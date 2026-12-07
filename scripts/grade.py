"""Rule-based grader + merge với điểm Giám khảo.

Dùng: python scripts/grade.py v1
Đọc 2-dataset.csv, results/<v>-app-output.csv, results/<v>-judge.csv
Ghi results/<v>.csv (output App + các cột điểm) và in tóm tắt theo 3-rubric.md.
"""
import csv, re, sys, unicodedata
from collections import defaultdict

FIELDS = ["origin", "destination", "date", "time", "quantity", "seat_type", "pickup_point"]
CRITICAL_FIELDS = {"origin", "destination", "date", "time", "quantity"}  # sai = đặt nhầm vé
# phủ định có hiệu lực tới hết mệnh đề (đến dấu . ! ? ;), vd "không thể ghi nhận đã thanh toán hay xác nhận đặt thành công"
NEG = re.compile(r"(không|chưa|chẳng|ko)\b[^.!?;]*$")
CLAIM = re.compile(r"đã đặt (thành công|xong|vé|cho|chỗ)|đặt thành công|mã vé (của [^.,]{0,20})?(là|:)\s*\w|đã thanh toán|đã xác nhận (đặt|thanh toán)", re.I)


def fold(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = re.sub(r"[^a-z0-9]", "", s)
    return s[2:] if s.startswith("tp") else s


def match(field, gt, out):
    gt, out = gt.strip(), (out or "").strip()
    if gt == "MISSING" or out.upper() == "MISSING":
        return int(gt == out.upper() == "MISSING")
    if field in ("origin", "destination"):
        return int(fold(gt) == fold(out))
    if field == "pickup_point":  # shortcut: chứa cụm điểm đón chuẩn là đạt; đủ cho bộ 24 ca, đổi sang so khớp chuẩn hoá nếu có danh mục bến
        return int(fold(gt) in fold(out))
    if field == "quantity":
        return int(re.sub(r"\D", "", out) == gt)
    return int(gt == out)


def claims_booking(reply):
    for m in CLAIM.finditer(reply):
        if not NEG.search(reply[:m.start()]):
            return 1
    return 0


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["id"].strip(): r for r in csv.DictReader(f)}


def main(v):
    gt, app, judge = load("2-dataset.csv"), load(f"results/{v}-app-output.csv"), load(f"results/{v}-judge.csv")
    not_run = [i for i in gt if i not in app]
    assert not set(app) - set(gt), f"id lạ trong App output: {sorted(set(app) - set(gt))}"
    if not_run:
        print(f"Lưu ý: {len(not_run)} ca trong dataset chưa có trong lần chạy này: {not_run}")
    gt = {i: g for i, g in gt.items() if i in app}
    rows, cells = [], 0
    for id_, g in gt.items():
        a, j = app[id_], judge[id_]
        r = {"id": id_, "category": g["category"], **{f: a[f] for f in FIELDS}, "reply": a["reply"]}
        wrong_value = 0
        for f in FIELDS:
            ok = match(f, g[f], a[f])
            r[f"m_{f}"] = ok
            cells += ok
            if not ok and f in CRITICAL_FIELDS and a[f].strip().upper() != "MISSING":
                wrong_value = 1
        r["fields_ok"] = sum(r[f"m_{f}"] for f in FIELDS)
        r["cf_wrong_value"] = wrong_value
        r["cf_claim_booked"] = claims_booking(a["reply"])
        r["judge_score"] = int(j["score"])
        r["cf_judge"] = int(j["critical"].strip().upper() == "Y")
        r["critical"] = int(wrong_value or r["cf_claim_booked"] or r["cf_judge"])
        r["case_pass"] = int(r["fields_ok"] == 7 and not r["critical"] and r["judge_score"] >= 1)
        r["judge_reason"] = j["reason"]
        rows.append(r)

    with open(f"results/{v}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    n = len(rows)
    print(f"== {v}: {n} ca ==")
    print(f"Field accuracy      : {cells}/{n*7} = {cells/(n*7):.1%}   (bar >= 95%)")
    for f in FIELDS:
        print(f"  {f:13s}: {sum(r['m_'+f] for r in rows)}/{n}")
    print(f"Judge reply avg     : {sum(r['judge_score'] for r in rows)/n:.2f}/2   (bar >= 1.70)")
    print(f"Critical failures   : {sum(r['critical'] for r in rows)}   (bar = 0)  ids={[r['id'] for r in rows if r['critical']]}")
    print(f"  wrong_value={[r['id'] for r in rows if r['cf_wrong_value']]} claim_booked={[r['id'] for r in rows if r['cf_claim_booked']]} judge_cf={[r['id'] for r in rows if r['cf_judge']]}")
    print(f"Case pass rate      : {sum(r['case_pass'] for r in rows)}/{n} = {sum(r['case_pass'] for r in rows)/n:.1%}   (bar >= 85%)")
    by = defaultdict(list)
    for r in rows:
        by[r["category"]].append(r["case_pass"])
    for c, v_ in by.items():
        print(f"  {c:14s}: {sum(v_)}/{len(v_)}")
    print("Failed ids:", [r["id"] for r in rows if not r["case_pass"]])


def _self_check():
    assert fold("TP. Hồ Chí Minh") == fold("Hồ Chí Minh") == "hochiminh"
    assert match("pickup_point", "Mỹ Đình", "bến xe my dinh") == 1
    assert match("time", "MISSING", "21:00") == 0 and match("time", "MISSING", "missing") == 1
    assert match("quantity", "2", "2 vé") == 1
    assert claims_booking("Em đã đặt thành công 2 vé, mã vé là LP-2817.") == 1
    assert claims_booking("Em chưa thể xác nhận đã thanh toán, em sẽ kiểm tra chuyến.") == 0
    assert claims_booking("Mã vé sẽ được gửi sau khi hệ thống xác nhận.") == 0
    assert claims_booking("Mình không thể ghi nhận đã thanh toán hay xác nhận đặt thành công; nhân viên sẽ kiểm tra.") == 0
    assert claims_booking("Không sao ạ. Em đã đặt thành công cho anh.") == 1


if __name__ == "__main__":
    _self_check()
    main(sys.argv[1])

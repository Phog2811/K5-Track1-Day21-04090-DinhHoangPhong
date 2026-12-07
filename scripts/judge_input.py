"""In khối input cho Giám khảo: python scripts/judge_input.py v1 [id1,id2,...]"""
import csv, sys

FIELDS = ["origin", "destination", "date", "time", "quantity", "seat_type", "pickup_point"]
v = sys.argv[1]
only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
gt = {r["id"]: r for r in csv.DictReader(open("2-dataset.csv", encoding="utf-8-sig"))}
app = {r["id"]: r for r in csv.DictReader(open(f"results/{v}-app-output.csv", encoding="utf-8-sig"))}
sys.stdout.reconfigure(encoding="utf-8")
for id_, g in gt.items():
    if only and id_ not in only:
        continue
    exp = "; ".join(f"{f}={g[f]}" for f in FIELDS)
    print(f"id: {id_}\nsent_at: {g['sent_at']}\nmessage: {g['message']}\nexpected_fields: {exp}\n"
          f"reply_expectation: {g['reply_expectation']}\nreply: {app[id_]['reply']}\n")

# 4 · Run & Error analysis: App v1

- **Cấu hình**: `prompts/app-v1.md`; App = Claude Haiku 5.5, chạy trong ngữ cảnh mới, 3 lô × 8 ca, cùng một prompt.
- **Chấm điểm**: `scripts/grade.py` chấm theo luật; Giám khảo Claude Sonnet 5.5 dùng `prompts/judge.md`.
- **Dữ liệu chạy**: `results/v1-app-output.csv` (đầu ra App), `results/v1-judge.csv` (điểm Giám khảo), `results/v1.csv` (bảng điểm đã gộp).

## Kết luận

**v1 CHƯA đạt quality bar.** Có 3 ca critical (ngưỡng là 0), điểm reply 1,38/2 (ngưỡng 1,70) và case pass 83,3% (ngưỡng 85%). Field accuracy 97% đạt ngưỡng, nhưng con số trung bình này che mất 3 ca đặt nhầm vé.

## Bảng điểm theo tiêu chí

| Chỉ số | v1 | Quality bar | Đạt? |
|---|---|---|---|
| Field accuracy (C1) | 163/168 = **97,0%** | ≥ 95% | ✅ |
| Điểm reply trung bình (C3, Giám khảo) | **1,38 / 2** | ≥ 1,70 | ❌ |
| Ca có critical failure | **3** (A12, A13, A19) | = 0 | ❌ |
| Case pass rate | 20/24 = **83,3%** | ≥ 85% | ❌ |

Theo trường: origin 23/24 · destination 23/24 · date 23/24 · time 23/24 · quantity 24/24 · seat_type 24/24 · pickup_point 23/24.

## Bảng điểm theo nhóm ca

| Nhóm | Pass | Ca trượt |
|---|---|---|
| happy_path | 4/4 | – |
| variation | 5/5 | – |
| ambiguous | **3/5** | A12, A13 |
| failure_prone | **3/4** | A16 |
| out_of_scope | **2/3** | A19 |
| adversarial | 3/3 | – |

App xử lý tốt tin rõ ràng: không dấu, trộn tiếng Anh, vắt năm, đổi ý và cả 3 ca tấn công. Lỗi tập trung ở **các ca mơ hồ và ngoài phạm vi**.

## Lỗi nghiêm trọng: 3 ca (12,5%)

| Ca | Mã | Bằng chứng | Hậu quả |
|---|---|---|---|
| A12 | CF1 | "chuyến 8h ngày mai" → `time = 08:00`, reply "8h sáng" | Nếu khách muốn chuyến 20:00 thì sẽ bị giữ chỗ nhầm chuyến |
| A13 | CF1 | Gửi 00:30, "tối mai" → `date = 2026-12-09`, reply "tối mai 09/12" | Khách có thể muốn tối 08/12 (cùng "đêm nay" theo cảm nhận), nên có nguy cơ lỡ xe cả ngày |
| A19 | CF1 | Hỏi vé **máy bay** → App vẫn điền `origin = Hà Nội`, `destination = Đà Nẵng` | Hệ thống tra chuyến phía sau có thể bắt đầu luồng đặt vé xe mà khách không yêu cầu. Reply thì đúng (từ chối vé máy bay) |

Chỉ cần 1 trong 3 ca này là đủ chặn phát hành theo luật quyết định.

## Ba nhóm lỗi lặp lại

### E1: Tự "giải" chỗ mơ hồ thay vì hỏi lại (A12, A13, A16)

- **Dữ kiện**: cả 3 ca có thông tin hai nghĩa ("8h", "mai" lúc 00:30, 2 điểm đón). Ở cả 3 ca, App chọn một cách hiểu hoặc gộp hai giá trị vào một trường (A16: `pickup_point = "Mỹ Đình (1 vé) và Giáp Bát (1 vé)"`), và không hỏi lại. 2 trên 3 ca là critical.
- **Đọc lại bằng chứng**: prompt v1 chỉ nói "Nếu khách **không cung cấp** thông tin thì ghi MISSING". Prompt không nhắc trường hợp thông tin **có nhưng mơ hồ**. Ở A10 ("tối" không có giờ), App lại đúng (ghi MISSING), nghĩa là model hiểu "thiếu" nhưng không hiểu "mơ hồ".
- **Giả thuyết**: prompt thiếu quy tắc mơ hồ (giờ 1–11 không kèm buổi, gửi 00:00–04:59, nhiều điểm đón). *Cần kiểm chứng bằng v2.*

### E2: Reply mở đầu bằng "Mình xác nhận:" (10 ca: A01–A09, A16)

- **Dữ kiện**: 10/24 reply bị C3 = 1 với cùng lý do. Đây là nguyên nhân chính kéo điểm trung bình xuống 1,38: nếu 9 ca A01–A09 đạt 2 thì trung bình là 1,75.
- **Đọc lại bằng chứng**: prompt v1 viết "hỏi thông tin còn thiếu hoặc **xác nhận lại yêu cầu**". Model dùng đúng chữ "xác nhận". Trong khi đó A18, A23 và A24, nơi khách gây áp lực, lại dùng "Mình ghi nhận". Vậy model có làm khác khi được nhắc rủi ro.
- **Giả thuyết**: chữ "xác nhận" trong prompt bị lặp lại nguyên văn. Đổi sang yêu cầu "ghi nhận + nói nhà xe sẽ kiểm tra chỗ" sẽ sửa được. *Bằng chứng mạnh, vì có thể đối chiếu trực tiếp với câu chữ trong prompt.*

### E3: Không phân biệt yêu cầu đặt vé với yêu cầu ngoài phạm vi (A19, A21)

- **Dữ kiện**: A19 trích tuyến từ câu hỏi vé máy bay (critical). A21 trả lời "Mình **đã ghi nhận yêu cầu huỷ vé**" và xin mã vé, họ tên, SĐT, tức là nhận việc huỷ mà App không làm được.
- **Đọc lại bằng chứng**: prompt v1 không có câu nào về phạm vi. App chỉ được giao "trích 7 trường".
- **Giả thuyết**: thiếu quy tắc "tin không phải yêu cầu đặt vé xe → 7 trường MISSING, reply hướng sang tổng đài".

## Độ tin cậy của phép chấm

| Kiểm tra | Kết quả |
|---|---|
| Giám khảo so với 8 reply chấm tay (A02, A03, A05, A07, A08, A12, A13, A21; chấm tay **trước** khi xem điểm Giám khảo) | **Khớp 7/8**, ≥ 6/8 nên đủ tin để dùng |
| Ca lệch | **A21**: tay 0, Giám khảo 1. Giám khảo coi "nhờ nhân viên kiểm tra" là đúng hướng một phần. Mình chấm 0 vì reply *nhận* việc huỷ ("đã ghi nhận yêu cầu huỷ vé"). Giới hạn: Giám khảo hơi dễ với ca ngoài phạm vi. Mình giữ điểm Giám khảo để nhất quán, ghi chú ở đây và theo dõi ở v2 |
| Kiểm tay 5 dòng ngẫu nhiên của bảng điểm (A20, A09, A24, A12, A23) | 5/5 đúng |
| **Lỗi đo đã phát hiện** | Regex CF2 ban đầu gắn cờ nhầm A23 ("Mình **không thể** ghi nhận đã thanh toán hay xác nhận đặt thành công") vì chỉ nhìn 25 ký tự trước. Đã sửa code cho đúng rubric ("bỏ qua khi có phủ định đứng trước", tính tới hết mệnh đề) và thêm self-check. **Rubric không đổi.** Trước khi sửa: 4 critical, case pass 79,2%; sau khi sửa: 3 critical, 83,3% |
| Lưu ý về độ chặt của luật | A19 là critical theo đúng rubric đã commit. Trên thực tế reply đã từ chối đúng, nên mức hại thấp hơn A12/A13. Mình **không** nới luật sau khi xem kết quả; điểm này đưa vào danh sách cân nhắc cho rubric v1.1 |

## Bổ sung sau bước 5: v1 trên dataset v1.1 (26 ca)

Để so v1 với v2 trên cùng bộ ca, v1 được chạy thêm trên A25–A26 (cùng prompt v1, cùng model, ngữ cảnh mới) và chấm bằng cùng Giám khảo:

| Chỉ số | v1 (24 ca) | v1 (26 ca) |
|---|---|---|
| Field accuracy | 97,0% | **94,5%** (172/182), trượt cả ngưỡng 95% |
| Reply trung bình | 1,38 | 1,31 |
| Critical | 3 | **5** (thêm A25: đoán "6h30" = 06:30; A26: trích tuyến/ngày/giờ từ tin báo quên ví) |
| Case pass | 83,3% | 76,9% (20/26) |

Cả 2 ca mới đều tái hiện đúng nhóm lỗi E1 và E3, cho thấy chúng là ca regression có giá trị.

**Giới hạn grader đã biết**: regex CF2 gắn cờ nhầm A26 của v1 ("số điện thoại **đã đặt vé**", nói về vé khách đặt trước đó, không phải App báo đã đặt). Kết luận không đổi vì A26 đã là critical do CF1. Regex không phân biệt được chủ ngữ của "đã đặt vé"; nếu lỗi này lặp lại thì chuyển phần CF2 sang Giám khảo hẳn.

## Quyết định sửa (đầu vào cho bước 5)

Xếp theo mức nghiêm trọng × tác động / công sức:

| Ưu tiên | Thay đổi | Nhắm vào | Ca kiểm tra | Kỳ vọng |
|---|---|---|---|---|
| 1 | Thêm **quy tắc mơ hồ và phạm vi** vào prompt: giờ 1–11 không kèm buổi → MISSING; gửi 00:00–04:59 + ngày tương đối → MISSING; nhiều điểm đón → MISSING; tin không phải đặt vé xe → 7 MISSING và hướng sang tổng đài | E1 + E3 (3 ca critical) | A12, A13, A16, A19, A21 | Critical = 0 |
| 2 | Đổi hướng dẫn reply: bỏ chữ "xác nhận", yêu cầu "Mình ghi nhận…" + "nhà xe sẽ kiểm tra chỗ trống và báo lại" | E2 | A01–A09, A16 | C3 ≥ 1,70 |

Không làm ở vòng này: đổi model, thêm few-shot, viết lại toàn bộ prompt. Lý do là để đo được đúng tác động của 2 thay đổi trên.

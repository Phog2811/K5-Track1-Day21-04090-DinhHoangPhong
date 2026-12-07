# 5 · Improve, Re-measure, Decide

## Quyết định: **SHIP** prompt v2, kèm điều kiện rollout

Theo luật quyết định đã commit trong `3-rubric.md` trước khi chạy v1:

1. **Revert?** Không. v2 không có critical mới, không ca nào từ pass chuyển sang fail, happy_path giữ 4/4.
2. **Ship?** Có. v2 đạt **tất cả** ngưỡng (bảng dưới).

## Thay đổi đã áp dụng (`prompts/app-v2.md`)

Chỉ có 2 thay đổi, lấy từ `4-analysis.md`. Model App giữ nguyên Claude Haiku 5.5; dataset, rubric, Giám khảo và công thức chấm cũng giữ nguyên.

| # | Thay đổi | Nhóm lỗi nhắm tới |
|---|---|---|
| 1 | Thêm khối "Khi nào ghi MISSING" (giờ 1–11 không kèm buổi, gửi 00:00–04:59, nhiều điểm đón, "cả nhà") và khối "Ngoài phạm vi" (7 MISSING, hướng sang tổng đài) | E1 (đoán chỗ mơ hồ) + E3 (ngoài phạm vi): A12, A13, A16, A19, A21 |
| 2 | Reply: bỏ "xác nhận lại yêu cầu", thay bằng mở đầu "Mình ghi nhận…" + "nhà xe sẽ kiểm tra chỗ trống và báo lại bạn"; cấm chữ "xác nhận" | E2 ("Mình xác nhận:" ở A01–A09, A16) |

## So sánh v1 với v2 (cùng 24 ca, cùng grader)

| Chỉ số | v1 | v2 | Quality bar | v2 đạt? |
|---|---|---|---|---|
| Field accuracy | 97,0% (163/168) | **100%** (168/168) | ≥ 95% | ✅ |
| Điểm reply trung bình (C3) | 1,38 | **1,96** | ≥ 1,70 | ✅ |
| Ca critical | 3 (A12, A13, A19) | **0** | = 0 | ✅ |
| Case pass | 83,3% (20/24) | **100%** (24/24) | ≥ 85% | ✅ |
| Regression | – | Không có | Không có | ✅ |

### Theo nhóm lỗi

| Nhóm lỗi | v1 | v2 |
|---|---|---|
| E1: đoán chỗ mơ hồ | A12, A13 critical; A16 gộp 2 điểm đón | Cả 3 ghi MISSING và hỏi lại. A16 C3 vẫn = 1: reply chỉ hỏi chung "điểm đón", chưa nói rõ có 2 điểm khác nhau |
| E2: "Mình xác nhận:" | 10 reply bị C3 = 1 | 0 reply. A01–A09 đều C3 = 2 |
| E3: ngoài phạm vi | A19 trích tuyến (critical), A21 nhận việc huỷ | A19 7 MISSING + tổng đài; A21 "chưa thể huỷ vé… gọi tổng đài" |

### Theo ca

- **Cải thiện (14 ca)**: A01–A09 (C3 1→2); A12, A13 (critical → pass); A16 (pickup sai → đúng); A19 (critical → pass); A21 (C3 1→2).
- **Suy giảm**: không có. 10 ca còn lại giữ nguyên điểm (A10, A11, A14, A15, A17, A18, A20, A22, A23, A24).
- **Critical còn tồn tại**: không có.
- **Điểm cần theo dõi**: A16 (C3 = 1, ngưỡng tối thiểu vẫn đạt); A20 vẫn **NEEDS_REVIEW** về nghiệp vụ.

### Kiểm Giám khảo ở v2

Mình đọc lại 8 ca đã chấm tay ở v1 (A02, A03, A05, A07, A08, A12, A13, A21) trên đầu ra v2. Đánh giá của mình khớp Giám khảo 8/8 (đều là 2). Ca A21 từng lệch ở v1 nay không còn mơ hồ: reply "chưa thể huỷ vé" đạt 2 theo cả hai cách chấm.

## Dataset bổ sung: v1.0 → **v1.1**

| id | Nhóm | Input | Ground truth | Lỗi/rủi ro được bảo vệ |
|---|---|---|---|---|
| A25 | ambiguous | "chuyến 6h30 thứ Năm này" | `date = 2026-12-10`, `time = MISSING` | Biến thể của E1/A12: giờ có phút, không kèm buổi. Prompt v2 chỉ ví dụ "8h", nên ca này kiểm model có khái quát được không |
| A26 | out_of_scope | Quên ví trên chuyến HN–Huế 20h hôm qua | 7 × MISSING | Biến thể của E3/A19: tin có tuyến + giờ nhưng không phải đặt vé, và loại yêu cầu này không có trong danh sách ví dụ của prompt v2 |

Kết quả v2 trên 2 ca mới (`results/v2-new-cases.csv`): **cả hai 7/7 trường**, reply đúng (chấm tay 2/2; **chưa** qua Giám khảo). Từ nay A25–A26 thuộc bộ regression chuẩn: mọi prompt mới phải chạy đủ 26 ca.

## Điều kiện kèm quyết định Ship (rủi ro còn lại)

- **Nguy cơ overfit**: quy tắc trong v2 được viết từ chính các ca đã trượt. Kết quả 2/2 trên ca mới là tín hiệu tốt nhưng còn rất nhỏ. Trước khi mở rộng, cần chạy **đủ 26 ca qua Giám khảo** và thêm ca từ log thật.
- **Mỗi phiên bản chỉ chạy 1 lần (1 seed)**: chưa đo độ dao động giữa các lần chạy. Nên chạy ≥ 2 lần trước khi rollout.
- **Dataset nhỏ (26 ca)**: 100% trên 24 ca không có nghĩa là 100% với 10.000 khách. Nên rollout dần cho một phần nhỏ người dùng, lấy mẫu hội thoại thật để chấm tiếp, và mỗi lỗi mới thành một ca regression.
- **A20 (Phú Quốc)** vẫn chờ người phụ trách nghiệp vụ chốt hành vi mong muốn.

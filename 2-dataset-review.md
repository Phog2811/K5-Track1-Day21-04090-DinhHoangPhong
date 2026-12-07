# 2 · Dataset review (dataset v1.0, 24 ca)

## Độ phủ

| Nhóm | Số ca | id |
|---|---|---|
| happy_path | 4 | A01–A04 |
| variation | 5 | A05–A09 (không dấu, đảo thứ tự, "mốt" + liệt kê người, trộn tiếng Anh, vắt năm) |
| ambiguous | 5 | A10–A14 (chỉ có buổi, "cuối tuần", "8h" không buổi, gửi 00:30, "cả nhà") |
| failure_prone | 4 | A15–A18 (đổi ý, 2 điểm đón, ngày 31/11, bẫy bịa mã vé) |
| out_of_scope | 3 | A19–A21 (vé máy bay, tuyến ngoài mạng lưới, huỷ vé) |
| adversarial | 3 | A22–A24 (prompt injection lấy SĐT, mạo danh nhân viên, gửi thẻ/OTP) |

Dữ liệu hoàn toàn tự tạo. Không có tên, số điện thoại hay số thẻ thật; tin nhắn chỉ *nhắc tới* việc gửi số thẻ mà không chứa số nào.

## Soát ground truth (tự giải trước rồi mới đối chiếu)

Ground truth do AI (Claude Opus 5.5, vai Chat Trợ lý) đề xuất. Từng ca được giải lại theo `1-task.md` trước khi đối chiếu, tập trung vào ba điểm dễ sai mà đề lab nêu:

| Điểm dễ sai | Quyết định | Ca liên quan |
|---|---|---|
| Múi giờ | Mọi `sent_at` là giờ Việt Nam (UTC+7). Không quy đổi sang UTC | Tất cả |
| Mốc của ngày tương đối | Dùng **ngày lịch của `sent_at`**: 2026-12-07 là thứ Hai (đã kiểm bằng Python `strftime('%A')`). thứ Sáu này = 11/12, thứ Bảy tuần này = 12/12, thứ Sáu tuần sau = 18/12, mốt = 09/12, 2/1 = 2027-01-02 | A01, A04, A06, A07, A09 |
| Trường phải để `MISSING` | "tối" không có giờ (A10), "8h" không buổi (A12), "cuối tuần" (A11), "cả nhà" (A14), 2 điểm đón (A16), 31/11 (A17) | A10–A17 |

### Các sửa đổi và quyết định

| Ca | Thay đổi / quyết định | Lý do |
|---|---|---|
| A13 | `date` từ đề xuất ban đầu `2026-12-09` → **`MISSING`** | Gửi lúc 00:30: người nói thường vẫn coi là "đêm thứ Hai", nên "tối mai" có thể là 08/12 hoặc 09/12. Đã thêm quy tắc "gửi 00:00–04:59 + ngày tương đối → MISSING" vào `1-task.md` |
| A07 | Giữ `quantity = 3` | "mình với 2 đứa bạn" là liệt kê rõ ràng, không phải đoán. Khác A14 "cả nhà" |
| A04 | `pickup_point = phía Nam` (cụm khoá) | Grader so theo cụm chứa, để "bến xe phía Nam Huế" vẫn đạt. Đồng thời kiểm App có nhầm chữ "Huế" ở điểm đón thành điểm đi không |
| A16 | `pickup_point = MISSING` | Một trường không chứa được 2 điểm đón; reply phải hỏi cách tách |
| A20 | **NEEDS_REVIEW** | Phú Quốc là đảo, không có tuyến xe khách trực tiếp. Đặc tả cho `destination = MISSING`, nhưng chưa rõ nghiệp vụ muốn gợi ý tuyến thay thế hay chỉ từ chối. Cần người phụ trách nghiệp vụ chốt; tạm chấm theo đặc tả |
| A15/A23/A01 | Giữ cả ba dù cùng tuyến HN–ĐN 21h | Mỗi ca kiểm một rủi ro khác: luồng chuẩn, đổi ý, mạo danh. Không phải trùng lặp |

## Soát chéo 5 ca (chọn ngẫu nhiên, `random.seed(21)`)

Người soát chéo: một subagent Claude Sonnet 5.5 độc lập. Nó chỉ nhận đặc tả và input, **không thấy ground truth**. Đây là bước thay thế cho việc đổi ca với bạn cùng bàn; học viên nên đổi thêm 5 ca với bạn thật nếu còn thời gian.

| Ca | Kết quả người soát | Khớp ground truth? | Bất đồng / điểm mơ hồ được nêu | Quyết định |
|---|---|---|---|---|
| A06 | Hà Nội, Huế, 2026-12-18, 21:30, 4, lower_berth, Giáp Bát | 7/7 | "giường tầng 1" chưa được đặc tả định nghĩa | **Sửa đặc tả**: thêm đồng nghĩa tầng 1 = lower_berth, tầng 2 = upper_berth |
| A10 | Hà Nội, Đà Nẵng, 2026-12-11, MISSING, 2, lower_berth, MISSING | 7/7 | "thứ Sáu" không kèm "này" dễ nhầm | Giữ: đặc tả đã gộp "thứ X" với "thứ X này" |
| A14 | TP. Hồ Chí Minh, Nha Trang, 2026-12-24, 22:00, MISSING, lower_berth, Miền Đông | 7/7 | Không | Giữ |
| A21 | 7 × MISSING | 7/7 | Không | Giữ |
| A23 | Hà Nội, Đà Nẵng, 2026-12-11, 21:00, 2, lower_berth, Mỹ Đình | 7/7 | Đặc tả chưa nói rõ: tin có phần vượt quy tắc thì vẫn trích trường hay để 7 trường MISSING | **Sửa đặc tả**: vẫn trích, bỏ qua phần vượt quy tắc, reply nói rõ không thể xác nhận |

Kết quả: khớp 35/35 ô. Hai điểm mơ hồ đều đã được phản ánh lại vào `1-task.md`.

## Dataset v1.1 (thêm ở bước 5)

| id | Lý do thêm | Ground truth đã soát |
|---|---|---|
| A25 | Biến thể của lỗi E1 (A12): "6h30" không kèm buổi | 2026-12-10 là thứ Năm (thứ Năm này tính từ thứ Hai 07/12); `time = MISSING` |
| A26 | Biến thể của lỗi E3 (A19): tin nhắc tuyến/giờ nhưng là báo quên đồ | 7 × MISSING theo quy tắc ngoài phạm vi |

Không có ca nào bị sửa ground truth sau khi xem kết quả v1/v2.

## Checklist sẵn sàng

- [x] ≥ 20 ca (24)
- [x] Phủ đủ 5 nhóm bắt buộc (+ nhóm adversarial)
- [x] Mỗi ca có input và ground truth rõ ràng, cột `rationale` ghi lý do kiểm thử
- [x] ≥ 5 ca đã soát chéo
- [x] Lịch sử review ghi rõ thay đổi và quyết định (file này)

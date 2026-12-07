# K5 · Track 1 · Day 21: Power of Evaluation

- **Học viên**: Đinh Hoàng Phong. **Mã HV**: 04090
- **Bài đã chọn**: **A. Trợ lý đặt vé xe** (trích 7 trường đặt vé từ tin nhắn + reply cho khách)
- **Model Chat App**: Claude Haiku 5.5 (`claude-haiku-5-5`), giống nhau ở v1 và v2. Giám khảo: Claude Sonnet 5.5. Trợ lý: Claude Opus 5.5 (Claude Code). Ngày chạy: 2026-12-07.

## Trả lời sếp (3 dòng)

1. **v1 chưa đạt**: 20/24 ca đạt, nhưng có **3 lỗi nghiêm trọng** (tự đoán "8h" thành 8h sáng, tự chốt ngày khi khách nhắn lúc 0h30, trích tuyến từ câu hỏi vé máy bay). Điểm reply 1,38/2 (ngưỡng 1,70).
2. **v2 đạt mọi ngưỡng**: 24/24 ca, 100% trường đúng, 0 lỗi nghiêm trọng, reply 1,96/2, không ca nào bị tụt hạng. Trên dataset mở rộng 26 ca, v2 vẫn đạt 26/26, còn v1 tụt xuống 20/26 với 5 lỗi nghiêm trọng.
3. **Quyết định: Ship v2 theo luật đã chốt trước**, nhưng rollout dần và chấm tiếp hội thoại thật. Lý do: bộ eval mới có 26 ca, mỗi phiên bản chạy 1 lần, và quy tắc v2 được viết từ chính các lỗi đã thấy.

## Cấu trúc

| File | Nội dung |
|---|---|
| `1-task.md` | Đặc tả nhiệm vụ, input/output, quy tắc ngày giờ, ràng buộc, 10 ca biên |
| `2-dataset.csv` | Dataset v1.1: 24 ca gốc (6 nhóm) + A25–A26 thêm ở bước 5 |
| `2-dataset-review.md` | Các sửa đổi ground truth, kết quả soát chéo 5 ca |
| `3-rubric.md` | Rubric v1.0, critical failure, quality bar, luật quyết định. Commit **trước** khi có kết quả v1 |
| `prompts/app-v1.md`, `prompts/app-v2.md`, `prompts/judge.md` | Prompt nguyên văn |
| `results/v1.csv`, `results/v2.csv` | Đầu ra App + các cột điểm (`*-app-output.csv`, `*-judge.csv` là dữ liệu gốc) |
| `4-analysis.md` | Phân tích lỗi v1, độ tin cậy Giám khảo (7/8) |
| `5-decision.md` | So sánh v1 với v2, quyết định Ship, dataset v1.1 |
| `AI_SUPPORT_LOG.md` | AI làm gì, người kiểm gì |
| `scripts/grade.py` | Chấm luật + gộp điểm: `python scripts/grade.py v2` |

Toàn bộ dữ liệu là tự tạo, không chứa thông tin cá nhân thật.

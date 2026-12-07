# AI Support Log

Công cụ đã dùng (ngày 2026-12-07):

- **Chat Trợ lý**: Claude Code (Claude Opus 5.5). Đọc đề lab trên trang khoá học, soạn đặc tả, dataset, rubric, script chấm, báo cáo, và điều phối các chat bên dưới.
- **Chat App**: Claude Haiku 5.5. Mỗi lần chạy là một subagent với **ngữ cảnh mới**, không dùng tool. Chỉ nhận prompt App và input (`id | sent_at | message`), **không** thấy đáp án hay rubric.
- **Chat Giám khảo**: Claude Sonnet 5.5. Mỗi lần chấm là một subagent với ngữ cảnh mới. Chỉ nhận `prompts/judge.md`, đáp án và reply của App.
- **Người soát chéo**: Claude Sonnet 5.5, ngữ cảnh mới. Chỉ nhận đặc tả và 5 input, không thấy ground truth.

Luồng thông tin đi một chiều: input → App → Giám khảo → hồ sơ eval. App không bao giờ thấy đáp án.

| Việc | AI hay người? | Kiểm lại thế nào |
|---|---|---|
| Đọc 7 chặng lab và slide trên trang khoá học | AI (Trợ lý), qua trình duyệt sau khi học viên tự đăng nhập | Phát hiện trang thiếu đặc tả chi tiết của bài A, nên hỏi học viên chọn bài. **Học viên chọn A** và chọn cách chạy App/Giám khảo bằng subagent riêng |
| Viết đặc tả `1-task.md` (7 trường, quy tắc ngày giờ, 10 ca biên) | AI | Kiểm thứ trong tuần bằng Python (`2026-12-07` = thứ Hai). Sửa đặc tả 2 chỗ sau soát chéo: "tầng 1" = lower_berth, và tin có phần vượt quy tắc vẫn trích trường |
| Sinh 24 ca và ground truth | AI | Tự giải lại từng ca theo đặc tả. Sửa **A13** (`date` 2026-12-09 → MISSING, vì gửi 00:30). Gắn **A20** là NEEDS_REVIEW (nghiệp vụ Phú Quốc chưa rõ) |
| Soát chéo 5 ca ngẫu nhiên | AI (subagent độc lập, không thấy đáp án) | Khớp 35/35 ô. 2 điểm mơ hồ được đưa lại vào đặc tả. **Chưa** đổi ca với bạn cùng bàn thật |
| Vibe check 5 input → kiểu hỏng cho rubric | AI (App) chạy, AI (Trợ lý) đọc | Ghi 3 kiểu hỏng thật (đoán "8h", "Mình xác nhận:", thiếu bước tiếp theo) vào `3-rubric.md` |
| Đề xuất rubric, critical failure, quality bar, luật quyết định | AI | Commit `3-rubric.md` **trước** khi có `results/v1.csv` (xem `git log`). Không đổi rubric sau khi xem kết quả |
| Script chấm luật `scripts/grade.py` | AI | Có self-check bằng assert. **Phát hiện lỗi đo**: regex CF2 gắn cờ nhầm A23 vì không thấy phủ định ở xa trong mệnh đề. Đã sửa code cho đúng rubric (rubric không đổi) và thêm assert cho ca đó |
| Chấm tay 8 reply v1 | AI (Trợ lý), **trước** khi xem điểm Giám khảo | Lưu ở `results/v1-hand-scores.csv`. Khớp Giám khảo 7/8 (lệch ở A21: Giám khảo dễ hơn) |
| Chấm reply bằng Giám khảo (v1, v2) | AI (Giám khảo) | Kiểm tay 5 dòng ngẫu nhiên của bảng điểm v1: 5/5 đúng. Đọc lại 8 ca ở v2: khớp 8/8 |
| Phân tích lỗi, chọn 2 thay đổi cho prompt v2 | AI | Đọc lại từng ca trong mỗi nhóm lỗi, đối chiếu với câu chữ trong prompt v1 (ví dụ chữ "xác nhận lại yêu cầu" xuất hiện nguyên văn trong prompt v1) |
| Thêm A25–A26, chạy lại v1 và v2 trên 26 ca | AI | Chạy cả v1 và v2 trên ca mới (ngữ cảnh mới) và chấm bằng cùng Giám khảo. v1 trượt cả 2 (critical), v2 đạt cả 2. Phát hiện thêm một chỗ regex gắn cờ nhầm ở A26 của v1 ("số điện thoại đã đặt vé"); không đổi kết luận, đã ghi vào giới hạn ở `4-analysis.md` |
| Chốt quyết định Ship | Áp luật đã commit; **học viên cần duyệt lại** | Đối chiếu từng ngưỡng trong `5-decision.md` |

## Học viên cần tự kiểm trước khi nộp

Toàn bộ phần "người" ở trên (chấm tay, soát ground truth, quyết định) do Trợ lý AI làm thay theo yêu cầu của học viên. Để log trung thực và bài đạt đúng yêu cầu "người chịu trách nhiệm", học viên nên:

1. Tự đọc lại ground truth của vài ca khó (A07, A13, A16, A20) và đồng ý hoặc sửa.
2. Tự chấm lại 8 reply ở `results/v1-hand-scores.csv` và sửa file nếu có ý khác.
3. Đổi 5 ca với bạn cùng bàn (đề lab yêu cầu), rồi ghi kết quả vào `2-dataset-review.md`.
4. Đọc `5-decision.md` và xác nhận mình đồng ý với quyết định Ship cùng các điều kiện kèm theo.

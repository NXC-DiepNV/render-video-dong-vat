# Lệnh giao việc cho Codex

Mở **thư mục chứa AGENTS.md** trong VS Code rồi dán nội dung khối dưới vào Codex có quyền chỉnh sửa workspace.

```text
Hãy triển khai dự án phần mềm Wildlife Studio trong thư mục đang mở. Đọc AGENTS.md, README.md, TASKS.md, PROGRESS.md, các tài liệu docs, hợp đồng contracts và xem mã renderer trước khi sửa. Đây là yêu cầu viết và chạy ứng dụng. Khi hoàn thành tôi sẽ mở web local, nhập một tiêu đề tiếng Việt và bấm Tạo video. Từ đó ứng dụng tự nghiên cứu, viết kịch bản, chọn hành động có sẵn, render 2D trên máy, phối hiệu ứng và xuất hai MP4 cùng tệp TTS, SRT. Chỉ worker AI được gọi Codex CLI hoặc Antigravity CLI khi người vận hành chọn chế độ đó. Web và API không nhận lệnh shell.

Bắt đầu bằng kiểm tra môi trường và chạy test có sẵn. Triển khai theo TASKS.md, từ T00 đến T10, ưu tiên có một đường chạy xuyên suốt UI, API, MySQL, worker và video thật càng sớm càng tốt. Tái sử dụng renderer hiện có. Đừng chỉ trả lại kế hoạch, chỉ viết tài liệu hoặc dừng sau scaffold. Đừng sao chép video mẫu làm kết quả.

Dùng giao diện Next.js, API FastAPI, MySQL, Redis/Celery và Docker Compose. Cần chế độ fixture có nhãn và adapter Gemini thực cấu hình ở server. Nếu chưa có key, viết adapter, test bằng dữ liệu giả lập và hoàn thiện toàn bộ phần chạy được. Không dùng tài khoản Codex thay khóa AI. Không yêu cầu tôi nhập gì thêm cho từng tập ngoài tiêu đề. Xử lý rõ loài thiếu hình và nguồn thiếu bằng chứng.

Chạy test ở mỗi mốc. Sửa lỗi, tiếp tục những phần độc lập, cập nhật TASKS.md và PROGRESS.md. Không xóa dữ liệu hoặc thay đổi repo khác. Khi bàn giao, ghi rõ URL local, lệnh chạy, trường cấu hình một lần, bằng chứng render thật từ worker, kết quả test và phần chưa thể kiểm. Nếu hết phiên hãy lưu đúng task tiếp theo.
```

## Tiếp tục dự án ở phiên khác

```text
Đọc AGENTS.md, PROGRESS.md và TASKS.md. So trạng thái với source và test, tiếp tục task chưa đạt đầu tiên rồi làm tiếp các mốc phụ thuộc còn lại. Giữ nguyên quyết định và dữ liệu đang có. Chạy kiểm thử, cập nhật tiến độ, nêu rõ giới hạn xác minh.
```

## Bổ sung một loài sau khi bản đầu chạy

```text
Mở rộng Wildlife Studio cho chủ đề “Vì sao cá thòi lòi lên bờ được mà vẫn đào hang?”. Thực hiện quy trình bổ sung loài trong docs/05-RENDER.md. Kiểm chứng loài và sinh cảnh, tạo gói đồ họa, chuyển động, âm nền, dữ liệu thử và kiểm thử độc lập. Dựng thực qua UI từ tiêu đề mới, kiểm cảnh chuyển khí và giữ nguyên các ca mẫu trước. Không dùng lại thân cá rô phi cho cá thòi lòi.
```

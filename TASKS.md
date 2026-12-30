# Kế hoạch triển khai cho Codex

Dùng tài liệu này như backlog thực thi. Không đánh dấu xong bằng cách tạo file rỗng, mock giao diện hoặc in ra đường dẫn tới phim mẫu. Ghi bằng chứng vào PROGRESS.md. Các mốc T00–T10 dưới đây dành cho máy triển khai. Xem ghi nhận trên máy đích ở cuối tệp và báo cáo trong PROGRESS.md.

## T00 · Khảo sát và kiểm bộ dựng

- [x] Kiểm git status, đọc AGENTS, tài liệu và hợp đồng. Ghi rõ nền tảng, tài nguyên, điều kiện thiếu và các cổng đang dùng. Không thay dự án cũ tùy tiện.
- [x] Chạy test Python và ba trường hợp plan. Dựng proof cho eggs, draft cho ít nhất một tập, mở ảnh và nghe thử. Kiểm bằng ops/verify_run.py trên thư mục result của draft.
- [x] Kiểm tra Docker Desktop hoặc Docker Engine. Nếu không có Docker, tiếp tục phần mã và test không phụ thuộc, ghi phần chưa kiểm.
- **Đạt** khi tập eggs dùng slot 4 ở cảnh 01, tilapia dùng slot 1, ca chim không vẽ cá, test sai dữ liệu bị chặn.

## T01 · Khung mã và môi trường, sau T00

- [x] Thiết lập apps/web, services/studio, test, lockfile, quy ước lint, biến môi trường. Dựa trên docs/02. Không chuyển mã renderer thành bản sao bên trong backend.
- [ ] Tạo compose.yaml, image web, API và hai worker. Dùng dịch vụ health, migrate và dispatcher. Không dùng Docker socket làm phương tiện khởi động container con.
- [ ] Dùng db/001_core.sql viết migration Alembic, chỉ seed một dự án. Cấu hình persistent volume, kết nối MySQL, broker, kiểm tra startup và shutdown.
- **Đạt** khi compose config hợp lệ, DB trống nâng cấp thành công, khởi động lại giữ dữ liệu và web mở được trang với health thật.

## T02 · API và vòng đời, sau T01

- [x] Implement OpenAPI health, create, list, get, events, artifacts và chuẩn lỗi. ORM, repository, outbox, event stream dạng polling, idempotency và lease.
- [x] Kiểm request schema và DTO. Viết test hai request đồng thời, xung đột idempotency, phát trùng outbox. Tạo client TS từ hợp đồng.
- **Đạt** khi POST title trả 202 không chờ render, F5 còn run, cùng khóa không tạo hai công việc, gửi trùng message không làm lại công đoạn.

## T03 · Pipeline mẫu có video thật, sau T02

- [x] Tách FixtureProvider từ renderer/demo.py. Nạp đúng request, research, evidence, story. Kiểm evidence và compile_story. Lưu snapshot. Đẩy task tới worker-render qua outbox.
- [x] Dựng proof rồi render bằng mã từ thư mục input, kiểm tra file bằng ops/verify_run.py và ffprobe. Ghi event OK từng cảnh, ghép, kiểm, upload manifest. Tạo ZIP của tập không chứa bí mật.
- [x] Thử ngắt một worker rồi khôi phục. Không tạo hai bản ready khác nhau hoặc ghi đè một thư mục.
- **Đạt** khi từ HTTP tạo ra hai video mới, âm khớp, có tệp chỉnh sửa, hash và tiến độ thật. Thử khi không mount reference.

## T04 · Màn hình một tiêu đề, sau T02, kết nối T03

- [x] Trang tạo, gợi ý theo provider, lịch sử, trạng thái cấu hình, màn hình chi tiết, tiến độ và lỗi. Xử lý chữ tiếng Việt, focus, mạng chậm, submit đúp và F5.
- [x] Áp dụng docs/06. Không đưa JSON, provider selector hoặc ô climax bắt buộc ra luồng chính.
- **Đạt** khi người thử tạo phim mẫu từ web, rời trang, trở lại và xem được video qua URL đúng run.

## T05 · Bàn dựng và tệp, sau T03–T04

- [x] Hiện MP4 dọc, chọn hai bản đồng bộ vị trí, highlight theo khung, danh sách cảnh, nguồn, tệp TTS và ZIP. Hỗ trợ HTTP Range qua proxy, kiểm mobile.
- [x] So với ux/index.html. Thay dữ liệu hardcode bằng API typed. Viết test chuyển cảnh và tua trên bản có chữ.
- **Đạt** khi chọn cảnh 08 tập tilapia nhảy về 40 giây, cảnh 14 về 77 giây. Không để lộ URL nội bộ hay đọc file ngoài run.

## T06 · Nghiên cứu AI, có thể làm sau T02

- [x] Cài provider bằng interface. Cấu hình tên model qua env. Nghiên cứu có grounding, lấy nguồn thực, map tới evidence.schema và research.schema. Tách prompt khỏi mã UI. Kiểm thời gian và hạn mức.
- [x] Xử lý tiêu đề mơ hồ, thiếu nguồn, phản hồi sai định dạng, quota và xác thực. Tạo kiểm thử adapter với response đã ẩn khóa. Không lấy URL tự bịa từ model.
- **Đạt** khi thiếu nguồn có trạng thái riêng, mệnh đề có liên kết chứng cứ, chế độ thật không chuyển ngầm sang mẫu.

## T07 · Kịch bản và lập cảnh tự động, sau T03 và T06

- [x] Lọc pack theo loài và hành vi. Tự chọn hướng kể, xuất Story, validate, sửa giới hạn hai lượt rồi nối vào pipeline T03. Kiểm dùng đúng động tác và đúng nhịp nói.
- [x] Khi thiếu asset, ghi brief để developer mở rộng, hiển thị thiếu gì trên web. Thêm adapter status riêng cho needs_sources, needs_asset. Không bắt schema story chứa cờ trạng thái.
- [ ] Cho chạy qua provider thật nếu đã có quyền và ngân sách. Dùng một tiêu đề ngoài ba ca mẫu. Ghi trace ID, model, kết quả có nguồn và clip. Nếu chưa có key, ghi rõ kiểm online đang chờ.
- **Đạt** khi một tiêu đề chưa có trong examples thuộc hành vi hỗ trợ được dựng thành phim mới. Mock không thay được tiêu chí cuối này.

## T08 · Sửa lời, hủy, thử lại, sau T05

- [x] Cài PATCH scene, cancel, retry và kiểm đồng thời theo docs/04. Giữ version trước, cache theo hash. Thử tạo bản mới không chạy C++ nếu chỉ sửa chữ.
- [ ] Quản lý process group, deadline, heartbeat, dọn đúng thư mục tạm. Lưu nguyên nhân lỗi có stage và scene_id. Kiểm khôi phục sau restart.
- **Đạt** khi sửa một câu không làm thay đổi hash clean và timeline hình không đổi. Hủy dừng tiến trình đúng job. Retry không phá bản cũ.

## T09 · Kiểm chất lượng và vận hành, sau T07–T08

- [ ] Chạy ma trận docs/08, xử lý lỗi công cụ, dung lượng, network, rate limit, giới hạn dữ liệu. Chạy typecheck, lint, unit, integration, production build, browser, thử FHD và kiểm đồng bộ.
- [ ] Test môi trường mới từ volume rỗng, sau đó restart với volume còn dữ liệu. Kiểm secrets và phạm vi mở cổng. Viết hướng dẫn backup, restore, logs, rollback và cập nhật model.
- **Đạt** khi báo cáo có lệnh, số liệu đo và lỗi còn lại. Không có secret trong client, zip, log hay source.

## T10 · Bàn giao, sau T09

- [x] Cập nhật README bằng lệnh thật của ứng dụng. Ghi cấu hình một lần, URL local và cách tạo, tải, thử lại, sửa cảnh và thêm loài. Đưa ví dụ kiểm thử vào CI. Bổ sung mục rõ ràng về giới hạn thực tế.
- [ ] Dựng một tập từ browser ở máy sạch, lưu bằng chứng technical và editorial. Ghi riêng tình trạng mẫu và thật. Chỉ đánh dấu sản phẩm hoàn tất nếu cả hai qua tiêu chí.
- **Đạt** khi người dùng mở web, nhập một tựa ngoài mẫu trong phạm vi được hỗ trợ và nhận kết quả mà không mở IDE, terminal hay phần mềm dựng khác cho tập đó.

## Kiểm trên Windows · 30/12/2026

- **T00** · 25 tests, plan, proof và draft đã qua, chưa duyệt toàn phim

- **T01** · Migration và Compose config đạt, chờ chạy Docker

- **T02** · Đã kiểm HTTP, trùng khóa và claim

- **T03** · Đã kiểm 2 tập FHD từ fixture, khôi phục sau mất lease trên DB thử

- **T04** · Đã tạo tập eggs từ Chrome và F5 thành công

- **T05** · Đạt trên Chrome, tua 40/77 giây, Range 206/416 và tải ZIP

- **T06** · Đạt 9 test giả lập Gemini cùng T07, chưa gọi online

- **T07** · Đã kiểm giới hạn sửa, lọc motion và compiler bằng mock, chờ L01

- **T08** · Giữ hash clean khi sửa lời. Đã dựng lại riêng cảnh 05. Đã hủy FHD giữa chừng qua API trên DB thử. Tệp chẩn đoán còn trên đĩa

- **T09** · 37 pytest đạt, Ruff, OpenAPI, frontend, Playwright và FHD trên Windows đạt các ca đã ghi

- **T10** · Đã bàn giao bản local fixture, còn nghiệm thu Docker và Gemini thật


## Bổ sung T06–T07 · 30/12/2026 · CLI theo yêu cầu chủ dự án

- [x] Đăng ký codex_cli và antigravity_cli trong worker, nhận lệnh Windows, kiểm đăng nhập riêng, hỗ trợ kho dữ kiện và nghiên cứu Gemini.
- [x] Kiểm thử giả lập hai giao thức, lọc bằng chứng, viết, sửa, lập lịch, HTTP/MySQL, giữ nguồn khi chỉnh cảnh. Kiểm tra CLI đã cài và phát hiện chưa đăng nhập.
- [ ] Nghiệm thu viết trực tuyến cho từng CLI sau đăng nhập, kiểm duyệt lời, số token và kết quả FHD. Kiểm thử với binary Linux trong Docker Engine.


- [x] Build production và kiểm tra nhãn Codex CLI, Antigravity CLI trên trang cấu hình và trang tạo bằng Playwright với health giả lập.


- [x] T06/T09 · Sửa PermissionError của hồ sơ CLI theo tài khoản Windows. Xác nhận --check-ai, khởi động và health thật với Antigravity CLI trên cổng 3100. Chưa gửi yêu cầu sinh kịch bản.

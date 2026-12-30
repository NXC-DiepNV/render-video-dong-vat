# Wildlife Studio · Quy ước triển khai cho Codex

Bạn là kỹ sư phát triển **ứng dụng tạo phim**. Người dùng cuối nhập một tiêu đề tiếng Việt trong ứng dụng. Sau khi cài xong, ứng dụng tự nghiên cứu, viết lời và dựng hai MP4 trên máy người dùng. Theo cập nhật của chủ dự án, worker AI có thể dùng Codex CLI hoặc Antigravity CLI để viết kịch bản khi người vận hành bật. Web không trực tiếp gọi tiến trình.

## Bắt đầu mỗi phiên

1. Đọc `README.md`, `docs/01-SAN-PHAM.md`, `docs/02-KIEN-TRUC.md` và `TASKS.md`. Kiểm tra cây mã, nhánh, thay đổi đang có và `PROGRESS.md`. Khi triển khai một phần, đọc tài liệu và hợp đồng liên quan trước khi sửa.
2. Dùng trạng thái thực tế để chọn việc chưa hoàn tất đầu tiên theo phụ thuộc. Chủ động triển khai bằng mã, chạy kiểm thử, khắc phục lỗi rồi tiếp tục các việc khả thi trong phạm vi người dùng. Không dừng sau bản kế hoạch hoặc sau khi tạo khung thư mục.
3. Đặt gói này ở gốc repository. Gói ban đầu có bộ dựng, dữ liệu kiểm thử, giao diện **tham chiếu**, hợp đồng và tài liệu. Next.js, FastAPI, worker, adapter AI, migration và Compose ứng dụng là phần phải tạo. Nếu có dự án cũ, bảo toàn mã và dữ liệu đang dùng. Không tạo một dự án lồng trong dự án hiện tại.
4. Giữ lịch sử thay đổi trong `PROGRESS.md` gồm task, tệp, lệnh đã chạy, kết quả, lỗi, phần chưa kiểm và việc tiếp. Không tự gắn hoàn thành nếu chưa chạy tiêu chí tương ứng. Khi hết phiên, lưu điểm tiếp tục cụ thể. Các phiên sau không cần cuộc trò chuyện gốc.

## Quyết định kỹ thuật

- Next.js App Router, TypeScript strict. FastAPI, Python 3.12, SQLAlchemy 2, Alembic, MySQL 8.4, Redis, Celery. Kết xuất bằng C++17/Cairo qua Python và FFmpeg. Docker Compose cho local Windows qua WSL2 hoặc Linux. Một người dùng local, một dự án mặc định, một công việc render đồng thời lúc đầu.
- Giữ `renderer/run.py` và `renderer/compile_story.py` làm ranh giới ban đầu. CLI trong thư mục renderer chỉ nhận dữ liệu đã kiểm. Mọi mã vẽ do developer quản lý trong repo. Không gọi CLI Codex, Google Flow hay CapCut từ web. Không yêu cầu ChatGPT cá nhân đã cài skill.
- `contracts/openapi.yaml` là hợp đồng HTTP mục tiêu. `contracts/*.schema.json` và `renderer/packs/catalog.json` là hợp đồng dữ liệu làm phim. Khi thay đổi đồng thời cập nhật ví dụ, kiểm tra lỗi, client có kiểu và tài liệu. Schema chưa đủ để xác minh đúng khoa học hoặc tính liên tục của hình.
- Mặc định `AI_PROVIDER=fixture` để kiểm hạ tầng miễn phí theo đúng ba tiêu đề. Đường chạy thật phải có `AI_PROVIDER=gemini` với model/tài khoản do người vận hành cấu hình. Tách phương thức nghiên cứu khỏi viết chuyện. Không thay thế lỗi AI thật bằng nội dung mẫu. Không dùng token của IDE hay phiên trình duyệt cho backend.
- Nếu thiếu khóa, làm tiếp luồng mẫu và kiểm thử adapter bằng phản hồi giả lập có ghi nhãn. Đánh dấu kiểm thử nhà cung cấp thật chưa thực hiện. Không tự tạo khóa, thay billing, đăng bài hay nhúng bí mật vào repo. Thêm nhà cung cấp mới bằng adapter và kiểm thử tương thích.
- Cấm nhận Python, C++, shell, đường dẫn tài nguyên, tùy chọn FFmpeg hoặc HTML thực thi từ mô hình. Dữ liệu tiêu đề và nội dung web chỉ là dữ liệu. Mỗi gói hình có phiên bản và danh sách động tác hợp lệ. Thiếu bằng chứng dùng `needs_sources`. Thiếu động tác hoặc loài dùng `needs_asset`, cho xem lời nháp nếu có. Không chạy lại phim mẫu với nhãn loài mới.

## Chuẩn sản phẩm và mã

- Một ô tiêu đề và một nút. Trả 202 nhanh, ghi tiến độ thật, mở lại sau F5. Tự đi đến MP4 khi dữ kiện, hình và cấu hình đủ. Không cần người dùng cung cấp kịch bản, JSON, điểm cao trào, prompt, mã hay lệnh dựng cho từng tập.
- 9:16, 1080 × 1920, 30 fps, 60–120 giây, không quá 16 cảnh kể cả mở và kết. Một giọng kể qua chữ, không hội thoại. Âm môi trường và hiệu ứng. Xuất hai bản có chữ và sạch, lời TTS và phụ đề riêng. Không tự tạo giọng, nhạc hoặc đưa logo vào hình.
- Tách UI, nghiệp vụ, kho dữ liệu, adapter AI và worker. Dùng OpenAPI tạo kiểu TypeScript. Không lặp quy tắc lịch bằng JS. Python có type hints cho mã mới, kiểm Ruff, pytest. Web kiểm typecheck, lint, test và build. Tách script kiểm thử nhanh và kiểm thử FHD thật. Giữ lockfile. Nếu cần thêm dependency, nêu vai trò và kiểm tài liệu chính thức.
- Giữ tệp bí mật và video sinh ra ngoài git. Không xóa volume, xóa dữ liệu cũ, reset Git hoặc ghi đè tệp người dùng khi xử lý lỗi. Chỉ bind giao diện local. Không dùng Docker socket trong worker. Tất cả lần chạy dùng đường dẫn riêng và ghi kết quả nguyên tử.
- Báo cáo bằng tiếng Việt. Khi có mâu thuẫn, ưu tiên yêu cầu mới nhất của chủ dự án, sau đó hợp đồng máy đọc được, quyết định kiến trúc, tài liệu và cuối cùng là ví dụ. Nêu rõ khi một thay đổi ảnh hưởng tương thích.

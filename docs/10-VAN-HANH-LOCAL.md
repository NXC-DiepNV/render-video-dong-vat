# Vận hành Wildlife Studio

## Chọn môi trường

Sau khi clone trên Windows x64, chạy `setup.bat` rồi `start.bat` từ thư mục gốc. Xem [bộ cài Windows](13-CAI-WINDOWS.md).

Bản cài tại E:\DU_AN\Wildlife-Studio-Codex chạy trên Windows bằng Python 3.12, MySQL 8.4.11, Redis Windows, hai worker Celery solo, Next.js và bộ dựng MSYS2. Thư mục runs chứa cả bản cài riêng, CSDL MySQL, môi trường Python gốc và nhật ký. Giữ nguyên runs, .venv, data và .env. Khi vừa bật lại máy, từ PowerShell tại gốc dự án chạy lệnh dưới đây. Giữ cửa sổ mở trong lúc làm việc.

```powershell
.\.venv\Scripts\python.exe ops\windows_local.py
```

Truy cập [Wildlife Studio](http://127.0.0.1:3100). Nếu đã hoạt động, lệnh chỉ kiểm trạng thái. Chờ phim hoàn tất trước khi nhấn Ctrl+C ở cửa sổ đã khởi động. Cổng 3100 dành cho trình duyệt, 8104 cho API, 33184 cho MySQL và 6394 cho Redis, đều trên loopback. Redis này dành cho một người trên máy tin cậy. Khi cập nhật thư viện hoặc giao diện, dừng ứng dụng rồi chạy lại setup.bat. Các thư mục chạy không đưa lên Git.

Nếu chọn Docker, dùng Docker Desktop với Linux containers hoặc Docker Engine và Compose. Từ thư mục gốc chạy các lệnh dưới. Bỏ bước init_env khi đã có .env. Script không thay mật khẩu cũ.

```powershell
python ops/init_env.py
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail 80 api worker-ai worker-render dispatcher
```

Mở http://127.0.0.1:3100/api/v1/health. Khi các worker đăng ký xong, status phải là ok. Migrate thoát 0 sau khi nâng DB là bình thường. Lệnh docker compose stop giữ dữ liệu. Chạy docker compose up -d để mở lại. Bản Windows và Compose có kho dữ liệu khác nhau và dùng cùng cổng web mặc định. Chỉ mở một bản tại một thời điểm. Nếu đổi cổng Compose, đổi đồng thời WEB_PORT và WEB_ORIGIN. Tuyệt đối tránh đưa ứng dụng một người dùng lên Internet.

## Quy trình biên tập

1. Mở **Xưởng phim**. Khi có nhãn **Dữ liệu mẫu**, chọn một trong ba tựa bên dưới, sau đó bấm **Tạo video**. Tựa khác bị từ chối với ba gợi ý. Mọi video đều đi qua C++ và FFmpeg. Các tệp trong reference chỉ dùng để so sánh.
2. Sao chép địa chỉ /runs/… hoặc trở lại từ lịch sử. Ảnh kiểm có ba khung của một cảnh. Trạng thái Hoàn tất chỉ xác nhận kiểm kỹ thuật. Kiểm đầu, giữa, cuối, khung cắt và lời so với nguồn trước khi đăng.
3. Tua qua danh sách, nhấn **Bản sạch** hoặc **Có chữ**. Chọn **Kịch bản**, sửa từng cụm, giữ hoặc thay số giây. **Lưu thành phiên bản mới** dùng lại clip khi dấu vân tay của hình khớp. **Dựng lại cảnh** buộc vẽ lại cảnh đã chọn. Đổi thời lượng có thể buộc dựng thêm các cảnh sau vì nền dùng thời gian tuyệt đối. Khi hai tab cùng sửa, mở bản mới nhất và đối chiếu trước khi lưu lại.
4. **Nguồn** hiển thị mệnh đề cùng liên kết. Tại **Tệp**, tải hai MP4, lời TTS dạng văn bản, SRT, ASS, âm môi trường hoặc ZIP chứa dữ liệu để dựng lại. ZIP không kèm video, khóa hoặc mã thực thi. Tải đoạn rời không âm trong **Kịch bản**. Chữ khớp lịch khung ước tính. Không có giọng đọc hoặc nhạc.
5. **Hủy dựng** dừng công việc. **Thử lại** tạo run khác. Bản trước được giữ. Nếu thiếu bằng chứng, kiểm tiêu đề và nguồn. Nếu thiếu động tác, dùng brief và [quy trình bổ sung gói](05-RENDER.md). Không tráo hình giữa các loài. Tài nguyên và cấu hình AI trên giao diện là chế độ xem. Việc đăng ký gói mới do người phát triển thực hiện.

## AI và giới hạn

Chỉ đổi .env trên máy chủ. Mặc định AI_PROVIDER=fixture. Để bật Gemini đặt AI_PROVIDER=gemini cùng GEMINI_API_KEY, GEMINI_RESEARCH_MODEL và GEMINI_WRITER_MODEL. Dùng ID model dạng trần có quyền gọi generateContent. Model nghiên cứu cần hỗ trợ Google Search và đầu ra JSON theo schema ở các lượt tách biệt. Khởi động lại dịch vụ sau khi đổi. Trên Docker chạy docker compose up -d --build. Worker AI là thành phần duy nhất nhận khóa. Xem [Google Search](https://ai.google.dev/gemini-api/docs/google-search), [định dạng](https://ai.google.dev/gemini-api/docs/structured-output) và [quản lý khóa](https://ai.google.dev/gemini-api/docs/api-key). Kiểm điều kiện hiển thị gợi ý Google Search trước khi phát hành cho bên thứ ba.

Các lượt gồm tìm kiếm, chuẩn hóa chứng cứ, viết và kiểm lại. Prompt yêu cầu xét ba hướng, chỉ trả một. Nguồn lấy từ metadata của Gemini. Đoạn hỗ trợ là phần trả lời gắn trích dẫn, không bảo đảm là trích nguyên văn trang gốc. Phải kiểm khoa học thủ công trước khi công bố, đặc biệt khi thay lời. Không có chức năng tự tải trang tùy ý hoặc đọc tài khoản IDE. Không dùng fixture để thay một lần gọi thất bại.

AI_MAX_CALLS=7, AI_MAX_TOKENS=50000, AI_MAX_REPAIRS=2 và AI_TIMEOUT_S=180 mặc định cho mỗi lần xử lý. Số token tính theo phản hồi đã nhận nên không phải trần tiền tuyệt đối. Có thể phát sinh phí tìm kiếm và phí retry. Chưa có bảng giá, hạn mức theo ngày hoặc tác vụ hàng loạt. Không ghi khóa vào file frontend, issue hoặc log. Khi đổi model, kiểm lần lượt cấu hình, quota và một tựa mới có nguồn trong phạm vi gói. Quay lại model cũ nếu không tương thích.

## Lưu trữ, sao lưu và phục hồi

- Mỗi lần dựng có thư mục riêng theo project/episode/vN/run/lease. Kết quả chính được đổi tên nguyên tử từ result.tmp sang result, sau kiểm tra mới ghi manifest. API chỉ phục vụ ID đã đăng ký. Phim lỗi có thể để lại thư mục chẩn đoán. Theo dõi dung lượng và sao lưu trước khi dọn thủ công.
- Windows cần dừng dịch vụ sạch rồi sao lưu runs/mysqldata, data, .env và bản mã cùng thời điểm, mã hóa bản sao có thông tin đăng nhập. Khôi phục vào thư mục riêng, cùng phiên bản MySQL, không chép đè dữ liệu đang chạy.
- Compose cần dừng tiếp nhận đề mới, đợi hàng trống, dùng docker compose stop, sao lưu cả hai volume mysql-data và media khi đã dừng. Dùng docker volume ls để xác nhận tên có tiền tố dự án. Lưu .env riêng và bản mã cùng lockfile. Khi phục hồi, tạo project Compose tên khác, volume trống khác, nạp bản sao, dùng cổng khác, kiểm alembic current, health và SHA-256 của một phim cũ trước khi chuyển sang bản phục hồi. Không dùng down -v.
- Trước khi nâng cấp hãy chốt bản sao. Nếu cần quay lui sau migration, dùng cặp DB và media đã sao lưu trên namespace riêng cùng phiên bản mã trước đó. Revision đầu từ chối tự động xóa các bảng.
- Theo dõi mã lỗi và trace_id, nhật ký công đoạn hoặc docker compose logs. Ở bản Windows xem runs/local-*.log. Nếu kẹt queued, kiểm dispatcher, broker, heartbeat và worker tương ứng. Khi hết đĩa, giải phóng dung lượng an toàn rồi thử lại. Nếu chỉ sai font, kiểm Inter và libass. Khi không vào được Docker, kiểm docker version phải có mục Server và quyền truy cập Docker Desktop.

## Phụ thuộc và kiểm thử

SQLAlchemy 2 ánh xạ bảng sau Alembic, PyMySQL kết nối MySQL 8.4, Celery và Redis giao tác vụ, FastAPI và Uvicorn cung cấp HTTP, HTTPX gọi Gemini, Pillow đo chữ và kiểm PNG, jsonschema kiểm hợp đồng. Next.js dùng React, lucide-react cho biểu tượng, openapi-typescript sinh kiểu, Playwright điều khiển trình duyệt. Phiên bản cụ thể nằm trong uv.lock và apps/web/package-lock.json.

```bash
uv sync --frozen
npm ci --prefix apps/web
uv run python ops/check_fast.py
npm run build --prefix apps/web
uv run python ops/check_fhd.py
```

Bài nhanh không yêu cầu FFmpeg. Để chạy cả tích hợp, tạo MySQL trống tên kết thúc bằng _tests, không chạy dispatcher trên DB đó. Cấu hình các biến MYSQL_* của terminal, chạy uv run alembic upgrade head rồi đặt STUDIO_INTEGRATION=1 trước khi chạy check_fast. Có thể chạy thêm uv run python ops/check_cancel.py với DB thử và các công cụ vẽ, dùng psutil kiểm không còn tiến trình con. Chạy uv run python ops/check_api.py để kiểm phản hồi đọc đối với hợp đồng OpenAPI khi web ở chế độ mẫu. Bài FHD cần ứng dụng đang hoạt động ở cổng 3100 và fixture, sẽ tạo phim mới trong lịch sử. Kiểm nghiệm thu thật phải dùng tiêu đề mới, ví dụ “Trứng cá rô phi đi đâu sau khi cá mẹ rời ổ?”.

# Cài Wildlife Studio trên Windows x64

## Máy mới

Cài Git nếu cần clone. Nên dùng đường dẫn ngắn, có quyền ghi, ví dụ `D:\Wildlife Studio`. Dùng Windows 10/11 x64, Windows PowerShell 5.1, curl.exe và kết nối Internet. Nên dành ít nhất 10 GB trống cho công cụ, cache và build, cộng thêm dung lượng video. Nếu máy thiếu runtime Visual C++ x64 của MySQL, bộ cài tải gói có chữ ký Microsoft rồi mở trình cài đặt để người dùng xác nhận.

Sau khi clone, mở PowerShell ngay thư mục có README.md.

```powershell
.\setup.bat
.\start.bat
```

Trong CMD có thể bỏ tiền tố `.\`. Chờ dòng **Sẵn sàng** trước khi chạy start.bat. Mở địa chỉ được in ra, thường là http://127.0.0.1:3100. Nếu cổng web bận, bản Windows thử 3101. Các cổng API 8104, MySQL 33184 và Redis 6394 cần trống. Giữ cửa sổ mở, đợi hoàn tất dựng rồi nhấn Ctrl+C để tắt. Lần sau chỉ chạy start.bat.

## Bộ cài làm gì

1. Kiểm tra runtime, dùng uv 0.11.16 để cài Python 3.12.13 trên bản mới và đồng bộ .venv theo uv.lock.
2. Tạo .env với hai mật khẩu ngẫu nhiên nếu chưa có cấu hình và dữ liệu. Tạo runs, data và artifacts. Tải Node.js 22, MySQL 8.4, Redis Windows, FFmpeg, FFprobe, GCC và Cairo UCRT64 vào dự án. Gói zstandard cho Python chỉ dùng để giải nén các gói MSYS2. Các gói có SHA-256 cố định trong ops/windows-tools.lock.json và ops/windows_bootstrap.ps1.
3. Khởi tạo MySQL mới trong thư mục tạm, đặt tài khoản, chạy Alembic, kiểm tra dự án mặc định và tắt MySQL trước khi đưa dữ liệu vào runs/mysqldata. Bản cài đã có MySQL giữ dữ liệu cũ và thực hiện migration khi khởi động.
4. Chạy npm ci theo package-lock.json rồi build Next.js. Lệnh này tạo lại node_modules và bản build trong apps/web.
5. Kiểm tra binary, chạy chương trình C++17 dùng Cairo và dò hai CLI tùy chọn. PATH của Windows không bị thay đổi vĩnh viễn.

## Dùng AI

Bản mới dùng **fixture** để dựng ba đề tài mẫu mà không tốn lượt AI. Bộ cài chỉ dò CLI đã cài. Để dùng AI thật, cài Codex CLI hoặc Antigravity CLI chính thức và đăng nhập khi được yêu cầu. Chọn một trong hai lệnh.

```powershell
.\start.bat --provider codex
.\start.bat --provider antigravity
```

Đặt AI_PROVIDER=codex_cli hoặc AI_PROVIDER=antigravity_cli trong .env nếu muốn dùng mặc định. Để trống AI_CLI_BIN, AI_CLI_HOME và AI_CLI_MODEL nếu dùng tự động. Xem [nguồn dữ kiện và tài khoản](12-CLI-KICH-BAN.md). Chi phí dịch vụ tùy tài khoản.

## Cập nhật và xử lý lỗi

- Dùng `.\setup.bat --check` để kiểm tra công cụ và bản build hiện có. Lệnh không tải gói, không khởi tạo CSDL và không gọi mô hình.
- Trước khi cập nhật, đợi tác vụ xong, dừng Studio rồi sao lưu. Sau khi cập nhật source, chạy setup.bat để đồng bộ và build lại. Các gói hợp lệ đã tải được dùng lại. Tệp .env có sẵn được giữ nguyên.
- Nếu tải bị gián đoạn, kiểm tra Internet hoặc proxy rồi chạy lại setup.bat. Nếu gặp lỗi SHA-256, giữ nguyên kiểm tra và xác minh gói ở nguồn phát hành. Không sửa hash chỉ để bỏ qua lỗi.
- Nếu thiếu .env nhưng còn runs/mysqldata, hãy khôi phục đúng .env của cơ sở dữ liệu đó. Nếu muốn cài mới, dùng một thư mục clone riêng.
- Git chỉ mang theo mã nguồn, khóa phiên bản và .env.example. Lịch sử nằm trong MySQL, các phim nằm trong data, bản xuất thủ công có thể nằm trong artifacts. Xem [sao lưu và phục hồi](10-VAN-HANH-LOCAL.md). Không commit .env, runs, data, artifacts, node_modules hoặc .venv. Hồ sơ đăng nhập và quyền truy cập thư mục gắn với tài khoản Windows, hãy đăng nhập lại trên máy mới.

## Nguồn phân phối

[uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org/dist/), [MySQL](https://dev.mysql.com/downloads/mysql/), [Redis Windows của cộng đồng](https://github.com/redis-windows/redis-windows), [FFmpeg của Gyan](https://www.gyan.dev/ffmpeg/builds/), [MSYS2](https://repo.msys2.org/mingw/ucrt64/), [zstandard](https://pypi.org/project/zstandard/0.26.0/) và [Visual C++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).

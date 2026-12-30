# 07 · Windows, WSL2, Docker và vận hành

## Bắt đầu trên máy Windows

Có thể cài trực tiếp bằng [setup.bat và start.bat](13-CAI-WINDOWS.md) trên Windows x64. Phần tiếp theo hướng dẫn phương án WSL2 và Docker.

Giải nén gói vào thư mục sạch, ví dụ `D:\DuAn\Wildlife-Studio-Codex`. Mở đúng thư mục đó bằng VS Code. Codex cần thấy AGENTS.md, renderer và docs cùng cấp. Có thể dùng ngay prompt giao việc. Với máy Windows, WSL2 thuận tiện cho bộ dựng dùng g++ và libcairo.so.2. Không cần cài lại WSL nếu đã có distro phù hợp.

```powershell
wsl --status
wsl --list --verbose
docker version
docker compose version
```

Nếu chưa có WSL, thực hiện `wsl --install` trong PowerShell quản trị và hoàn tất bước khởi động lại khi máy yêu cầu. Nếu đã có nền WSL nhưng thiếu Ubuntu, dùng `wsl --list --online` rồi `wsl --install -d Ubuntu`. Khi cài Docker Desktop dùng Linux containers, bật WSL Integration cho distro phát triển nếu chạy docker từ WSL. Xem [hướng dẫn Microsoft](https://learn.microsoft.com/en-us/windows/wsl/install) và [tích hợp Docker Desktop](https://docs.docker.com/desktop/features/wsl/).

Có thể chép nguyên thư mục dự án từ ổ D vào Linux để build. Chỉ làm khi thư mục đích chưa có. Nếu đã có repo, mở repo đó và không chép đè.

```bash
mkdir -p ~/projects
test ! -e ~/projects/Wildlife-Studio-Codex && cp -a /mnt/d/DuAn/Wildlife-Studio-Codex ~/projects/
cd ~/projects/Wildlife-Studio-Codex
code .
```

Nếu code chưa nằm trên PATH, mở bằng lệnh giao diện Open Folder trong VS Code ở cùng môi trường WSL. Không sửa hai bản sao cùng lúc. Hướng dẫn nền tảng có sẵn tại [Codex trong IDE](https://developers.openai.com/codex/ide/) và [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/). Không bắt buộc sử dụng CLI Codex.

## Kiểm thử gói ngay hôm nay

Dùng Ubuntu 24.04 hoặc Linux tương đương, Python 3.12. Những lệnh sau chỉ cài phụ thuộc cho bộ dựng trong máy phát triển. Kích hoạt venv lại khi mở terminal mới. Trước khi chạy, bảo đảm các tệp thuộc gói do bạn tin cậy.

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-venv g++ libcairo2 ffmpeg fontconfig fonts-dejavu-core
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r renderer/requirements.txt
mkdir -p ~/.local/share/fonts/wildlife
cp renderer/assets/Inter_700Bold.ttf ~/.local/share/fonts/wildlife/
fc-cache -f
fc-match 'Inter:style=Bold'
python3 -B -m unittest discover -s tests -v
python3 -B renderer/demo.py "Sao cá rô phi con lại chui vào miệng mẹ?" --mode plan --out runs/try-01
```

Muốn dựng một phim kiểm thử thì dùng `--mode draft` hoặc `--mode render` với thư mục mới. Gói renderer cần FFmpeg có libass, libx264, AAC và ffprobe. Cách kiểm độc lập bằng Docker dưới đây dùng Dockerfile dành riêng cho renderer. Image cài phụ thuộc khi build, không cần mạng khi chạy ví dụ. Chạy từ Bash của WSL hoặc Linux, không phải PowerShell.

```bash
docker build -t wildlife-render:dev -f ops/renderer.Dockerfile .
mkdir -p runs
docker run --rm --network none --user "$(id -u):$(id -g)" --mount "type=bind,src=$PWD/runs,dst=/out" wildlife-render:dev proof examples/tilapia --out /out/tilapia-proof01 --jobs 2
docker run --rm --network none --user "$(id -u):$(id -g)" --mount "type=bind,src=$PWD/runs,dst=/out" wildlife-render:dev render examples/tilapia --out /out/tilapia-final01 --jobs 2
```

## Khởi động ứng dụng

Đã có compose.yaml và các Dockerfile trong ops. Xem [cách vận hành](10-VAN-HANH-LOCAL.md) để mở bản cài Windows hoặc dùng Compose trên máy mới.

```bash
python3 ops/init_env.py
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail=100 api worker-ai worker-render dispatcher
```

`ops/init_env.py` tạo mới .env với hai mật khẩu DB ngẫu nhiên, giữ nguyên nếu đã tồn tại. Không in nội dung .env. Nếu đã có, tự đối chiếu các tên khóa với .env.example. Không xoay mật khẩu của DB đã có dữ liệu bằng cách ghi đè tệp. Mở `http://127.0.0.1:3100` sau khi dịch vụ khỏe. Cổng 3100 được đề xuất để tránh các dự án đang dùng 3000 hoặc 3001. Nếu đổi WEB_PORT, đổi WEB_ORIGIN tương ứng.

| Dịch vụ cần tạo | Yêu cầu triển khai |
|---|---|
| mysql | MySQL 8.4, utf8mb4, volume dữ liệu, kiểm kết nối thật. Root chỉ cho khởi tạo. API dùng tài khoản ứng dụng |
| redis | Broker nội bộ, không mở cổng host. Phục hồi task bằng outbox, lease và DB |
| migrate | Chạy Alembic upgrade head bằng image backend. Chỉ chạy một lần trước API và worker |
| api | FastAPI, quyền đọc artifact, ghi DB, health không lộ khóa. Không biên dịch C++ |
| dispatcher | Phát hàng outbox, xử lý lease quá hạn, giới hạn retry, ghi log mỗi sự kiện |
| worker-ai | Nhận hàng ai. Cấu hình provider và khóa AI chỉ ở tiến trình cần dùng. Đưa lại JSON qua DB |
| worker-render | Nhận hàng render, volume ghi, quyền thường, giới hạn CPU/RAM/tệp, không mang API key. Chỉ mạng nội bộ cho DB/broker |
| web | Next.js, proxy /api/v1 đến API, chỉ bind 127.0.0.1. Chuyển tiếp Range và status code |

Khóa phiên bản dependencies trong CI, tránh tag latest. Kiểm readiness DB và Redis bằng healthcheck. Dịch vụ phụ thuộc cần chờ trạng thái healthy hoặc migration thành công. Dùng volume lưu video tách khỏi MySQL. Không mount socket Docker vào app. Tách network nội bộ và mạng ra ngoài cho worker AI. Bật giới hạn kích thước, timeout, kiểm quyền thư mục. Xem [thứ tự khởi động](https://docs.docker.com/compose/how-tos/startup-order/) và [cách mở cổng](https://docs.docker.com/engine/network/port-publishing/).

## Đổi sang AI thật một lần

Chỉ khi đã kiểm luồng mẫu, cấu hình AI_PROVIDER=gemini và ba biến GEMINI_API_KEY, GEMINI_RESEARCH_MODEL, GEMINI_WRITER_MODEL bằng giá trị đang có quyền sử dụng. Không lưu bí mật trong code, lịch sử git, frontend hoặc ảnh chụp. Không bắt người biên tập nhập từng tập. Tạo lại các service bị thay env bằng `docker compose up -d --build`. Health chỉ báo provider, khả năng đã cấu hình và phụ thuộc. Xác thực thật với một lần chạy có ngân sách. Không dựa vào việc VS Code đang đăng nhập để suy ra API sử dụng được.

## Triệu chứng và khắc phục

| Triệu chứng | Kiểm và xử lý |
|---|---|
| Không thấy docker daemon | Mở Docker Desktop, kiểm Linux containers, WSL Integration, docker version phải có Server |
| Không có compose.yaml | Kiểm tra thư mục gốc và bản mã tải về. Lệnh chạy riêng renderer nằm ở trên |
| Lỗi permission denied ở /out | Thử bên trong Linux, dùng UID/GID chủ thư mục, kiểm mount và quyền. Không mở toàn quyền 777 |
| Thiếu libass hoặc lỗi font | Kiểm ffmpeg -filters, fc-match, file TTF và dấu tiếng Việt. Cài đúng lib rồi dựng lại |
| Output already exists | Mỗi lần chạy phải dùng --out mới. Không xóa thư mục người dùng để vượt lỗi |
| Mẫu chạy, tựa mới bị từ chối | Kiểm nhãn fixture, chuyển provider sau khi có adapter. Nếu needs_asset, đọc mã động tác đang thiếu |
| 401/403 hoặc 429 | Kiểm key, tài khoản, model và quota tại nhà cung cấp. Chỉ retry lỗi tạm thời, không ghi key ra log |
| Job đứng queued | Kiểm worker đăng ký queue, dispatcher, Redis, migration và lease. Không chạy lại ngay khi worker cũ vẫn còn |
| Clip đúng hình nhưng chữ sai | So timeline với SRT, kiểm first/stop và bản renderer. Chữ thay thì tái tạo từ clean, tránh ghi chữ hai lần |
| Máy hết RAM hoặc đĩa | Giảm jobs về 1, kiểm dung lượng trước khi chạy tiếp, dọn tệp tạm đã xác minh ngoài run đang dùng |

Dừng bằng `docker compose stop`. Khởi động bằng `docker compose up -d`. Sao lưu cả DB và volume artifact cùng mốc nhất quán trước migration. Kiểm thử phục hồi vào namespace riêng. Không dùng lệnh xóa volume làm bước xử lý sự cố mặc định.

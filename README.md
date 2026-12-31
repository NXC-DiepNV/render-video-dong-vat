# Wildlife Studio

Ứng dụng local tạo phim động vật 2D từ một tiêu đề tiếng Việt. Web Next.js gọi FastAPI. MySQL lưu lịch sử và phiên bản, Redis/Celery điều phối hai worker. C++17, Cairo và FFmpeg dựng từng khung, ghép âm và phụ đề. Sau cài đặt, quy trình tạo phim chạy độc lập với IDE.

## Cài trên Windows x64 sau khi clone

Cần Internet, Windows 10/11 x64 có PowerShell và curl.exe. Mở PowerShell trong thư mục gốc của bản clone, chạy lần lượt hai lệnh. Chỉ chạy lệnh thứ hai sau khi bộ cài báo sẵn sàng.

```powershell
.\setup.bat
.\start.bat
```

**Những lần sau chỉ cần chạy `.\start.bat`.** Mở địa chỉ in ra, thường là [127.0.0.1:3100](http://127.0.0.1:3100). Có thể mở [localhost:3100](http://localhost:3100) trên cùng máy. Nếu cổng này bận, dùng cổng 3101 được thông báo. Khi thử lại, mỗi lần dựng có liên kết riêng. Mở trang cũ và chọn **Mở lần dựng mới hơn** để theo dõi phiên bản mới trong 50 lần dựng gần nhất. Giữ cửa sổ mở. Chờ dựng xong và nhấn Ctrl+C để dừng.

Bộ cài tự tạo .env khi chưa có, tải công cụ vào runs, khởi tạo MySQL và build web. Bản mới dùng fixture với ba tựa mẫu. Cài CLI riêng nếu muốn dùng kịch bản AI. Xem [hướng dẫn cài đặt, cập nhật và chuyển máy](docs/13-CAI-WINDOWS.md). Kiểm tra bản cài không tải lại bằng `.\setup.bat --check`.

## Chạy trực tiếp qua Python sau khi cài

Vào [Xưởng phim](http://127.0.0.1:3100). Nếu đã tắt máy, chạy từ PowerShell ở thư mục dự án và giữ cửa sổ mở.

```powershell
.\.venv\Scripts\python.exe ops\windows_local.py
```

Bản Windows này dùng bộ công cụ riêng tại runs và dữ liệu tại data. Không xóa hai thư mục này. Có thể dùng Docker Compose ở mục dưới. Hai môi trường dùng kho lưu trữ riêng.

## Dùng Codex CLI hoặc Antigravity CLI viết kịch bản

Trong PowerShell tại thư mục dự án, chọn **một** lệnh. Nếu xưởng đã mở bằng một chế độ khác, chờ dựng xong rồi nhấn Ctrl+C tại cửa sổ cũ.

```powershell
.\start.bat --provider codex
```

Hoặc

```powershell
.\start.bat --provider antigravity
```

Đăng nhập theo hướng dẫn của CLI lần đầu. Giữ cửa sổ PowerShell mở và vào [Xưởng phim](http://127.0.0.1:3100). Kiểm tra tên CLI ở góc trên. Nhập thử “Khi có nguy hiểm, cá rô phi con trốn đâu?” rồi nhấn **Tạo video**. CLI viết lời mới từ kho dữ kiện có sẵn. Chế độ này không cần khóa Gemini. Tài khoản CLI có thể bị tính phí. Lệnh không sửa .env. Xem [hướng dẫn CLI](docs/12-CLI-KICH-BAN.md) để chọn model, bật tra cứu web hoặc kiểm tra đăng nhập.

## Cài bằng Docker Compose

Cần Docker Desktop với Linux containers hoặc Docker Engine và Compose. Dòng đầu chỉ dành cho lần đầu chưa có .env. Dùng python3 nếu máy Linux không có lệnh python.

```bash
python ops/init_env.py
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Mở http://127.0.0.1:3100, chọn một tựa mẫu rồi nhấn **Tạo video**. Có thể tải lại hoặc mở từ lịch sử. **Kịch bản** cho xem ảnh kiểm, sửa lời và dựng lại từng cảnh. **Tệp** có MP4 sạch, MP4 có chữ, phụ đề, lời TTS, báo cáo và ZIP dữ liệu. Lời TTS là văn bản riêng. Không có giọng đọc hoặc nhạc. Bản chính 1080 × 1920, 30 fps, 60–120 giây, tối đa 16 cảnh. Thời gian đọc ước tính.

## Phạm vi đã kiểm

- **Fixture** dùng ba tiêu đề bên dưới, không gọi AI. Cả hai phim rô phi đã được dựng Full HD qua ứng dụng trên Windows. Tập tu hú đã dựng ở chế độ nháp. Xem [báo cáo kiểm thử](docs/11-BAO-CAO-KIEM-THU.md) và [nhật ký](PROGRESS.md) và [trạng thái nghiệm thu](TASKS.md).
- **Gemini** cần đặt AI_PROVIDER=gemini, GEMINI_API_KEY, GEMINI_RESEARCH_MODEL và GEMINI_WRITER_MODEL trong .env, sau đó khởi động lại. Dịch vụ có thể tính phí. Adapter đã kiểm bằng phản hồi giả lập. Chưa nghiệm thu online. Thiếu nguồn trả needs_sources. Thiếu hình hoặc chuyển động trả needs_asset. Hiện có hai gói cho cá rô phi vằn và chim tu hú. Chưa có gói cá thòi lòi đào hang.
- **Docker** đã kiểm cú pháp Compose. Phiên triển khai không được truy cập Docker Engine hoặc WSL để chạy container.
- Xem [hướng dẫn sử dụng và sao lưu](docs/10-VAN-HANH-LOCAL.md), [thêm loài và chuyển động](docs/05-RENDER.md), [kiểm thử](docs/08-NGHIEM-THU.md). Dữ liệu tham chiếu ở [ux](ux/index.html) và [preview](reference/preview.mp4) chỉ dùng đối chiếu. Mã backend không truy cập chúng.
- Kiểm nhanh sau khi cài uv và Node.js bằng uv sync --frozen, npm ci --prefix apps/web, uv run python ops/check_fast.py. Chạy npm run build --prefix apps/web khi web đã dừng. Bài FHD riêng uv run python ops/check_fhd.py tạo một lần dựng mới. Dùng npm run browser --prefix apps/web với Chrome và tập rô phi 88 giây đã sẵn sàng.

## Kiểm bộ dựng độc lập

Sau khi cài phụ thuộc theo docs/07, chạy từ thư mục gốc trong Linux hoặc WSL. Đây là lệnh cho người phát triển kiểm thành phần sẵn có. Ứng dụng phải tự thực hiện quy trình khi người dùng nhập tiêu đề.

```bash
python3 -B -m unittest discover -s tests -v
python3 -B renderer/demo.py "Sao cá rô phi con lại chui vào miệng mẹ?" --out runs/try-02 --mode draft --jobs 2
python3 -B ops/verify_run.py runs/try-02/result --decode
```

Đổi draft thành render và dùng thư mục mới để xuất Full HD. Kết quả ở `runs/try-02/result/`. Cả hai bản có âm môi trường và hiệu ứng. TTS tách riêng. Các tựa mẫu được nhận diện chính xác sau khi chuẩn hóa chữ và khoảng trắng.

| Tiêu đề | Bộ mẫu | Kết quả |
|---|---|---|
| Sao cá rô phi con lại chui vào miệng mẹ? | tilapia | 88 giây · 15 cảnh |
| Cá rô phi mẹ ngậm đầy trứng thì ăn bằng cách nào? | eggs | 72,5 giây · 12 cảnh |
| Tại sao chim tu hú có tên như vậy? | koel | 66 giây · 12 cảnh |

## Thứ tự đọc tài liệu

| Tệp | Quyết định chính |
|---|---|
| [01 · Sản phẩm](docs/01-SAN-PHAM.md) | Đầu vào, đầu ra, phạm vi và tiêu chí thành công |
| [02 · Kiến trúc](docs/02-KIEN-TRUC.md) | Cấu trúc source, dịch vụ, luồng xử lý và ranh giới module |
| [03 · AI và kịch bản](docs/03-AI-VA-KICH-BAN.md) | Nguồn, ba hướng kể, cao trào, schema, xử lý đề tài mới |
| [04 · API và dữ liệu](docs/04-API-VA-DU-LIEU.md) | Endpoint, MySQL, phiên bản, chống trùng, hủy và retry |
| [05 · Render](docs/05-RENDER.md) | Motion, lịch khung, âm, kiểu chữ, gói loài, cache |
| [06 · Giao diện](docs/06-GIAO-DIEN.md) | Phân màn hình, trạng thái, UI và tương tác |
| [07 · Local và Docker](docs/07-LOCAL-VA-DOCKER.md) | Windows, WSL2, Docker, cấu hình, lỗi thường gặp |
| [08 · Nghiệm thu](docs/08-NGHIEM-THU.md) | Ca kiểm mẫu, một tiêu đề thật mới và các lỗi bắt buộc |
| [09 · Vận hành](docs/09-BAO-MAT-VA-MO-RONG.md) | Bảo mật, tài nguyên, mở rộng và tài liệu chính thức |

## Cách đọc source

`ai/prompts/` chứa các prompt runtime, tách biệt với prompt giao việc Codex. `contracts/` chứa định dạng dữ liệu và API. `db/` là DDL để tạo migration. `examples/` là ba bộ dữ liệu không phụ thuộc mạng. `renderer/` chứa lõi lập lịch, âm, chữ, mã đồ họa và font. `tests/` có kiểm thử tự động. `reference/` dùng cho đối chiếu thủ công. Không yêu cầu tài liệu nào từ các cuộc trò chuyện trước.

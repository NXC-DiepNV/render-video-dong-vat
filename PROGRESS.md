# Nhật ký bàn giao

## Trạng thái khởi điểm

Bộ giao việc đã có tài liệu và lõi dựng độc lập. Ứng dụng chưa triển khai. **Ở thời điểm đóng gói, việc tiếp theo của Codex là T00**, sau đó làm T01–T10 theo TASKS.md. Luôn xem source và test trước khi dùng ghi chú cũ. Ghi bổ sung sau mỗi mốc, tránh xóa bằng chứng cũ.

### Kết quả kiểm trong môi trường soạn gói

| Thành phần | Kết quả |
|---|---|
| Python 3.12 trên Linux x86-64, g++, Cairo, FFmpeg | Đã chạy bộ dựng với ba tập, hai bản sạch và có phụ đề mỗi tập |
| Lệnh python3 -B -m unittest discover -s tests -v | 25 kiểm thử đạt. Gồm hai gói hình, giới hạn lịch, liên kết nguồn, nhận tiêu đề và lỗi đầu vào |
| Tập tilapia | Full HD 1080 × 1920, 88 s, 15 cảnh, 2.640 khung, 77 cụm |
| Tập eggs | Draft 360 × 640, 72,5 s, 12 cảnh, 2.175 khung, 56 cụm |
| Tập koel | Draft 360 × 640, 66 s, 12 cảnh, 1.980 khung, 51 cụm |
| ops/verify_run.py --decode | Sáu file video được giải mã. Kiểm kỹ thuật, mã cảnh, hai đường âm từng cặp, SRT và ASS đạt. Không đại diện kiểm nội dung khoa học tự động |
| Giao diện mẫu tĩnh | Đã kiểm logic tua bằng DOM mô phỏng. Chưa xác minh bố cục và phát trong trình duyệt thật do môi trường thiếu binary Chromium |
| Hợp đồng | Kiểm cú pháp YAML, liên kết schema, tham số đường dẫn và tập trạng thái SQL/API. Chưa chạy MySQL hoặc kiểm conformance HTTP với dịch vụ thật |
| Docker, Compose, adapter Gemini, Next.js, FastAPI, Celery | Chưa nghiệm thu. Docker không có trong môi trường soạn gói. Compose cho ứng dụng, các dịch vụ web và kết nối AI do Codex triển khai. Chưa dùng API key hay thực hiện gọi AI trả phí |

Các file trong reference thuộc **tập chuẩn ban đầu**. Bản xem được giảm kích thước. Tệp checks.json trong đó ghi thông số bản gốc Full HD, không phải thông số file preview. Thư mục kiểm thực tế của mỗi lần dựng có checks.json riêng. Các phim render để kiểm thử không đưa toàn bộ vào gói.

### Mẫu ghi khi làm việc

| Trường | Điền sau mỗi task |
|---|---|
| Task và trạng thái | Txx · đang làm, có trở ngại hoặc đã kiểm đạt |
| Tệp đã thay đổi | Đường dẫn và quyết định có ảnh hưởng |
| Môi trường và lệnh | Lệnh thực tế, phiên bản, chế độ fixture hay thật |
| Bằng chứng | Log rút gọn, run ID, URL local, số khung hoặc lỗi cụ thể |
| Còn thiếu | Bước chưa chạy, nguyên nhân và điều kiện tiếp tục |
| Việc kế tiếp | Task, tệp và tiêu chí nghiệm thu tiếp theo |


### 30/12/2026 · T00 · 25 tests, plan, proof và draft đã qua, chưa duyệt toàn phim

Windows 4 CPU logic, trống 172 GB, không có .git. Cổng 8000,6379 bận. Docker 29.10.2 và WSL từ chối truy cập. Đã kiểm SHA256 gói, xem reference qua Video Understanding. Dùng uv Python 3.12.13, MSYS2 g++ 16, Cairo và FFmpeg 9.1 riêng trong runs. Sửa renderer/scripts/{studio,typeset}.py, run.py, assets/v2 để chạy Windows sau lỗi font, M_PI và stdout. python -B -m unittest discover -s tests đạt 25. renderer/run.py plan cho eggs/tilapia/koel, proof eggs tại runs/proof-eggs3, draft koel tại runs/draft-koel3. ops/verify_run.py runs/draft-koel3 --decode đạt 1980 khung/51 cue. Đã xem ảnh đào tổ và chim, tiếp tục T01.


### 30/12/2026 · T01 · Migration và Compose config đạt, chờ chạy Docker

pyproject.toml, uv.lock, apps/web/package.json, ops/*.Dockerfile, compose.yaml, services/studio/migrations, alembic.ini. python ops/init_env.py, uv lock, uv sync, docker compose config --quiet trả 0. MySQL 8.4.11 trên 33184 ban đầu chưa khởi động xong, sau đó alembic upgrade head và current đạt 001_core với 1 dự án. Redis riêng 6394. Cần kiểm restart và web sau T02.


### 30/12/2026 · T02 · Đã kiểm HTTP, trùng khóa và claim

services/studio/app/{api,infra,domain,application}, tests/test_http.py. OpenAPI 1.1 mở rộng DTO và sinh client bằng npm run generate. STUDIO_INTEGRATION=1 pytest -q đạt 26, có cảnh báo TestClient. Tiếp tục kiểm worker thực và tải tệp T03–T05.


### 30/12/2026 · T03 · Đã nối Celery với bộ dựng, đang xác minh FHD

app/workers, app/application/{plan,lease,render}, app/infra/process, renderer/run.py và studio.py. Uvicorn 8104, Redis, dispatcher và hai celery worker -P solo -c 1. POST tilapia 202 sau 0,585 s. Run d07c2381-0b07-45ce-a804-070e0e7c49f4 đã xuất 15 proof, 15 đoạn, đang verify --decode. Cần thử hồi phục.


### 30/12/2026 · T04 · Giao diện và client đã qua kiểm kiểu, chờ trình duyệt

apps/web/src/app, features/create,runs,settings, lib/api, public. npm run generate, lint, typecheck. Đã sửa lỗi cast và wildcard Windows. Tiêu đề mẫu từ API, ảnh gợi ý từ C++ của từng pack.


### 30/12/2026 · T05 · Test mốc thời gian đã qua, chờ Range và trình duyệt

features/review, route.ts, tests/local.cjs. npm test đạt 40/77 giây và khung cuối. Lần build đang chạy.


### 30/12/2026 · T06 · Đạt 9 test giả lập Gemini cùng T07, chưa gọi online

app/infra/gemini.py, tests/test_provider.py. REST generateContent + googleSearch, chỉ dùng URI từ groundingChunks gắn groundingSupports. pytest -q services/studio/tests/test_provider.py bao gồm 401,403,429,503, timeout và lỗi nguồn. Chưa có khóa.


### 30/12/2026 · T07 · Đã kiểm giới hạn sửa, lọc motion và compiler bằng mock, chờ L01

Đối chiếu species và required_motions, prompt 02-writer yêu cầu cân nhắc ba hướng và chỉ xuất bản đã chọn. Tối đa hai lượt sửa. Bằng chứng thật, chi phí và nghiệm thu tiêu đề mới chưa có.


### 30/12/2026 · T08 · Phục hồi lease và phiên bản đã kiểm trên MySQL riêng, chờ so hash

app/application/edit.py, infra/winjob.py, infra/process.py, tests/test_recovery.py. Cài cache theo hash code, motion và mốc khung, force_render. Sửa redispatch khi phải chờ phim khác quá 120 s. Test timeout quyền temp đã đổi sang marker trong dự án. Test hủy phát hiện taskkill không dừng tiến trình con của venv, đã chuyển sang Windows Job Object. pytest -k cancel đạt 1. Playwright đã tạo v2 sửa cảnh 14, đang chờ worker.


### 30/12/2026 · T09 · 37 pytest đạt, Ruff, OpenAPI, frontend, Playwright và FHD trên Windows đạt các ca đã ghi

ops/check_fast.py, check_api.py, check_fhd.py, windows_local.py, .github/workflows/studio.yml. Xem docs/11-BAO-CAO-KIEM-THU.md cho lệnh, ID, lỗi EBUSY khi build lại, giới hạn và số liệu. Web đã build lại sau khi dừng đúng node của dự án. MySQL, Redis và các tiến trình được khởi động lại, health ok và npm run browser đạt. Chưa kiểm Docker Engine, khôi phục từ backup và Gemini thật.


### 30/12/2026 · T10 · Đã bàn giao bản local fixture, còn nghiệm thu Docker và Gemini thật

README.md, docs/04, 07, 10, 11, TASKS.md, .env.example, ops/, apps/web và services/studio. Lệnh .\\.venv\\Scripts\\python.exe ops\\windows_local.py đã mở lại bộ dịch vụ. http://127.0.0.1:3100 trả health ok. Run d07c2381-0b07-45ce-a804-070e0e7c49f4 và 7afd47eb-afde-459e-994e-bbf790c04d59 đã xuất hai cặp FHD ở artifacts/ro-phi và artifacts/trung-ca. V2 rô phi con dùng lại 15 cảnh, hash clean giữ nguyên, lời và SRT đổi. Sau restart run 0f1b3db9-c253-4abc-85d1-d9fd1200a2c3 vẽ lại đúng cảnh 05 và dùng lại 11 cảnh khác, 36 tệp ready. pytest -q cuối đạt 37 gồm tiến trình con ngắt sau claim, kiểm phục hồi và giao trùng. Ruff, npm run browser, kiểm OpenAPI và Compose config đều qua. Gói source trong artifacts có manifest riêng. Không có .git. Chưa xác nhận toàn bộ T01/T07/T08/T09/T10. Tiếp tục với Docker Engine có quyền, kiểm volume và hủy giữa lúc dựng trên bản thử, sau đó cấu hình Gemini để kiểm L01–L03 khi được phép. Xem docs/11-BAO-CAO-KIEM-THU.md.

### Bổ sung T08–T10 · 30/12/2026

Đã chạy ops/check_cancel.py với MYSQL_DATABASE=wildlife_tests riêng, psutil chỉ để kiểm tiến trình. Hai lần hủy FHD tu hú qua TestClient khi có hai paint.exe và hai ffmpeg.exe đều cho cancelled, không còn con, chỉ 12 proof, retry tạo run riêng. Lần cuối bfa7b2a6-d971-4d78-88ce-36767616da72. Dòng ERROR Problem khi hủy là log của worker, trạng thái DB đúng. Giữ vùng tạm riêng để chẩn đoán. uv lock --check và Ruff đạt. Health ok trên 3100 và yêu cầu Range cho 8 MP4 của 4 run ready trả 206. Đã đóng gói mã nguồn bằng runs/package_source.py vào artifacts/Wildlife-Studio-source.zip, loại bí mật, công cụ cài cục bộ và sản phẩm render. SHA256SUMS.txt ở gốc vẫn là manifest gói ban đầu. Trong ZIP có manifest mới. Điểm chờ còn lại là Docker Engine, nghiệm thu online L01–L03, duyệt biên tập đầy đủ và kiểm phục hồi backup.


### 30/12/2026 · Mở rộng T06–T07 theo yêu cầu dùng Codex CLI hoặc Antigravity CLI

Đã cập nhật services/studio/app/{config,infra,application,api,workers}, ai/prompts/04-curated.md, ops/windows_local.py, apps/web/src, .env.example, compose.yaml, ops/compose.cli.yaml và tài liệu. Từ PowerShell dùng .\.venv\Scripts\python.exe ops\windows_local.py --provider codex hoặc --provider antigravity. Không thay .env người dùng. Hai CLI được chọn rõ trong worker. Mặc định dùng dữ kiện gắn nguồn từ examples, không đọc story mẫu. Nguồn live cần AI_CLI_RESEARCH=gemini. Đã tách kiểm tra Story và kiểm duyệt khỏi Gemini.

codex.cmd lỗi EPERM trong phiên phát triển nên chạy binary npm codex.exe 0.141.0. Phát hiện agy.exe 1.6.6 qua Python. --check-ai phát hiện hai hồ sơ Studio chưa đăng nhập. Kiểm tra không tài khoản với Codex exec dừng do hết 14 giây, agy báo authentication required. Chưa xác nhận phản hồi trực tuyến hoặc tạo phim mới bằng CLI thật.

Ban đầu một bài tiến trình Windows lỗi OSError. Đã xử lý trường hợp tiến trình thoát trước lúc gắn Job Object và ghi mã lỗi OS. Trên DB wildlife_tests với STUDIO_INTEGRATION=1, python -m pytest -q --tb=short đạt 48 bài, một cảnh báo TestClient. Có hai ca HTTP kiểm đến 15 cảnh và sửa cảnh với dữ liệu CLI giả lập. Ruff, npm run typecheck, npm run lint, npm test đạt. docker compose config --quiet cho cấu hình chính và -f compose.yaml -f ops/compose.cli.yaml đều trả 0, có cảnh báo thiếu quyền đọc cấu hình Docker. Chưa chạy Docker Engine. Hướng dẫn và điểm tiếp tục tại docs/12-CLI-KICH-BAN.md.


### Bổ sung T09–T10 · Kiểm giao diện và bàn giao CLI

Đã dừng bản Windows fixture sau khi kiểm tra 4 run ready, 1 cancelled, không có tập đang dựng. npm run build đạt. Từ apps/web chạy node tests/cli.cjs trên Chrome 127.0.0.1:3196 đạt cả hai nhãn CLI với health giả lập, đã tắt máy chủ kiểm thử. Sau khi bổ sung ba bài kiểm về token và lỗi giao thức, python -m pytest -q services/studio/tests/test_cli.py đạt 12 bài, bỏ qua 2 bài cần MySQL đã chạy ở đợt tích hợp. Trong lúc đóng gói phát hiện repository main mới chưa có commit, không còn thư mục .github trong cây làm việc. Gói CLI lấy theo cây hiện tại. Không đổi cấu hình Git hoặc các video có sẵn. Tiếp theo đăng nhập một CLI bằng lệnh ở docs/12 rồi kiểm tập mới, so bằng chứng và video. Gói nguồn mới đặt riêng trong artifacts/Wildlife-Studio-CLI-source.zip.


### 30/12/2026 · Sửa lỗi quyền Antigravity trên Windows

Tái hiện WinError 5 tại runs/ai-cli/antigravity_cli/AppData/Roaming khi tài khoản Windows thay đổi. Đã cập nhật services/studio/app/infra/cli_runner.py, ops/windows_local.py, services/studio/tests/test_cli.py và docs/12-CLI-KICH-BAN.md. Khi AI_CLI_HOME trống, dùng thư mục theo tài khoản tiến trình. Giữ nguyên quyền, hồ sơ cũ và .env. Sửa in tiếng Việt vào đầu ra được chuyển hướng. Ruff đạt, pytest -q services/studio/tests/test_cli.py đạt 13, bỏ qua 2 bài MySQL, cảnh báo quyền ghi cache pytest. Lệnh .\.venv\Scripts\python.exe ops\windows_local.py --check-ai chạy bằng tài khoản Windows của người dùng trả mã 0 và xác nhận đăng nhập Antigravity.

Lần chạy đầu gặp EADDRINUSE khi Docker chiếm 3100. Đã thêm chọn cổng 3101 nếu 3100 bận và đối chiếu provider trước khi in URL. Kiểm 4 trường hợp cổng bằng mock. Lần sau cổng 3100 trống. Đã chạy .\.venv\Scripts\python.exe ops\windows_local.py. GET /api/v1/health trên 3100 và 8104 cùng trả ok, antigravity_cli, curated, configured và ai_worker đều true. GET /settings trả HTTP 200. Giữ ứng dụng chạy trên http://127.0.0.1:3100. Chưa gọi AI viết kịch bản tính phí. Điểm tiếp tục là nghiệm thu một đề tài mới khi người dùng chọn.

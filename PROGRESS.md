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

### 31/12/2026 · T03/T07/T09 · Kiểm tra luồng hiện tại

Chỉ cập nhật PROGRESS.md. Đọc services/studio/app/application/plan.py, render.py và infra/cli_provider.py, cli_runner.py. docker ps cho thấy MySQL và Redis healthy, curl không kết nối được 3100, 3101, 8104. python ops/windows_local.py --check-ai đạt với codex_cli và antigravity_search. SELECT trên runs cho thấy dcbf6298 dừng researching 4% do JSON không đọc được, 0c50849d dừng writing 12% vì thiếu bằng chứng. Chưa gọi AI mới.
python -m pytest -q -p no:cacheprovider --tb=short đạt 51, bỏ qua 4, lỗi 2 test_process do mock command thiếu search. Ruff check services, npm test, typecheck, lint trong apps/web đạt. renderer/demo.py eggs --mode draft --jobs 2 gặp WinError 5 trong sandbox tại runs/check-23e09ce3. Chạy lại bằng quyền người dùng, ops/verify_run.py runs/check-d4ddde14/result --decode đạt cả hai MP4 360 × 640, 72,5 giây. Chưa duyệt nội dung, chưa thử FHD qua web. Tiếp theo kiểm phản hồi Antigravity đã lọc thông tin nhạy cảm tại _parse_search_json, cập nhật mock và kiểm lại từ web đến ready.

### 31/12/2026 · T06–T07/T09 · Sửa phản hồi tìm kiếm CLI

Sửa services/studio/app/infra/cli_runner.py, cli_provider.py, thêm cli_research.py và cập nhật services/studio/tests/test_cli.py, docs/12-CLI-KICH-BAN.md. Ghép text_delta theo bước, kiểm trạng thái hoàn tất, xử lý BOM/Markdown, đối chiếu ID theo URL khi có nguồn trong sự kiện, từ chối ID trùng hoặc thiếu và tránh cắt câu dang dở. Khi CLI ẩn URL, chỉ có xác nhận chạy công cụ và nguồn do AI khai báo. Chưa xác minh độc lập các nguồn này.

Khởi động bằng .venv/Scripts/python.exe ops/windows_local.py --external-db. Playwright Chrome gửi một tập thật về Eublepharis macularius, HTTP 202, F5 giữ run ec1bb1d1-04e5-4ce5-b840-a2ce9b0cfae5. Dừng ở researching 4% với needs_sources (missing_json_object). Sau đó kiểm tra agy --help, bổ sung --json-schema cho Antigravity search, kiểm schema nguồn và khởi động lại Studio trên http://127.0.0.1:3100, health ok. Chưa thử lại AI thật với bản sửa cuối.

Ruff check services đạt. Chạy alembic upgrade head và pytest -q -p no:cacheprovider --tb=short với MySQL 8.4 tạm trên tmpfs, 69 đạt, một cảnh báo Starlette TestClient/httpx. Đã dừng container tạm. g++ -fsyntax-only đạt, studio.render proof cho 12 động tác mỗi gói ở runs/check-packs-f98cc9dd/{gecko,snake}. Chưa duyệt hình thủ công. Bước tiếp theo khi có quyền dùng thêm hạn mức là retry cùng tập, theo dõi bằng API và kiểm hai MP4 FHD.

### 31/12/2026 · T04/T07/T09 · localhost và kiểm duyệt lần dựng

Chrome tái hiện lỗi 403 “Địa chỉ truy cập không hợp lệ” ở localhost:3100 do proxy chỉ cho 127.0.0.1. Sửa apps/web/src/app/api/v1/[...segments]/route.ts cho phép hai tên loopback đúng cổng, kiểm Origin trùng host khi ghi rồi chuyển về origin cấu hình. RunPage.tsx chỉ rõ lỗi thuộc phiên bản cũ, dẫn đến bản mới hơn trong 50 lần dựng gần nhất. Cập nhật README.md và apps/web/tests/origin.cjs. npm run typecheck, npm run lint, npm test, npm run build và node tests/origin.cjs tại apps/web đạt. Chrome mở cả hai host, kiểm tra F5 và liên kết v1 → v3.

Hai lượt retry thật cùng tập. v2 a8489f72-3b6e-459c-beba-2d781d2f4ecf nhận JSON, 9 dữ kiện, needs_sources ở writing vì phạm vi bằng chứng. Sửa ai/prompts/01-research.md và 02-writer.md. v3 1ea5322a-52ac-4920-908d-754b5c48c19f nhận 10 dữ kiện, 4 nguồn, needs_asset tại 12% vì hình và lời không khớp. Sau v3 sửa services/studio/app/infra/writer.py và ai/prompts/03-repair.md để dùng lượt sửa còn lại khi đánh giá motion_matches_subject thất bại với catalog đủ, vẫn bắt buộc đánh giá lại. Thêm 2 test services/studio/tests/test_cli.py. Ruff đạt, pytest -q --tb=short -p no:cacheprovider đạt 67, bỏ qua 4 test MySQL. git diff --check đạt, cảnh báo CRLF. Đã nạp lại worker và để Studio chạy qua ops/windows_local.py --external-db. Hết hai lần thử, chưa chạy AI thật với sửa đổi cuối, chưa có MP4 của tập. Tiếp theo nếu được phép dùng thêm hạn mức, retry từ v3, kiểm duyệt và xác minh 2 tệp FHD.

### 31/12/2026 · T04/T07/T09 · Phân biệt lỗi kiểm duyệt và thiếu tài nguyên, chỉ kiểm ngoại tuyến

Sửa services/studio/app/infra/writer.py, ai/prompts/02-writer.md và services/studio/tests/test_cli.py. Nếu catalog đã chứa động tác bắt buộc nhưng bản nháp chọn sai, worker đưa phản hồi vào lượt sửa trong hạn mức, kiểm tra lại, trả invalid_story khi chưa đạt. Giữ needs_sources khi thiếu bằng chứng cho đáp án và needs_asset khi thiếu tài nguyên. Bổ sung nhãn cho lỗi lịch sử chưa có reason trong apps/web/src/lib/api/index.ts, features/runs/History.tsx và RunPage.tsx, kiểm tra bằng apps/web/tests/cli.cjs.

Ruff đạt. MySQL 8.4 tạm trên RAM với image local, alembic upgrade head, pytest -q -p no:cacheprovider --tb=short đạt 75/75, cảnh báo Starlette TestClient/httpx. Đã dừng container tạm. npm run typecheck, lint, test và build đạt. Bản build riêng runs/ui-check-d32f0339 dùng node_modules nối từ workspace nên Next cảnh báo 27 tệp ngoài tracing root, không dùng làm gói phát hành. node ../../apps/web/tests/cli.cjs đạt cả hai CLI giả lập. Chrome 3197 kiểm dữ liệu lỗi v3 đọc từ API local, ảnh runs/ui-check-d32f0339/v3-offline.png. Phát lại dữ kiện và nhận xét v3 với kịch bản giả lập, hai lượt sửa sai vẫn trả invalid_story/motion_mismatch, bản giả lập sửa đạt lập được 12 cảnh gecko, 67 s, 2010 frame. Không chạy AI, không chỉnh DB v3, không xuất MP4. Chưa triển khai thay đổi vào tiến trình cổng 3100. Khi triển khai cần dừng Studio lúc rảnh, npm.cmd run build --prefix apps/web và chạy lại .venv/Scripts/python.exe ops/windows_local.py --external-db. Chỉ thử AI thật khi có quyền mới.

### 31/12/2026 · T04/T09 · Khởi động lại Studio với bản sửa v3

Đã kiểm tra không có tập đang chạy, dừng đúng launcher cũ, chạy npm.cmd run build --prefix apps/web thành công. Khởi động ops.windows_local.main() với --external-db và ánh xạ tạm codex_cli sang codex_search cho biến nghiên cứu nếu cần. Không ghi .env. Khi kiểm tra lại tệp đã có AI_CLI_RESEARCH=codex_search. Hai worker ready, trang chủ và v3 trả 200. Health lúc web vừa khởi động chưa kết nối được, kiểm lại localhost:3100/api/v1/health trả ok, codex_search và default. node apps/web/tests/origin.cjs đạt. Giữ ứng dụng chạy trên 3100, không tạo tập mới. Chưa kiểm AI thật sau bản sửa.

### 31/12/2026 · T06/T07 · codex_search và cảnh báo JSONL

Run 5493e560-26ac-43ab-b6a7-a7cf8c9a6b77 dừng ở researching với ai_response. Không có JSONL gốc. Tái hiện cùng lỗi bằng codex-cli 0.180.0 với CODEX_HOME tạm và Responses API giả lập tại 127.0.0.1. Sự kiện item.completed type error severity warning trước turn.started khiến bộ đọc cũ từ chối cả lượt thành công. CLI chỉ cung cấp query với action search trong ca thử, cung cấp URL với open_page/find_in_page.

Sửa services/studio/app/infra/cli_runner.py, cli_provider.py, cli_research.py, services/studio/tests/test_cli.py và docs/12-CLI-KICH-BAN.md. Bỏ qua cảnh báo, từ chối lỗi thật và công cụ lạ, dùng --web-search và --output-schema, ánh xạ theo URL của công cụ thay cho thứ tự. Kiểm ngoại tuyến qua CLI thật và API giả lập tới collect đạt (nguồn S3, 24 token mô phỏng). Ruff đạt. MySQL 8.4 tạm trên RAM, alembic upgrade head và pytest -q -p no:cacheprovider --tb=short đạt 84 test, một cảnh báo Starlette/httpx, đã dừng container tạm. Khởi động lại ops/windows_local.py --external-db khi không có việc, health ok với codex_search, cả hai worker ready, trang run trả 200. Giữ nguyên .env và bản ghi cũ. Chưa kiểm online, chưa tạo tập mới. Chỉ retry khi có quyền dùng thêm hạn mức.

### 31/12/2026 · T06/T07 · codex_search và sự kiện tra danh sách công cụ

Run 2d6d0015-1415-4f55-98d2-a2abe44bde72 chỉ lưu unexpected_item. Không còn JSONL gốc hoặc bản ghi trong logs_2.sqlite của Studio để xác định tên sự kiện cũ. Tái hiện đúng lỗi trên Codex CLI 0.180.0 với Responses API giả lập tại 127.0.0.1 và CODEX_HOME tạm. CLI phát item.completed type tool_call tool tool_search trước các sự kiện web_search.

Sửa services/studio/app/infra/cli_runner.py, services/studio/tests/test_cli.py và docs/12-CLI-KICH-BAN.md. Chỉ bỏ qua tool_call/tool_search trong chế độ tìm kiếm, không lấy bằng chứng từ đó. Tắt goals, view_image, image_generation. Từ chối tác vụ lạ, ghi mã loại và tên công cụ giới hạn định dạng. Sau sửa, cùng chuỗi sự kiện chạy qua collect và map nguồn S3 đúng trong thử nghiệm ngoại tuyến. Ruff và git diff --check đạt. MySQL 8.4 tạm, alembic upgrade head và pytest -q -p no:cacheprovider --tb=short đạt 90, một cảnh báo Starlette/httpx. Đã dừng MySQL tạm. Khởi động lại ops/windows_local.py --external-db khi rảnh. Health cổng 3100 ok, hai worker ready, trang run trả 200. Giữ nguyên .env, chưa chạy AI thật. Khi có lần chạy mới, nếu vẫn gặp unexpected_item, đối chiếu details.item_type và details.tool trước khi thay đổi xử lý.

### 31/12/2026 · T06/T07 · codex_search với model code_mode_only

Run 4caae614-0dc0-48f8-9e29-ef8ee8975872 báo unexpected_item tool_call / exec khi researching. Kiểm danh mục model cục bộ của Studio và codex debug models --bundled, thấy tool_mode code_mode_only ở các model hiển thị. Bài thử trước dùng model khác. Đã tái hiện thông báo exec chỉ có id/type/tool qua Codex CLI 0.180.0 với model gpt-6.3-astra, CODEX_HOME tạm và API giả lập localhost. Không còn JSONL gốc của lần chạy thật.

Sửa services/studio/app/infra/cli_runner.py, cli_provider.py, services/studio/tests/test_cli.py, docs/12-CLI-KICH-BAN.md. Chỉ bỏ qua thông báo exec thuần túy khi nghiên cứu có URL web_search độc lập, từ chối lệnh, tham số, output, command_execution và exec khi viết. Không có URL trả needs_sources. Kiểm collect ngoại tuyến với CLI thật và API giả lập có exec, ba web_search, agent_message và nguồn S3 đạt. Ruff, git diff --check, alembic upgrade head và pytest -q -p no:cacheprovider --tb=short trên MySQL tạm đạt 96 test, một cảnh báo Starlette/httpx. Đã dừng container tạm. Nạp lại ops/windows_local.py --external-db khi rảnh. localhost:3100 health ok, worker AI và render sẵn sàng, trang cũ 200. Không thay .env, không retry trực tuyến. Khi có quyền kiểm online cần xác nhận CLI cung cấp URL web_search độc lập rồi kiểm tiếp qua bước viết và dựng.

### 31/12/2026 · T06/T07 · Liên kết đoạn bằng chứng với từng dữ kiện

Run 273b7f62-fdd5-48f4-b40e-45e8e4cbe2bc có 6 locator giống nhau, S1 là đoạn Abstract 157 ký tự bị cắt. Không có JSONL gốc để xác định CLI từng trả thêm những đoạn nào. Sửa services/studio/app/infra/cli_runner.py, cli_research.py, cli_provider.py, writer.py, services/studio/tests/test_cli.py và docs/12-CLI-KICH-BAN.md. Giữ nhiều đoạn trên cùng URL, yêu cầu excerpt cho từng fact Codex, đối chiếu với văn bản công cụ, cấp ID riêng cho các đoạn khác nhau. Khi CLI chỉ trả URL, dùng lượt duyệt sẵn có mở lại đúng URL qua Codex và yêu cầu xác nhận từng mã F. Có thể tốn thêm token và thời gian trong lượt duyệt. Không đổi schema HTTP, giữ needs_sources nếu không đủ bằng chứng. Tăng giới hạn nội dung lỗi duyệt đáp án lên 1200 ký tự.

Kiểm ngoại tuyến với dữ liệu S1 đã lưu và phản hồi dựng lại, bị chặn F1/S1 ở researching. Kiểm Codex CLI 0.180.0 với Responses API giả lập localhost tái hiện CLI lược bỏ snippet và kiểm lượt duyệt mở lại nguồn. Ruff, git diff --check, alembic upgrade head và pytest -q -p no:cacheprovider --tb=short trên MySQL tạm đạt 104 bài, một cảnh báo Starlette/httpx. Đã dừng DB tạm, nạp lại ops/windows_local.py --external-db khi không có việc, hai worker ready, health ok, trang cũ 200. Chưa gọi AI trực tuyến, chưa xác minh nội dung bài báo gốc hoặc kết quả MP4. Tiếp theo nếu được phép thử thật cần kiểm tra từng locator và bằng chứng trước khi nghiệm thu video.

### 31/12/2026 · T06/T07 · Đối chiếu lại nguồn khi kết quả web thiếu đoạn cần tìm

Run ec37e8cf-38bf-4c08-8586-3bfa4be6be41 dừng researching vì unmatched_excerpt F1/S1, chưa lưu research hay đoạn gốc. Bản trước chỉ chuyển URL không có văn bản sang lượt duyệt. Sửa services/studio/app/infra/cli_provider.py, cli_research.py, services/studio/tests/test_cli.py và docs/12-CLI-KICH-BAN.md. Khi kết quả chỉ có đoạn khác của trang, dùng một phần trích liên tục hợp lệ làm gợi ý tìm trong lượt duyệt đã có. Phải mở lại đúng URL và xác nhận từng mã F. Không ghép hai đầu dấu ba chấm, chặn đoạn không an toàn hoặc quá ngắn, tách lỗi chưa mở trang với lỗi chưa xác nhận dữ kiện.

Kiểm CLI 0.180.0 và Responses API giả lập 127.0.0.1 có chèn đoạn không khớp, kịch bản giả lập đã qua lượt kiểm chứng giả lập và lập lịch 12 cảnh gecko, 67 giây. Test một URL thiếu xác nhận F1 dù F2–F6 được xác nhận vẫn dừng. Ruff, git diff --check, alembic upgrade head và pytest -q -p no:cacheprovider --tb=short đạt 111 bài trên MySQL tạm, một cảnh báo Starlette/httpx. Đã dừng container tạm, nạp lại ops/windows_local.py --external-db khi rảnh, health ok, hai worker ready, trang cũ 200. Không sửa .env, không gọi AI online hay tạo MP4. Chờ quyền thử trực tuyến nếu cần xác minh F1 và nguồn thật.

## 2026-12-31 · Giảm token khi duyệt lại và báo chi tiết ai_budget

Run fa9b7b71-b9eb-49b6-b28e-f1ec40e0b451 đã lưu F1–F5, dừng writing khi tổng token vượt 250000. Lỗi cũ không lưu usage nên chưa biết chính xác từng lượt. Sửa services/studio/app/infra/cli_provider.py, services/studio/tests/test_cli.py và docs/12-CLI-KICH-BAN.md. Thu gọn JSON, tránh lặp schema đã gửi qua CLI, hướng dẫn tra cứu tập trung. Chỉ dùng lại xác minh nguồn trong cùng tập khi đã mở đủ URL, xác nhận đủ mã F, hỗ trợ đáp án và giữ nguyên tựa, dữ kiện và URL. Mọi bản sửa hợp lệ vẫn qua duyệt. Lỗi chạm hoặc vượt giới hạn CLI giờ có tổng, hạn mức và từng lượt trong details và brief.

Ruff check services, ruff format --check và git diff --check đạt. Thử cấu hình context_size trên máy chủ giả lập hết thời gian 25 giây, không đưa tùy chọn vào source. Kiểm CLI với Responses giả lập loopback và tham số hiện hành đạt 12 cảnh gecko 67 giây. alembic upgrade head và pytest -q -p no:cacheprovider --tb=short trên MySQL tạm đạt 113 bài, một cảnh báo Starlette/httpx, đã dừng container tạm. Nạp lại ops/windows_local.py --external-db khi rảnh, health ok, hai worker ready, trang run trả 200. Giữ nguyên .env và lịch sử. Chưa thử AI online hay dựng MP4 cho tập này. Khi có quyền thử thật, đối chiếu usage từng lượt với trần đã cấu hình.

## 2026-12-31 · Hạn mức 300.000 token mỗi tập

Theo yêu cầu, chỉ đổi AI_MAX_TOKENS trong .env từ 250000 lên 300000. Kiểm tra các byte còn lại giữ nguyên, xác nhận không có tập đang chạy rồi nạp lại ops/windows_local.py --external-db. Select-String xác nhận 300000, GET /api/v1/health trả ok và hai worker ready. Không tạo tập hay gọi AI thật. Lần chạy mới sẽ dùng hạn mức mới.

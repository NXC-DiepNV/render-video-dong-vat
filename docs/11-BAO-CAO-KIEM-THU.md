# Nghiệm thu trên máy đích · 30/12/2026

## Môi trường

Windows, 4 CPU logic, RAM khoảng 12 GB, ổ E còn khoảng 172 GB khi bắt đầu. Gói được giải nén vào thư mục không có .git. Đã đối chiếu SHA256SUMS.txt với gói ban đầu trước khi sửa. Không gắn commit hoặc nhánh. Python 3.12.13 qua uv, Node 20.19.4, Next.js 16.5.3, MySQL 8.4.11, Redis Windows 8.12.2, Celery solo, g++ 16.2, Cairo 1.18.6, FFmpeg 9.1 có libass. Tất cả listener của dự án chỉ ở 127.0.0.1.

Docker CLI 29.10.2, Compose 5.8.1. docker compose config --quiet trả 0, có cảnh báo không đọc được cấu hình Docker cá nhân. Docker Engine trả permission denied ở docker_engine, WSL báo E_ACCESSDENIED. Chưa chạy container, build image hoặc kiểm volume Docker. Đã thử khởi động từ DB MySQL mới, migration tới 001_core, 1 dự án mặc định. Dừng riêng các tiến trình kiểm thử của dự án, shutdown MySQL và Redis rồi khởi động lại bản cài Windows bằng ops/windows_local.py. Health trở lại ok. Ba lần dựng đã hoàn tất trước khi restart vẫn truy cập được, Chrome phát được MP4 qua web.

## Phim và bằng chứng

| Tập | Run ID | Kết quả |
|---|---|---|
| Rô phi con trở về miệng mẹ | d07c2381-0b07-45ce-a804-070e0e7c49f4 | HTTP 202 sau khoảng 585 ms. FHD 88 s, 2.640 khung, 15 cảnh, 77 cue. Worker render 372 s. 42 tệp đăng ký |
| Cá mẹ ngậm trứng | 7afd47eb-afde-459e-994e-bbf790c04d59 | Tạo từ Chrome. FHD 72,5 s, 2.175 khung, 12 cảnh, 56 cue. Worker render 637 s. 36 tệp đăng ký |
| Rô phi con v2 | 7c37b526-abca-4ef0-af97-02fc1d12fa9b | Sửa cụm lời cảnh 14 từ Chrome. 15 sự kiện reused, cùng mốc khung và SHA-256 bản sạch, SRT, TXT và MP4 có chữ đổi. Worker render 205 s |
| Cá mẹ ngậm trứng v2 | 0f1b3db9-c253-4abc-85d1-d9fd1200a2c3 | Sau restart dùng PATCH force_render cảnh 05. 11 sự kiện dùng lại và 1 sự kiện vẽ mới đúng cảnh 05. Hai MP4 đạt kiểm FHD sau 232 s |
| Tu hú | runs/draft-koel3 | CLI draft 360 × 640, 66 s, 1.980 khung, 12 cảnh, 51 cue |

Các tập dùng dữ liệu fixture. Có 0 lần gọi Gemini thật. Hai video của mỗi lần hoàn tất đã chạy ops/verify_run.py --decode, H.264 yuv420p 30 fps, AAC stereo 48 kHz, âm trùng sau giải mã, lời khớp SRT và ASS. Hai cặp FHD v1, checks.json, SRT, TXT và ZIP đã chép vào artifacts/ro-phi và artifacts/trung-ca, đối chiếu SHA-256 với manifest. Kiểm CRC và danh sách tệp trong ZIP. Kiểm giá trị mật khẩu DB hiện tại vắng mặt trong JS, CSS và tệp bàn giao đã quét. Không có khóa AI được cấu hình.

Đã xem mẫu gốc qua Video Understanding, đoạn cuối từ giây 80 đến 88 có tiếng nước và bọt khi cá con ra. Đã xem ảnh kiểm cảnh đào tổ, ảnh chim ở giây 18, nghe mẫu gió của bản nháp, kiểm mặt cắt và nhãn tại giây 43 của phim FHD và chuyển động khi tua đến cảnh 14. Mức kiểm biên tập là lấy mẫu. Chưa rà từng điểm cắt ±4 khung, thẩm định lại từng nguồn khoa học hoặc duyệt đăng. Bản ghi checks.json giữ manual_review=pending.

## Lệnh và ma trận

- python -B -m unittest discover -s tests chạy 25 kiểm thử ban đầu. renderer/run.py plan kiểm cả ba ví dụ. Cảnh mở eggs dùng slot 4, tilapia slot 1. R01–R07 đã kiểm kỹ thuật, riêng R07 dùng đường dẫn input độc lập và Docker context loại reference. Các MP4 mới lấy từ mã pack.
- Với MYSQL_DATABASE=wildlife_tests, STUDIO_INTEGRATION=1 và biến kết nối, pytest -q đạt 37 kiểm thử, gồm 9 ca Gemini giả lập. Có cảnh báo thư viện TestClient về httpx. Ruff đạt cho services và các script kiểm tra. python ops/check_fast.py chạy được. ops/check_fhd.py tách khỏi bộ nhanh, kiểm thử FHD lần này chạy trực tiếp qua API và Playwright.
- A01–A02 kiểm hai yêu cầu đồng thời, 409 khi đổi dữ liệu, nhận job trùng, worker con mất sau khi claim và phục hồi khi lease hết hạn trên DB thử. A03 kiểm hủy khi chờ, cờ cancelling và thu hồi tiến trình con. Đã hủy qua API với TestClient khi chạy FHD tu hú trên DB thử. Hai tiến trình paint và hai FFmpeg cùng các tiến trình Python con đều dừng. Chỉ 12 ảnh proof được đăng ký, retry tạo run mới và hủy khi chờ. Chưa bấm hủy từ Chrome. A04 kiểm retry tạo run khác sau trạng thái lỗi giả lập. Chưa làm đầy đĩa thật.
- A05–A07 kiểm sửa lời, thay giây trên bản thử, xung đột phiên bản HTTP 409, tệp khác run 404, Range 206 với 96 byte và 416. A08–A10 kiểm 401, 403, quota, timeout, dữ liệu sai và giả lập broker lỗi. Lệnh ghi khác origin trả 403. Chưa chạy mọi tổ hợp mạng và lỗi hệ điều hành.
- npm run generate, typecheck, lint, test và build đạt trong apps/web. Lần build lại gặp EBUSY do standalone đang chạy. Dừng đúng server web trước khi build lại đã xử lý. python ops/check_api.py kiểm DTO đọc qua proxy theo OpenAPI 1.1. npm run browser kiểm U01–U02 trên Chrome ở 360, 390, 768 và 1440 px, đóng mở trang, F5, tua 40 và 77 giây, đổi bản, phát, tải ZIP và kiểm không tràn ngang. Ảnh chụp trong runs/home*.png và runs/review.png.
- L04 đạt với fixture. L01–L03 chưa nghiệm thu trực tuyến. Chưa kiểm quyền model, hóa đơn, tính đúng của nguồn thật, hiển thị gợi ý theo điều khoản Google hoặc một phim ngoài ba mẫu. CI đã có cấu hình, chưa chạy trên GitHub. Chưa thử phục hồi từ bản sao lưu trên máy khác.

## Điểm tiếp tục

Ưu tiên chạy docker compose up -d --build trong môi trường được phép dùng Docker Engine. Kiểm volume sạch và khởi động lại. Dùng tài khoản Gemini được cấp quyền và ngân sách để kiểm ma trận L01–L03 trước khi xác nhận sản phẩm chạy đề mới. Để minh họa cá thòi lòi cần thêm gói sinh cảnh bãi bùn, hình thái và chuyển động đào hang theo docs/05-RENDER.md.


## Bổ sung CLI · 30/12/2026

- Codex CLI 0.141.0 và Antigravity CLI 1.6.6 chạy được lệnh phiên bản và kiểm đăng nhập. Hai hồ sơ dành cho Studio chưa đăng nhập. Không có kết quả viết hoặc video thực từ tài khoản CLI. Kiểm tra khi chưa đăng nhập bằng codex exec hết 14 giây, agy trả lỗi xác thực.
- Với DB wildlife_tests, pytest đạt 48 bài gồm 2 bài tích hợp HTTP qua bước lập cảnh và sửa cảnh với phản hồi mô phỏng. Sau khi thêm ba bài kiểm tính giới hạn token và lỗi giao thức, chạy riêng test_cli.py đạt 12, bỏ qua 2 bài cần DB trong đợt chạy riêng này.
- Ruff, kiểm kiểu, ESLint, test timeline, Next.js production build đạt. Sau build, chạy node tests/cli.cjs ở apps/web với Chrome đạt kiểm tra cả hai provider trên trang tạo và cấu hình bằng health mô phỏng.
- Docker Compose kiểm cú pháp cấu hình mặc định và cấu hình gắn CLI Linux thành công, có cảnh báo chưa đọc được cấu hình tài khoản Docker. Chưa kiểm trên Docker Engine. Xem [cách chạy CLI](12-CLI-KICH-BAN.md).

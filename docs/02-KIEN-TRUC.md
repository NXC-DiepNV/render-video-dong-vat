# 02 · Kiến trúc triển khai

Mục tiêu là sở hữu quy trình trong ứng dụng. Máy local phụ trách dữ liệu, dựng và lưu. Chỉ khâu cần hiểu nội dung gửi tiêu đề, dữ kiện cần dùng và danh mục động tác đến AI nếu bật provider từ xa. Không gửi MP4, tài khoản Codex hoặc toàn bộ repo cho nhà cung cấp.

```mermaid
flowchart TD
  UI["Next.js"] --> API["FastAPI"]
  API --> DB["MySQL"]
  DB --> O["Outbox dispatcher"]
  O --> Q["Redis / Celery"]
  Q --> A["Worker AI"]
  A --> M["Gemini, Codex CLI, Antigravity CLI hoặc mẫu"]
  A --> DB
  Q --> R["Worker dựng"]
  R --> F["Kho tập cục bộ"]
  R --> DB
  API --> F
```

## Bố trí mã cần tạo

| Đường dẫn | Trách nhiệm và ranh giới |
|---|---|
| apps/web/src/app | Trang tạo, lịch sử, chi tiết /runs/[id], trạng thái tải và trang lỗi. Proxy cùng origin /api/v1 qua route handler hoặc rewrite đã thử truyền Range |
| apps/web/src/features/{create,runs,review,settings} | Form, danh sách, tiến độ, trình xem, bảng cảnh và chế độ cấu hình chỉ đọc |
| apps/web/src/components/ui, lib/api | Điều khiển dùng chung, kiểu sinh từ OpenAPI, client typed và phân loại lỗi |
| services/studio/app/api | Router, DTO, middleware trace id, lỗi chuẩn. Không import SDK AI hoặc chạy FFmpeg tại đây |
| services/studio/app/domain | Máy trạng thái, quy tắc sửa phiên bản, quyết định cache, lỗi nghiệp vụ. Hàm thuần có unit test |
| services/studio/app/application | CreateRun, ResearchAndWrite, RenderRun, ReviseScene, Cancel, Retry. Chỉ phụ thuộc các interface |
| services/studio/app/infra | SQLAlchemy repository, lưu tệp, outbox, Gemini, fixture, bộ gọi renderer qua argv |
| services/studio/app/workers | Celery task mỏng, heartbeat, lease, tiến độ, thu hồi tiến trình con |
| services/studio/migrations | Alembic từ DDL đã cho. Khởi tạo một lần trước khi chạy API/worker |
| renderer, examples, contracts, ai/prompts | Phần đã cung cấp. Giữ điểm vào và dữ liệu thử độc lập với web |
| ops, compose.yaml, tests | Image, cấu hình local, smoke test, contract test, browser test và hướng dẫn vận hành |

## Luồng dữ liệu

1. `web` chỉ mở `127.0.0.1:3100` theo mặc định. `api` gọi nội bộ qua `http://api:8000`. MySQL, Redis và worker chỉ dùng mạng Compose. Web dùng URL tương đối để tránh ghi địa chỉ của Docker ra browser.
2. `api` lưu episode, version, run và outbox trong một giao dịch. Khi commit thành công mới trả HTTP 202. `dispatcher` đọc outbox và phát Celery task JSON chỉ chứa run_id, stage và delivery_no. Không truyền media qua Redis.
3. Hàng `ai` có worker riêng. Tra cứu → lưu evidence → viết → kiểm hợp đồng → khóa phiên bản. Lưu gói kết quả và sự kiện chuyển sang `render` trong cùng transaction. Không giữ transaction mở khi gọi mô hình.
4. Hàng `render` quản lý một lần dựng tại một thời điểm ban đầu. Đọc phiên bản đã khóa, chuẩn bị thư mục input và output, chạy proof, render, đo kết quả. Dùng print sự kiện có cấu trúc để đọc tiến độ. DB là nguồn sự thật. Không dùng trạng thái Celery làm lịch sử.
5. Khi thành công đăng ký manifest artifact, checksum và chuyển ready. UI đọc API mỗi 2 giây khi tab mở, chậm dần lúc tab ẩn, dừng ở trạng thái kết thúc. Mở lại trang lấy snapshot và sự kiện từ ID đã thấy.
6. Tất cả tệp nằm dưới `ARTIFACT_ROOT/{project_uuid}/{episode_uuid}/v{n}/{run_uuid}/`. Tạo thư mục tạm theo lease, xuất riêng từng bước, đóng file, đo, rồi rename cùng volume. Công bố sau khi commit. Khi lỗi, giữ chẩn đoán và tệp hợp lệ đã hoàn tất. Không dùng tiêu đề làm đường dẫn.

## Hợp đồng nội bộ

| Cổng | Đầu vào | Kết quả |
|---|---|---|
| ResearchProvider.collect | TitleRequest, locale, timeout, budget | Research và EvidenceSnapshot hoặc needs_sources |
| WriterProvider.write | TitleRequest, Research, MotionCatalog, promptVersion | Story hoặc đề xuất thiếu tài sản |
| SceneCompiler.compile | Request + Research + Story | Episode + Direction đã qua validate |
| Renderer.execute | RunId, chế độ, hai JSON, nơi lưu do máy chủ tạo | Sự kiện theo cảnh, đầu ra, kiểm tra |
| Store.publish, Store.open | RunId, artifactId, tệp hoặc byte range | Đường dẫn nội bộ được kiểm, metadata hoặc stream |
| JobRepository.claim, heartbeat, finish | RunId, stage, leaseToken | Giao việc duy nhất hoặc bỏ qua bản trùng |

## Quyết định mở rộng

Cấu hình ban đầu cho máy phát triển dùng RENDER_CONCURRENCY=1 và RENDER_JOBS=2. Tăng sau khi đo RAM và dung lượng. Render C++ theo CPU, không yêu cầu GPU. Chạy 2 worker cùng job phải bị chặn bằng lease. Lịch dựng là nơi quyết định thời gian duy nhất. Nếu đã có dự án video khác, có thể chuyển domain này vào workflow `wildlife_2d`, vẫn giữ DTO và renderer độc lập.

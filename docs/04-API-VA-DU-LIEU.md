# 04 · HTTP, lưu trữ và vòng đời một lần chạy

Đặc tả HTTP ở [openapi.yaml](../contracts/openapi.yaml). Đích triển khai là FastAPI qua proxy cùng origin. Hợp đồng 1.1 mở rộng nhóm trường tùy chọn trong Health, Run và Edit. Client mới cần sinh lại kiểu từ OpenAPI. Phần đường dẫn bên dưới nối vào `/api/v1`.

## Yêu cầu từ giao diện

```http
POST /api/v1/runs HTTP/1.1
Content-Type: application/json
Idempotency-Key: 9a7a0a31-5bde-43b6-b849-652c1b0dff28

{"title":"Sao cá rô phi con lại chui vào miệng mẹ?"}
```

```json
{
  "run_id": "62fdd9dc-d486-4b44-9d8c-bc93751ae837",
  "episode_id": "1f69ae67-49d5-4558-bff1-e6fb59b9974c",
  "version": 1,
  "state": "queued"
}
```

Ví dụ trên là phản hồi 202 minh họa. Client tự sinh UUID cho ý định tạo và giữ nguyên khi gửi lại. Khi người dùng chủ ý tạo tập mới, sinh UUID mới dù tựa trùng. Máy chủ băm method + path + body chuẩn hóa cùng cấu hình đầu vào do client kiểm soát, so với khóa đã lưu. Cùng khóa và nội dung trả lại cùng run. Khác nội dung trả 409. Ràng buộc unique và rollback bảo vệ cả lúc hai yêu cầu chạy đồng thời. Không giữ kết nối đợi video.

| Thao tác | Hợp đồng | Hành vi cần có |
|---|---|---|
| Kiểm tra | GET /health | Trạng thái DB, queue, renderer và cấu hình provider. Không trả key. Tránh gọi AI tính phí khi tải trang |
| Lịch sử | GET /runs?limit=20&cursor=… | Sắp giảm theo created_at và id. Cursor không dựa vào thứ tự hiển thị |
| Chi tiết | GET /runs/{run_id} | Tựa, phiên bản, giai đoạn, %, lỗi, cảnh, danh sách artifact. 404 khi không tồn tại |
| Sự kiện | GET /runs/{run_id}/events?after=0 | Mảng ID tăng dần lớn hơn after. Lấy lô tối đa 100, lưu ID cuối. Không mặc định ID liên tục |
| Hủy | POST /runs/{run_id}/cancel | Hủy lặp an toàn, trả snapshot 200. Nếu đã kết thúc, không xóa tệp |
| Thử lại | POST /runs/{run_id}/retry | Có Idempotency-Key. Chỉ khi đã kết thúc lỗi, bị hủy hoặc đã bổ sung điều kiện còn thiếu. Tạo run con, không ghi đè bản cũ |
| Sửa lời | PATCH /runs/{run_id}/scenes/06 | Có Idempotency-Key và body theo Edit. Lưu version mới rồi 202. Xung đột phiên bản trả 409 |
| Tệp | GET /runs/{run_id}/artifacts/{artifact_id} | 200 hoặc 206 cho một khoảng byte hợp lệ. Kiểm file thuộc run. Video có Accept-Ranges, Content-Length, Content-Range đúng, lỗi 416 khi vượt phạm vi |

```json
{"base_version":1,"lines":["Cá mẹ cúi xuống.","Gom một lượt.","Lại thêm một lượt.","Ủa,","*hết trứng rồi?*"],"seconds":6}
```

Thêm "force_render": true vào Edit để buộc vẽ lại cảnh đã chọn. Mặc định false. Chi tiết Run bổ sung scenes, research, evidence và parent_run_id nếu có. Danh sách chỉ tải proof đầu tiên. Health bổ sung ai_worker, titles, models và catalog.

Sửa trước khi dựng lại phải kiểm lịch mới. Nếu đổi số cụm thì xóa cue_weights cũ hoặc tính lại. Nếu giữ nguyên giây, giữ khung của từng cảnh. Khi thay giây, đặt lại duration_s bằng tổng giây mong muốn nếu nằm trong 60–120, xác minh tốc độ motion rồi chốt lại toàn lịch. Tránh đẩy số giây tuyệt đối vào trường trọng số mà vẫn giữ tổng cũ. Sửa câu mang ý khoa học mới cần kiểm nguồn lại.

## Dữ liệu và phiên bản

Dùng [DDL khởi điểm](../db/001_core.sql) làm chuẩn để Codex tạo Alembic revision đầu. Chạy thử trên database trống, thêm test nâng cấp. Chỉ một cơ chế tạo bảng, tránh vừa nạp DDL thủ công vừa chạy cùng migration. Seed dự án mặc định đúng UUID trong SQL. Dùng utf8mb4 và UTC khi lưu, hiển thị Asia/Ho_Chi_Minh.

| Bảng | Bất biến |
|---|---|
| projects, episodes | Mỗi tập thuộc một dự án. latest_version chỉ tăng. Khi sửa, khóa hàng episode và kiểm base_version |
| episode_versions | Snapshot request, research, evidence, story, episode, direction, timeline và cấu hình đã lược bí mật. Khi frozen_at có giá trị, không thay nội dung |
| runs | Từng lần chạy có id riêng, idempotency_key, request_hash, provider, trạng thái, trace lỗi, lease và liên kết parent |
| run_steps | Công đoạn, số lần, thời lượng, input_hash, số liệu. Mã 00 cho bước toàn tập, 01–16 cho cảnh |
| artifacts | Mỗi loại + mã cảnh chỉ một kết quả đã kiểm mỗi run. Lưu khóa tương đối, hash và số byte. Không đặt blob video trong DB |
| run_events | Ghi lịch sử tiến độ thật cùng giao dịch cập nhật run. Khi tải lại lấy snapshot, sau đó đọc sự kiện mới |
| outbox | Sự kiện giao việc chờ phát. Retry khi Redis tạm lỗi. Không coi Redis là kho lịch sử |

Retry cùng input đã khóa dùng lại version, tạo run mới. Nếu cần thay model, bằng chứng, pack, prompt hoặc nội dung, tạo version mới. Khi chưa khóa, sao dữ liệu còn hợp lệ sang version riêng, tránh hai worker ghi cùng nháp. Giữ file của run trước nếu kết quả mới lỗi.

## Máy trạng thái

```mermaid
flowchart TD
  A[queued] --> B[researching]
  B --> C[writing]
  B --> X[needs_sources]
  C --> D[planning]
  C --> Y[needs_asset]
  D --> Y
  D --> E[previewing]
  E --> F[rendering]
  F --> G[muxing]
  G --> H[checking]
  H --> I[ready]
```

Từ mọi bước chưa kết thúc có thể sang failed hoặc cancelling → cancelled. Các bước dùng lại vẫn có event với trạng thái reused. Không chuyển từ trạng thái kết thúc về queued trên cùng run. Chặn worker đã mất lease bằng cập nhật có điều kiện theo id, trạng thái dự kiến, lease_token và cancel_requested. Điểm cuối ready phải kiểm lại điều kiện hủy trong giao dịch công bố kết quả.

- Bản đầu dùng lease 90 giây với heartbeat 20 giây và kiểm tra hết hạn định kỳ. Khi bị mất lease, dừng nhóm tiến trình đang sở hữu. Lần nhận lại dùng thư mục riêng và xác minh input_hash trước khi tái sử dụng. Tránh chạy tiếp song song hai bộ mã hóa.
- Khi lỗi sau khi gửi message nhưng trước khi đánh dấu sent_at, dispatcher có thể phát trùng. Consumer claim bằng transaction. Giao trùng ở trạng thái đã chuyển phải trả thành công và bỏ qua. Dùng tác vụ hòa giải phát hiện run queued mất message hoặc lease hết hạn, tăng delivery_no có giới hạn.
- Khi hủy, đặt cờ trước. Worker ngừng cấp cảnh mới, gửi tín hiệu dừng tới nhóm tiến trình của run, đợi ngắn rồi thu hồi nếu cần. Không kết thúc các tiến trình ngoài job. Không công bố tệp dở dang. Với job chưa được nhận, ghi cancelled trong DB.

## Lỗi

```json
{"code":"needs_asset","message":"Chưa có động tác đào hang cho loài đã chọn.","stage":"planning","scene_id":"06","retryable":false,"trace_id":"run-d1d24","details":{"missing_motion":"burrow_entry"}}
```

Mã 400 cho cú pháp sai, 422 cho dữ liệu sai, 409 cho xung đột, 429 cho hạn mức, 503 cho phụ thuộc bắt buộc chưa sẵn sàng. Với việc đã nhận 202, truy vấn chi tiết vẫn trả 200 và có state, error. Lỗi không lộ stack, đường dẫn máy chủ, URL chứa token hay prompt bí mật. Dùng DTO Error thống nhất kể cả lỗi validation mặc định của FastAPI.

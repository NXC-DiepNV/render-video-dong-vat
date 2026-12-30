# 09 · Vận hành, chi phí và nâng cấp

## Ranh giới bản local

Ứng dụng bản đầu chỉ dành cho người điều khiển máy. Giao diện chỉ nghe trên loopback. Không đưa lên Internet, mạng công ty hoặc public tunnel với cấu hình này. Nếu chuyển sang nhiều người dùng phải thêm xác thực, phân quyền dự án, hạn mức theo chủ sở hữu, thông báo quyền sử dụng tài nguyên và kiểm quyền tải tệp.

| Khu vực | Cách triển khai | Cách thử |
|---|---|---|
| Browser | API cùng origin, kiểm Host và Origin ở thao tác ghi. Chỉ chấp nhận JSON hợp lệ. Không dùng innerHTML cho lời hoặc nội dung nguồn | Tiêu đề có ký tự đặc biệt hiện đúng, origin ngoài bị chặn |
| Provider | Chỉ worker AI có khóa. Truyền biến cần thiết từng dịch vụ, không nạp cả .env vào web. Che định danh nhạy cảm trong log, DTO và lỗi | Kiểm bundle web, log, artifact, thông báo lỗi không có giá trị bí mật |
| Nguồn | Ưu tiên công cụ tra cứu có provenance. Không tải URL tùy ý từ client. Nếu thêm dịch vụ đọc nguồn, giới hạn host được phép, kiểm địa chỉ, redirect, timeout, MIME và số byte. Không đi tới mạng riêng | Tài liệu chèn chỉ dẫn không thay đổi quy trình. URL không hợp lệ bị từ chối |
| Hình | Bất kỳ input ngoài nào chỉ là JSON đã kiểm. Đường dẫn asset chọn từ catalog đóng, mã vẽ thuộc bản phát hành. Tách executable khỏi thư mục input. Gọi subprocess theo danh sách đối số | Mã loài lạ, đường dẫn ngoài repo hoặc giá trị command bị chặn |
| Tài nguyên | Tài khoản worker thường, không mount socket, chỉ ghi thư mục job và vùng tạm. Giới hạn CPU, RAM, process, thời lượng, số job và byte đầu ra | Worker hỏng không làm treo API, không ghi chồng kết quả |
| Lưu trữ | Ghi tệp nguyên tử, kiểm quyền đọc, không theo symlink, chuẩn hóa khóa và kiểm đường dẫn sau resolve. Không dùng title làm tên tệp | Artifact khác run không thể tải, Range vượt file trả 416 |

## Quan sát hệ thống

Mỗi bản ghi JSON có timestamp UTC, trace_id, run_id, version, stage, scene_id nếu có, attempt, elapsed_ms, status, error_code, model và token khi đo được. Không ghi toàn bộ prompt, nội dung nguồn hoặc URL truy cập riêng. Gắn alert cục bộ khi broker đứt, worker mất heartbeat, thiếu đĩa hoặc nhiều lần thất bại. Lưu công đoạn đạt và mã cảnh lỗi.

Chi phí một tập gồm lượt tìm kiếm, token vào và ra, phí công cụ nếu có, số lượt sửa và chi phí tài nguyên do chủ máy tự quy đổi. Không đặt giá cứng. Lưu phiên bản bảng giá và đơn vị. Thiếu giá trả “chưa có dữ liệu”. Bổ sung hạn mức theo công việc và theo ngày trước khi cho phép chạy lô. Nếu 429, hiển thị thời gian thử lại có căn cứ, không tự đổi tài khoản.

## Mở rộng sau MVP

1. **Từ gói riêng sang thư viện dùng chung.** Bắt đầu với loài thứ ba. Khi lặp lại môi trường, tách vật liệu, ánh sáng, nền và camera. Duy trì hình thái theo từng nhóm. Mỗi motion thêm trường điều kiện đầu, hiệu ứng, chứng cứ trực quan và cách điều khiển nhanh/chậm. Xuất proof trước khi cho phép dùng.
2. **Chạy nhiều AI.** Bổ sung adapter đọc dữ liệu có sẵn, ví dụ kho nguồn đã duyệt kết hợp mô hình cục bộ. Giữ schema duy nhất. Thử cùng bộ test lỗi và ít nhất ba câu hỏi khác nhau. Không bỏ lớp kiểm nguồn khi đổi model.
3. **Sửa theo cảnh.** Cho chỉnh nhịp và caption có dự đoán phần phải dựng lại. Khi nhiều pack hơn, tách công đoạn tính chuyển động khỏi encode clip. Có thể tính trước pose và kiểm camera làm thay đổi vùng nhìn.
4. **TTS tách riêng.** Chỉ khi bật, nhận audio và mốc thật. So word boundaries, chặn cắt chữ đầu, dồn âm qua điểm cắt, tiếng chồng và lệch phụ đề. Giữ nguyên hai bản gốc làm đầu ra độc lập.
5. **Quản lý nhiều tập.** Chỉ lập lịch hàng loạt khi đã đo CPU, RAM, đĩa và chi phí AI. Tách dự án, lịch phát và tài khoản đích khỏi quy trình dựng. Đăng tự động là một tính năng riêng cần cấu hình và quyền riêng.

## Tài liệu kỹ thuật để Codex đối chiếu khi triển khai

Kiểm lại API hiện hành tại lúc cài và khóa phiên bản trong dự án. Các liên kết này là tài liệu tham chiếu, không thay đổi yêu cầu chức năng.

- [Cấu trúc dự án Next.js](https://nextjs.org/docs/app/getting-started/project-structure) và [tổ chức module FastAPI](https://fastapi.tiangolo.com/tutorial/bigger-applications/).
- [MySQL 8.4 CHECK](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html), [Celery tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html) và [Celery với Redis](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html).
- [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output), [tìm kiếm có nguồn](https://ai.google.dev/gemini-api/docs/google-search) và [quản lý khóa](https://ai.google.dev/gemini-api/docs/api-key).
- [Docker Compose startup](https://docs.docker.com/compose/how-tos/startup-order/), [Docker Desktop với WSL](https://docs.docker.com/desktop/features/wsl/) và [port publishing](https://docs.docker.com/engine/network/port-publishing/).
- [Cách Codex đọc AGENTS.md](https://developers.openai.com/codex/guides/agents-md/). Chỉ dùng cho triển khai mã dự án.

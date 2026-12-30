# Viết kịch bản bằng CLI

## Chạy trên máy Windows đã cài Wildlife Studio

Mở PowerShell. Chạy một lệnh ứng với CLI đã cài. Lần đầu CLI sẽ yêu cầu đăng nhập dành riêng cho Studio. Hoàn tất trong trình duyệt theo chỉ dẫn. Các lần sau dùng lại cùng lệnh.

```powershell
Set-Location E:\DU_AN\Wildlife-Studio-Codex
.\.venv\Scripts\python.exe ops\windows_local.py --provider codex
```

Nếu dùng Antigravity CLI, chọn lệnh sau tại thư mục dự án.

```powershell
.\.venv\Scripts\python.exe ops\windows_local.py --provider antigravity
```

Mở địa chỉ in trong cửa sổ chạy lệnh rồi chọn **Cấu hình AI** để kiểm tra tên CLI và trạng thái worker. Cổng mặc định là [3100](http://127.0.0.1:3100/settings). Khi cổng này bận, ví dụ Docker đang chạy bản mẫu, bản Windows dùng [3101](http://127.0.0.1:3101/settings). Về Xưởng phim, nhập tiêu đề và chọn **Tạo video**. CLI có thể sử dụng hạn mức hoặc phát sinh phí của tài khoản. Khi muốn đổi CLI, chờ các tập dựng xong, nhấn Ctrl+C trong cửa sổ chạy xưởng rồi khởi động bằng lệnh còn lại. Lựa chọn trên dòng lệnh chỉ áp dụng lần chạy đó.

Thêm `--check-ai` vào cuối lệnh để chỉ kiểm tra chương trình và đăng nhập. Thêm `--login` để chỉ mở đăng nhập. Trên Windows, khi để trống `AI_CLI_HOME`, Studio tách hồ sơ theo tài khoản Windows dưới `runs/ai-cli/user-…`. Hồ sơ cũ vẫn được giữ nguyên. Nếu đã có hồ sơ riêng trước đây và có quyền truy cập, có thể đặt `AI_CLI_HOME=runs/ai-cli` để dùng lại. Nếu gặp `PermissionError`, để trống biến này rồi kiểm tra lại với `--check-ai`. Giữ thư mục này riêng tư. Không đóng gói, đăng lên Git, gửi tài khoản, sao chép token của IDE hay đưa khóa vào ô tiêu đề.

## Đặt mặc định trong .env

| Biến | Ý nghĩa |
|---|---|
| AI_PROVIDER | fixture, gemini, codex_cli hoặc antigravity_cli. Tham số --provider được ưu tiên. |
| AI_CLI_RESEARCH | curated dùng nguồn có sẵn. gemini bật tra cứu Google Search, cần GEMINI_API_KEY và GEMINI_RESEARCH_MODEL. |
| AI_CLI_MODEL | Để trống dùng mặc định của CLI hoặc đặt tên model tài khoản hỗ trợ. |
| AI_CLI_BIN | Tùy chọn đường dẫn tuyệt đối tới codex.exe hoặc agy.exe, không có dấu nháy, không kèm tham số. Xóa giá trị nếu chuyển CLI và muốn tự dò. |
| AI_CLI_HOME | Thư mục gốc riêng cho hồ sơ đăng nhập. Studio tạo thư mục con theo tên provider. |
| AI_MAX_CALLS, AI_TIMEOUT_S, AI_MAX_REPAIRS | Giới hạn số lượt, tổng thời gian tính bằng giây và số lượt sửa tối đa 2. Nếu viết chậm, có thể tăng AI_TIMEOUT_S lên 480. |

Không cần đổi schema hoặc chạy lại migration riêng cho CLI. Luôn khởi động lại ứng dụng sau khi sửa .env. Bản Windows dùng công cụ local. Image Docker cơ bản chưa chứa CLI. Không đặt đường dẫn Windows vào container Linux.

## Nguồn và nội dung gửi đi

Mặc định worker đọc research.json cùng evidence.json trong examples. Kho hiện chứa dữ kiện rô phi vằn và chim tu hú. CLI lựa chọn bằng mã nguồn, chỉ dùng dữ kiện cùng một loài. Worker giữ nguyên mệnh đề, vị trí trích dẫn và liên kết. Không đọc kịch bản mẫu để viết. Phạm vi chỉ gồm kiến thức đã lưu, không tự xác minh lại trang web. Với AI_CLI_RESEARCH=gemini, worker dùng Google Search qua Gemini để tìm nguồn mới trước khi CLI viết. Khi thiếu bằng chứng trả needs_sources. Thiếu hình hoặc động tác trả needs_asset.

CLI nhận tiêu đề, dữ kiện, danh mục động tác, hợp đồng JSON và bản nháp nếu cần sửa. Chương trình cân nhắc ba cách kể, viết một bản, kiểm tra cấu trúc, lịch khung, chuyển động và phụ đề. Lượt CLI riêng rà soát ý nghĩa. Kết quả vẫn cần kiểm duyệt biên tập. Lỗi AI không tự chuyển sang provider khác. Các phim có sẵn giữ tên provider và nguồn khi sửa cảnh.

Worker dùng thư mục tạm, đối số cố định và stdin. Chỉ dùng chương trình tin cậy. Cấu hình tách biệt và sandbox của nhà cung cấp không thay thế tài khoản hệ điều hành cô lập. Không chạy worker với quyền quản trị. Xem [Codex exec](https://developers.openai.com/codex/noninteractive/), [Antigravity headless](https://antigravity.google/docs/cli/headless/) và [cờ lệnh agy](https://antigravity.google/docs/cli/reference/).

## Docker Compose với binary Linux

Đặt chương trình Linux chính thức tương ứng tại `runs/linux-cli-bin/codex` hoặc `runs/linux-cli-bin/agy`. Dùng bản đúng kiến trúc có quyền chạy cho UID 1000. Chọn AI_PROVIDER=codex_cli hoặc AI_PROVIDER=antigravity_cli trong .env. Bản Windows đã cài ở trên không cần bước này.

```bash
docker compose -f compose.yaml -f ops/compose.cli.yaml build worker-ai
docker compose -f compose.yaml -f ops/compose.cli.yaml run --rm --no-deps worker-ai python -m app.infra.cli_runner
docker compose -f compose.yaml -f ops/compose.cli.yaml up -d --build
```

Chỉ worker-ai gắn thư mục binary chỉ đọc cùng volume cli-profiles. Đăng nhập Codex theo mã thiết bị cần tài khoản cho phép. Kiểm tra tương thích của CLI với môi trường container. Cấu hình này mới kiểm tra cú pháp.

AI_MAX_TOKENS áp dụng cho tổng usage do CLI và Gemini trả về, kiểm tra sau mỗi lượt. Hạn mức này có thể bị vượt trong lượt đang chạy và không phải giới hạn thanh toán. Hãy theo dõi hạn mức tài khoản.

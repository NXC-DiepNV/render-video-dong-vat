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
| AI_CLI_RESEARCH | curated dùng nguồn có sẵn. gemini bật tra cứu Google Search, cần GEMINI_API_KEY và GEMINI_RESEARCH_MODEL. antigravity_search và codex_search dùng CLI tương ứng để tra cứu. |
| AI_CLI_MODEL | Để trống dùng mặc định của CLI hoặc đặt tên model tài khoản hỗ trợ. |
| AI_CLI_BIN | Tùy chọn đường dẫn tuyệt đối tới codex.exe hoặc agy.exe, không có dấu nháy, không kèm tham số. Xóa giá trị nếu chuyển CLI và muốn tự dò. |
| AI_CLI_HOME | Thư mục gốc riêng cho hồ sơ đăng nhập. Studio tạo thư mục con theo tên provider. |
| AI_MAX_CALLS, AI_TIMEOUT_S, AI_MAX_REPAIRS | Giới hạn số lượt, tổng thời gian tính bằng giây và số lượt sửa tối đa 2. Nếu viết chậm, có thể tăng AI_TIMEOUT_S lên 480. |

Không cần đổi schema hoặc chạy lại migration riêng cho CLI. Luôn khởi động lại ứng dụng sau khi sửa .env. Bản Windows dùng công cụ local. Image Docker cơ bản chưa chứa CLI. Không đặt đường dẫn Windows vào container Linux.

## Tra cứu web bằng CLI

Có thể dùng `AI_PROVIDER=codex_cli` cùng `AI_CLI_RESEARCH=antigravity_search`. Cần đăng nhập cả hai CLI và dùng bản agy hỗ trợ `--json-schema`, `--input-format stream-json` và `--output-format stream-json`. Kiểm tra bằng `agy --help` và `.\.venv\Scripts\python.exe ops\windows_local.py --check-ai`. Kiểm tra đăng nhập chưa xác nhận quyền tìm kiếm hay chất lượng nguồn.

Worker yêu cầu một báo cáo JSON. Với Antigravity, worker đối chiếu nguồn bằng URL khi công cụ trả danh sách liên kết. Nếu CLI chỉ báo hoàn thành tìm kiếm mà ẩn kết quả, thông tin nguồn và đoạn tóm tắt do mô hình cung cấp, chưa được đối chiếu độc lập với trang gốc. Cần kiểm tra nguồn trước khi xuất bản. Với `AI_CLI_RESEARCH=codex_search`, dùng bản Codex hỗ trợ `exec --json --web-search live --output-schema` (đã kiểm ngoại tuyến với 0.180.0). Worker chỉ bỏ qua cảnh báo có mức `warning`, yêu cầu câu trả lời cuối và thông tin token. Mỗi nguồn khai báo phải khớp URL HTTPS từ sự kiện web_search của công cụ, thường là open_page hoặc find_in_page. Sự kiện `tool_call` có tên `tool_search` chỉ mô tả việc tra danh sách công cụ. Worker bỏ qua sự kiện này riêng trong bước nghiên cứu. Cả sự kiện này lẫn câu truy vấn đều không được coi là nguồn. Với model dùng `code_mode_only`, worker chỉ bỏ qua thông báo `tool_call / exec` thuần túy khi nghiên cứu có URL từ sự kiện `web_search` riêng. Thiếu URL dẫn đến `needs_sources`. Worker vẫn từ chối `command_execution`, lệnh hoặc dữ liệu đính kèm `exec` và không chạy mã trong phản hồi. Khi gặp tác vụ ngoài phạm vi, thông báo mới ghi loại sự kiện và tên công cụ nếu có định dạng hợp lệ, không ghi tham số hay nội dung phản hồi. Với Codex, mỗi dữ kiện có một trích đoạn riêng. Worker giữ các đoạn khác nhau của cùng URL và so trích đoạn với văn bản công cụ trả về. Khi CLI chỉ gửi URL hoặc trả một phần trang không chứa trích dẫn, đoạn chờ kiểm tra chỉ dùng để định vị trong bản gốc. Với dấu ba chấm, worker chọn một phần liên tục, không ghép hai đoạn. Lượt duyệt độc lập dùng Codex Search để mở lại từng URL và xác nhận từng mã dữ kiện, kể cả khi người viết là Antigravity. Đây vẫn là kiểm tra bằng AI. Không có lượt gọi bổ sung cho bước đối chiếu này, nhưng lượt duyệt có thể sử dụng thêm thời gian và token. Nếu công cụ không mở lại đúng URL hoặc người duyệt không xác nhận dữ kiện, hệ thống dừng ở `needs_sources`. Một tài liệu có thể có nhiều mục bằng chứng cùng URL, mỗi mục liên kết đến những dữ kiện dùng chung trích đoạn. Thiếu dữ liệu, sai liên kết hoặc phản hồi sai định dạng dẫn tới `needs_sources`. Lỗi `missing_json_object` nghĩa là không tìm thấy đối tượng JSON trong câu trả lời. Mỗi lần thử lại có thể dùng thêm hạn mức AI.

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

AI_MAX_TOKENS áp dụng cho tổng usage do CLI và Gemini trả về, kiểm tra sau mỗi lượt. Hạn mức này có thể bị vượt trong lượt đang chạy và không phải giới hạn thanh toán. Hãy theo dõi hạn mức tài khoản. Khi CLI chạm ngưỡng trước lượt tiếp theo hoặc vượt ngưỡng sau một lượt, lỗi ai_budget hiển thị tổng, giới hạn và số token theo từng lượt. Thử lại sẽ nghiên cứu lại. Worker chỉ gửi schema tìm kiếm và kiểm nguồn qua tùy chọn của CLI. Khi sửa kịch bản trong cùng tập, nếu đã mở đủ trang, xác nhận đủ mã F và đáp án, worker dùng lại kết quả xác minh khi tiêu đề, dữ kiện và URL giữ nguyên. Mỗi bản sửa đạt kiểm tra cấu trúc vẫn phải qua lượt duyệt nội dung độc lập.

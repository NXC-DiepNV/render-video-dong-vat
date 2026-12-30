# 06 · Giao diện Next.js

Khởi đầu từ [bàn dựng tham chiếu](../ux/index.html). Mở bằng trình duyệt sau khi giải nén cả thư mục. File HTML tham chiếu chỉ hiển thị video và lời của tập mẫu. Phần web chính dùng dữ liệu API. Không đưa video trong reference vào bundle production hoặc dùng ảnh chụp UI làm trang thật.

## Trang tạo và lịch sử · /

- Thanh đầu có tên Wildlife Studio, trạng thái worker và nhãn “Dữ liệu mẫu” hoặc “Gemini”. Link cấu hình cho biết còn thiếu mục nào, không bao giờ hiện giá trị API key.
- Ô nhập lớn có nhãn “Bạn muốn kể chuyện về con gì?”, gợi ý “Sao cá rô phi con lại chui vào miệng mẹ?”. Một nút “Tạo video”. Bên dưới ghi “Dọc 9:16 · 1–2 phút · Tối đa 16 cảnh · Tách giọng đọc”. Không bắt chọn model, bối cảnh, cao trào hoặc thời lượng. Enter gửi một lần, tránh submit khi IME đang ghép chữ tiếng Việt.
- Khi ở chế độ mẫu chỉ hiện ba tiêu đề bấm được. Gõ tựa khác hiển thị “Bạn đang dùng dữ liệu mẫu. Chọn một đề tài bên dưới hoặc cấu hình AI để viết tập mới.” Chế độ thật cho gợi ý hành vi đang có. Không khóa form vào một danh sách tên loài.
- Lịch sử bên dưới có ảnh đại diện nếu có, tiêu đề, ngày giờ VN, phiên bản, tiến độ, trạng thái và hành động phù hợp. Mục vừa tạo đứng đầu. Có trống, đang tải, lỗi mạng, tải thêm, mở lại. Lưu ID trong URL, không dựa vào state chỉ tồn tại trong tab.

## Trang theo dõi và bàn dựng · /runs/[id]

| Khi nào | Hiển thị |
|---|---|
| queued | Đã vào hàng đợi. Chỉ hiện vị trí nếu API có số liệu |
| researching, writing | Đang tìm nguồn, đang viết lời, số nguồn khi đã xác minh. Tránh in nội dung suy luận nội bộ |
| planning, previewing | Tên loài, câu trả lời, mốc dự kiến, ảnh proof đầu/giữa/cuối khi đã có |
| rendering | Số cảnh đã hoàn thành trên tổng, mã cảnh vừa xong, thời gian đã chạy và hủy. Nếu xử lý song song đừng suy số lượng theo số id vừa hoàn tất |
| muxing, checking | Phối âm, ghi phụ đề, kiểm tệp. Giữ dưới 100% tới khi đủ hai phim |
| ready | Phát, chuyển bản có chữ/sạch giữ vị trí, xem bảng cảnh, lời đọc và nguồn. Tải MP4, SRT, TXT hoặc ZIP |
| needs_sources, needs_asset | Chỉ rõ chưa đủ nguồn hay thiếu động tác, hiển thị nháp có thật và gợi ý tạo yêu cầu bổ sung. Không hiện nút tải phim rỗng |
| failed, cancelling, cancelled | Nêu công đoạn, mã lỗi, cách xử lý, cho thử lại khi thích hợp hoặc tạo tập khác |

Cột trái phát video 9:16, có điều khiển gốc, âm lượng và chế độ toàn màn hình. Cột phải hiện lời đọc cùng động tác, danh sách cảnh, nguồn và phiên bản. Nút trước/sau, thanh thời gian có phần rộng theo số khung, bấm một phần để tua tới first/30. Khi phát, tô đúng cảnh từ [first,stop). Ở đúng cuối phim vẫn giữ cảnh cuối. Khi thay URL cần đợi loadedmetadata trước khi seek.

Sửa cảnh bằng một panel bên phải. Cho sửa lines theo cụm, xem số tiếng/ký tự, ước thời gian, xem trước chỗ nhấn vàng. Khi nhập vượt ngưỡng, nêu ví dụ và khóa lưu. “Lưu thành phiên bản mới” gửi PATCH với base_version. Nếu gặp 409, giữ nội dung đang viết và cho so với bản mới. Không sửa run cũ. Bản nháp ghi nhãn chất lượng thực. Bản TTS ghi nhãn “Thời gian dự kiến, chưa có giọng”.

## Quy chuẩn thị giác

- Nền #F6F7F3, chữ xanh đậm #142F2A, nút #134F41, chọn cảnh #E5F3EB, điểm nhấn vàng #DE9A25. Inter Bold cho tiêu đề, system sans cho nội dung. Chữ tối trên nền sáng, trạng thái có chữ, không chỉ màu.
- Lưới tối đa 1190 px, khoảng cách 8/12/16/24/32. Desktop chia player 320–385 px và nội dung linh hoạt. Dưới 780 px chuyển một cột, giảm chiều cao player để dùng được bằng ngón tay, nút tối thiểu 44 px, không tràn ngang ở 360 px.
- Tab logic, focus ring, aria-live cho công đoạn, không tự phát âm khi mở trang. Chỉ đổi phần tử active, không kéo trang người dùng đang cuộn. Kiểm 360, 390, 768 và 1440 px. Dùng chuỗi dài tiếng Việt và trường hợp chưa có thumbnail.

## Cấu trúc frontend cần tạo

- `src/app/page.tsx` lắp CreateEpisodeForm, PipelineHealth và RunHistory. `src/app/runs/[id]/page.tsx` đọc route, lấy snapshot. `loading.tsx` và `error.tsx` cho mỗi nhóm cần thiết.
- `features/create` giữ form và khóa idempotency. `features/runs` có truy vấn, polling, cancel/retry. `features/review` giữ player, scene rail, editor, evidence list, downloads. `components/ui` chỉ chứa điều khiển không biết domain.
- `lib/api` có client sinh kiểu từ contracts, adapter lỗi, AbortController và cache query. Chỉ dùng provider ở backend. Không nhân đôi công thức chia khung hoặc giữ secrets trong biến NEXT_PUBLIC.
- Test trình duyệt cần chọn tiêu đề, gửi đúp, reload, chờ worker, tua, đổi bản, tải file, sửa và xem phiên bản cũ. Dùng chế độ giả lập HTTP cho test UI nhanh và một lượt Compose thật khi nghiệm thu.

# 01 · Đặc tả sản phẩm

## Người dùng và kết quả

Một người biên tập video động vật sử dụng PC. Sau khi cấu hình một lần, họ gõ “Cá rô phi mẹ ngậm đầy trứng thì ăn bằng cách nào?” và bấm **Tạo video**. Họ có thể đóng tab, quay lại xem tiến độ, phát bản có chữ, sửa một câu, dựng lại và tải bản sạch để ghép TTS.

**Định nghĩa thành công** là một tiêu đề mới thuộc nhóm hành vi được hỗ trợ tạo ra lời kể mới, lịch riêng, hành động ăn khớp với lời và tệp video thực. Hành động mới có thể được phối từ thư viện. Đặt tên mới lên video có sẵn là lỗi nghiệm thu.

## Luồng chính

1. Lúc cài đặt, kiểm MySQL, hàng đợi, phần mềm dựng, font và nhà cung cấp AI. Tạo dự án mặc định. Nếu chưa cấu hình AI thật thì hiển thị nhãn “Dữ liệu mẫu” và ba đề tài mẫu có thể chọn.
2. Chỉ yêu cầu tiêu đề dài 1–200 ký tự sau chuẩn hóa NFC và bỏ khoảng trắng ngoài. Giữ cả cách viết người dùng nhập và tựa biên tập nếu sửa tiền đề. Chặn tiêu đề trống trước khi tạo công việc.
3. API xác nhận và trả mã. Người dùng nhận màn hình theo dõi ngay. Khi bấm đúp, mất mạng hoặc tải lại, cùng một yêu cầu không sinh thêm tập.
4. Nghiên cứu đúng loài, giải thích và bằng chứng. So sánh ba lối kể, chọn một, viết toàn bài một mạch. Liên kết từng nhịp với động tác, âm và dữ kiện. Dùng bộ dựng kiểm chứ không đợi người dùng duyệt mặc định.
5. Xuất khung kiểm trước. Khi đạt kiểm tra máy, chạy render cuối. Lưu ảnh kiểm để có thể xem sau. Chế độ duyệt tay chỉ là tùy chọn sau MVP.
6. Kết quả có trình xem dọc, chọn bản có chữ/sạch, bảng 01–16 theo thời gian, đọc lời kể, xem nguồn, mở cảnh, xem lỗi và tải tệp. Mọi tệp chỉ mở từ lần chạy tương ứng.
7. Sửa lời giữ độ dài nếu đọc kịp. Lưu phiên bản mới và biến đổi đúng đầu ra phụ thuộc. Mất cấu hình, thiếu nguồn, sai cảnh, hết đĩa hoặc lỗi render có thông báo và cách xử lý.

## Phạm vi

| Bắt buộc trong bản local | Để sau khi bản đầu đạt |
|---|---|
| Web tiếng Việt, dự án mặc định, một người dùng | Tổ chức, đăng nhập nhiều người dùng, phân quyền kênh |
| Dữ liệu mẫu, một provider AI thật, kiểm tra nguồn và chi phí | Thêm adapter OpenAI, mô hình local, nhiều nguồn tìm kiếm |
| Hành vi đã hỗ trợ của rô phi và tu hú, cơ chế mở rộng gói | Rắn, thú, côn trùng, gói mặt cắt hang, tạo tài sản bán tự động |
| Tiến độ, thử lại, hủy, chỉnh lời, lịch sử và tải tệp | Lịch nội dung 30 ngày, lịch đăng, phân phối đa nền tảng |
| Tiếng nền + SFX, lời TTS tách rời | Thu giọng có quyền sử dụng, căn từ thực, bản thứ ba có giọng |

## Tệp giao của từng lần chạy

| Tệp đề xuất | Nội dung và kiểm tra |
|---|---|
| clean.mp4 | H.264 yuv420p, AAC stereo, không chữ, không người đọc |
| subtitled.mp4 | Cùng khung và âm với bản sạch, có ASS tiếng Việt được ghi lên hình |
| narration.txt, vi.srt, captions.ass | Lời đọc liền, phụ đề thời gian tuyệt đối và kiểu chữ riêng |
| episode.json, direction.json, timeline.json | Kịch bản, mã động tác và lịch khung đã chốt |
| sources.json, checks.json | Nguồn theo F1…, thông số đo, trạng thái kiểm nội dung |
| shots/01.mp4 …, ambience.wav | Từng cảnh rời không tiếng, đường âm chung 48 kHz |
| project.zip | Tập hợp tệp chỉnh sửa, nguồn và hướng dẫn chạy lại đúng phiên bản, không kèm khóa hoặc file biên dịch |

Bản chính 1080 × 1920, 30 fps, 1.800–3.600 khung. Không cộng intro, outro ngoài trần 16 cảnh. Bản nháp 360 × 640 ghi rõ chất lượng. Lịch chữ khi chưa có giọng thật luôn mang nhãn ước tính. Hai bản MP4 phải xem được trên trình duyệt hỗ trợ H.264.

## Mẫu chuẩn phải xem

Mở [bàn dựng mẫu](../ux/index.html) bằng trình duyệt hoặc [phim 88 giây](../reference/preview.mp4). Xem riêng giây 0–15,5, 34–46,5 và 65,5–88 để kiểm mở đầu, mặt cắt và cảnh lặp. Ảnh đại diện UX và phim đính kèm dùng dữ liệu người tạo đã dựng bằng mã. Không cần video tải từ mạng.

Bộ thư viện hiện có 15 mã cảnh rô phi và 12 mã cảnh tu hú. Phim tu hú là ca kiểm đổi sinh cảnh, có minh họa nhịp gọi và tiếng gió, chưa có ghi âm chim thật. Một tập rất khác đề tài có thể cần thêm gói hình dù trùng tên loài.

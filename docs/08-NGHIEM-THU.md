# 08 · Ma trận nghiệm thu và kiểm tra chất lượng

## Tầng nào đã chạy

1. Lõi dựng có thể chạy độc lập với dữ liệu cố định. `python3 -B -m unittest discover -s tests -v` kiểm schema, liên kết nguồn, động tác, lịch, chữ, tên loài và lỗi. Kiểm thử này không gọi API hoặc MySQL.
2. Kiểm tích hợp khi Codex đã triển khai. DB thử tách biệt, Redis, hai worker, API, giao diện, nguồn mẫu và artifact thật. Khi CI thiếu tài nguyên có thể chạy draft trong bài test riêng. Đầu ra thật vẫn phải kiểm Full HD.
3. Kiểm nghiệm thu online với tài khoản được phép. Không dùng lại tiêu đề có trong examples. Ghi nhận trường hợp provider offline, chưa có key hoặc quota, không tính là đạt AI thật.

| Mã | Ca kiểm | Kết quả bắt buộc |
|---|---|---|
| R01 | Tựa đúng của tilapia | 88 giây, 15 cảnh, 2.640 khung hình, 77 cụm phụ đề |
| R02 | Tựa đúng của eggs | 72,5 giây, 12 cảnh, 2.175 khung, 56 cụm. Cảnh đầu là đào tổ |
| R03 | Tựa đúng của koel | 66 giây, 12 cảnh, 1.980 khung, 51 cụm. Hình vườn và chim, tiếng gió, không giả tiếng chim |
| R04 | Cảnh thứ 17, 59 hoặc 121 giây | Chặn khi kiểm schema, không tạo tiến trình vẽ |
| R05 | Kịch bản yêu cầu mã khác loài, mã không có, sai version | needs_asset, ghi id bị thiếu, không dùng lại cá cho chủ đề chim |
| R06 | Lỗi nguồn, diagram thiếu nhãn, match sai, lời dài | Sai liên kết hoặc quy tắc hình/chữ bị phát hiện trước khi render |
| R07 | Bỏ thư mục reference khỏi worker | Cả hai phim vẫn được tạo từ dữ liệu input và pack đã duyệt |
| A01 | Gửi cùng khóa hai lần và hai lần đồng thời | Một episode/run. Khác payload cùng khóa trả 409 |
| A02 | Tạo công việc, đóng trang, khởi động lại worker | Không mất lịch sử, cùng ID, một bộ artifact hợp lệ |
| A03 | Hủy queued, hủy rendering, hủy sau ready | Không phát sinh phim dở ở ready, không xóa sản phẩm hoàn tất |
| A04 | Retry sau hết đĩa/lỗi render | Run mới liên kết run gốc. Chỉ dùng cache kiểm được, tệp cũ còn nguyên |
| A05 | Một câu mới vẫn đủ thời gian | Bản sạch giữ hash cũ, lời và SRT mới, phụ đề cháy mới, bản cũ mở được |
| A06 | Sửa tăng thời gian, hai tab cùng sửa version | Lịch hình và âm tính lại. Bản ghi đến sau với base_version cũ bị 409 |
| A07 | Đọc file khác run, truy cập đường dẫn bất kỳ, đoạn byte sai | 404/403/416. File video hợp lệ trả 200/206 và tua được |
| A08 | Giả lập timeout, 429, output sai schema, 401 | Không retry vô hạn. Hiện đúng lỗi, không lộ khóa, không thay bằng fixture |
| A09 | Tiêu đề chứa đoạn ra lệnh, HTML, chuỗi dài | Bị từ chối nếu sai giới hạn hoặc chỉ hiển thị như văn bản. Không thực thi, không thành đường dẫn |
| A10 | Mất Redis trước lúc phát tác vụ | DB còn run và outbox. Dispatcher gửi lại an toàn khi broker phục hồi |
| U01 | Desktop/mobile, tải lại và trở về chi tiết | Không tràn màn hình. Copy URL khi lên lại xem được đúng trạng thái |
| U02 | Tua đến cảnh, đổi bản, tải ZIP | Không reset thời gian vô lý. ZIP mở được, có JSON và lời, không có .env hoặc binary paint |
| L01 | Provider thật với “Trứng cá rô phi đi đâu sau khi cá mẹ rời ổ?” | Đúng loài, có nguồn, tựa không có sẵn, lời viết mới và hành động đào tổ, gom, ấp khớp. Phim được dựng qua worker |
| L02 | “Tại sao chim tu hú lại đẻ nhờ tổ chim khác?” | Với catalog hiện tại chưa có cảnh đẻ nhờ. Trả needs_asset nếu bằng chứng đủ, không lấy footage chim đang kêu để thay |
| L03 | Loài hư cấu hoặc tiền đề chắc chắn sai | Nêu cách hiểu có căn cứ hoặc needs_sources. Không dựng như sự thật |
| L04 | Không có token dịch vụ nhưng đã đăng nhập Codex | Fixture vẫn chạy. Không dùng thông tin đăng nhập của IDE cho provider |

## Kiểm tra đầu ra ngoài trình duyệt

```bash
python3 -B ops/verify_run.py runs/try-02/result --decode
ffprobe -v error -show_streams -show_format -of json runs/try-02/result/subtitled.mp4
```

Lệnh đầu dành cho thư mục kết quả có cả hai video. Kiểm số khung, âm giống nhau sau giải mã, SRT khớp lời, ASS, hình của từng đoạn, codec, đúng kích thước và thời gian. Nếu chạy máy khác cần cùng font. Chỉ dùng flag --decode khi muốn giải mã toàn bộ. Mỗi lần có nhãn pending phải ghi nhận việc chưa duyệt bằng mắt, không biến kiểm kỹ thuật thành duyệt nội dung.

## Kiểm thủ công hoặc thị giác

- Đọc liền narration khi không xem hình, xác định câu hỏi và câu trả lời. Tắt tiếng xem phim lần nữa. Trong 5 giây đầu phải biết con gì và chuyện gì đang diễn ra.
- Kiểm đầu/giữa/cuối và ±4 khung hai bên điểm cắt. So hướng di chuyển, hình cơ thể, vị trí trứng, chu kỳ vây, mỏ, mắt, phần thân đi xuyên vật cản. Kiểm khung chứa hành động nhanh, kết thúc và màn hình điện thoại.
- Bản sạch không chữ, clip rời không tiếng. Cả hai bản chính không người đọc và nhạc. Nghe riêng hiệu ứng, không dùng âm loài giả làm bằng chứng. Xem chữ có trước tình huống hay che cử động chính không.
- Đối chiếu từng số, tên, kết quả và giới hạn trong lời với URL, vị trí và bằng chứng. Ghi một trong ba trạng thái chưa duyệt, đã kiểm mẫu, đã duyệt toàn bộ. Trong sản phẩm tự động, trạng thái kỹ thuật ready là tải được, không đồng nghĩa được duyệt đăng.

## Mẫu báo cáo

Ghi môi trường, commit, phiên bản pack, provider, title, run_id, mode, số cảnh, tổng khung, thời gian thực, dung lượng, dung lượng đỉnh, số lần gọi AI nếu đo được, kết quả từng nhóm test và lỗi có thể tái hiện. Dùng tối thiểu một lượt mẫu và một lượt thực. Chỉ ước tính thông lượng sau khi đo nhiều tập, không cam kết số video/ngày dựa vào một máy.

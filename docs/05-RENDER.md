# 05 · Dựng video 2D bằng mã

## Cách tích hợp ngay

Bộ dựng nhận gói dữ liệu của một tập và chọn mã đồ họa có sẵn. Dịch vụ AI tự viết kịch bản và chỉ dẫn hình có cấu trúc. C++ thực thi chính động tác đã đăng ký. Không chạy mã do API AI hoặc người xem đưa lên. Đây là ranh giới giữa chức năng viết phim và việc phát triển một gói loài mới.

| Đầu vào | Nội dung |
|---|---|
| request.json | title là trường duy nhất của người dùng |
| research.json | species theo tên khoa học, answer, facts kèm URL và đoạn hỗ trợ |
| evidence.json | Ánh xạ nguồn S1… tới F1…, nguồn gốc fixture/live/curated. Live phải lưu thời điểm truy cập. Không đưa vào lệnh vẽ |
| story.json | pack, pack_version, duration_s, scenes với motion, join, facts, lines, seconds, sfx và tùy chọn label, cue_weights |
| episode.json | Được compiler tạo. Giữ định dạng wildlife-2d-v2 để dùng lõi lịch. Bộ chữ hiện dùng story |
| direction.json | Mỗi id thời gian trỏ tới mã motion. Không chứa code hoặc đường dẫn |
| timeline.json | Sản phẩm lập lịch, có first, stop, frames, motion_slot, cues. Web và âm thanh bám cùng mốc |

Chạy từ thư mục gốc. Mỗi --out phải là đường dẫn **chưa có**. Thay hậu tố khi chạy lại.

```bash
python3 -B renderer/compile_story.py examples/eggs --out runs/eggs-01/input
python3 -B renderer/run.py plan runs/eggs-01/input --out runs/eggs-01/plan
python3 -B renderer/run.py proof runs/eggs-01/input --out runs/eggs-01/proof --jobs 2
python3 -B renderer/run.py draft runs/eggs-01/input --out runs/eggs-01/draft --jobs 2
python3 -B renderer/run.py render runs/eggs-01/input --out runs/eggs-01/final --jobs 2
```

Compiler chỉ đọc ba tệp request/research/story. Adapter thực phải kiểm evidence trước khi gọi. `renderer/demo.py` đã nối kiểm ánh xạ nguồn cho dữ liệu mẫu. Mỗi bước của `renderer/run.py` tự kiểm và lập lịch từ hai JSON, do đó không truyền thư mục plan để đọc timeline đã sửa thủ công. Với cùng input, so khớp lịch sau các bước. Nếu khác, hủy kết quả và điều tra phiên bản.

- `plan` tạo lịch, chữ, nguồn, CSV, lời đọc và sao chép hai JSON.
- `proof` thêm một PNG mỗi cảnh gồm ba ảnh ghép ngang đầu, giữa, cuối. Đây là ảnh kiểm, không dùng làm các khung duy nhất để làm phim.
- `draft` dựng cả hai MP4 ở 360 × 640. Tùy chọn khi rà chuyển động. Không dùng làm bản giao cuối.
- `render` dựng thật ở 1080 × 1920. Tạo âm, các đoạn rời, bản sạch, bản phụ đề và checks.json. Lõi hiện biên dịch mã đáng tin cho từng lần gọi. Có thể build trước theo digest phiên bản sau khi đo thời gian. Khi có nhiều job, dùng tiến trình riêng vì Cairo và lớp phụ đề có trạng thái toàn cục.

## Từ động tác đến khung hình

Xem [danh mục thật](../renderer/packs/catalog.json). Cảnh 01 của tập 88 giây dùng `approach`, slot 1. Cảnh 01 của tập 72,5 giây dùng `dig`, slot 4. Thứ tự trên timeline không còn buộc trùng thứ tự hàm vẽ. Dùng mã action của catalog cho phần hình, không lấy mô tả sfx làm một lệnh. Đổi thứ tự vẫn phải đúng sinh học, cùng hướng di chuyển và đúng quan hệ trước/sau.

1. `compile_story.py` kết hợp thông tin hình có sẵn với lời, gán id 01… Không tự đổi loài. `run.py` kiểm phiên bản, mã chuyển động, view, start/end, số cảnh và độ dài hợp lý.
2. `studio.compile_plan` chia 30 × duration_s khung theo trọng số seconds. Làm tròn biên cộng dồn rồi lấy hiệu, không cộng số giây làm tròn của từng cảnh. Khoảng [first, stop) có frames = stop − first. Cảnh tiếp bắt đầu tại stop. Một cue có ít nhất 17 khung, tối đa 5,2 tiếng hoặc 21 ký tự trên mỗi giây theo hai điều kiện độc lập. Nếu sai, phân bổ lại hoặc rút câu.
3. Chỉ số `sc` mà C++ nhận là slot động tác trong gói. `frame` và `T` là khung và giây toàn tập. `L` và `D` là giây cục bộ cùng độ dài cảnh. `U` chạy từ 0 tới 1 trên các khung giữ. Dùng `step(a,b)` nội suy mượt, `g` cho nhịp nhanh. Không đặt lại pha nước và gió tại điểm nối. Khoảng thời lượng cho phép ban đầu là 0,68–1,50 lần số khung gốc của động tác. Đề xuất cảnh mới ngoài khoảng này cần thiết kế lại.
4. `assets/v2/entry.cpp` gọi `draw()` trong film.cpp, xuất khung BGR0 theo pipe. FFmpeg mã hóa từng MP4 không âm. Ghép theo id, không theo thứ tự worker trả xong. Dùng lịch đơn vị khung cho mọi điểm cắt. Kiểm stream với ffprobe và thử giải mã cả hai tệp.
5. `OK 06 180` từ script nghĩa là cảnh 06 đã đạt 180 khung. In thêm sự kiện JSON có stage, scene_id, frames và status ở bước mux, ass, verify khi tích hợp. Log không chứa title thô, token hay command do mô hình đề nghị.

## Đạo diễn và chất lượng

- Bố cục dọc có hậu cảnh ít tương phản, vùng hành động thoáng, tiền cảnh ở mép. Khung mở cho thấy toàn thân và sinh cảnh. Ở góc rộng, con vật thường khoảng 25–45% ngang. Áp gần mắt, mỏ, hàm hoặc chi khi cần nhìn bằng chứng rồi lùi máy ra. Khung cận không liền nhau, tối đa một phần ba tổng cảnh.
- Rô phi dùng nước lục lam chuyển sắc, ruộng phía xa, bờ có rễ và đất sỏi. Chim có tán, cành và hướng nắng. Không chép cùng nền nước cho mọi con. Vân, vảy và lông bám theo thân. Dùng hạt giống cố định cho chi tiết nền. Giữ dấu hiệu nhận diện, giới tính, tuổi và hướng nhìn xuyên cảnh.
- Động tác có chuẩn bị, dừng, hành động nhanh, môi trường phản ứng rồi khoảng nhìn kết quả. Đuôi trễ pha, hàm khép khi con đã đi qua. Không chỉ zoom hình tĩnh. `match` bắt buộc trùng mã cuối/đầu và kiểm bằng hình. `scene` cho đổi thời gian hoặc góc có chủ đích. Mặt cắt `diagram` có chữ “Mô phỏng” trên bản có chữ.
- Chữ trắng đậm viền đen, nhấn vàng một cụm, giữa dòng ở y=1354 trên 1920. Tránh đặt điểm quan trọng ở 66–75% chiều cao. Nhãn số xuất hiện từ cụm chứa dấu sao đầu tiên, phải đúng thời điểm nói số. Phông Inter Bold kèm [giấy phép](../renderer/assets/OFL.txt).
- Bản thô không nhạc, giọng hoặc diễn viên nói. Tập rô phi dùng audio gốc từ mã dựng đã có, cắt theo ref_first/ref_frames của motion, đổi nhịp và fade ngắn nếu đổi lịch. Gói chim hiện dùng nền gió tổng hợp, không giả tiếng chim. Trường sfx là ý định âm thanh, chưa phải công cụ tự tạo mọi hiệu ứng. Bổ sung cue có mã, vị trí U, gain và asset được phép dùng cho gói mới. Mốc audio ở 48 kHz bằng first × 1600 + round(U × (frames − 1) × 1600). Không lấy âm trong clip mạng.
- Khi có TTS thật, đo từng cụm và biên câu, kiểm lại từng cảnh. Đừng suy ra khớp câu từ tổng thời gian file. Giữ hai bản môi trường và xuất bản có giọng riêng chỉ khi bật.

## Mở rộng cho loài mới

1. Chọn một loài và một hành vi cụ thể, mở nguồn loài và lập mô tả. Lưu input và kết quả kỳ vọng trong examples/<case>. Tách diễn biến mô phỏng khỏi quan sát thật.
2. Tạo `renderer/packs/<slug>/film.cpp` cùng header tư thế và sinh cảnh. Tái sử dụng drawing.hpp, không thêm main. Thiết kế ít nhất một chuyển động có sức nặng, một trung cảnh giải thích và một hình kết gợi lại mở đầu. Một gói hiện nhận slot 1–16, nên tách gói mới khi cần thêm.
3. Thêm slug có version, species, habitat và motions vào catalog. Mỗi motion có slot, ref_first, ref_frames, view, action, start, end. Đăng ký bản phối tiếng thích hợp trong ambience. Không ánh xạ loài khác bằng đổi nhãn. Pin bản mã dựng với gói và version, không sửa đè nội dung đã dùng bởi run cũ.
4. Dựng proof của từng tư thế, đối chiếu hướng khớp, tỉ lệ và chữ. Chạy thử hai lịch khác nhau rồi một phim thật từ web. Thêm test động tác không có, gói sai loài và phiên bản cũ. Chỉ mở cho AI thấy gói khi đã kiểm.
5. Nếu muốn AI hỗ trợ viết code cho gói còn thiếu, lưu một asset brief vào hàng phát triển riêng. Codex tạo mã trong repo, qua test và review hình trước khi đưa vào catalog. Worker xử lý tiêu đề dùng bộ mã đã duyệt. Mở rộng lâu dài bằng các thành phần chung như hồ, tán cây, chuyển động hướng đầu và bộ xương theo nhóm giải phẫu.

## Chạy lại khi sửa

Cache hình theo phiên bản renderer, mã pack, motion, first, frames, độ phân giải, seed, tham số máy và hash tài sản. Cùng chữ khác thời lượng có thể đổi cả pha nền. Cache âm theo thứ tự motion và mốc. Nếu chỉ sửa chữ và không thay lịch, dùng clean cũ, tạo SRT/ASS, narration, mux bản có chữ và cập nhật manifest. Nếu first đổi, dựng lại mọi cảnh dùng thời gian tuyệt đối bị ảnh hưởng. Luôn xác thực hash và tệp trước khi tái dùng.

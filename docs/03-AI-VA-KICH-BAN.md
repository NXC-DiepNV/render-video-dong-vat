# 03 · AI nghiên cứu và viết chuyện

## Các chế độ chạy phải phân biệt rõ

- `fixture` đọc đúng cặp nghiên cứu và kịch bản trong `examples`. So tiêu đề bằng NFC, trim, gộp khoảng trắng và casefold. Chỉ chấp nhận ba tựa đã có. Cho phép chủ động chọn khi ở chế độ mẫu. Tiêu đề khác trả 422 `fixture_title_unknown` với ba đề xuất. Vẫn phải chạy compiler và renderer thật. Không sao chép bất kỳ file nào trong reference để làm đầu ra.
- `gemini` dùng backend với Gemini API. Cấu hình khóa, model nghiên cứu và model viết qua biến môi trường của worker AI. Kiểm model có thực, thuộc tài khoản và hỗ trợ đúng tính năng trước khi đưa vào sử dụng. Khi chưa thiết lập, trả `provider_unconfigured` và hướng dẫn điền cấu hình. Không hạ cấp âm thầm sang mẫu.
- `codex_cli` và `antigravity_cli` chỉ chạy trong worker AI khi người vận hành chọn. Đọc [hướng dẫn CLI](12-CLI-KICH-BAN.md). Kho dữ kiện cục bộ dùng origin curated. Gemini Search dùng origin live.
- Lúc chạy ứng dụng không cần IDE. Khóa của nhà cung cấp độc lập với tài khoản sử dụng để lập trình. Không gửi khóa lên Next.js. Khi bật provider thật có thể phát sinh phí. Chỉ chạy kiểm thử bên ngoài nếu người vận hành đã cấu hình và cho phép.
- Có thể thay bằng Ollama sau bằng interface cùng kiểu. Khi chạy mô hình local vẫn cần tài liệu khoa học đáng tin cậy. Hỗ trợ kho tài liệu đã duyệt thay web. Chưa có adapter offline tổng quát trong gói.

## Trình tự bắt buộc

1. **Chuẩn hóa đề.** `contracts/request.schema.json`. Chỉ gửi title. Bỏ tiêu đề trống hoặc quá dài. Không suy ra vùng địa lý từ tiếng Việt. Nếu tên nhiều nghĩa, khóa một loài có chứng cứ trực tiếp và nêu trong lời đầu. Không tự đổi loài cụ thể để khớp thư viện.
2. **Gom nguồn.** Tách lượt tìm kiếm có căn cứ và lượt biên tập có cấu trúc. Có thể dùng chức năng tìm nguồn của Gemini khi model hỗ trợ. Thu URL thật từ kết quả nguồn, tiêu đề, phần hỗ trợ, thời gian tra, mức tin cậy, mối liên hệ với mệnh đề. Giữ thông tin gợi ý tìm kiếm và cách hiển thị theo điều khoản provider hiện hành. Không coi URL do mô hình tự viết là nguồn đã mở. Không yêu cầu AI truy cập địa chỉ nội bộ hoặc chạy mã.
3. **Kiểm sự thật.** Cho mỗi F1… trong `research.json`, lập bản ghi `evidence_json` theo `contracts/evidence.schema.json`. Phải truy được đoạn/mục trực tiếp hỗ trợ mệnh đề hoặc bài được chủ dự án duyệt. Ưu tiên nghiên cứu gốc, cơ quan khoa học, bảo tàng, cơ sở dữ liệu chuyên ngành. Kiểm chéo con số và chi tiết gây sốc. Ghi rõ quan sát, diễn giải có căn cứ, giả thuyết hoặc cách hiểu dân gian. Chỉ đưa nguồn có liên quan. Không nhúng nguyên bài vào app. Đáp án chính chưa đủ nguồn thì dừng ở needs_sources và lưu bản nháp.
4. **Chọn hình.** Lọc catalog theo tên khoa học, môi trường, hành vi, giới tính và giai đoạn. Tồn tại tên loài vẫn chưa đủ. Thiếu hành vi cốt lõi, tạo brief ngắn gồm lời thô, mã còn thiếu, tư thế đầu/cuối và bằng chứng để bổ sung. Dừng ở needs_asset. Không tráo hành động.
5. **Viết chuyện.** Đưa vào prompt dữ liệu nguồn đã duyệt và catalog gói vừa chọn. Xét ba cách mở trên cùng dữ kiện, chọn một. Chỉ lưu phương án tốt nhất. Viết đoạn kể liền rồi mới chia động tác và cụm chữ. Mỗi scene trong `story.json` chọn một motion. Không cần mô hình tự ghi lại start/end hoặc đoán số khung.
6. **Chuẩn hóa hợp đồng.** Gemini chỉ hỗ trợ một phần JSON Schema, nên tạo DTO chuyển tiếp đơn giản nếu cần. Ví dụ dùng mảng flat fact có id sau đó chuyển thành bản đồ F1… ở backend. Không gắn nguyên schema phức tạp rồi tin hoàn toàn vào đầu ra. Validate JSON cục bộ, liên kết evidence, loài, cue và nhịp. Giữ field lạ ngoài dữ liệu được kiểm. Dữ liệu web chỉ được dùng làm nội dung.
7. **Sửa có giới hạn.** Cho tối đa hai lần sửa cho cả công việc biên tập, gửi đi đúng mã lỗi, JSON path, bản nháp và giới hạn. Không thay facts đã khóa để hợp thức hóa câu kể. Dùng timeout, giới hạn token, tổng lượt gọi và chi phí theo run. Retry mạng 429/5xx riêng, tối đa hai lần có backoff và jitter, tôn trọng Retry-After. 401/403 báo lỗi cấu hình. Không tự chuyển nhà cung cấp mất phí.
8. **Giao bộ dựng.** `renderer/compile_story.py` nhận ba tệp đầu vào rồi sinh `episode.json` và `direction.json`. Dữ liệu có nguồn gốc không rõ, clip lặp không có dụng ý hoặc đoạn cuối không trả lời câu hỏi phải được sửa trước khi dựng. Bộ CLI chỉ kiểm cấu trúc, app phải bổ sung kiểm nghĩa và nguồn.

## Từ tiêu đề thành 15 cảnh

Tập tham chiếu “Sao cá rô phi con lại chui vào miệng mẹ?” dùng 88 giây. Học cách sắp xếp, không áp độ dài từng mốc cho mọi loài.

| Thời gian | Mạch kể | Hành động phải nhìn thấy |
|---|---|---|
| 0–15,5 s | Gọi đúng con vật, tạo hiểu lầm rồi hé mở | Cá con bơi đến, biến mất rồi bơi ra |
| 15,5–34 s | Quay lại nguyên nhân bằng mốc thời gian trong lời | Đào tổ, đẻ, thu từng nhóm trứng |
| 34–52,5 s | Trả lời vì sao, đưa một sự đánh đổi | Lộ khoang miệng, đảo trứng, cá mẹ ít ăn |
| 52,5–65,5 s | Cho thấy thay đổi qua thời gian | Túi noãn hoàng nhỏ dần, cá con được thả ra |
| 65,5–77 s | Tình huống buộc hành vi xuất hiện trở lại | Cá lạ xuất hiện, cá mẹ đuổi, đàn con quay lại |
| 77–88 s | Dùng lại góc đầu với nghĩa mới | Con non cuối chui vào trú, cả đàn bơi ra |

## Tiêu chí biên tập

Một người kể giọng Việt đời thường, có thể phảng phất Nam Bộ. Không hội thoại, không dạy đời. Nêu con vật trong câu đầu và cho thấy động tác ngay. Đừng mở bằng chào kênh. Trong 5 giây đầu khán giả nhận ra con gì và điều gì lạ. Sau mỗi thông tin phải thấy lý do cần câu tiếp theo. Đặt cao trào bằng chuyện thật. Kết quả phải trả lời được câu “tại sao” khi xem không tiếng.

Mỗi cụm chữ 1–6 tiếng, thường 2–5 tiếng. Không tách sai tên loài hay chèn dấu nghỉ giữa từ ghép. Dùng `*...*` một lần cho cụm quan trọng. Lượng lời gợi ý 3–4 tiếng/giây có kể cả nghỉ. Nhịp quan trọng hơn việc nhồi số từ. Từ ngữ bất ngờ không xuất hiện trước hình. Quay lại chi tiết đầu ở đoạn kết nếu tự nhiên. Đề tên gọi hoặc màu sắc dùng đối chiếu, không ép kịch tính săn mồi.

## Giao tiếp với provider

Đọc [tra cứu nguồn](https://ai.google.dev/gemini-api/docs/google-search), [đầu ra có cấu trúc](https://ai.google.dev/gemini-api/docs/structured-output) và [khóa API](https://ai.google.dev/gemini-api/docs/api-key) trước khi chọn model, phương thức gọi và định dạng response. Chốt SDK đang dùng trong lockfile, thêm test xử lý response thật đã ẩn dữ liệu nhạy cảm. Phiên bản prompt, model, số token và chi phí nếu tính được đi vào metrics, không ghi bí mật hay suy luận nội bộ.

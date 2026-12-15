---
name: video-use-remote
description: Quy trình dựng & chỉnh màu video hội thoại theo kiến trúc browser-use/video-use, chạy 100% từ xa trên Máy B qua SSH (ssh may-anh) bằng FFmpeg tại Máy B. Hỗ trợ cả video có lời nói lẫn video sự kiện/tiệc/cưới ghép nhạc nền, lưu bộ nhớ project.md + edl.json trên Máy B để chỉnh sửa lặp lại nhiều vòng qua khung chat, tuyệt đối không lưu video hay đụng ổ cứng Máy A.
---

# Video-Use Remote (Chạy 100% trên Máy B qua `ssh may-anh`)

Kỹ năng này kế thừa nguyên tắc cốt lõi của `browser-use/video-use` (tham khảo thêm tại `C:\Users\quyen\.gemini\config\skills\video-use\SKILL.md`) nhưng tối ưu cho **mô hình 2 máy (Máy A điều khiển, Máy B xử lý tại chỗ)** và hỗ trợ cả **video tiệc/cưới ghép nhạc nền** lẫn **video có lời nói**.

## Ràng buộc bảo mật cứng (KHÔNG ĐƯỢC VI PHẠM)
1. **100% file video gốc, file tạm cắt ghép và video xuất (`<videos_dir>\edit\final.mp4`) nằm trên MÁY B.**
2. **TUYỆT ĐỐI KHÔNG copy file video gốc về Máy A**, không ghi kết quả lên ổ cứng Máy A. Chỉ được phép `scp` ảnh contact sheet keyframe nhẹ (vài trăm KB) vào `%TEMP%` Máy A để soi mắt bằng `read_file`, rồi **xóa ngay trong cùng phiên**.
3. **FFmpeg trên Máy B:** Ưu tiên dùng `C:\VideoTools\ffmpeg\bin\ffmpeg.exe` và `ffprobe.exe` (hoặc `ffmpeg` trên PATH của Máy B).

## 8 Quy tắc sản xuất bắt buộc (Hard Rules từ `video-use`)
1. **Phụ đề / chữ tiêu đề áp dụng CUỐI CÙNG** trong chuỗi filter (sau color grade & overlay) để không bị che.
2. **Fade âm thanh 30ms ở mọi điểm cắt** (`afade=t=in:st=0:d=0.03,afade=t=out:st={dur-0.03}:d=0.03`) để tuyệt đối không bị tiếng *tách/bụp*.
3. **Chỉnh màu RIÊNG TỪNG CLIP** (soi keyframe từng clip bằng mắt để cân sáng/tương phản/ấm lạnh riêng bằng FFmpeg `eq` / `colorbalance` / `curves`, không áp mù 1 thông số cho mọi clip có ánh sáng khác nhau).
4. **Cắt trích xuất từng đoạn vào `edit\clips_graded\` rồi nối lại** (`concat demuxer` hoặc `xfade` mượt) để dễ sửa riêng từng đoạn ở các vòng chat tiếp theo mà không phải dựng lại từ đầu.
5. **Đo âm lượng thực tế bằng `ebur128`** (`ffmpeg -i final.mp4 -af ebur128=peak=true -f null -`) để đảm bảo nhạc nền không át lời nói hoặc bị rè clipping.
6. **Tự kiểm duyệt hình ảnh đầu ra bằng mắt (Self-Eval):** Sau khi render `edit\final.mp4`, trích 6–8 khung hình mẫu (đầu, giữa, điểm chuyển cảnh, cuối) trên Máy B → kéo contact sheet nhẹ về soi bằng `read_file` để kiểm tra màu, chữ, khung hình (9:16 hay 16:9) trước khi báo xong cho khách.
7. **Luôn lưu bộ nhớ vào `<videos_dir>\edit\project.md` và `<videos_dir>\edit\edl.json`:**
   - `edl.json` lưu danh sách các đoạn cắt (clip nguồn, `start`, `end`, `speed`, bộ lọc màu riêng, chữ overlay, nhạc nền).
   - `project.md` ghi tóm tắt bản dựng hiện tại (thời lượng, cấu trúc các cảnh, các thay đổi qua từng vòng chat) để **mọi lượt chat chỉnh sửa tiếp theo đều nhớ chính xác trạng thái hiện tại**.
8. **Luôn xuất file thành quả cuối tại `<videos_dir>\edit\final.mp4`** (hỗ trợ `-movflags +faststart` để trình duyệt web phát & tua ngay lập tức).
9. **Hỗ trợ xuất song song Dự án CapCut PC (khi khách yêu cầu hoặc máy có cài CapCut):** Dùng thư viện `pycapcut` chuyển `edl.json` thành thư mục dự án CapCut PC tại `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\<TenDuAn>\` với đầy đủ track video cắt sẵn `source_timerange` + track nhạc + track chữ rời để khách mở CapCut chỉnh tay tiếp bất cứ lúc nào.

## Quy trình làm việc

### Lần dựng đầu tiên (chưa có `edit\edl.json`)
1. **Kiểm kê nguồn trên Máy B:** Chạy `ffprobe` qua `ssh may-anh` trên tất cả file video (`.mp4/.mov/.mkv/.avi`) và nhạc nền (`.mp3/.wav/.m4a`) trong `<videos_dir>` để lấy độ phân giải, FPS, thời lượng, có âm thanh/lời nói không.
2. **Trích xuất Contact Sheet keyframe trên Máy B:** Mỗi clip trích 4–6 khung hình nhỏ ghép thành 1 ảnh `edit\_scan\<clip>_sheet.jpg` (~120 KB) → kéo về `%TEMP%` Máy A soi mắt bằng `read_file` để chọn các khoảnh khắc đẹp nhất, loại đoạn rung/mờ/quay đất và chấm lỗi sáng/màu từng clip.
3. **Lập `edit\edl.json` & dựng video trên Máy B:**
   - Cắt & chỉnh màu riêng từng đoạn vào `edit\clips_graded\seg_01.mp4`, `seg_02.mp4`... (thêm `afade` 30ms, chuẩn hóa FPS & độ phân giải đích 1080x1920 hoặc 1920x1080).
   - Ghép nhạc nền (nếu có trong thư mục hoặc khách yêu cầu), cân âm lượng, thêm tiêu đề/phụ đề, xuất `edit\final.mp4` với `-c:v libx264 -pix_fmt yuv420p -movflags +faststart`.
4. **Tự kiểm duyệt & lưu `edit\project.md`:** Soi contact sheet của `final.mp4`, sửa nếu phát hiện lỗi, ghi `edit\project.md`, xóa ảnh tạm trong `%TEMP%` Máy A, và trả lời ngắn gọn, rõ ràng trong khung chat (nêu thời lượng, các cảnh đã chọn, màu đã chỉnh và gợi ý khách có thể nhắn sửa thêm gì).

### Các lượt chat chỉnh sửa tiếp theo (đã có `edit\edl.json` và `edit\project.md`)
1. Đọc `edit\project.md` và `edit\edl.json` trên Máy B để nắm chính xác bản dựng hiện tại.
2. Chỉ sửa đúng các đoạn/thông số khách yêu cầu (vd: tăng sáng clip 2, cắt bỏ giây 10–13, đổi chữ tiêu đề, giảm nhạc nền...) — tái sử dụng các đoạn không đổi trong `edit\clips_graded\` cho cực nhanh.
3. Lưu bản cũ thành `edit\final_prev.mp4`, xuất bản mới vào `edit\final.mp4` (`-movflags +faststart`), tự soi mắt lại, cập nhật `edit\project.md` và báo cáo ngắn gọn những gì vừa thay đổi.

# Quy Trình Kết Hợp `rea-video` 100% Cục Bộ & Đôi Mắt Vision Của Agent (`read_file`)

## 1. Nguyên Tắc Bất Di Bất Dịch: 100% Cục Bộ — Cấm Cờ Đám Mây
Khi gọi `rea-video` (được dò tự động qua `env_resolver.py` tại `$HOME\.gemini\tools\rea-video\.venv\Scripts\rea-video.exe` hoặc `PATH`), **TUYỆT ĐỐI KHÔNG BAO GIỜ** truyền `--vlm` hoặc `--env-file`, và không bao giờ đụng tới bất kỳ khóa API bên ngoài nào.
- Chính **Agent là bộ thẩm định thị giác (VLM)** chính xác nhất thông qua công cụ `read_file` trên các bảng ảnh `storyboard.jpg`, `shots/shot_XXX.jpg` và `visual_beats_sheet_XX.jpg`!
- `scripts/forensic_probe.py` đã tích hợp sẵn chốt chặn `assert_local_only_args()` để đảm bảo `rea-video` luôn chạy 100% offline trên máy.

---

## 2. Thứ Tự Đọc Hồ Sơ `rea-video` Tiết Kiệm Token Nhất
Sau khi `forensic_probe.py` (hoặc lệnh `rea-video decompose <sample.mp4> -o <rea_dir> --lang en --no-asr`) chạy xong, đọc theo đúng thứ tự phân tầng từ tổng quan xuống chi tiết:
1. **`<rea_dir>/storyboard.jpg` & `<rea_dir>/audio.png`** (mở bằng `read_file`): Nắm ngay toàn cảnh nhịp điệu thị giác, mật độ cắt cảnh, sự phân bố giọng nói – nhạc nền xuyên suốt toàn tập.
2. **`<rea_dir>/VIDEO.md`** (~2k token): Xem thẻ tóm tắt cấu trúc, danh sách phân cảnh và bản đồ file.
3. **`<rea_dir>/video/rhythm.md` & `<rea_dir>/video/packaging.md`**: Xem mốc frame chính xác (`@frame_number`) của từng điểm cắt, loại chuyển cảnh (`cut`, `flash`, `dissolve`, `wipe`, `slide`, `whip`, `zoom`), các nhịp MG nội cảnh và quy cách chữ/nhãn phủ trên màn hình.
4. **`<rea_dir>/shots/shot_XXX.jpg`** (chỉ mở các cảnh trọng yếu hoặc cảnh độ tin cậy thấp bằng `read_file`): Bảng liên hoàn Đầu – Giữa – Cuối của từng cảnh để kết luận chính xác chất liệu gốc.
- **Lưu ý:** Không bao giờ đọc thẳng toàn bộ file `breakdown.json` thô vào hội thoại vì file đó dài hàng chục vạn ký tự (`forensic_probe.py` đã tự trích xuất sẵn phần thống kê gọn nhẹ vào `02_03_visual_audio_forensics.json`).

---

## 3. Bảng Phân Định 11 Lớp Chất Liệu Gốc & Hướng Tái Tạo Trong Skill Mới

Khi soi mắt `visual_beats_sheet_XX.jpg` và `shots/shot_XXX.jpg`, phân loại chính xác từng nhóm cảnh của kênh đối thủ vào 11 lớp chuẩn của `rea-video` để chọn đúng công nghệ dựng cho skill mới:

| Mã lớp `rea-video` | Dấu hiệu nhận diện bằng tín hiệu + mắt nhìn (`read_file`) | Công nghệ tái tạo chuẩn trong Skill Mới |
|---|---|---|
| `code_render` | Khối màu phẳng, vector/chữ sắc nét tuyệt đối, nền đứng yên từng pixel trong khi thẻ chữ/biểu đồ/dây nối chuyển động mượt theo easing | **Engine `html-cdp-studio`** (HTML/CSS/SVG/Canvas chụp khung deterministic qua Playwright `1080p` `CRF 17`) |
| `still_motion` | Một hoặc nhiều bức ảnh tĩnh/khung truyện tranh chạy Ken Burns pan/zoom mượt hoặc bay xếp lớp (không có chu kỳ lặp frame `24→30` của AI video) | **Engine `panel-compositor-studio`** (OpenCV/Pillow hoặc HTML Layer Stack + `visual_lead_sec` + `h264_nvenc`) |
| `screen_capture` | Giao diện web, bài báo thật, phần mềm, khung trình duyệt cuộn dọc hoặc zoom vào đoạn văn bản | **Component `browserShowcase` / `newsCard`** ghép ảnh chụp/bóc nguồn thật HD `>= 1200px` (cấm bịa URL giả!) |
| `live_action` | Người thật tự quay (noise cảm biến thay đổi từng frame, 30/60fps nguyên bản, cử chỉ tay & vật lý tự nhiên) | Lập **Kịch bản quay (Góc máy + Ánh sáng + Thiết bị)** hoặc ghép B-roll thật qua **Engine `hybrid-edl-studio`** |
| `film_footage` | Cảnh cắt từ phim điện ảnh/truyền hình/phóng sự tài liệu (24/25fps, ánh sáng đoàn phim, diễn viên/đài truyền hình) | Module thu thập B-roll tư liệu (`clipStart`..`clipEnd`) + lớp phủ đồ họa biên tập trong `hybrid-edl-studio` |
| `ai_video` | Chuyển động hơi trôi lơ lửng, nguồn 24fps kéo lên 30fps, đôi khi biến dạng nhẹ ở chi tiết nhỏ/chữ nền hoặc quá mịn | Tích hợp quy trình tạo clip chuyển động AI (ví dụ kết nối skill `muse-us-vpn-video` 0đ API hoặc clip AI cục bộ) + ghép EDL |
| `avatar` | Khung hình cố định chính diện, chỉ miệng và đầu nhúc nhích theo âm thanh thoại | Kết hợp giọng `VieNeu-TTS` 48kHz + công cụ lip-sync avatar theo yêu cầu người dùng |
| `cg_3d` | Hình khối 3D có chất liệu/đổ bóng ổn định tuyệt đối qua mọi frame (như cốc sứ 3D xoay cuối clip Cái Bát hoặc mô hình sản phẩm) | Render CSS 3D / Three.js WebGL ngay trong `html-cdp-studio` hoặc Blender clip lặp |
| `anim_2d` | Nhân vật hoạt hình 2D diễn xuất có xương/frame-by-frame ("one-on-twos"), nét vẽ ổn định không trôi như AI | Bộ sprite nhân vật PNG nền trong (`assets/characters/`) đổi trạng thái theo `at(t)` hoặc Spine/SVG rig |
| `stop_motion` | Vật liệu thủ công thật (đất sét, giấy cắt) chuyển động giật nhịp ~12fps với ánh sáng cố định | Chụp stop-motion thật hoặc giả lập nhịp stepped-frame `12fps` trên texture giấy cắt trong Canvas |
| `static_hold` | `>85%` số frame giống hệt nhau từng pixel | Chuyển thành cảnh có `micro_zoom: 1.5%` + tách thêm nhịp thẻ chữ để tránh cảm giác video bị treo |

### Kiểm tra Gia công AI trên cảnh quay thật (`ai_edits`)
Nếu cảnh gốc là `live_action` / `film_footage`, soi kỹ viền mặt, miệng, tóc và nền để phát hiện kênh đối thủ có dùng:
- `lip_sync` (nhép lại miệng theo kịch bản mới), `face_swap`, `bg_replace` (tách nền phông xanh ghép studio ảo), hay `restyle` (vẽ đè phong cách hoạt hình lên video người thật).

---

## 4. Hợp Nhất Kết Quả Thẩm Định Của Agent Vào `rea-video` (Khi Cần Xuất Báo Cáo HTML Chi Tiết)
Nếu người dùng muốn nhận thêm file `report.html` trực quan của `rea-video`:
1. Chạy `rea-video review <rea_dir>` để sinh `review_tasks.json` và `review_answers.json`.
2. Mở các ảnh được đánh dấu `priority=high` bằng `read_file`, điền xác suất lớp (`label_probs`), bằng chứng mắt thấy (`evidence`), vai trò tự sự (`narrative.role`, `narrative.point`) và danh sách chữ phủ hậu kỳ (`overlay_text`) vào `review_answers.json`.
3. Chạy `rea-video apply-review <rea_dir> --by AntigravityVision` để kết xuất `report.html` đã hiệu chuẩn 100% bằng mắt thật.

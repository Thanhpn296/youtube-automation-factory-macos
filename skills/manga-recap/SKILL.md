---
name: manga-recap
description: >-
  End-to-end v5.3 Script-First broadcast-grade pipeline to create coherent, animated multi-panel Vietnamese Manga Recap videos directly from any manga web URL or local folder ("Genz Tóm Tắt" visuals + "AL Tổng Hợp" storytelling + local 48kHz VieNeu-TTS fp32 voice cloning). Enforces strict Script-First workflow (read chapters chronologically -> write cause-and-effect script with <=18 words/panel -> select exact story-order panels -> on-demand Zero-Oversplit XY-Cut & rec-verified RapidOCR speech-bubble removal -> Zero-Lag pre-roll 0.16s/0.24s animated 2-4 panels/sentence rendering with natural +5% pace, 0.24s sentence pause, gentle 0.25s Cubic Ease-Out fly-in, 34% dimming stack, uniform -32 dB panel_slide SFX, bright_blur YouTube safety, and seamless multi-chunk concatenation).
  Kích hoạt khi người dùng gửi link truyện hoặc yêu cầu "đọc bộ truyện này làm clip tóm tắt", "làm video manga recap", "dựng clip tóm tắt truyện tranh", "làm clip giống Genz Tóm Tắt", "tạo video review manga/manhwa", "cắt panel truyện tranh dựng video", hoặc nhắc tới "Manga Recap".
---

# Manga Recap v5.3 — Bộ Luật Chuẩn Sản Xuất Video Tóm Tắt Truyện Tranh (Zero-Lag Sync, Max 18 Từ/Khung & Chuẩn Chữ fp32)

Thư mục gốc của skill: đường dẫn thư mục `manga-recap` của bạn (ví dụ `$SKILL = "E:\Manga Recap\manga-recap"` hoặc `~/.gemini/config/skills/manga-recap`).
> **Tách biệt thư mục dự án (Bắt buộc):** Toàn bộ truyện tải về, kịch bản, panel đã cắt và video render phải lưu tại **thư mục dự án riêng bên ngoài thư mục skill** (ví dụ `E:\Manga Recap Projects\<ten_truyen>` hoặc `../manga-recap-projects/<ten_truyen>`) để thư mục skill luôn sạch gọn.
Python 3.11+ venv cục bộ (cài từ `requirements.txt`: `cv2`, `PIL`, `numpy`, `vieneu`, `rapidocr-onnxruntime`, cộng `ffmpeg` + GPU `h264_nvenc` nếu có):
```powershell
$PY = "python"  # hoặc đường dẫn tới python.exe trong venv của bạn
$SKILL = "E:\Manga Recap\manga-recap"
$PROJ_ROOT = "E:\Manga Recap Projects"  # thư mục dự án riêng, tách khỏi skill
```
> **Nguyên tắc môi trường:** Windows PowerShell 5.1 (KHÔNG dùng `&&` hay `||`, nối lệnh bằng `;`). Chạy **100% cục bộ & miễn phí**, tuyệt đối không dùng API key ngoài.

---

## BỘ LUẬT CỐT LÕI — 8 ĐIỀU BẮT BUỘC (CẤM VI PHẠM)

### ĐIỀU 1 — Thứ Tự Quy Trình Bắt Buộc: VIẾT SCRIPT TRƯỚC → CHỌN KHUNG TỪ TRANG GỐC → MỚI CẮT & XÓA CHỮ
1. **Bước 1:** Tải trang truyện gốc và tạo bảng đọc nhanh 3×2 (`reading_sheet_XX.jpg`) — **CHƯA CẮT PANEL**.
2. **Bước 2:** Đọc từng trang truyện theo đúng thứ tự thời gian → **Viết xong toàn bộ kịch bản (`script.md`)** trước, kiểm tra độ rành mạch Nhân–Quả.
3. **Bước 3:** Bám sát từng vế câu trong `script.md` đã viết → mở đúng trang truyện gốc theo mạch truyện → lập `panel_plan.json` chọn chính xác `(trang gốc, khung số mấy)`.
4. **Bước 4:** Chạy `extract_selected_panels.py` để **CHỈ cắt & xóa chữ đúng những khung đã chọn** → soi mắt bảng `_preview_sheet` xác nhận 100% chuẩn khung, sạch chữ, đúng nhân vật.
5. **Bước 5:** Biên dịch `script_to_storyboard.py` → Render `render_recap.py` → Soi mắt `qc_sheet.jpg` trước khi giao.
- **CẤM TUYỆT ĐỐI:** Không được cắt mù hàng nghìn khung trước rồi chọn ảnh tự động theo điểm mật độ nét/tương phản!

---

### ĐIỀU 2 — Kể Chuyện Rành Mạch Nhân–Quả, Không Chia Tập & Đúng Định Mức Độ Dày Từng Chương
1. **Rành mạch Nhân–Quả (Cấm nhảy cóc kiểu gạch đầu dòng Wikipedia):**
   - Người chưa từng đọc truyện xem clip vẫn phải hiểu 100%: **Ai là ai → Vì sao họ làm vậy (Nguyên nhân) → Dẫn tới biến cố gì (Hệ quả)**.
   - Mọi bước ngoặt phải có cầu nối tự nhiên (*"vì thế nên..."*, *"đúng lúc đó..."*, *"chính vì lời nói ấy mà..."*, *"không ngờ là..."*).
2. **CẤM TUYỆT ĐỐI phân chia tập/chương/phần trong lời đọc:**
   - Không bao giờ nói *"Tập 1"*, *"Chương 2"*, *"Chap 5"*, *"Sang phần 2"*, *"Kết thúc tập..."* (trình biên dịch `script_to_storyboard.py` sẽ tự chặn báo lỗi).
   - Mọi chuyển đoạn giữa các chương truyện nối liền thành một dòng chảy câu chuyện duy nhất.
3. **Định mức độ dày ĐỒNG ĐỀU TUYỆT ĐỐI từ chương đầu tới chương cuối (CẤM đầu voi đuôi chuột — Khóa cứng bằng Code v5.4):**
   - **Mục tiêu chuẩn cho MỖI chương (~20–30 trang):** **`10–12 khung tranh / chương`** và **`155–185 từ / chương`** (~**35–42 giây / chương** ở tốc độ `-3%`).
   - **BẮT BUỘC chia định mức đều từng chương trước khi viết:** Trong 1 Chunk (5 chương, ví dụ `ch_021`..`ch_025`), chương nào cũng phải được phân bổ đều **10–12 khung (3–4 câu đa khung `>>`)** — **CẤM** dồn 30 khung vào 2 chương đầu rồi lướt 3 chương sau, và **CẤM** làm `chunk_01` dày gấp đôi `chunk_02..chunk_N`!
   - **3 Chốt chặn bằng Code bắt buộc bật (tự động từ chối biên dịch nếu lệch mật độ):**
     1. **Cân bằng từng chương trong chunk (`extract_selected_panels.py --strict-balance`):** Tự đếm số khung lấy từ từng thư mục `ch_XXX`; báo lỗi thoát ngay nếu có bất kỳ chương chuẩn nào bị dưới `8 khung` hoặc vượt `15 khung` (tự co giãn theo tỉ lệ nếu gặp chương ngắn `<15 trang` hoặc chương đôi `>38 trang`).
     2. **Khóa dải mật độ & chống trượt giữa các chunk (`script_to_storyboard.py --strict --require-chapters`):** Mọi `script.md` bắt buộc khai báo `chapter_range: <đầu>-<cuối>` (ví dụ `chapter_range: 21-25`). Trình biên dịch khóa cứng phần thân truyện (không tính Hook/Outro) trong dải **`9.0–13.0 khung/chương`** & **`130–210 từ/chương`** (~**45–65 khung & 650–1.050 từ / chunk 5 chương**), đồng thời **tự đối chiếu trung vị các `chunk_*/storyboard.json` anh em — lệch quá `±18%` là chặn báo lỗi ngay**!
     3. **Kiểm định tổng thể 3 phần Đầu – Giữa – Cuối (`concat_arcs.py --strict-uniformity`):** Đo `giây/chương` của `1/3 Đầu`, `1/3 Giữa`, `1/3 Cuối`; nếu bất kỳ phần nào lệch quá `±20%` so với trung bình toàn bộ thì chặn không cho xuất bản.
   - Nếu làm dự án dài nhiều chunk, nên chốt chất lượng **Chunk 1** với người dùng trước khi chạy hàng loạt các chunk tiếp theo.

---

### ĐIỀU 3 — Đa Khung Hoạt Hình (Giới Hạn Cứng ≤ 18 Từ/Khung) & Khớp Hình Nghĩa Đen 100%
1. **GIỚI HẠN CỨNG SỐ TỪ TRÊN MỖI KHUNG (BẮT BUỘC — `--strict --max-words 18`):**
   - **Mỗi khung hình (kể cả khung đơn lẫn từng vế `//` trong chuỗi đa khung) TUYỆT ĐỐI KHÔNG QUÁ `18 từ` (~2.0s–3.5s/khung), lý tưởng nhất là `10–15 từ / khung`!**
   - Mọi câu dài 25–45 từ bắt buộc phải chia nhỏ thành **2–4 khung liên tiếp** bằng cú pháp `>>` và `//`, và biên dịch với cờ **`--strict`** để code tự chặn nếu còn bất kỳ khung nào vượt quá 18 từ (diệt tận gốc tình trạng câu dài đứng im trên 1 tấm!).
     ```markdown
     - `p1.png` >> `p2.png` >> `p3.png` [left, center_left, right | from_left, pop_zoom, drop_in]: Vế 1 (≤15 từ) // Vế 2 (≤15 từ) // Vế 3 (≤15 từ).
     ```
2. **Hook mở đầu BẮT BUỘC phải có nhưng phải gọn & cuốn (`~6–10 giây`, 1–2 câu sắc lẹm — ƯU TIÊN DÙNG TRANG BÌA MÀU CỦA TRUYỆN):**
   - **Ảnh nền Hook:** Ưu tiên dùng **trang bìa màu gốc của bộ truyện (`cover.jpg` tải tự động từ trang truyện)** hoặc khung màu cận mặt đẹp nhất chạy Ken Burns chậm (`hook_kenburns`); có thể nối thêm 1 nhịp cận cảnh cảm xúc ngắn (`hook_tremble`, `tremble_amp: 0.8`) nếu cần tăng kịch tính.
   - **Lời thoại Hook:** Vào thẳng nghịch lý / câu hỏi móc nối gây tò mò trong **1–2 câu gọn (tổng ≤ 32 từ, ~6–9 giây)** rồi bước ngay vào mạch truyện chính — **CẤM** đọc dài dòng kiểu *"Xin chào các bạn... Hôm nay chúng ta sẽ cùng theo chân..."* mất 20 giây mới ra truyện!
3. **Linh hoạt nối cảnh trong cùng 1 câu để mạch truyện liền mạch:**
   - Có thể dùng `>>` + `//` cho **diễn biến liên tiếp trong cùng một cảnh** (ví dụ: *mở cửa → thấy thi thể → giật mình quay lại*) **HOẶC nối mượt 2–3 cảnh khác nhau có liên kết trực tiếp** (*song song đối lập*, *nguyên nhân → kết quả tức thì*) để câu chuyện trôi chảy tự nhiên — miễn có từ nối rõ ràng, mỗi vế `//` khớp sát hình cảnh đó và không nhảy cóc rời rạc.
4. **Khớp nghĩa đen 1-1 & Sạch nội dung:**
   - Lời dẫn nhắc đến **nhân vật nào** hoặc **hành động/đồ vật gì** thì khung tranh bắt buộc phải vẽ đúng nhân vật/hành động đó.
   - **CẤM TUYỆT ĐỐI** để lọt trang QR donate nhóm dịch, banner quảng cáo web truyện, hoặc hình ảnh nhạy cảm (NSFW) vào video.

---

### ĐIỀU 4 — Văn Phong Kể Chuyện Chuẩn "AL Tổng Hợp"
- Chi tiết đầy đủ xem tại [references/al-style-scriptwriting.md](references/al-style-scriptwriting.md).
- **Vào thẳng vấn đề:** Cấm chào hỏi rườm rà (*"Xin chào các bạn đã đến với kênh..."*), mở màn ngay bằng Hook nghịch lý/gây tò mò.
- **Khẩu ngữ đời thường, tự nhiên:** Dùng `nhưng mà`, `nên là`, `thế là`, `lúc này`, `cơ mà`, luân phiên tên nhân vật với `thanh niên này`, `anh chàng này`, `gã`, `hắn`, `lão` — **cấm văn dịch máy khô khan**.
- **Tỷ lệ vàng `3 kể : 1 bình luận/ví von`:** Sau mỗi 2–3 câu kể diễn biến, chêm 1 câu nhận xét/cà khịa nhẹ hoặc ví von giàu cảm xúc.
- **Tránh từ khóa nhạy cảm YouTube:** Nói giảm tinh tế các mô tả bạo lực/máu me cực đoan để an toàn bật kiếm tiền.

---

### ĐIỀU 5 — Giọng Đọc Clone 48 kHz Chuẩn Chữ (`VieNeu-TTS` CUDA GPU / ONNX `fp32`) & Nhịp Ngắt Câu Tự Nhiên
- **Engine mặc định:** **`VieNeu-TTS v3 Turbo` (48 kHz, 100% offline)** chạy chế độ **`backend="auto"`**:
  - Tự động kích hoạt **PyTorch CUDA GPU + `infer_batch(batch_size=8)`** nếu máy có GPU NVIDIA cài PyTorch CUDA (đạt **`~8.3× realtime`**, nhanh hơn CPU ONNX **~24 lần**, chỉ tốn **~580 MB VRAM**, tự xả VRAM trước khi chạy FFmpeg `h264_nvenc`).
  - Tự động fallback sang **ONNX `fp32` trên CPU** nếu máy không có GPU CUDA.
  - Nhân bản giọng từ hồ sơ đa mẫu `assets/voices/my_voice_profile.json` / `my_voice_ref.wav` (hoặc giọng dựng sẵn studio như `"Hải Đăng"`, `"Xuân Vĩnh"`, hoặc giọng thu âm thật kèm `.srt`).
- **4 quy tắc chống đọc sai / nuốt chữ (BẮT BUỘC — đã khóa cứng trong code v5.3):**
  1. **Dùng `tts_precision: fp32`** thay vì `int8` (tránh méo âm vị do lượng tử hóa trên CPU không có VNNI).
  2. **Khóa sampling ổn định thanh điệu tiếng Việt (đã kiểm chứng trên 6 thanh điệu):** `tts_temperature: 0.45`, `tts_top_k: 10`, `tts_top_p: 0.82`, `tts_repetition_penalty: 1.15` (giữ chắc dấu `hỏi/ngã/sắc/nặng`, không vỡ nhịp dừng EOS).
  3. **Clone giọng ĐA MẪU bằng `scripts/clone_voice_multisample.py` (`.json` Multi-Sample Profile):** Tuyệt đối không chỉ cắt 1 đoạn ngắn dính nhạc nền! Dùng `clone_voice_multisample.py` để khử nhạc bằng `OnnxDenoiser` xuyên suốt file gốc dài, gom **15–40 đoạn hoàn chỉnh sạch nhất** tính **trung bình vector giọng (`speaker_emb` centroid, lọc nhiễu cosine `>= 0.84`)** + chọn đoạn mỏ neo `4.8–6.0s` thuần Việt đủ 6 thanh điệu sạch nền nhất cho `ref_codes` → lưu thành `assets/voices/my_voice_profile.json` và khai báo `ref_audio: my_voice_profile.json`.
  4. **Phiên âm tiếng Việt cho tên riêng nước ngoài & từ vay mượn:** Khai báo qua dòng `pronounce: TenRieng=Phien Am | ...` trong đầu `script.md` (hoặc dùng bộ phiên âm tích hợp sẵn trong `tts_voiceover.py`) để bộ G2P không đọc méo tên Nhật/Đức/Anh sang kiểu tiếng Anh lơ lớ.
- **Bộ thông số nhịp thở & đồng bộ hình–tiếng v5.3 (Zero-Lag Sync — CẤM tự ý chỉnh lệch):**
  | Thông số | Giá trị chuẩn v5.2 | Mục đích |
  |---|---|---|
  | `tts_rate` | **`-3%`** | Tốc độ kể trầm ấm, rõ từng chữ (~4.0 âm tiết/giây), không vội |
  | `clause_pause_sec` | **`0.09s`** | Nghỉ nhẹ chuyển vế giữa các khung trong cùng một câu (`>>`) |
  | `sentence_pause_sec` | **`0.28s`** | Nghỉ rõ ràng tự nhiên giữa 2 câu hoàn chỉnh (không dính câu) |
  | `scene_pause_sec` (`board_reset`) | **`0.36s`** | Khoảng thở êm khi đổi sang bối cảnh mới |
  | `visual_lead_sec` | **`0.16s`** | **Hình bay ra sớm hơn giọng 0.16s** (0.24s khi `board_reset`) ngay trong nhịp nghỉ trước đó → tiếng cất lên là hình đã hiện sẵn, triệt tiêu 100% cảm giác đọc trước rồi hình mới ra! |
  | `enter_duration` / `reset_duration` | **`0.25s` / `0.24s`** | Bay êm mượt Cubic Ease-Out và dừng sắc nét đúng nhịp lời |
  | **Cumulative Frame Lock** | **Bật mặc định** | Khóa số frame từng khung theo mốc thời gian âm thanh tích lũy tuyệt đối → **0 trôi hình–tiếng** dù video dài 60 phút! |
  | `max_internal_gap_sec` | **`0.18s`** | Giữ dấu phẩy tự nhiên; chỉ nén đoạn đơ dài `>0.18s` bằng **crossfade cosine 14ms + fade biên 15–22ms (0 tiếng giựt/tách)** |

---

### ĐIỀU 6 — Cắt Khung Chính Xác & Xóa Sạch Chữ Bóng Thoại (v4.1)
1. **Tách khung bằng Zero-Oversplit Recursive XY-Cut (`extract_panels.py` / `extract_selected_panels.py`):**
   - Tự nhận diện cả **rãnh trắng** lẫn **rãnh đen** (trang bìa/trang tối), chỉ cắt đúng rãnh phân tách (`>= 99.2%`, chống cắt xuyên viền đen khung tranh), đúng thứ tự đọc Nhật Bản (`--rtl`: Phải → Trái, Trên → Dưới) hoặc Manhwa (`--ltr`).
2. **Xóa chữ bóng thoại bằng AI cục bộ (`RapidOCR` PP-OCRv4 DBNet + Recognition ONNX):**
   - Chỉ xóa các vùng đã được **xác thực nhận diện đúng là chữ thật** nằm trên nền giấy trắng tinh ít bão hòa (`min_ch >= 225`) — tạo bóng thoại trắng sạch giống clip gốc *Genz Tóm Tắt* mà **bảo toàn 100% mắt, mặt, tóc và viền khung nhân vật**.
   - **Trang màu mở đầu** giữ nguyên màu (`grayscale_manga=false`) cho đoạn Hook và trang màu gốc của truyện.

---

### ĐIỀU 7 — Đồ Họa Tràn Viền, Chuyển Động Mượt & An Toàn YouTube
- Chi tiết đầy đủ xem tại [references/visual-grammar.md](references/visual-grammar.md).
- **Tràn viền không khung Polaroid:** `panel_border_px: 0`, không hardsub, watermark góc trên-trái chuẩn tỉ lệ (`font_size_ratio: 0.072`, `stroke_width_ratio: 0.0095`).
- **Nền khói fractal HD thực (`thematic_backdrop`):** Dùng `"horror_fog"` hoặc `"noir_smoke"` sau mỗi lần `board_reset` (`reset_duration: 0.34s`).
- **Làm tối đồng bộ:** Nền cũ tối mượt xuống **`34%`** (`dim_factor: 0.34`) trong đúng `0.32s` thẻ mới bay vào; giữ khung bằng `micro_zoom: 0.015`.
- **6 nhóm / 15 hiệu ứng xuất hiện êm (`Cubic Ease-Out`, `enter_duration: 0.32s`):**
  - *Trượt hướng:* `from_left`, `from_right`, `from_top`, `from_bottom`
  - *Lướt chéo:* `from_top_left`, `from_top_right`, `from_bottom_left`, `from_bottom_right`
  - *Trải biên (Wipe):* `wipe_left`, `wipe_right`, `wipe_top`, `wipe_bottom`
  - *Đặt thẻ / Nhô tại chỗ:* `drop_in`, `pop_zoom`
  - *Lấy nét / Hòa mờ:* `blur_fade`, `fade`
  - *Hé lộ 2 nhịp:* `progressive_shift`
- **Quy tắc chống nhàm & Cấm gây mỏi mắt:**
  - Không lặp `from_left` ↔ `from_right` liên tục; không dùng cùng 1 hiệu ứng quá 2 khung liền kề; chọn hiệu ứng khớp nội dung cảnh hoặc để `enter: "auto"`.
  - **CẤM TUYỆT ĐỐI** `shake` rung lắc toàn màn hình và **CẤM** `flash: "red" | "white"`. Hook 2 (`hook_tremble`) chỉ giữ `tremble_amp: 0.8–0.9`.
- **Che kiểm duyệt máu me:** Dùng `censor_mode: "bright_blur"` kèm `censor_boxes=[[x1,y1,x2,y2]]` (elip mờ sáng giữ màu giấy trắng, không tạo đốm xám bùn).

---

### ĐIỀU 8 — Âm Thanh Đồng Nhất, Êm Tai & Ghép Nối Không Lỗi DTS
- **SFX chuyển khung đồng nhất & thì thầm:** Toàn bộ khung tranh mới dùng **1 tiếng lướt giấy êm duy nhất `panel_slide.wav` ở mức `-32 dB`** (`auto_slide_sfx: true`, `slide_sfx: "panel_slide"`, `slide_sfx_volume_db: -32.0`).
- **CẤM** rải lộn xộn nhiều loại tiếng lớn (`boom`, `ding`, `pop`, `blur_whoosh`, `riser`) giữa các khung thường.
- **Phối nhạc & Loudness:** Giữ giọng trầm ấm tự nhiên (EQ nhẹ `highpass 75Hz`, `+1.8dB @ 2.8kHz`), chuẩn YouTube **`-15 LUFS`**, nhạc nền BGM đa hồi (`dark_aminor_suspense.wav` / `eerie_ambient_pad.wav`) ở `-15.5` đến `-19.5 dB` duck dưới giọng đọc.
- **Ghép nhiều chunk liền mạch:** Dùng `concat_arcs.py` với `-c:v copy -c:a aac -b:a 192k -af aresample=async=1:first_pts=0` để giữ nguyên chất lượng hình ảnh gốc và triệt tiêu 100% lỗi `Non-monotonic DTS` hay tiếng khựng tại điểm nối.

---

## QUY TRÌNH SẢN XUẤT CHUẨN v5.3 (ÁP DỤNG CHO CẢ 1 CHƯƠNG LẪN FULL BỘ 100+ CHƯƠNG)

```powershell
$PY = "python"  # hoặc đường dẫn tới python.exe trong venv của bạn
$SKILL = "E:\Manga Recap\manga-recap"
$PROJ = "E:\Manga Recap Projects\<ten_truyen>"  # luôn tách khỏi thư mục skill!

# Bước 1: Tải trang truyện gốc + tạo bảng đọc nhanh 3x2 (reading_sheet_XX.jpg) — CHƯA CẮT PANEL!
#   - 1 chương lẻ:
& $PY "$SKILL\scripts\fetch_manga_chapter.py" "https://truyenqq.com.vn/<ten-truyen>/chapter-1" -o "$PROJ" --sheets-dir "$PROJ\reading_sheets"
#   - Nhiều chương liên tiếp (chống HTTP 429, đa luồng tải ảnh):
& $PY "$SKILL\scripts\fetch_series_chapters.py" "https://truyenqq.com.vn/<ten-truyen>/chapter-1" -o "$PROJ\chapters" --chapters "1,2,3,4,5" --delay 1.1 --img-workers 6

# Bước 2 (VIẾT SCRIPT TRƯỚC):
#   Đọc reading_sheet_XX.jpg theo đúng thứ tự từng chương (mỗi chunk = 5 chương, đạt 8-14 khung/chương) ->
#   Viết kịch bản thuần Việt `script.md` (AL Tổng Hợp, rõ Nhân-Quả, 0 chia tập, tts_rate: +5%, dùng >> và //).

# Bước 3 (CHỌN KHUNG TỪ TRANG GỐC -> CẮT, XÓA CHỮ & KIỂM ĐỊNH CÂN BẰNG TỪNG CHƯƠNG):
#   Lập `panel_plan.json` phân bổ đều 10-12 khung cho TỪNG chương trong chunk ->
#   Chạy `extract_selected_panels.py --rtl --strict-balance` để kiểm tra không chương nào bị thiếu (<8) hay thừa (>15),
#   cắt (v4.1 XY-Cut) & xóa chữ RapidOCR, rồi MỞ `_preview_sheet_XX.jpg` bằng read_file để soi mắt xác nhận 100%!
& $PY "$SKILL\scripts\extract_selected_panels.py" "$PROJ\chunk_01\panel_plan.json" -o "$PROJ\chunk_01\selected_panels" --rtl --strict-balance

# Bước 4: Khởi tạo SFX/BGM/Backdrop (nếu chưa có) & biên dịch CỨNG `--strict --require-chapters --max-words 18`
#   (Trong đầu `script.md` bắt buộc có dòng `chapter_range: 1-5` để khóa mật độ 9-13 khung/chương & lệch <= ±18% giữa các chunk!)
& $PY "$SKILL\scripts\generate_sfx.py"
& $PY "$SKILL\scripts\script_to_storyboard.py" "$PROJ\chunk_01\script.md" -o "$PROJ\chunk_01\storyboard.json" --strict --require-chapters --max-words 18

# Bước 5: Render bằng GPU RTX NVENC (tối đa 3 luồng an toàn) & SOI MẮT qc_sheet.jpg!
& $PY "$SKILL\scripts\render_recap.py" "$PROJ\chunk_01\storyboard.json" -o "$PROJ\output\chunk_01.mp4" --qc-sheet "$PROJ\output\qc_chunk_01.jpg"

# Bước 6 (Nếu ghép nhiều chunk thành clip dài): Kiểm định độ đều Đầu-Giữa-Cuối (`--strict-uniformity`) + ghép liền mạch
& $PY "$SKILL\scripts\concat_arcs.py" "$PROJ\output\chunk_01.mp4" "$PROJ\output\chunk_02.mp4" -o "$PROJ\output\full_recap.mp4" --qc-sheet "$PROJ\output\qc_full.jpg" --strict-uniformity
```

---

## BẢNG KIỂM DUYỆT BẮT BUỘC TRƯỚC KHI BÀN GIAO (AGENT TỰ CHECK 100%)
- [ ] **Đúng quy trình Script-First:** Đã viết xong `script.md` trước khi cắt khung?
- [ ] **Rành mạch & Đủ độ dày:** Mọi bước ngoặt đều rõ Nhân–Quả? Không có câu chia tập/chương? Đạt định mức ~8–14 khung/chương (~40–60s/chương)?
- [ ] **Đa khung & Khớp hình 100%:** Các câu diễn biến đều bung 2–4 khung (`>>` + `//`, linh hoạt cả trong cùng cảnh lẫn nối mượt nhiều cảnh liên kết có cầu nối)? Đã soi mắt `_preview_sheet` xác nhận đúng nhân vật/hành động, 0 trang QR/quảng cáo/NSFW, 0 mặt bị xóa nhầm?
- [ ] **Âm thanh & Nhịp thở chuẩn v5.1:** `tts_rate: +5%`, `clause_pause_sec: 0.07`, `sentence_pause_sec: 0.24`, `scene_pause_sec: 0.36`, `slide_sfx_volume_db: -32.0`, 0 tiếng giựt/tách?
- [ ] **Hình ảnh & QC mắt cuối cùng:** Đã mở `qc_sheet.jpg` bằng `read_file` xác nhận tràn viền (`panel_border_px: 0`), bóng thoại trắng sạch, nền tối `34%`, `bright_blur` đúng chỗ máu me, không `shake`/`flash`?

---

## Danh Mục Công Cụ & Tài Liệu Tham Chiếu
- **Tài liệu luật chi tiết:**
  - [references/al-style-scriptwriting.md](references/al-style-scriptwriting.md) — Văn phong, từ nối, tỷ lệ 3 kể : 1 cà khịa, xưng hô & thông số đọc v5.1.
  - [references/visual-grammar.md](references/visual-grammar.md) — Đồ họa tràn viền, bảng đối chiếu 15 hiệu ứng mượt, khói fractal HD & kiểm duyệt `bright_blur`.
  - [references/script-and-pacing.md](references/script-and-pacing.md) — Định mức thời lượng từng chương, nhịp thở v5.1, SFX `-32 dB` & phối nhạc BGM đa hồi.
  - [references/storyboard-schema.md](references/storyboard-schema.md) — Cú pháp `script.md` (`>>`, `//`) và cấu trúc chi tiết `storyboard.json`.
- **Scripts cốt lõi (`E:\Manga Recap\manga-recap\scripts\`):**
  - `fetch_manga_chapter.py` / `fetch_series_chapters.py` — Tải 1 chương hoặc chuỗi nhiều chương + tạo bảng đọc nhanh 3×2.
  - `extract_selected_panels.py` — Cắt khung v4.1 & xóa chữ RapidOCR theo đơn `panel_plan.json` (Script-First).
  - `extract_panels.py` / `search_panels.py` / `clean_bubbles_batch.py` — Công cụ cắt, đánh chỉ mục OCR tìm khung theo thoại & xóa chữ hàng loạt khi cần.
  - `script_to_storyboard.py` — Biên dịch `script.md` (`>>`, `//`) → `storyboard.json` + tự chặn lỗi chia tập.
  - `tts_voiceover.py` / `generate_sfx.py` / `render_recap.py` / `concat_arcs.py` — Tổng hợp giọng clone 48 kHz không giựt, dựng phim GPU RTX NVENC & ghép đa chunk.

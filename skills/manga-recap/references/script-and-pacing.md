# Nhịp Điệu, Định Mức Thời Lượng & Phối Âm Chuẩn v5.1

## 1. Định Mức Thời Lượng & Mật Độ Khung Theo Từng Chương (BẮT BUỘC)
Để câu chuyện luôn **rành mạch Nhân–Quả, không bị cụt lủn và không nhảy cóc**:
- **1 chương manga (~20–30 trang):** tối thiểu **8–14 khung tranh** (~**40–60 giây / chương**).
- **1 Chunk chuẩn (5 chương liên tiếp):** ~**45–65 khung tranh** (~**3,5–5 phút / chunk**).
- **Series dài (ví dụ 50 chương):** dựng tuần tự **10 Chunk** rồi ghép liền mạch = **~35–45 phút** (tuyệt đối KHÔNG nén 5 chương thành 3–4 khung!).
- **Nhịp thay hình (`beat_group` đa khung `>>`):**
  - Mục tiêu trung bình **`2.0s – 3.2s / khung tranh`**.
  - Các câu có diễn biến hành động hoặc dài >22 từ nên bung **2–4 khung liên tiếp** (cùng 1 cảnh hoặc nối mượt 2–3 cảnh có liên kết nhân–quả / đối lập trực tiếp) để mạch truyện trôi chảy và hình ảnh chuyển động liên tục như hoạt hình, không để 1 tấm đứng im quá 5–6 giây.

## 2. Giọng Đọc Cục Bộ 48 kHz (`VieNeu-TTS`) & Nhịp Ngắt Câu v5.1
- **Tùy chọn 1 (Mặc định 100% cục bộ, miễn phí):** **`VieNeu-TTS v3 Turbo` (48 kHz ONNX int8)** nhân bản giọng từ file mẫu `assets/voices/my_voice_ref.wav` (hoặc giọng dựng sẵn `"Hải Đăng"`).
- **Tùy chọn 2 (Giọng người thật / TTS Pro):** Nạp trực tiếp file `.wav/.mp3` + `.srt` qua `audio.voice_audio` & `audio.srt_path`.
- **Thông số tốc độ & khoảng nghỉ chuẩn v5.1:**
  - `tts_rate`: **`+5%`** (~4.3 âm tiết/giây — thong thả, rõ chữ, cuốn hút; không ép nhanh `+14%`/`+28%`).
  - `clause_pause_sec`: **`0.07s`** (ngắt vế mượt giữa các khung trong cùng 1 câu `>>`).
  - `sentence_pause_sec`: **`0.24s`** (ngắt nghỉ tự nhiên giữa 2 câu hoàn chỉnh, không dính câu).
  - `scene_pause_sec` (`board_reset`): **`0.36s`** (khoảng thở đổi bối cảnh).
  - `max_internal_gap_sec`: **`0.18s`** (bảo toàn dấu phẩy tự nhiên; chỉ nén phần im lặng dài quá `0.18s` bằng crossfade cosine 14ms + fade biên 15–22ms → **0 tiếng giựt/tách**).

## 3. Nhạc Nền (BGM), SFX & Chuẩn Mixing YouTube
- **Thang âm & Mood nhạc nền (đổi đa hồi theo `audio.bgm_tracks`):**
  - *Trinh thám / Tâm lý / Kinh dị (như Monster, Happiness):* Tone **La thứ (A minor)**, luân phiên giữa `dark_aminor_suspense.wav` (căng thẳng điều tra) và `eerie_ambient_pad.wav` (lạnh lẽo, tâm lý, cao trào bi kịch).
  - *Hành động / Shonen:* Nhạc kịch tính `110–130 BPM`.
  - *Đời thường / Tình cảm:* Piano lo-fi nhẹ `75–90 BPM`.
- **Tỷ lệ Mixing chuẩn YouTube:**
  - **Loudness tổng thể:** **`-15 LUFS`** (True Peak ≤ `-1.5 dBTP`), EQ giọng nhẹ (`highpass 75Hz`, `+1.8dB @ 2.8kHz`) giữ chất trầm ấm tự nhiên.
  - **BGM:** Duck tự động dưới giọng ở mức **`-15.5 dB` đến `-19.5 dB`** — đủ dẫn cảm xúc nhưng tuyệt đối không lấn lời thoại.
  - **SFX đồng nhất siêu nhẹ (BẮT BUỘC):**
    - Toàn bộ khung mới dùng **1 tiếng lướt giấy êm duy nhất `panel_slide.wav`** ở mức thì thầm **`-32.0 dB`** (`auto_slide_sfx: true`, `slide_sfx: "panel_slide"`, `slide_sfx_volume_db: -32.0`).
    - **CẤM** trộn lộn xộn nhiều loại SFX lớn (`boom`, `ding`, `pop`, `blur_whoosh`, `riser`) giữa các khung kể chuyện thường.
- **Ghép nhiều chunk thành clip dài (`concat_arcs.py`):** Giữ nguyên luồng hình `-c:v copy` và đồng bộ lại âm thanh AAC 192kbps `-af aresample=async=1:first_pts=0` để tuyệt đối không bị lỗi `Non-monotonic DTS` hay khựng tiếng ở điểm ghép.

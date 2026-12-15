# Cú Pháp Kịch Bản `script.md` & Storyboard Schema v5.1 (`storyboard.json`)

## 1. Cú Pháp Chuẩn `script.md` (Biên Dịch Qua `script_to_storyboard.py`)
```markdown
# Tên Dự Án / Chunk
project_name: ten_du_an_chunk_01
watermark: Genz
thematic_backdrop: horror_fog
tts_engine: vieneu
tts_precision: int8
ref_audio: ../../../assets/voices/my_voice_ref.wav
tts_rate: +5%
sentence_pause_sec: 0.24
clause_pause_sec: 0.07

### [HOOK] selected_panels/00_hook1.png | hook_kenburns | bgm=../../../assets/bgm/dark_aminor_suspense.wav | bgm_vol=-16.5
Câu mở đầu vào thẳng nghịch lý hoặc bi kịch gây tò mò (không chào hỏi rườm rà).

### [HOOK2] selected_panels/00b_hook2.png | hook_tremble
Câu thứ hai dẫn trực tiếp vào nhân vật và bối cảnh chính.

### [SCENE 1] board_reset
- `selected_panels/01_a.png` >> `selected_panels/02_b.png` >> `selected_panels/03_c.png` [left, center_left, right | blur_fade, pop_zoom, drop_in | grayscale_manga=false]: Vế 1 khớp khung 1, // vế 2 khớp khung 2, // vế 3 khớp khung 3 trong cùng một cảnh.

### [SCENE 2] board_reset | bgm=../../../assets/bgm/eerie_ambient_pad.wav | bgm_vol=-15.5
- `selected_panels/04_blood.png` [center_left | drop_in | censor_mode=bright_blur | censor_boxes=[[0.20,0.50,0.60,0.90]]]: Khung đơn kèm che kiểm duyệt máu me chuẩn YouTube.

### [OUTRO] selected_panels/99_outro.png | outro_scroll
Câu chốt gợi mở hoặc kết đọng cảm xúc.
```

> **Cú pháp Đa Khung Hoạt Hình (`>>` và `//`):**
> - Dấu `>>` nối **2–4 khung liên tiếp** thuộc cùng 1 câu nói (linh hoạt dùng cho cả diễn biến nối tiếp trong 1 cảnh lẫn nối mượt 2–3 cảnh liên kết nhân–quả / đối lập trực tiếp để câu chuyện liền mạch).
> - Dấu `//` đánh dấu đúng điểm chuyển vế câu để khung tiếp theo bay vào mượt mà (`clause_pause_sec: 0.07s`), kết câu tự động nghỉ `sentence_pause_sec: 0.24s`.
> - Trình biên dịch tự kiểm tra & **báo lỗi chặn ngay** nếu phát hiện cụm chia tập/chương (*"Tập 1"*, *"Chương 2"*, *"Chap 3"*, *"Phần 1"*...).

---

## 2. Cấu Trúc `panel_plan.json` (Cắt Khung Theo Đơn — `extract_selected_panels.py`)
```json
[
  {
    "out": "01_tenma_op.png",
    "page": "../chapters/ch_001/pages/page_002.jpg",
    "panel_index": 2,
    "clean_bubbles": true
  }
]
```
- `panel_index`: Thứ tự khung (đếm từ `1`) theo đúng chiều đọc Manga (`--rtl`: Phải → Trái, Trên → Dưới).
- `clean_bubbles`: `true` (mặc định) dùng RapidOCR DBNet + Rec xóa chữ bóng thoại thành trắng tinh, giữ nguyên mặt nhân vật; đặt `false` với trang bìa trích dẫn cố ý giữ chữ.

---

## 3. Các Thông Số Mặc Định Chuẩn v5.1 Trong `storyboard.json`
- **Video:**
  - `width: 1280`, `height: 720`, `fps: 30`, `crf: 18`
  - `dim_factor: 0.34` (nền cũ tối mượt xuống 34%)
  - `enter_duration: 0.25` (Cubic Ease-Out êm & gọn), `reset_duration: 0.24`, `visual_lead_sec: 0.16` (hình bay ra sớm 0.16s vào khoảng nghỉ trước để khớp tuyệt đối chữ đầu tiên, kết hợp khóa frame tích lũy 0 trôi hình–tiếng), `micro_zoom: 0.015`
  - `panel_border_px: 0` (tràn viền, không viền hộp Polaroid)
  - `thematic_backdrop`: `"horror_fog"` | `"noir_smoke"` | đường dẫn ảnh nền tùy chỉnh
  - `panel.enter` (15 kiểu êm + `"auto"`): `from_left/right/top/bottom`, `from_top_left/top_right/bottom_left/bottom_right`, `wipe_left/right/top/bottom`, `drop_in`, `pop_zoom`, `fade`, `blur_fade`, `progressive_shift`
  - `shake: 0.0`, `flash: null` (CẤM dùng trên khung thường); `hook_tremble.tremble_amp: 0.8–0.9`
  - `panel.censor_mode`: `"bright_blur"` | `"mosaic"` | `"full_blur"` + `censor_boxes: [[x1,y1,x2,y2]]`
- **Watermark:** `position: "top_left"`, `font_size_ratio: 0.072`, `stroke_width_ratio: 0.0095`, `opacity: 0.98`.
- **Audio:**
  - `tts_engine: "vieneu"`, `tts_precision: "fp32"` (chất lượng tối đa, tránh méo chữ `int8`), `tts_temperature: 0.55`, `tts_top_k: 12`, `tts_top_p: 0.85`, `ref_audio: "../assets/voices/my_voice_ref.wav"`, `pronunciation_map` (phiên âm tên riêng nước ngoài qua header `pronounce: A=B | C=D`)
  - `tts_rate: "+5%"`, `sentence_pause_sec: 0.24`, `clause_pause_sec: 0.07`, `beat_group.pause_after: 0.36`
  - `auto_slide_sfx: true`, `slide_sfx: "panel_slide"`, `slide_sfx_volume_db: -32.0`, `target_lufs: -15.0`
  - `bgm_tracks`: danh sách đổi nhạc đa hồi (`path`, `start_item`, `volume_db`)
  - Tùy chọn giọng ngoài: `voice_audio` + `srt_path` + `srt_cue` / `srt_range`
- **Render GPU:** Tự động sử dụng NVIDIA RTX `h264_nvenc` (giới hạn an toàn tối đa 3 worker song song, tự dự phòng `libx264`).

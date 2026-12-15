# Cẩm Nang Suy Luận 9 Phương Pháp Sản Xuất Hậu Trường Của Kênh Đối Thủ (`creator_workflow_mode` v3.0)

## Nguyên Tắc Tối Thượng Của `clone-youtube` v3.0
**Suy luận chính xác chủ kênh đối thủ tạo ra từng lớp nội dung & hình ảnh bằng cách nào trước khi đúc cặp 2 skill (`<slug>-scriptwriter` + `<slug>-studio`)!**

Trước khi chạy `scaffold_channel_skill.py build`, Agent bắt buộc đối chiếu kết quả tự động `diagnosed_creator_methodology` trong `02_03_visual_audio_forensics.json` với việc mở xem trực tiếp **`cold_open_0_60s_sheet_*.jpg`** (ngữ pháp 60s đầu) và **`unique_archetypes_sheet_*.jpg`** (mọi mẫu thẻ/bố cục trong thân bài) bằng `read_file` để chốt đúng **1 trong 9 phương pháp chuẩn** dưới đây:

---

## 1. `code_drawn_cards_plus_live_web_capture` — Vẽ Thẻ UI/Neo-Brutalist Bằng Code + Chụp Live Web/GitHub Retina
- **Ví dụ thực chiến:** *Misha AI / VUTU Digital* (`1080×1920` Reels/Shorts/TikTok), các kênh giới thiệu AI Tools / Open-Source GitHub / Marketing Case Study hiện đại.
- **Cách chủ kênh thực sự hoạt động:**
  - **Không bao giờ** đi cào B-roll đường phố và **không đốt phụ đề đáy (`hardsub: false`)** vì mọi luận điểm đã nằm trên các thẻ UI bóng cứng (`Neo-Brutalist 7–8px hard shadow`) trên nền sổ tay giấy chấm sáng (`#F2EDE2`) kèm thanh Header thương hiệu cố định trên đỉnh.
  - Khi giới thiệu công cụ hoặc repo GitHub, họ mở trực tiếp trang thật chụp màn hình độ phân giải cao hiện rõ tên `owner/repo` + số sao thật + ảnh minh họa giao diện sản phẩm.
  - Âm thanh: **`0% BGM`** (không nhạc nền), chỉ có giọng đọc nhanh gãy gọn (`8–16 từ/câu`) + 4 tiếng Foley UI nhẹ, chuyển cảnh màn kéo chéo (`wipe`), mastering `-14.0 LUFS`.
- **Bộ đôi 2 Skill được đúc ra:**
  - `<slug>-scriptwriter`: `research_topic_dossier.py` lấy live GitHub Stars/README + khóa thuật ngữ tự nhiên (`sao trên GitHub`, `token`, `repo`) + CTA mở tìm tên repo trực tiếp.
  - `<slug>-studio`: `capture_live_web_proof.py` (chụp CDP tức thì không treo GIF + trích ảnh README `*_illust_*.png`) + `prepare_canvas_assets.py` (vẽ Vector/Logo SVG) + bộ thẻ `brutalistCard`, `liveRepoShowcaseCard`, `openSearchCtaCard`.

---

## 2. `pure_code_canvas` — Vẽ 100% Bằng Đồ Họa Code / Infinite Canvas / Sơ Đồ Kiến Trúc Vector
- **Ví dụ thực chiến:** *Kênh Đất*, *3Blue1Brown*, *Fireship* kiến trúc, *Dan Koe*.
- **Cách chủ kênh thực sự hoạt động:** Đào paper/docs gốc -> Biểu diễn 100% khái niệm bằng sơ đồ nút & dây Bezier động, khối code/terminal, logo SVG chính hãng và nhân vật vector tách nền (cấm tuyệt đối ảnh báo mạng).
- **Bộ công cụ `<slug>-studio`:** `prepare_canvas_assets.py` (`--logos`, `--draw-vectors`, `--key-images`) + `codeCanvasDiagram` + `progressiveFlowBoard` + Cổng chặn ảnh ngoài.

---

## 3. `press_broll_documentary` — Phim Tài Liệu Đa Chất Liệu (Cold-Open 6 Bề Mặt + B-Roll Trinh Sát 2 Pha + Ảnh Báo Khóa Mặt Vision + Bảng Sổ Cái)
- **Ví dụ thực chiến:** *@cáibát5.0* (v6.7), *Vox*, *MagnatesMedia*, *ColdFusion*.
- **Cách chủ kênh thực sự hoạt động:**
  - **Phút đầu (`0:00–1:00`):** Tuyệt đối không chiếu 1 clip dài nhàm chán hay 60s toàn hộp trắng nhỏ — đổi liên tục **6 bề mặt tràn khung** (`recShot`, `blurComposite`, `darkMetric`, `marketReport`, `ledgerSnap`, `typewriterStamp`) mỗi `2.5–4.2s`.
  - **Thân bài:** Phối hợp ~40% Video B-Roll truyền hình/thương hiệu thật (không tua boomerang, không lặp ở 12 cảnh đầu) + ~30% Ảnh báo HD `4:4:4` khóa tâm mặt + ~30% Bảng mổ sổ cái / Biểu đồ âm-dương / `statementCard` bật từng dòng theo từ khóa (**Zero-Spoiler Speak-To-Reveal**).
- **Bộ đôi 2 Skill được đúc ra:**
  - `<slug>-scriptwriter`: Nghiên cứu 5 nhóm sự thật + quy đổi kinh tế vi mô (*100 đồng / mỗi ngày*) + cầu nối Domino + xoay vòng xưng hô tự nhiên.
  - `<slug>-studio`: `research_videos.py` (Pha 2A trinh sát Tier-1 VTV/Báo chí/Thương hiệu) + `harvest_sources.py` (`--video-plan`, `--append`, `vi-VN`) + `vision_sources.py` (khóa tâm mặt & chặn `wide_split_two_shot`) + `prepare_canvas_assets.py`.

---

## 4. `comic_panel_recap` — Tóm Tắt Manga / Manhwa / Webtoon (Script-First + Accordion Pacing + XY-Cut)
- **Ví dụ thực chiến:** *@alanimeofficial* + *Genz Tóm Tắt* (`al-anime-scriptwriter` + `manga-recap`).
- **Bộ đôi 2 Skill được đúc ra:**
  - `<slug>-scriptwriter`: `research_topic_dossier.py --comic-dir` xuất tờ đọc 2×2 HD gắn cờ `[DENSE-DIALOGUE — ZOOM FULL-RES]` -> lập `story_ledger.md` -> viết kịch bản liền mạch không chia Tập/Chương theo Nhịp Đàn Xếp (Hạng S/A/B).
  - `<slug>-studio`: `ingest_comic_panels.py extract --strict-balance` cắt XY-Cut đúng khung đã chọn, tẩy bóng thoại bằng OCR cục bộ và dựng `panelStack` (`<= 18 từ/khung`, `visual_lead: 0.16s`, SFX `-32 dB`).

---

## 5–9. Các Phương Pháp Chuyên Biệt Khác & Tổ Hợp Lai (`custom_hybrid`)
- **`film_footage_recap`:** `slice_source_footage.py` (quét cảnh phim gốc + cắt EDL `<= 5.0s` an toàn ContentID) + `vision_sources.py`.
- **`aroll_talking_head_hybrid`:** `process_aroll_footage.py` (cắt Jump-Cut khoảng lặng trên video tự quay + giữ giọng thật) + thẻ đè `arollOverlayStage`.
- **`screen_tutorial_workflow`:** `process_aroll_footage.py` + `capture_live_web_proof.py` + `prepare_canvas_assets.py`.
- **`ai_generative_story`:** `build_ai_shot_prompts.py` (khóa cứng Character & Style Bible) + `vision_sources.py`.
- **`social_thread_commentary`:** `ingest_thread_data.py` (chuẩn hóa thread & ẩn SĐT/Email) + `socialThreadCard` bật từng dòng.

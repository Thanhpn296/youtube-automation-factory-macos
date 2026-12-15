---
name: clone-youtube
description: >-
  Hệ thống "Clone YouTube" v3.0 Dual-Skill Factory — tự động suy luận sâu PHƯƠNG PHÁP SẢN XUẤT HẬU TRƯỜNG
  mà kênh đối thủ thực sự sử dụng (họ tự vẽ thẻ UI/Neo-Brutalist/Canvas bằng Code + chụp Live Web/GitHub,
  hay trinh sát Video B-Roll phóng sự 2 pha + khóa tâm mặt Vision, hay đọc truyện lập Sổ Cái Script-First
  cắt XY-Cut xóa bóng thoại, cắt EDL <=5s từ phim gốc, tự quay A-Roll Jump-Cut, hay sinh AI Character Bible),
  rồi biên dịch ra BỘ ĐÔI 2 SKILL ĐỘC LẬP & PHỐI HỢP NGUYÊN VĂN 100%:
  (1) `<slug>-scriptwriter` (nghiên cứu hồ sơ sự thật cấp 1 + viết 100% kịch bản nói thuần túy + kiểm toán 10 trục `>=90/100`) và
  (2) `<slug>-studio` (đạo diễn hình ảnh, tìm source phù hợp HOẶC vẽ hình phù hợp, Zero-Spoiler Speak-To-Reveal
  Nói tới đâu bật tới đó, 48 kHz GPU VieNeu-TTS phân biệt hoa-thường & cổng chặn cứng 8 lớp).
  Kích hoạt khi người dùng yêu cầu "clone youtube", "clone kênh đối thủ", "nghiên cứu cách làm clip/kịch bản/edit
  của kênh X", hoặc "tạo skill kịch bản và skill edit đúng phong cách kênh đó".
---

# clone-youtube v3.0 — Hệ Thống Suy Luận Phương Pháp Kênh Đối Thủ & Đúc Bộ Đôi 2 Skill (`*-scriptwriter` + `*-studio`)

Ba đột phá kiến trúc cốt lõi của **`clone-youtube` v3.0** (đúc kết từ 3 bộ đôi skill thực chiến `@cáibát5.0` v6.7, `Misha AI / VUTU Digital` và `AL Anime + Manga Recap`):

1. **Suy Luận Đa Tầng Phương Pháp Thực Sự Của Kênh Ref (`forensic_probe.py` v3.0):**
   - Không bao giờ áp một công thức lấy source mù quáng! Hệ thống đo trực tiếp trên từng khung hình: **độ phẳng đồ họa vẽ Code/AE vs nhiễu cảm biến ảnh chụp**, **bóng cứng thẻ Neo-Brutalist & sổ tay giấy chấm**, **ngữ pháp 60 giây mở đầu (`cold_open_0_60s_sheet`) tách biệt khỏi thân bài**, **chuỗi bật phần tử con (`MG_BEAT` -> `Zero-Spoiler Speak-To-Reveal`)**, **chuyển cảnh màn kéo `WIPE` / `FLASH` / `CUT`**, **OCR giao diện GitHub/Web/Báo chí & Hardsub ON/OFF**, cùng **3-Stem âm thanh UVR (`0% BGM` vs BGM ducking, `-14` vs `-16 LUFS`)** để suy luận chính xác tỷ trọng **Vẽ Hình vs Tìm Source** của kênh gốc.
2. **Kiến Trúc Tách Biệt Bộ Đôi 2 Skill Trong Cùng 1 Suite/Plugin (`scaffold_channel_skill.py` v3.0):**
   - **Skill 1 — `<slug>-scriptwriter`:** Chuyên đi nghiên cứu hồ sơ sự thật cấp 1 (`research_topic_dossier.py`: lấy số sao GitHub, số liệu BCTC, hoặc tờ đọc Manga 2×2 HD), gom cụm khuôn mẫu tập (`discovered_archetypes`), khóa chuẩn thuật ngữ tự nhiên (`sao trên GitHub`, `token`, `repo` — cấm dịch gượng kiểu *"ngôi sao"*, *"lượng chữ tiêu tốn"*, *"mẫu việc"*), viết **100% lời thu âm thuần túy** (0 thẻ `[Cảnh]`/`[SFX]`) và chấm **Kiểm Toán Kịch Bản Nói 10 Trục (`audit_spoken_script.py >= 90/100`)**.
   - **Skill 2 — `<slug>-studio`:** Nhận bàn giao nguyên văn 100% từ `<slug>-scriptwriter` (`spoken_script_lock.txt`), trang bị **đúng bộ công cụ tìm source HOẶC vẽ hình của kênh ref** (`capture_live_web_proof.py` chụp CDP tức thì + trích ảnh README, `prepare_canvas_assets.py` vẽ Vector/Logo SVG, `research_videos.py` + `harvest_sources.py` săn B-roll truyền hình 2 pha, `vision_sources.py` khóa tâm mặt chống cắt mặt ở mép khung), tuân thủ luật sắt **Nói Tới Đâu Bật Tới Đó (`Zero-Spoiler Speak-To-Reveal`)**, tổng hợp giọng 48 kHz phân biệt từ viết tắt IN HOA (`"AI"` vs `"ai"`) và khóa bằng **Cổng Chặn Cứng 8 Lớp**.
3. **100% Cục Bộ & Duyệt Mắt Agent (`read_file`):** Tuyệt đối không dùng `--vlm` hay `--env-file`, không chạm bất kỳ khóa API đám mây nào; chạy trên Windows PowerShell 5.1 (nối lệnh bằng `;`).

---

## Bản Đồ Công Cụ Thực Thi (`clone-youtube` v3.0)

| Thành phần | Vai trò trong `clone-youtube` v3.0 |
|---|---|
| [scripts/env_resolver.py](./scripts/env_resolver.py) | Tự dò FFmpeg (`h264_nvenc`), `yt-dlp`, `faster-whisper`, `librosa`, `playwright`, `winocr` & venv CUDA `rea-video` (`VieNeu-TTS v3 Turbo`, `UVR MDX-Net` 3-stem) |
| [scripts/channel_scout.py](./scripts/channel_scout.py) | **Pha 1:** Quét `50+` video, chấm `Outlier Ratio`, dựng ma trận `16` thumbnail HD (`thumbnails_grid.jpg`), tải video mẫu `1080p` (`16:9` hoặc `9:16`) kèm `.info.json`, phụ đề gốc, Chapters & domain nguồn |
| [scripts/forensic_probe.py](./scripts/forensic_probe.py) | **Pha 2 & 3:** Suy luận 4 tầng phương pháp kênh Ref (`9` mô hình: tách rõ `code_drawn_cards_plus_live_web_capture`, `pure_code_canvas`, `press_broll_documentary`, `comic_panel_recap`...), xuất bảng **`cold_open_0_60s_sheet_*.jpg`**, **`unique_archetypes_sheet_*.jpg`** (chuẩn khung `9:16` / `16:9`), phát hiện `WIPE` & `Zero-Spoiler Speak-To-Reveal` |
| [scripts/script_dna_miner.py](./scripts/script_dna_miner.py) | **Pha 4:** Bóc băng `faster-whisper`, tự động phân cụm **Khuôn mẫu tập (`discovered_archetypes`)**, bóc thuật ngữ chuyên ngành, công thức quy đổi số liệu đời thực, bảng phiên âm từ viết tắt IN HOA (`"AI"` != `"ai"`), chiến lược CTA & trích mẫu nguyên văn `verbatim_gold_samples` |
| [scripts/scaffold_channel_skill.py](./scripts/scaffold_channel_skill.py) | **Pha 5 & 6 (Nhà Máy Đúc Bộ Đôi 2 Skill):** Hợp nhất `channel_dna.json` v3.0 (`merge`) và biên dịch trọn bộ Suite/Plugin (`build`) gồm **`skills/<slug>-scriptwriter`** + **`skills/<slug>-studio`** + `plugin.json` (hỗ trợ `--link-global`) |
| [scripts/scriptwriter_compiler.py](./scripts/scriptwriter_compiler.py) & [scripts/studio_modules_compiler.py](./scripts/studio_modules_compiler.py) | Bộ biên dịch chuyên biệt cho `<slug>-scriptwriter` (4 tài liệu DNA + `research_topic_dossier.py` + `audit_spoken_script.py` 10 trục) và bộ công cụ nguồn/vẽ hình thích ứng cho `<slug>-studio` |
| [scripts/source_harvester.py](./scripts/source_harvester.py) & [scripts/prepare_clips.py](./scripts/prepare_clips.py) | Thu hoạch B-Roll sạch đa kênh (`--video-plan`, `--append`, chặn mukbang/vlog rác), ảnh báo HD `vi-VN` & trích xuất frame không boomerang theo khóa mặt `vision_manifest.json` |
| [scripts/verify_clone_fidelity.py](./scripts/verify_clone_fidelity.py) | **Pha 7:** Bài thi tốt nghiệp **10 trục (`/100`)** chấm đồng thời cả điểm Kịch bản nói, độ khớp Tỷ trọng Vẽ Hình vs B-Roll, Hardsub ON/OFF, Pacing, F0, LUFS và xuất bảng song song chuẩn tỷ lệ `9:16` / `16:9` |
| [references/creator-workflow-archetypes.md](./references/creator-workflow-archetypes.md) | Cẩm nang suy luận **9 Phương pháp sản xuất hậu trường thật của kênh Ref** (bao gồm cả nhóm Vẽ Thẻ Neo-Brutalist + Chụp Live GitHub/Web) |
| [references/channel-dna-schema.md](./references/channel-dna-schema.md) | Bảng đối chứng 4 hồ sơ chuẩn vàng (`@cáibát5.0` v6.7, `Misha AI / VUTU Digital` 9:16, `AL Anime + Manga Recap`, `Kênh Đất`) |

---

## Quy Trình 7 Pha Suy Luận Kênh Đối Thủ & Đúc Bộ Đôi 2 Skill (`*-scriptwriter` + `*-studio`)

```powershell
$CLONE = "$HOME\.gemini\config\skills\clone-youtube"
python "$CLONE\scripts\env_resolver.py"

# Pha 1: Trinh sát kênh đối thủ, ma trận 16 thumbnails & tải mẫu đại diện
python "$CLONE\scripts\channel_scout.py" "<URL_KENH_DOI_THU>" --slug <ten-kenh> --max-catalog 50 --download-samples 4

# Pha 2 & 3: Giải phẫu hình ảnh, Cold-Open 0-60s, OCR, 3-Stem Audio & Suy luận phương pháp sản xuất kênh Ref
python "$CLONE\scripts\forensic_probe.py" "$HOME\Downloads\clone-youtube-forensics\<ten-kenh>" --max-sheets 14
# -> BẮT BUỘC mở xem cold_open_0_60s_sheet_*.jpg & unique_archetypes_sheet_*.jpg bằng read_file!

# Pha 4: Giải phẫu kịch bản đa khuôn mẫu, thuật ngữ, phiên âm IN HOA & kho mẫu nguyên văn
python "$CLONE\scripts\script_dna_miner.py" "$HOME\Downloads\clone-youtube-forensics\<ten-kenh>" --model medium --lang vi

# Pha 5: Hợp nhất channel_dna.json v3.0 (kiểm tra kỹ creator_methodology, discovered_archetypes & design_tokens)
python "$CLONE\scripts\scaffold_channel_skill.py" merge "$HOME\Downloads\clone-youtube-forensics\<ten-kenh>"

# Pha 6: Đúc Bộ Đôi 2 Skill (<ten-kenh>-scriptwriter + <ten-kenh>-studio) vào chung 1 Suite/Plugin
python "$CLONE\scripts\scaffold_channel_skill.py" build "$HOME\Downloads\clone-youtube-forensics\<ten-kenh>\channel_dna.json" --link-global

# Pha 7: Kiểm chứng thực chiến toàn trình 2 giai đoạn (Scriptwriter >= 90/100 -> Studio 8-Layer PASS -> Fidelity Exam >= 85/100)
python "$CLONE\scripts\verify_clone_fidelity.py" `
  --orig "$HOME\Downloads\clone-youtube-forensics\<ten-kenh>\samples\<video_mau_01>.mp4" `
  --clone "$HOME\Downloads\<ten-kenh>-studio-projects\calibration_demo\out\calibration_demo.mp4" `
  --audit-json "$HOME\Downloads\<ten-kenh>-studio-projects\calibration_demo\qc\audit_status.json" `
  --script-audit-json "$HOME\Downloads\<ten-kenh>-scriptwriter-workspaces\calibration_demo\script_audit.json"
```

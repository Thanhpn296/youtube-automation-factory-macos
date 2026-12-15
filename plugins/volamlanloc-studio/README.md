# Võ Lâm Lăn Lóc — Hoạt Hình Lật Đật Dual-Skill Studio (`volamlanloc-studio` v1.0.0)

Bộ đôi Skill Antigravity được giải phẫu ngược (Reverse-Engineered) trực tiếp từ kênh YouTube **Võ Lâm Lăn Lóc** (`https://www.youtube.com/@VoLamLanLoc`) qua 58.777 từ kịch bản gốc (8 tập full) và các bản chiếu 1080p @ 24fps.

## Kiến Trúc Bộ Đôi Skill (Dual-Skill Suite)

1. **[volamlanloc-scriptwriter](file:///C:/Users/quyen/.gemini/config/plugins/volamlanloc-studio/skills/volamlanloc-scriptwriter/SKILL.md)** — *Nghiên cứu Nguyên tác & Viết Kịch Bản Nói Thuần Túy + Khóa Sổ Cái Nhân Vật:*
   - Khai thác 4 khuôn mẫu cốt lõi: `full_novel_chronicle` (25–54 phút), `sect_or_lore_hierarchy` (14–22 phút), `top_list_countdown` (9–14 phút) và `focused_arc_or_top3_special` (1.5–8 phút).
   - Xưng **"mình - bạn"**, tốc độ `~240` âm tiết/phút, trung vị câu `17.0` từ, hài tỉnh bơ hiện đại cài vào cốt truyện nguyên tác, mật độ 3 hồi cân bằng `1.00 : 1.00 : 1.00`, kết bằng quy luật nhân sinh + 1 câu hỏi tranh luận mở + dư âm cá nhân.
   - Tích hợp `extract_character_cast_ledger.py` khóa cứng `character_cast_ledger.json` (`dna_sha256`) và kiểm toán 10 trục `audit_spoken_script.py` (`>= 90/100`).

2. **[volamlanloc-studio](file:///C:/Users/quyen/.gemini/config/plugins/volamlanloc-studio/skills/volamlanloc-studio/SKILL.md)** — *Engine Hoạt Hình Lật Đật Vector/SVG `1920x1080 @ 24fps` & Khóa Đồng Bộ Nhân Vật Tuyệt Đối:*
   - **Đồng bộ Nhân vật 100% (`character_bible.json` + `runtime/character_rig.js`):** Cài sẵn **38 nhân vật kinh điển** vũ trụ Kim Dung & dã sử Trung Hoa + bộ sinh DNA deterministic SHA-256 cho nhân vật mới, hỗ trợ `lifecycle_variants` (già tóc bạc, mặc giáp tướng, tù nhân, Tịch Tà Kiếm Pháp) mà không lệch khuôn mặt hay nhận diện.
   - **8 Sân Khấu 2D Phẳng:** `parchmentFocusStage` (`#D4A875`), `imperialPalaceStage`, `ancientCityMarketStage`, `battlefieldSteppeStage`, `mountainCliffForestStage`, `prisonNightRainStage`, `rankCountdownCardStage`, và `staircaseHierarchyStage` (**Zero-Spoiler Speak-To-Reveal** với vòng tròn dấu `?`).
   - **Âm Thanh Đa Tâm Trạng (`-14.0 LUFS`):** Giọng nam ấm `vieneu:Adam` 48 kHz + Foley binh khí + Nhạc nền 6 tâm trạng auto-duck `-10.7 dB`.
   - **Cổng Chặn Cứng 9 Lớp (`audit_and_validate.py` + `audit_character_sync.py`):** Chặn cứng mọi hành vi trôi tạo hình nhân vật (`[CHARACTER_DNA_DRIFT]`) hoặc lộ trước nội dung chưa đọc (`[PRE_REVEALED_SPOILER]`), xuất bảng đối chứng đồng bộ xuyên cảnh `qc/character_cross_scene_sync_proof.jpg`.

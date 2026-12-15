---
name: volamlanloc-studio
description: >-
  Hệ thống sản xuất video "Hoạt Hình Lật Đật" Vector/SVG 16:9 (1920x1080 @ 24fps) chuẩn 100% phong cách kênh YouTube
  "Võ Lâm Lăn Lóc" (@VoLamLanLoc): nhận kịch bản nói nguyên văn từ `volamlanloc-scriptwriter` + khóa đồng bộ nhân vật
  tuyệt đối 100% qua `character_bible.json` (38 nhân vật vũ trụ Kim Dung/dã sử cài sẵn + bộ sinh DNA băm SHA-256 cố định
  cho nhân vật mới, đầu tròn má hồng, mắt biểu cảm ^ ^ / O O / \ / / X X tự chớp, chuyển đổi tuổi/trang phục qua
  `lifecycle_variants`, lắc lật đật quanh trục đáy, bảng tên cuốn thư trên đầu), 8 sân khấu 2D phẳng (giấy cổ #D4A875,
  cung điện, cổng thành, chiến trường thảo nguyên, rừng hạnh/đỉnh núi đêm trăng, ngục tối mưa rơi, thẻ xếp hạng Top 10,
  bậc thang cấp bậc Zero-Spoiler dấu ?), chữ micro-beat 2–5 từ không hardsub đáy, giọng kể `vieneu:Adam` 240 âm tiết/phút
  kèm nhạc nền 6 tâm trạng auto-duck -10.7 dB ở -14.0 LUFS và Cổng Chặn Cứng 9 Lớp (`audit_character_sync.py`).
---

# volamlanloc-studio — Hệ Thống Dựng Phim "Hoạt Hình Lật Đật" & Khóa Đồng Bộ Nhân Vật Chuẩn "Võ Lâm Lăn Lóc"

> **Kiến trúc Dual-Skill (Bàn giao 100% nguyên văn từ `volamlanloc-scriptwriter`):**
> 1. Bắt buộc nhận `spoken_script.md` (`>= 90/100`) và `character_cast_ledger.json` từ `volamlanloc-scriptwriter` (tuyệt đối không sửa chữ lời đọc đã khóa trong `spoken_script_lock.txt`).
> 2. Mọi nhân vật xuất hiện trong video **BẮT BUỘC** tham chiếu qua `char_id` khóa cứng trong `character_bible.json` (`build_character_bible.py`), cấm vẽ tự do từng cảnh hay ghi đè màu áo/khuôn mặt/binh khí trực tiếp trên từng scene!

---

## 1. Cơ Chế Đồng Bộ Nhân Vật Tuyệt Đối (`Character Synchronization Engine`)

1. **Một `char_id` = Một Mã Băm `dna_sha256` Cố Định Xuyên Suốt Tập & Xuyên Suốt Vũ Trụ Kim Dung:**
   - Kho `references/canonical_wuxia_characters.json` đã khóa sẵn **38 nhân vật kinh điển** (`vi_tieu_bao`, `khang_hy`, `ngao_bai`, `tran_can_nam`, `kieu_phong`, `doan_du`, `hu_truc`, `mo_dung_phuc`, `doan_dien_khanh`, `dinh_xuan_thu`, `khang_man`, `quach_tinh`, `hoang_dung`, `duong_khang`, `au_duong_phong`, `hong_that_cong`, `hoang_duoc_su`, `duong_qua`, `tieu_long_nu`, `ly_mac_sau`, `cong_ton_chi`, `truong_vo_ky`, `trieu_man`, `chu_chi_nhuoc`, `lenh_ho_xung`, `nhac_bat_quan`, `dong_phuong_bat_bai`, `nham_nga_hanh`, `nham_doanh_doanh`, `ta_lanh_thien`, `lam_binh_chi`, `nhac_phi`, `tan_coi`, `tong_cao_tong`, `kim_ngot_thuat`, `nguu_cao`, `luc_van_long`, `lam_xung`).
   - Nhân vật phụ mới được khóa cố định trong `episode.json -> "characters": { "<char_id>": { ... } }` hoặc tự động sinh deterministic qua SHA-256 trong `build_character_bible.py`.
2. **Thay Đổi Theo Thời Gian / Biến Cố Mà Vẫn Giữ Nhận Diện (`lifecycle_variants`):**
   - Khi nhân vật già đi sau 20 năm (`aged_white_hair`), đổi từ thường dân sang đại tướng (`general`) hoặc bị giam ngục (`prisoner`), khai báo trong `lifecycle_variants` của `character_bible` và gọi `"variant": "aged_white_hair"` trên actor.
   - Cổng **Layer 9 (`audit_character_sync.py`)** sẽ chặn cứng (`[CHARACTER_DNA_DRIFT]`) nếu bất kỳ scene nào tự ý sửa `skin_hex`, `headgear`, `primary_robe_hex`, `signature_prop` trực tiếp, đồng thời xuất `qc/character_turnaround_sheet.jpg` & `qc/character_cross_scene_sync_proof.jpg` để AI Agent soi mắt bằng `read_file`!

---

## 2. Chín Sân Khấu 2D Phẳng Chuẩn `@VoLamLanLoc` v2.0 (`1920x1080 @ 24fps`)

| `type` | Công dụng & Đặc trưng thị giác |
|---|---|
| `parchmentFocusStage` | Nền giấy cổ màu nước `#D4A875` có vân giấy (`feTurbulence`) + loang mực ô-liu tự nhiên: giới thiệu nhân vật, tung miếng hài tỉnh bơ, chiết tự chữ Hán (`kanjiBreakdown`). |
| `imperialPalaceStage` | Điện rồng tường tím mận 4 cột son đai vàng, sàn gỗ phối cảnh 1 điểm tụ, bình phong 3 đỉnh núi chồng mờ sau ngai vàng tam cấp (hỗ trợ `desaturate: true` cho cảnh bi kịch / hồi ức). |
| `ancientTempleStage` | Miếu Thiết Thương / Từ đường / Quán trọ gỗ ấm, cột gỗ đỏ sẫm, bàn thờ/tượng ở giữa (hỗ trợ `dim: true` / `dimAt` để tắt đèn âm mưu ban đêm). |
| `ancientCityMarketStage` | Cổng thành mái cong nhà Tống/Thanh, phố chợ cửa gỗ ô vuông, đèn lồng đung đưa, đường phố phối cảnh (`snow: true`, `night: true`). |
| `battlefieldSteppeStage` | Thảo nguyên đồi nhấp nhô, lều trắng Nữ Chân/Mông Cổ + cờ hiệu bay phấp phới (`subtheme: "steppe"`) hoặc đường ra trận phối cảnh (`subtheme: "road"`), giao chiến (`duelClash: true`). |
| `mountainCliffForestStage` | Đỉnh núi đá bất đối xứng đêm trăng sao + **cây tùng bonsai bám vách núi** (`night: true` cho mở màn Top Ác Nhân), Rừng Hạnh cánh hoa bay (`subtheme: "forest"`), hoặc vách núi mây mù (`musicNotes: true`). |
| `prisonNightRainStage` | Tường đá xám đen `#26282C`, song sắt nổi khối và mưa rơi xiên (`Đình Phong Ba` / `Văn tự ngục`). |
| `rankCountdownCardStage` | Thẻ xếp hạng chuẩn Top N: Nhân vật Con Lật Đật lớn (`scale: 1.28`) đứng bên trái (`x=460`), chữ lớn viền đậm **`Hạng N`** + **`Tên Nhân Vật · Tên Truyện`** bên phải. |
| `staircaseHierarchyStage` | Bậc thang đá leo núi Cái Bang / Môn phái **Zero-Spoiler Speak-To-Reveal**: chỉ các bậc đã có `@nX:từ_khóa <= t` mới mở khung avatar tròn + tên bậc; các bậc chưa nhắc tới khóa sau vòng tròn dấu **`?`**. |

### Quy Tắc Đạo Diễn Hoạt Cảnh Kiểu Sân Khấu Rối (`Puppet-Theater Choreography v2.0`)
- **Kích thước & Bảng tên chuẩn bản gốc:** Nhân vật mặc định đứng sát đáy (`y=1025`, `scale=1.24`, cao ~46% khung hình) và **TẮT bảng tên (`showNameplate: false`)** trong lúc diễn hoạt cảnh để khung hình sạch như bản gốc (chỉ bật `showNameplate: true` nếu cần giới thiệu nhanh nhân vật mới lạ).
- **Diễn hoạt liên tục theo nhịp thoại (`keyframes` + `props` + `dim`/`desaturate`):** Cấm để nhân vật đứng im 1 chỗ suốt 10 giây! Mỗi cảnh dài `>4s` phải có ít nhất 1–2 chuyển động kịch tính:
  - Nhân vật bước vào tuần tự (`at: "@nX:keyword"`, `action: "hop_in_left" | "hop_in_right"`), hoặc rời cảnh (`exitAt`).
  - `keyframes: [{ at: "@nX:keyword", x, y, rot, flip, expression, action, duration }]`: trượt/nhảy sang đứng sát nhân vật khác để dụ dỗ/đánh lén, đổi biểu cảm (`happy`, `shocked_wide`, `closed_eyes`, `angry`, `smug`, `ko_dead`), ngã nghiêng (`tilt_ko_left` / `knockdown_90deg`) đúng lúc bị đánh!
  - `props: [{ type: "crow" | "flying_arrow" | "gold_pile" | "speech_bubble" | "shock_lines", at, fromX, toX, x, y, text }]` minh họa miếng hài (VD: con quạ bay qua khi nói *"quạ ăn cũng không tiêu"*).
  - `dim: true` / `dimAt: "@nX:keyword"` (tối đèn âm mưu) và `desaturate: true` (hồi ức bi kịch).

---

## 3. Sáu Tâm Trạng Nhạc Nền Đa Sắc Thái (`scene.mood` · Auto-Duck `-10.7 dB` · `-14.0 LUFS`)

- `scheming_pizzicato`: Nhịp búng dây pizzicato hóm hỉnh kiểu *Investigations* (mưu mẹo, hài tỉnh bơ, dẫn chuyện).
- `dark_intrigue`: Drone trầm bí hiểm kiểu *Hiding Your Reality / Dark Fog* (âm mưu triều đình, ngụy quân tử).
- `tense_danger`: Nhịp ostinato dồn dập kiểu *Clenched Teeth* (vây hãm, sát khí, bẫy độc).
- `battle_drums`: Trống trận dồn dập kiểu *Volatile Reaction / Rocket* (đại chiến, tỉ thí võ công).
- `warm_jianghu`: Đàn tranh ngũ cung ấm áp kiểu *Wholesome* (tình huynh đệ, tuổi thơ, quy ẩn).
- `reflective_outro`: Hợp âm dây sâu lắng kiểu *Lasting Hope / Heartbreaking* (bi kịch, dư âm kết bài).

---

## 4. Quy Trình 6 Bước Sản Xuất & Kiểm Duyệt Mắt Bắt Buộc

```powershell
$ST = "C:\\Users\\quyen\\.gemini\\config\\plugins\\volamlanloc-studio\\skills\\volamlanloc-studio"
$PROJ = "$HOME\\Downloads\\volamlanloc-studio-projects\\<slug>"

# Bước 1: Khởi tạo dự án từ kịch bản nói & sổ cái nhân vật đã duyệt của volamlanloc-scriptwriter
python "$ST\\scripts\\init_episode.py" <slug> --title "<Tiêu đề>" --spoken-script "<path_to_spoken_script.md>"

# Bước 2: Đạo diễn episode.json (chọn 8 sân khấu, gán actors theo char_id, biểu cảm neutral/happy/angry/shocked/sad/scheming,
#   chuyển động talk_wobble/enter_left/enter_right/duel_lunge_left/duel_lunge_right/knockdown_90deg/ghost_fade,
#   chữ micro-beat 2–5 từ topBeat/bottomTag/beats gắn @nX:keyword Zero-Spoiler, mood nhạc nền từng cảnh).

# Bước 3: Khóa character_bible.json + xuất bảng nhân vật qc/character_turnaround_sheet.jpg (MỞ XEM BẰNG read_file!)
python "$ST\\scripts\\build_character_bible.py" "$PROJ"

# Bước 4: Tổng hợp giọng đọc 48 kHz VieNeu-TTS + Foley binh khí + Nhạc nền 6 tâm trạng ở -14.0 LUFS
python "$ST\\scripts\\synth_audio.py" "$PROJ"

# Bước 5: Chạy Cổng Chặn Cứng 9 Lớp + Kiểm Toán Đồng Bộ Nhân Vật Xuyên Cảnh
#   (BẮT BUỘC mở xem cả qc/character_cross_scene_sync_proof.jpg và qc/beat_audit_01.jpg bằng read_file!)
python "$ST\\scripts\\audit_and_validate.py" "$PROJ"

# Bước 6: Render Thumbnail chế hài & Video Master 1920x1080 @ 24fps TV-range yuv420p
python "$ST\\scripts\\render.py" thumb "$PROJ"
python "$ST\\scripts\\render.py" video "$PROJ" --workers 4 --force
```

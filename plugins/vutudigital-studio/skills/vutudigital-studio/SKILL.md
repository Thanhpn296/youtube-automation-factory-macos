---
name: vutudigital-studio
description: >-
  Hệ thống sản xuất video ngắn dọc 9:16 (1080×1920 @ 30fps) dành cho AI Agent vận hành kênh "Misha AI":
  dựng 100% bằng Code HTML/CSS/SVG trên nền Sổ Tay Giấy Chấm Kem Ấm (#F2EDE2), header thương hiệu
  [ MISHA AI ] [ AI ], 18 loại thẻ Neo-Brutalist bóng cứng (gồm thẻ trình duyệt ảnh chụp GitHub live + kính lúp
  số sao thật vutuRepoSkillCard, khung trình chiếu ảnh minh họa giao diện thật của repo vutuRepoMediaShowcase,
  và thẻ CTA mở tìm trực tiếp tên repo + nút Like/Bình luận/Theo dõi nhận đề xuất vutuRepoSearchCta),
  tắt sub đáy mặc định, giọng Creator tự nhiên vieneu:Adam bựa (hoặc nhân bản giọng cá nhân) kèm 4 tiếng UI Foley
  ở -14.0 LUFS và cổng chặn cứng 7 lớp. Kích hoạt khi người dùng yêu cầu dựng clip/reel cho kênh Misha AI.
---

# Misha AI Studio — Quy Trình Dành Cho AI Agent Dựng Reels Dọc `1080×1920 @ 30fps` Kênh `Misha AI`

> [!IMPORTANT]
> **HỢP ĐỒNG BẮT BUỘC CHO AI AGENT DỰNG NỘI DUNG & STORYBOARD (`episode.json`):**
> Vì AI Agent trực tiếp biên soạn cả lời thoại lẫn kịch bản phân cảnh `episode.json`, mọi tập bắt buộc tuân thủ 6 nguyên tắc cứng dưới đây (được cưỡng chế tự động bởi `scripts/audit_and_validate.py --strict`):
> 1. **Thời lượng khung vàng `40 – 60 giây`** (`170 – 215 từ` ở tốc độ `+14%`, chặn cứng nếu `< 36s` hoặc `> 62s`, trừ series dài bật `meta.allowLongSeries: true`).
> 2. **Tắt phụ đề đáy & chữ chạy đáy mặc định** (`"hardsub": false`, `"showMarquee": false`).
> 3. **Khớp 1:1 chữ vẽ trên thẻ với lời đang đọc** (`>= 50%` từ khóa trên thẻ tại thời điểm `#peak` phải nằm trong `sc.narration` của chính cảnh đó, mật độ `<= 12 từ / sub-beat`).
> 4. **Chuẩn thuật ngữ AI/GitHub hợp lý:** dùng **`sao trên GitHub`** (cấm `"ngôi sao"`), **`token`** (cấm `"lượng chữ tiêu tốn"`), **`repo`** (cấm bịa từ tối nghĩa như `"mẫu việc"`, `"khung trò chuyện"`).
> 5. **Quy tắc thông minh "Khi nào cần — Khi nào không cần hình minh họa" (Được kiểm tra bởi `audit_and_validate.py`):**
>    - **Ảnh chụp trang chủ số sao (`vutuRepoSkillCard`):** Bắt buộc có khi giới thiệu Repo GitHub.
>    - **Ảnh minh họa giao diện/sản phẩm (`vutuRepoMediaShowcase`):** **CHỈ DÙNG** khi công cụ thật sự có giao diện đồ họa (GUI/Studio/Web UI), sản phẩm hình ảnh/video đầu ra hoặc ảnh chụp Case Study rõ nét trên điện thoại (`usable_for_mobile_reel: true`). **TUYỆT ĐỐI KHÔNG ÉP DÙNG** cho các repo dòng lệnh/prompt/rút gọn token chỉ có bảng chữ tiếng Anh li ti trong README (cổng kiểm định sẽ chặn `[ILLEGIBLE_MOBILE_ILLUSTRATION]` → bắt buộc thay bằng Biểu đồ cột 3D `vutu3dBarChart` hoặc Đối chiếu Trước/Sau `vutuPromptAnatomy4Part`!).
>    - **Nhịp thở Chữ sạch xen kẽ Hình vẽ SVG:** Không nhồi hình vẽ SVG vào mọi cảnh! Giữ cảnh Hook mở đầu (`vutuHookStack`) và bảng 3 bước cài đặt chữ (`vutuChecklistCard`) thuần chữ to thoáng mắt; chỉ dùng băng chuyền hình vẽ `vutuFilmstripTimeline` cho quy trình dựng khung hình/video và dùng `vutuSvgFlowDiagram` tối đa `1` lần/clip cho cơ chế kỹ thuật.
> 6. **CTA Mở không giấu link (`vutuRepoSearchCta`):** Hiện rõ `repoSearch: "<owner/repo>"` cho người xem tự lên GitHub tìm tải miễn phí ngay + thuyết phục thả Like, bình luận và theo dõi `Misha AI` để được đề xuất thêm nhiều mẹo AI hữu ích (cấm bắt comment từ khóa nhận link!).

---

## 1. 8 Khóa Thiết Kế & Âm Thanh Cốt Lõi Của Kênh `Misha AI`

1. **Phương Pháp Dựng `pure_code_canvas` (`1080×1920 @ 30fps`, `H.264 High yuv420p + faststart`):**
   - Dựng 100% bằng HTML/CSS/SVG deterministic qua Chromium CDP đa luồng (`--workers 4`), không ghép B-roll lộn xộn từ mạng xã hội.
2. **Thẩm Mỹ "Sổ Tay Giấy Chấm Kem Neo-Brutalist Pastel":**
   - Nền giấy kem `#F2EDE2` phủ lưới chấm `26×26px` + 4 hình tròn góc pastel viền mực đen `2.5px`.
   - Thẻ thông tin `#FFFDF8` viền `#1A1A1A` dày `3px`, bóng cứng `7px 7px 0 #1A1A1A`, phối 4 màu pastel (`#F7DF4B`, `#B9AEFA`, `#98E4CC`, `#F6AFA2`) và điểm nhấn Serif nghiêng `[[oval:...]]` / pill nhấn `[[hl:...]]`.
3. **Vùng An Toàn Reels & Khung Chữ Editorial Viewfinder Góc Trên (`topViewfinder: true`, `hardsub: false`):**
   - Thanh thương hiệu `[ MISHA AI ] [ AI ]` + pill đếm bước `[ bước 1/5 ]` đặt tại `top: 158px`.
   - Ngay bên dưới header (`top: 224px`, hoàn toàn tránh vùng caption đáy của Facebook Reels!) là **Khung Chữ Editorial 4 Góc Đỏ (`┌ ... ┘`)** tự động chạy từng cụm 7 từ chữ Serif nghiêng kèm pill màu pastel bật nảy lò xo (`spring`) khớp từng tiếng đọc, giúp giải phóng không gian giữa màn hình cho hình vẽ vector động (trong khi đáy màn hình vẫn sạch 100% `hardsub: false`).
4. **Thư Viện Vẽ Hoạt Cảnh Sống Động `runtime/draw_kit.js` (Tích Hợp Kỹ Thuật Từ `lemomo-ai/lemo-opuscar`):**
   - Tích hợp vật lý lò xo có đàn hồi `DK.spring` & nén-giãn `DK.squash`, chuyển động thở/trôi liên tục cho 4 hình tròn góc + lưới chấm + thẻ 2.5D, **nét bút SVG vẽ dần `stroke-by-stroke`** (`DK.handArrow`, `DK.handCircle`, `DK.handCheckSvg`), **con trỏ chuột lướt & click tóe tia sáng** (`DK.cursorOverlay`), **pháo giấy hạt Neo-Brutalist** (`DK.confettiBurst`), **linh vật Misha Bot nháy mắt đậu trên mép cửa sổ** (`DK.mascotBot`) và **kho hình vẽ SVG động 30fps** (`DK.illust`: `"mic_wave"`, `"local_pc"`, `"video_dub"`, `"video_select_edit"`, `"scissors_token"`, `"ui_palette_magic"`).
   - **Quy tắc nhịp dựng cho AI Agent:** Không giữ 1 thẻ đứng yên 10 giây! Chia mỗi clip `48–55s` thành **`6 – 9` cảnh ngắn (`4.5–7s / cảnh`)**, kết hợp linh hoạt `vutuSvgFlowDiagram` (sơ đồ khối SVG tự vẽ mũi tên) và `vutuFilmstripTimeline` (băng chuyền khung hình trượt ngang + bộ đếm khung kiểu clip 109K view).
   - Rèm chuyển cảnh quét chéo Pastel (`transition: "wipe"`, `0.28s`, `skewX(-13deg)`) khớp với tiếng `whoosh` đặt gọn trong khoảng lặng `0.32s` giữa 2 cảnh.
5. **Giọng Đọc Creator Tự Nhiên 48 kHz + 4 Tiếng UI Foley (`0% BGM`, `-14.0 LUFS`):**
   - Mặc định dùng **`vieneu:Adam bựa`** (`temperature: 0.58`, `rate: "+14%"`, tùy chọn nữ `vieneu:Trúc Ly`) hoặc **nhân bản giọng nói thật của chủ kênh (`vieneu_clone:`)** từ đoạn ghi âm 8–15 giây qua `scripts/enroll_personal_voice.py`.
   - Không dùng nhạc nền (`0% BGM`), dẫn nhịp bằng 4 tiếng UI Foley ở `-27.5 dB` (`pop`, `whoosh`, `click`, `ding`) chuẩn hóa tổng thể đúng **`-14.0 LUFS`**.
6. **Bảng Phiên Âm Thông Minh Cho Thuật Ngữ Tiếng Anh (`pronunciation_map`):**
   - Trong `channel_profile.json`, các từ viết HOA toàn bộ (`"AI"`, `"MP4"`, `"UI"`, `"UX"`, `"WEB"`) được đối sánh **phân biệt hoa-thường** để `"AI"` đọc là `"A I"` mà không bao giờ làm hỏng chữ `"ai"` ("người nào") trong tiếng Việt; các thuật ngữ như `"GitHub": "Gít Hấp"`, `"repo": "rê pô"`, `"like": "lai"`, `"Agent": "ây dần"` được chuẩn hóa tự động, còn `"token"` giữ nguyên vì `VieNeu v3` phát âm tự nhiên chuẩn 100%.
7. **4 Dòng Nội Dung Chủ Lực (`Content Pillars`):**
   - **Pillar 1 (`45–56s` — Chủ lực):** Giới thiệu Repo GitHub AI / Công cụ AI miễn phí (`vutuHookStack` → `vutuRepoSkillCard` → `vutuRepoMediaShowcase` → `vutuChecklistCard` / `vutuPromptAnatomy4Part` → `vutuRepoSearchCta`).
   - **Pillar 2 (`65–90s`):** Series học AI từ số 0 có đánh số `Tập X` (`vutuSeriesDayIntro` → `vutuPromptAnatomy4Part` → `vutuChecklistCard` → `vutuRepoSearchCta`).
   - **Pillar 3 (`45–58s`):** Giải phẫu Case Study kênh AI & bài toán chi phí/doanh thu (`vutuHookStack` → `vutu3dBarChart` → `vutuRevenueCalc` → `vutuStepBootstrapper` → `vutuRepoSearchCta`).
   - **Pillar 4 (`40–55s`):** Bản tin AI đáng chú ý hôm nay (`vutuHookStack` → `vutuDailyNewsStack` → `vutuRepoSearchCta`).
8. **Kiểm Định Kép Bắt Buộc Cho AI Agent (7-Layer Audit + Whisper + Vision `read_file`):**
   - Không bao giờ xuất MP4 khi chưa đạt `PASS (Errors: 0, Warnings: 0)` từ `audit_and_validate.py --strict`, chưa kiểm tra phát âm và chưa mở xem tận mắt toàn bộ `qc/beat_audit_*.jpg` + `out/<slug>_thumb.jpg` bằng `read_file`.

---

## 1B. Ma Trận Quyết Định "Khi Nào Cần Hình Minh Họa — Khi Nào Không & Cách Xử Lý" Dành Cho AI Agent

Trước khi lên `episode.json`, AI Agent bắt buộc tra bảng này để chọn đúng chất liệu hình ảnh cho từng loại clip và từng cảnh:

| Loại Clip / Ngữ Cảnh | Có cần hình minh họa không? | Nguồn hình & Loại Cảnh Chuẩn Trong `episode.json` |
|---|---|---|
| **1. Phần mềm / Web App có GUI, Công cụ AI tạo Video / Ảnh / Giọng nói / Giao diện Web** *(vd: VoiceStudio, HyperFrames, UI UX Pro Max)* | **CÓ — Bắt buộc ở phần tính năng** | - Số sao GitHub: `vutuRepoSkillCard` (`<repo>_live.png`)<br>- Tính năng giao diện thật: `vutuRepoMediaShowcase` (`1–2` ảnh `<repo>_illust_*.png` hoặc `<repo>_homepage.png` đạt `usable_for_mobile_reel: true`).<br>- Nếu là công cụ dựng khung hình/video: dùng `vutuFilmstripTimeline` cho 3 bước dựng; nếu là phần mềm cài đặt thường: dùng `vutuChecklistCard` thuần chữ cho 3 bước cài! |
| **2. Repo CLI / System Prompt / Bộ Kỹ Năng `.md` / Công cụ Tối ưu Token** *(vd: Caveman giảm 43% token, bộ rule code, prompt pack)* | **KHÔNG chiếu ảnh README** *(chỉ giữ 1 ảnh số sao GitHub)* | - Giữ `vutuRepoSkillCard` chứng minh số sao.<br>- **BỎ `vutuRepoMediaShowcase`** (tránh chiếu ảnh chữ nhỏ li ti!).<br>- Minh họa hiệu quả bằng **Biểu đồ cột 3D (`vutu3dBarChart`)** + **Checklist 3 bước sạch (`vutuChecklistCard`)** + **Đối chiếu Trước/Sau (`vutuPromptAnatomy4Part`)** hoặc **Ô gõ chat (`vutuPromptBox`)**. |
| **3. Case Study Kênh YouTube / TikTok / Website Kiếm Tiền Thực Tế** *(vd: giải phẫu kênh hoạt hình AI)* | **CÓ ở nửa đầu — TẮT ở nửa sau** | - Nửa đầu (bằng chứng kênh/web): chạy `scripts/capture_web_showcase.py` chụp trang kênh/sản phẩm thật → chiếu trên `vutuRepoMediaShowcase` / `vutuStepBootstrapper`.<br>- Nửa sau (giải thích doanh thu & cách làm): tắt ảnh chụp, chuyển sang `vutu3dBarChart` + `vutuRevenueCalc` + `vutuStyleBentoGrid` thuần chữ sạch! |
| **4. Chủ đề Phong Cách Mỹ Thuật / Hoạt Hình / Kể Chuyện Trực Quan Không Có Web Chụp** *(vd: 40+ style vẽ màu nước, sách pop-up, truyện cho bé)* | **CÓ — Tạo ảnh minh họa chuyên biệt** | - Gọi subagent `image-generator` tạo `1–2` tấm ảnh minh họa `16:10` đúng phong cách đang giảng giải, lưu vào `assets/illust/` và trình chiếu trong khung `vutuRepoMediaShowcase` hoặc `vutuStepBootstrapper`. |
| **5. Mẹo Viết Prompt / Tư Duy Giao Việc Cho AI / So Sánh Claude vs ChatGPT / Bản Tin Nhanh** | **KHÔNG (`0%` ảnh ngoài, `0%` icon rườm rà)** | - Dựng `100%` bằng Kinetic Typography & UI Card sạch: `vutuHookStack` (không icon) → `vutuPainStrike` → `vutuPromptBox` / `vutuPromptAnatomy4Part` → `vutuChecklistCard`. Chữ to, tương phản cao giúp tốc độ đọc trên điện thoại nhanh gấp đôi! |

---

## 2. Quy Trình 7 Bước Dành Cho AI Agent Sản Xuất Trọn Gói 1 Tập `Misha AI`

Đọc kỹ [references/visual-scene-schema.md](./references/visual-scene-schema.md), [references/script-voice-playbook.md](./references/script-voice-playbook.md) và [references/lessons.md](./references/lessons.md) trước khi dựng:

```powershell
$SKILL_STUDIO = "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-studio"
$SKILL_SCRIPT = "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-scriptwriter"
$PROJ         = "$HOME\Downloads\misha-ai-projects\<slug>"

# Bước 1: Khởi tạo thư mục dự án chuẩn Misha AI
python "$SKILL_STUDIO\scripts\init_episode.py" <slug> --title "<Tiêu đề clip Reel>"

# Bước 2 (Tùy theo Ma Trận Mục 1B):
# - Nếu là Repo GitHub: chụp trang chủ số sao (<repo>_live.png) + tự động chấm điểm ảnh README/Homepage (<repo>_meta.json -> recommended_visual_strategy)
python "$SKILL_STUDIO\scripts\capture_github_repo.py" "$PROJ" "https://github.com/<owner>/<repo>"
# - Nếu là Web App / Kênh Case Study ngoài GitHub: chụp ảnh trình duyệt Retina 2x sạch banner
# python "$SKILL_STUDIO\scripts\capture_web_showcase.py" "$PROJ" "https://<trang_web_hoac_kenh>" --slug "<ten_ngan>"
# -> NGAY SAU ĐÓ: Mở <repo>_meta.json + gọi read_file xem ảnh. Nếu ảnh đạt chuẩn giao diện thật (Nhóm 1/3) mới dùng vutuRepoMediaShowcase; nếu là bảng chữ nhỏ li ti hoặc repo CLI/token (Nhóm 2) thì BỎ QUA vutuRepoMediaShowcase, dùng vutu3dBarChart + vutuPromptAnatomy4Part!

# Bước 3: Viết kịch bản nói 4 phần vào $PROJ\script_misha_ai.md và kiểm định đạt PASS (>= 95/100, 0 Errors)
python "$SKILL_SCRIPT\scripts\audit_vutu_script.py" "$PROJ\script_misha_ai.md" --archetype tool_demo

# Bước 4: Chuyển 100% lời đọc đã PASS vào $PROJ\episode.json (đúng schema 18 cảnh trong references/visual-scene-schema.md)

# Bước 5: Tổng hợp giọng đọc GPU 48 kHz + 4 tiếng UI Foley @ -14.0 LUFS (0% BGM)
python "$SKILL_STUDIO\scripts\synth_audio.py" "$PROJ"
# -> Nếu kịch bản có tên công cụ tiếng Anh mới lạ, chạy faster-whisper kiểm tra master_audio.wav; nếu phát âm chưa tròn, bổ sung vào channel_profile.json -> pronunciation_map và chạy lại synth_audio.py.

# Bước 6: Chạy Cổng Chặn Cứng 7 Lớp + Xuất Ảnh Bìa 1080×1920 -> BẮT BUỘC mở xem bằng read_file!
python "$SKILL_STUDIO\scripts\audit_and_validate.py" "$PROJ" --strict
python "$SKILL_STUDIO\scripts\render.py" thumb "$PROJ"

# Bước 7: Kết xuất video MP4 1080×1920 @ 30fps (yuv420p + faststart) với cờ --force để xóa sạch cache cũ
python "$SKILL_STUDIO\scripts\render.py" video "$PROJ" --workers 4 --force
```

*(Tùy chọn cá nhân hóa giọng thật của chủ kênh bất cứ lúc nào: chạy `python "$SKILL_STUDIO\scripts\enroll_personal_voice.py" "<file_ghi_am_8_den_15s.wav>"`)*

---

## 3. Công Thức Bàn Giao Kèm Caption Facebook Reels Mở Chuẩn `Misha AI`

Khi gửi link file MP4 và ảnh bìa cho người dùng, AI Agent luôn đính kèm Caption đăng Facebook Reels theo cấu trúc mở không giấu link:
1. **Dòng 1 (Hook + Số sao GitHub):** Nêu thẳng nỗi đau + tên repo mã nguồn mở kèm số sao thực tế (`👇`).
2. **Thân bài (`1. 2. 3.` dễ Lưu bài):** Tóm tắt 2 giá trị nổi bật nhất + mục `3. Tìm tải miễn phí trực tiếp trên GitHub theo tên repo: <owner/repo>`.
3. **Dòng thuyết phục tương tác đề xuất:** `👍 Nếu thấy hữu ích, bạn thả giúp mình 1 Like, để lại bình luận và theo dõi Misha AI để được đề xuất thêm nhiều mẹo & công cụ AI hay nhé!`
4. **5 Hashtag chuẩn ngách:** `#mishaai #ai #github #<hashtag_repo> #congcuai` *(tuyệt đối cấm `#fyp`, `#viral`, `#foryou`)*.

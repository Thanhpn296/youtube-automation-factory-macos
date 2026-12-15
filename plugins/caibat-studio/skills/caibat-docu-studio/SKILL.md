---
name: caibat-docu-studio
description: >-
  Sản xuất video tài liệu kinh doanh / bóc tách thương trường tiếng Việt theo đúng phong cách kênh
  "Cái Bát 5.0" (@cáibát5.0) chuẩn 2026 (v6.7) — mở đầu đa chất liệu chuẩn phim tài liệu @cáibát5.0 gốc
  (caibatColdOpen cắt nhanh 2,5–4,2s/nhịp đan xen 6 chất liệu tràn khung 1080p, nối thẳng vào MacBook studio nắng xiên
  laptopShowcase + bìa popCurve chapterBumper + cú máy ● REC khởi hành), cơ chế NÓI TỚI ĐÂU BẬT TỚI ĐÓ KHÔNG LỘ TRƯỚC
  (Zero-Spoiler Speak-To-Reveal: ẩn 100% các thẻ/cột/dòng bảng/cột biểu đồ/lát bánh/điểm ghim chưa được giọng đọc nhắc tới,
  cấm hiện mờ hay liệt kê sẵn), kết hợp Vision khóa tâm mặt chống cắt mặt ở mép khung và nhịp dựng không tua lặp boomerang.
---

# caibat-docu-studio v6.7 — Studio Đạo Diễn Mở Đầu Đa Chất Liệu, Chống Lộ Trước Nội Dung & Vision Nguồn Chuẩn "Cái Bát 5.0" (`@cáibát5.0`)

Skill sản xuất trọn gói video `1920×1080 @ 30fps`, được hiệu chuẩn từ **45 phút / 938 khung hình giải phẫu gốc + 34.450 từ kịch bản nguyên văn trên kênh `@cáibát5.0`** (*Shark Phú & Sunhouse*, *Viễn Thông A*, *Tiki*, *Bách Hóa Xanh 2026*, *Siêu thị Metro*, *30Shine*, *Tiệm mắt kính*, *Vinaxuki*, *Thế Giới Di Động*, *Thầy dạy làm giàu*).

---

## Triết Lý Cốt Lõi: Agent Là Đạo Diễn Phim Tài Liệu Linh Hoạt — Không Phải Máy Chạy Script Rập Khuôn

> **ĐỌC BẮT BUỘC TRƯỚC KHI BẮT ĐẦU MỖI DỰ ÁN:** [references/visual-directing-playbook.md](./references/visual-directing-playbook.md)

Các file Python trong `scripts/` chỉ là **công cụ hỗ trợ tải/cắt/dựng và lưới bảo hiểm kỹ thuật cuối cùng** — chúng **không bao giờ thay thế óc phán đoán biên tập của Agent**. Mỗi tập phim có bối cảnh thời đại, ngành hàng, loại bằng chứng và nhịp cảm xúc hoàn toàn khác nhau, vì vậy Agent bắt buộc vận hành với **4 nguyên tắc đạo diễn linh hoạt**:

1. **Mỗi Khung Hình Phải Mang Lại Giá Trị Thật Cho Người Nghe (Cấm Hình Lấp Chỗ Trống):**
   - Trước khi chọn bất kỳ clip B-roll, bức ảnh hay loại cảnh nào, phải trả lời: *"Ở giây này người nghe nhận thêm được giá trị gì từ màn hình?"* — một bằng chứng thực tế mắt thấy tai nghe, không khí lịch sử của thập niên đó, một bảng bóc tách giúp nhẩm ngay phép tính tiền tỷ, hay một thẻ nhấn câu luận điểm đắt giá.
   - Tuyệt đối không dùng ảnh/video "cho có" chỉ vì trùng tên thương hiệu (ví dụ: cấm lấy cảnh MC ngồi đọc tin vô hồn trong trường quay, cấm chiếu cảnh mặt tiền quán lung linh khi lời thoại đang phân tích lỗ vận hành hoặc dây chuyền nguyên liệu).
2. **Kịch Bản Quyết Định Chiến Lược Săn Nguồn (Săn Đa Vòng & Ứng Biến Thông Minh):**
   - Không chạy 1 câu lệnh tìm kiếm chung chung rồi có gì xài nấy. Agent phải đọc toàn bộ kịch bản nói để lập **Bản Đồ Thế Giới Chất Liệu (`visual_plan.md`)** riêng cho tập đó (6–10 lát cắt chất liệu cụ thể), chủ động soi mắt kết quả, gạt bỏ nguồn yếu/rác và **mở thêm các vòng săn chuyên biệt** cho tới khi mọi hồi trong kịch bản đều có chất liệu giàu sức nặng.
   - Khi gặp "ca khó" (nhà sáng lập kín tiếng không có ảnh, sự kiện thập niên 70–80 ít video, thương vụ đàm phán kín, câu nói ẩn dụ), Agent phải **linh hoạt xoay chuyển ngôn ngữ hình ảnh** theo đúng hướng dẫn tại Mục 4 của [visual-directing-playbook.md](./references/visual-directing-playbook.md) thay vì lấy nguồn sai hoặc lặp lại nguồn cũ.
3. **Chống Lặp Tự Nhiên Theo Sự Tiến Hóa Của Câu Chuyện:**
   - Cùng kể về một doanh nghiệp suốt 12–15 phút, hình ảnh phải **tiến hóa theo từng chặng của câu chuyện**: *Trailer mở màn (dùng xong cất hẳn, không phát lại ở Hồi 1)* → *Vùng nguyên liệu / phố xưa / xưởng gốc* → *Đám đông bùng nổ* → *Hiện trường cú vấp / xung đột hành vi* → *Mô hình tái cấu trúc mới* → *Bàn cờ đối thủ trực diện*.
4. **Mở Đầu Chuẩn `@cáibát5.0` Đa Chất Liệu (`caibatColdOpen`) & Nhịp Thân Bài Không Rập Khuôn / Không Tua Lặp:**
   - **Phút mở đầu (`0:00 – 1:10`) — Cấm 2 thái cực sai lầm:** Tuyệt đối **KHÔNG** đắp 3–4 clip B-roll YouTube dài 12–19s không khớp ẩn dụ có banner đen dày dưới đáy, và cũng tuyệt đối **KHÔNG** trải 1 phút đồng hồ trên các thẻ hộp trắng vẽ vector nhỏ (`storyCanvas` `warmPaper`) gây nhạt nhòa như slide PowerPoint!
   - **Ngữ pháp mở đầu thật của `@cáibát5.0` (*Shark Phú*, *Bách Hóa Xanh 2026*, *Tiki*, *Viễn Thông A*, *TGDĐ*):**
     1. `0:00 – 0:55`: Dùng **`caibatColdOpen`** chớp trắng `0,18s` rồi cắt nhanh **12–15 nhịp (`2,5–4,2 giây/nhịp`)** luân phiên **6 chất liệu tràn khung `1920×1080`** (cấm quá 2 nhịp cùng chất liệu liên tiếp): *(i)* `recShot` — ảnh/clip thật ngắn 2,5–4s của đúng thương hiệu/nhà máy/nhà sáng lập tràn khung `● REC` không đè hộp chữ đen đáy, điểm xuyết pill số liệu đỏ bật giữa màn hình kèm làm mờ nhẹ nền (`metricPill`); *(ii)* `blurComposite` — ảnh thật làm mờ tràn nền (`blur 18px`) + đồ họa vector không viền hộp + ảnh Polaroid thật bật nối tiếp; *(iii)* `darkMetric` — sân khấu lưới xanh đậm + dãy cột 3D cam-đỏ tăng vọt; *(iv)* `marketReport` — bảng thị phần biểu đồ Donut khoanh oval đỏ; *(v)* `ledgerSnap` — sổ cái nghiêng đóng khung số liệu kiểm toán / cắt báo `CafeF`/`VnExpress`; *(vi)* `typewriterStamp` — gõ mốc năm bước ngoặt (`"Cuối năm 2026"`).
     2. `~0:55` (*"Hãy cùng tôi bóc tách..."*): Mở **`laptopShowcase`** (MacBook 3D trên bàn studio nắng xiên chiếu hình biểu tượng thương hiệu).
     3. `~1:00` (Câu tiêu đề tập): **`chapterBumper`** (`style: "popCurve"` xanh hoàng gia – cam vòng cung tương phản mạnh).
     4. `~1:07` (*"Rồi, bắt đầu cùng tôi luôn các sếp ơi!"*): Cú cắt **`recFootage` `2–3s` cận mặt nhà sáng lập `● REC`** đầy năng lượng trước khi vào Hồi 1 (tránh đặt 2 `chapterBumper` tối liền kề nhau!).
   - **Nhịp dựng thân bài tự nhiên, có hơi thở:** Luân phiên linh hoạt 3 ngữ pháp (cấm xếp `>= 3` cảnh hộp `storyCanvas` liên tiếp): *(a)* 1 câu dài nhiều nghịch lý chia thành **2–4 nhịp hình**; *(b)* 3–5 câu giải phẫu quy trình/cấu trúc diễn ra liền mạch trên **1 bảng vẽ sống (`storyCanvas` có `bgPhoto` làm mờ / `blueprint` / `darkStage` hoặc `diagramFlow`)**; *(c)* cảnh B-roll thực địa cắt gọn **4–7,5 giây** (`<= độ dài thật của clip`, cấm giữ 1 video 8s cho cảnh 15–20s).
5. **Luật Sắt "Nói Tới Đâu Mới Hiện Tới Đó" — Tuyệt Đối Cấm Liệt Kê Sẵn Hay Hiện Mờ Trước (`Zero-Spoiler Speak-To-Reveal`):**
   - Trong mọi cảnh có từ 2 mục dữ liệu trở lên (`storyCanvas` `progressiveFlow`/`anatomyBoard`, `darkChart` `bars`, `priceTable` `rows`, `pieSplit` `slices`, `editorialSplit` `bullets`, `pinMap` `pins`, `diagramFlow` `items`, `caibatColdOpen` `marketReport`/`auditTable`):
     - **Tuyệt đối CẤM** dàn sẵn toàn bộ các cột/dòng/thẻ lên màn hình từ đầu cảnh, và **tuyệt đối CẤM** để các mục tương lai hiện mờ (`opacity: 0.12 – 0.20`) làm khán giả đọc trước nội dung sắp nói!
     - Mọi mục chưa được giọng đọc nhắc tới bắt buộc ẩn 100% (`display: none` hoặc `opacity: 0; visibility: hidden`), và **mỗi mục thứ `2..N` bắt buộc gắn thuộc tính `"at": "sXX.Y:từ_khóa"`** khớp đúng từ khóa mà giọng đọc cất lên ý đó (`audit_script.py` chặn lỗi `[MISSING_SPEAK_TO_REVEAL_CUES]` và Playwright trong `audit_content.py` chặn cứng lỗi `[PRE_REVEALED_SPOILER]`).
6. **Xử Lý Vision Cho Mọi Nguồn Hình & Video (`vision_sources.py`):**
   - Mọi ảnh trong `assets/media/` và B-roll trong `assets/broll/` bắt buộc chạy qua `scripts/vision_sources.py` để phát hiện khuôn mặt, khóa tâm `object-position` (`focalX%`, `focalY%`), loại bỏ cảnh talkshow 2 người ngồi tạt 2 biên (`wide_split_two_shot`) khỏi khung hẹp `4:3`/`1:1` (gây cắt đôi mặt ở mép khung!), và bắt buộc Agent soi mắt `qc/vision_sources_sheet.jpg` trước khi dựng.

---

## Bản Đồ Tài Liệu & Công Cụ Trong Skill

| Đường dẫn | Vai trò |
|---|---|
| **[references/visual-directing-playbook.md](./references/visual-directing-playbook.md)** | **CẨM NANG ĐẠO DIỄN TRUNG TÂM (v6.4):** Tư duy chọn nguồn có giá trị theo 4 dạng đề tài, chiến thuật săn nguồn đa vòng, 5 cách ứng biến khi khuyết tư liệu, nghệ thuật chọn hiệu ứng/chuyển cảnh và nghi thức đạo diễn tự duyệt bản dựng |
| [references/script-voice-playbook.md](./references/script-voice-playbook.md) | Hệ thống cấu trúc & giọng văn kịch bản điều tra `@cáibát5.0` (khi tự viết kịch bản hoặc khi nhận `spoken_script.txt` từ `caibat-scriptwriter`) |
| [references/scene-schema.md](./references/scene-schema.md) | Đặc tả JSON `episode.json` cho **27 loại cảnh** & hệ thống nhúng video 30fps đa cảnh (`video`, `bgVideo`, `heroVideo`, `insetVideo`, `keepAudio`, `sourceTag`) |
| [references/forensics-caibat5.md](./references/forensics-caibat5.md) | Hồ sơ đo đạc nhịp hình, bố cục, mật độ B-roll và Thumbnail từ kênh gốc `@cáibát5.0` |
| [references/lessons.md](./references/lessons.md) | Nhật ký kinh nghiệm thực chiến tích lũy qua các tập đã sản xuất |
| `runtime/` | Engine HTML/CSS/Canvas/SVG render 27 loại cảnh, phát chuỗi khung B-roll 30fps mượt và giao diện xem thử |
| `scripts/init_episode.py` | Khởi tạo thư mục dự án tại `~/Downloads/caibat-videos/<slug>` |
| `scripts/research_videos.py` | Trợ lý trinh sát video đa kênh (Bing Web Videos + YouTube báo đài/thương hiệu + `.mp4` nhúng báo Việt, hỗ trợ `--top 22..28 --max-per-channel 2..3`), xuất bảng soi 3 mốc thời gian `research_preview_sheet.jpg` + mốc lời thoại `research_report.md` |
| `scripts/harvest_broll.py` | Trợ lý cắt & chuẩn hóa B-roll `1080p30` theo kế hoạch `video_sources.json` (`--plan`, hỗ trợ `--append` bồi đắp nguồn qua nhiều vòng săn, tự crop phụ đề đáy `winocr` & giữ âm gốc 48 kHz khi `keepAudio: true`) |
| `scripts/harvest_sources.py` | Trợ lý bóc ảnh gốc HD trên CDN báo Việt + Bing `imagesize-large`, gắn nhãn độ nét `[HD]` và cảnh báo chữ rác `[TEXT:Nw!]` trên `candidates_sheet.jpg` |
| `scripts/fetch_media.py` & `vision_sources.py` & `prepare_clips.py` | Chuẩn hóa ảnh HD, chạy OpenCV Vision nhận diện mặt khóa tâm `focalX/focalY` (`vision_manifest.js` + `qc/vision_sources_sheet.jpg`), và trích khung B-roll 30fps căn theo tâm Vision (không tua ngược boomerang) |
| `scripts/synth_audio.py` & `vieneu_worker.py` | Lồng tiếng GPU 48 kHz `VieNeu-TTS v3 Turbo` (`vieneu:Adam`), trộn âm thanh gốc `keepAudio: true`, nhạc nền 88 BPM tự nén và Foley thật |
| `scripts/audit_script.py` & `audit_content.py` & `validate.py` | Lưới bảo hiểm kỹ thuật cuối cùng: kiểm tra khớp chữ–thoại 6 lớp, quét OCR ảnh/video, kiểm tra độ nét HD `>= 1200px` cho cảnh tràn khung và chặn lặp nguồn đoạn đầu / toàn tập |
| `scripts/build.py` & `render.py` | Xuất bảng ảnh đối chiếu QC (`beat_audit_*.jpg`, `auto_*.jpg`), Thumbnail YouTube `1280×720` và render MP4 `1080p30` đa luồng (`CRF 17`) |

---

## Quy Trình Đạo Diễn Linh Hoạt 6 Pha (Chuẩn v6.4)

### Pha 1 · Nhận / Viết Kịch Bản Nói & Thiết Kế "Bản Đồ Thế Giới Hình Ảnh" (`visual_plan.md`)
1. Nếu người dùng tách riêng khâu kịch bản, nhận file kịch bản nói thuần túy từ skill **`caibat-scriptwriter`** (hoặc nghiên cứu dữ kiện thật bằng `search_web` và viết theo [script-voice-playbook.md](./references/script-voice-playbook.md)).
2. Khởi tạo thư mục dự án:
   ```powershell
   python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\init_episode.py <slug> --title "<Tiêu đề>"
   ```
3. **Đọc kỹ kịch bản từ đầu tới cuối với con mắt đạo diễn** (theo [visual-directing-playbook.md](./references/visual-directing-playbook.md)) và phác thảo nhanh **`visual_plan.md`** ngay trong thư mục dự án, xác định rõ:
   - Tập phim này thuộc tông nào (lịch sử đế chế, điều tra tài chính/pháp lý, giải phẫu giá vốn vi mô, hay bóc phốt tâm lý)?
   - **6 – 10 Thế Giới Chất Liệu riêng biệt** cần đi săn tương ứng với từng hồi (tránh gộp chung thành 1–2 từ khóa thương hiệu đơn điệu).
   - Những điểm rơi nào cần **soundbite giọng thật (`keepAudio: true`)**, điểm rơi nào cần **tư liệu thời đại / nhà máy thực địa**, điểm rơi nào cần **bàn mổ đồ họa số liệu**, điểm rơi nào cần **thẻ câu luận điểm chính (`statementCard`)**.

### Pha 2 · Đi Săn & Tuyển Chọn Chất Liệu Đa Vòng Có Phản Biện (Video Nguồn & Ảnh Tư Liệu HD)
1. **Vòng trinh sát rộng theo các Thế Giới Chất Liệu đã vạch ra:**
   ```powershell
   python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\research_videos.py <project_dir> --brands "<Thương hiệu>" --queries "<Thế giới chất liệu 1>" "<Thế giới chất liệu 2>" "<Thế giới chất liệu 3>" ... --top 24 --max-per-channel 2
   python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\harvest_sources.py <project_dir> --queries "<Truy vấn ảnh 1>" "<Truy vấn ảnh 2>" ... --max 40
   ```
2. **Đạo diễn soi mắt & săn bù vòng 2 (Bước quyết định chất lượng!):**
   - Mở `assets/broll/research_preview_sheet.jpg`, `research_report.md` và `assets/harvest/candidates_sheet.jpg` bằng `read_file`.
   - Loại thẳng tay các đoạn MC ngồi đọc tin trong trường quay, vlog rác, ảnh nhầm thương hiệu, ảnh/video dính banner quảng cáo rối mắt.
   - Kiểm tra xem trong 6–10 Thế Giới Chất Liệu của `visual_plan.md` còn mảng nào thiếu hoặc yếu không → **chủ động đổi góc truy vấn** (tìm đài truyền hình địa phương, phim tư liệu thập niên đó, dây chuyền ngành, khu trung tâm thương mại, họp báo, phóng sự đối thủ) để săn bù cho tới khi có đủ **`20 – 28` phân đoạn video thực địa đắt giá từ nhiều nguồn khác nhau** và **`30 – 40` ảnh báo chí/tư liệu HD sạch**.
3. **Cắt B-roll theo kế hoạch `video_sources.json` & duyệt mắt `broll_sheet.jpg`:**
   ```powershell
   python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\harvest_broll.py <project_dir> --plan <project_dir>\video_sources.json
   ```
   Mở `assets/broll/broll_sheet.jpg` (`START -> MID -> END`) bằng `read_file`: nếu bất kỳ clip nào cắt trúng đoạn MC trường quay hoặc cảnh chuyển xấu, dời mốc `start`–`end` vào đúng cảnh thực địa rồi cắt bổ sung (`--append`) ngay.

### Pha 3 · Dàn Dựng Đường Hình & Phối Hiệu Ứng Theo Ngữ Cảnh (`episode.json`)
Đọc [visual-directing-playbook.md](./references/visual-directing-playbook.md) và [scene-schema.md](./references/scene-schema.md) để biên tập `episode.json`:
- Nếu có kịch bản gốc từ `caibat-scriptwriter`, giữ **nguyên văn 100% lời thoại** khi phân cảnh vào `narration[]` (kèm phiên âm `say` chuẩn cho từ nước ngoài/viết tắt).
- **Chọn đúng loại cảnh & hiệu ứng cho từng ý thoại:**
  - Mở màn `kineticHook` chọn đúng nhịp (`recHero`, `counterCrash`, `crisisStamp`, `splitClash`, `triptych`) khớp bản chất xung đột của câu chuyện; các clip đã dùng làm "trailer" mở màn thì **cất hẳn, không phát lại ở Hồi 1**.
  - Các đoạn kể chuyện đời thực / lịch sử / hành vi khách hàng: ưu tiên B-roll thực địa toàn khung `recFootage` hoặc `rapidMontage` 2–3 góc máy cùng bối cảnh (thanh lower-third gọn dưới đáy, không che mặt người).
  - Các đoạn câu hỏi trung tâm, bẻ lái Domino, trích lời khách hàng, ẩn dụ hoặc chốt bài học: hiển thị câu luận điểm sắc gọn bằng `statementCard` (`center` / `portrait` / `quoteStyle`) hoặc `typewriterBeat` (tuyệt đối không nhặt danh từ lẻ ghép `photoCollage` rời rạc; `photoCollage` chỉ dùng `<= 1–2` lần khi so sánh 3 phần tử cùng một tập hợp đồng nhất).
  - Các đoạn giải phẫu P&L, cổ phần M&A, chuỗi cung ứng và bàn cân ngành: hình hóa rõ ràng bằng `editorialSplit` (bật `bullets` theo nhịp `at`), `pieSplit`, `darkChart` (`transition: "zoom"`), `verticalChain`, `pinMap`, `vsPhotoDuel`, `priceTable`, `newsCard`.
  - Mọi con số, nhãn chữ, tên thương hiệu và URL trên màn hình phải khớp trung thực với câu thoại đang phát và `sources[]`.

### Pha 4 · Lồng Tiếng GPU `vieneu:Adam` 48 kHz & Chạy Lưới Bảo Hiểm Kỹ Thuật
```powershell
python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\build.py <project_dir> --qc-only --every 4.0
python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\audit_content.py <project_dir> --strict-warnings
```
Xác nhận `validate.py`, `audit_script.py` và `audit_content.py --strict-warnings` đạt `0 Errors, 0 Warnings`.

### Pha 5 · Đạo Diễn Tự Xem Lại & Tinh Chỉnh Bằng Mắt (`beat_audit_*.jpg` + Thumbnail)
Mở **toàn bộ `qc/beat_audit_*.jpg`** và `out/<slug>_thumb.jpg` bằng `read_file`, tự phản biện với góc nhìn của một khán giả khó tính:
- 3 phút đầu có lôi cuốn, biến hóa chất liệu liên tục và không lặp cảnh nào không?
- Có khung hình nào chưa "đắt", lệch tông cảm xúc, khoanh chữ `[[oval:...]]` bị gãy dòng, hay ảnh tĩnh bị mờ cần thay bằng tư liệu sắc sảo hơn không?
Nếu thấy bất kỳ điểm nào có thể làm hay hơn cho người xem — **chỉnh ngay trước khi render**, dù công cụ kiểm tra code đã báo `PASS`.

### Pha 6 · Xuất Video `1080p30` Hoàn Chỉnh & Đúc Kết Kinh Nghiệm
```powershell
python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-docu-studio\scripts\render.py video <project_dir> --workers 10
```
Kiểm tra lại thông số stream bằng `ffprobe` (`1920×1080`, `30fps`, `h264`, `48000 Hz aac`), bàn giao đầy đủ link `file:///` và ghi lại kinh nghiệm đạo diễn mới (nếu có) vào [references/lessons.md](./references/lessons.md).

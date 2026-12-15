---
name: canvas-explainer
description: Sản xuất video giải thích công nghệ tiếng Việt theo phong cách kênh "Đất" (nền tối #101116, infinite canvas pan/zoom, logo hãng thật + nhân vật minh họa viền nâu, chữ trần đúng nhịp lời đọc, 0% nhạc nền) — từ chủ đề → nghiên cứu nguồn cấp 1 → kịch bản nghịch lý → giọng đọc có timestamp từng từ → dựng cảnh bằng code (engine HTML deterministic) → tự QC bằng mắt so với bản gốc → render MP4 1080p30. Dùng khi người dùng muốn "làm video giống kênh Đất", "video giải thích kiểu canvas tối", "làm clip nội dung và trình bày tương tự video Rust", hoặc đưa chủ đề công nghệ và muốn ra video explainer.
---

# canvas-explainer — video explainer kiểu "Đất" (dark infinite canvas)

Skill đóng gói từ việc giải phẫu video `P3MHiFP52rY` (*Vì Sao Phần Mềm Nào Bây Giờ Cũng Được Viết Lại Bằng Rust?*,
129k view) bằng `rea-video` + soi từng khung hình. Mọi thông số đo được nằm trong `references/`.

**Bản chất phong cách (thuộc lòng trước khi làm):**
1. Không cắt cảnh — một tấm canvas khổng lồ, camera lia/zoom giữa các "khu" ý tưởng đặt cạnh nhau; thỉnh thoảng zoom-out ôn lại.
2. Danh từ = **logo hãng thật** trong ô tối bo góc; khái niệm trừu tượng = **đạo cụ vật lý** (cán cân, cổng barie, xe đua đâm tường, người quét rác, ô nhớ) do **dàn nhân vật minh họa cố định** thực hiện.
3. Chữ trên màn hình chỉ 1–4 từ, không khung, hiện đúng lúc giọng đọc nói; số liệu lớn màu vàng kèm dòng trích nguồn nhỏ.
4. Một sự kiện hình ảnh mỗi 2–4 giây (thêm dòng, nối dây, đổi màu ô, con trỏ click, xe chạy…), không slide tĩnh.
5. Giọng nam tiếng Việt điềm tĩnh ~223 âm tiết/phút, không nhạc nền, không phụ đề cứng.
6. Kịch bản luôn mở bằng **nghịch lý**, có bằng chứng tên tuổi thật, có ~20% phản biện tỉnh táo, kết bằng nâng tầm + gọi lại đạo cụ mở đầu.

## Thư mục skill
| Đường dẫn | Nội dung |
|---|---|
| `engine/engine.js` | Engine canvas deterministic: `S.add`, `el.show/hide/to/dim/pulse/shake/at`, `S.wire` (dây cong vẽ dần), `S.cam` + `S.drift` (camera), `Explainer.Timing` (neo theo câu/từ) |
| `engine/components.js` | Thư viện thành phần Gen-1 & Gen-2 đầy đủ: `C.tile, logo, art, chip, card/listRow, cells, code (highlight+bracket), errorPanel, errorPill, scale, gate, bricks, robot, monitor, chart, waffle, blocks, braces, zone, vs, token, xBadge, checkBadge, cursor, icon(...), conveyor, label, title, bigNumber, source, concept, layerStack, barChart, vBarChart, terminal, meters, checklist, statCard, numberedCard, quoteCard (myth strikethrough), speechBubble, queueTube, stamp, datePill, portrait, outro` |
| `engine/style.css` | Bảng màu + font (Be Vietnam Pro, JetBrains Mono, Lora Italic) + 2 theme: `'grid'` (Rust) & `'spotlight'` (Dec 2026) |
| `engine/assets/logos/` | ~110 logo SVG (devicon + simple-icons `si_*.svg`). Thiếu logo → tải `https://cdn.simpleicons.org/<slug>` hoặc devicon |
| `engine/assets/characters/` | Dàn nhân vật & đạo cụ PNG nền trong: `dev_neutral, dev_happy, dev_stressed, dev_green, crowd_dev_blue, engineer_hardhat, janitor_broom, hacker_hood, f1_car, cardboard_box, magnifier, pencil, coins, calendar, book_open, rocket, ship, airplane, phone, laptop, lock, lightbulb` |
| `scripts/new_project.py` | Tạo project tự chứa (copy engine) tại `~/Downloads/canvas-explainer/<slug>` |
| `scripts/tts.py` | `script.json` → `voice.wav` + `timing.js` (timestamp từng từ, edge-tts) |
| `scripts/render.py` | `qc` (chụp khung hình + đặt cạnh bản gốc), `auto-qc` (lưới khung hình mỗi N giây), `video` (render song song + ghép tiếng), `thumb` (xuất thumbnail YouTube 1280×720 từ `thumb.html`) |
| `scripts/key_assets.py` | Tách nền magenta của ảnh minh họa mới → PNG trong suốt |
| `references/style-guide.md` | Màu, font, chuyển động, âm thanh, cấu trúc — số đo thật |
| `references/visual-grammar.md` | 13 mẫu "beat" của video gốc + công thức code (P1…P13) |
| `references/script-formula.md` | Kiểm tra chủ đề, hồ sơ nguồn, tỷ lệ cấu trúc, văn phong, viết cho TTS |
| `references/genre-playbooks.md` | 5 thể loại video (Nghịch lý, System Design, DevTool, Kinh tế/Giải ảo, Chân dung) + 5 nguyên tắc motion & 5 bệnh AI cần cấm từ chính tác giả kênh Đất |
| `references/lessons.md` | Nhật ký tự tiến hóa: ghi lại mọi góp ý người dùng đã sửa sau từng clip |
| `references/frames/` | Khung hình gốc tham chiếu để so sánh |
| `examples/git-anh-chup/` | Dự án mẫu Gen-2 Spotlight đầy đủ (`script.json`, `sources.md`, `beats.md`, `scene.js`, `thumb.html`) — ưu tiên copy mẫu này |
| `examples/redis-mot-luong/` | Dự án mẫu Gen-1 Grid (`script.json`, `sources.md`, `beats.md`, `scene.js`) |

Python: dùng `python` hệ thống (đã có playwright, edge-tts, Pillow). Chrome tại `C:\Program Files\Google\Chrome\Application\chrome.exe`.

## Quy trình (6 cổng — không bỏ cổng nào)

### Cổng 0 · Chốt chủ đề, thể loại & thời lượng
Hỏi (nếu người dùng chưa nói): chủ đề, thời lượng (mặc định 2–3 phút cho thử, 12–16 phút cho bản đầy đủ), theme (`spotlight` Gen-2 mặc định / `grid` Gen-1), giọng (`vi-VN-NamMinhNeural` mặc định / `vi-VN-HoaiMyNeural` / file thu âm thật).
Chọn đúng 1 trong 5 thể loại trong `references/genre-playbooks.md` và đọc `references/lessons.md` để không lặp lỗi cũ. Với thể loại Nghịch lý/Giải ảo, chạy bài kiểm tra nghịch lý trong `references/script-formula.md` §0.

### Cổng 1 · Hồ sơ nguồn (`sources.md`)
Dùng `search_web` (và đọc trang gốc) tìm ≥ 3 tầng nguồn: paper/báo cáo, engineering blog, docs/release notes, hiện vật thật (code/lỗi compiler chạy được). Mỗi con số/năm/tên lên hình hoặc lên tiếng phải có một dòng `claim | số | URL | trích | ngày kiểm`. Không có nguồn → cắt.

### Cổng 2 · Kịch bản (`script.json`)
`python scripts/new_project.py <slug>` rồi viết `script.json` theo `references/script-formula.md` (tỷ lệ 7/43/7/21/21, câu 15–35 âm tiết, mỗi câu có danh từ vẽ được, dùng `say` khi cần đọc khác chữ hiển thị). Tự chấm checklist Editorial Gate. Cho người dùng duyệt kịch bản trước khi dựng nếu video > 3 phút.

### Cổng 3 · Kinh thánh ẩn dụ + bảng beat (`beats.md`)
Trước khi viết code:
1. Chốt **2–3 ẩn dụ vật lý + 1 đạo cụ xương sống** (xuất hiện đầu, quay lại cuối) và **dàn nhân vật** (lấy từ `assets/characters`).
2. Bản đồ canvas: mỗi khu ý tưởng một toạ độ (cách nhau ~2 400–3 000 px), đường đi camera.
3. Bảng beat: `câu id | mẫu P# (visual-grammar) | vật thể lên hình | từ kích hoạt | toạ độ`. Kiểm tra mật độ ≥ 1 sự kiện / 4 s.
Thiếu nhân vật/đạo cụ → gọi subagent `image-generator` với prompt style ở mục "Thêm tài sản" bên dưới, rồi `key_assets.py`.

### Cổng 4 · Giọng đọc trước, hình sau
`python scripts/tts.py <project>` — tự động cắt sạch khoảng lặng thừa đầu/cuối của Edge TTS (`trim_silence`) để giữ đúng nhịp thở kênh Đất (`0.28–0.35s` giữa câu, `~0.55s` giữa mục, **cấm khoảng chết > 0.7s**), và in ra tốc độ âm tiết/phút (mục tiêu `215–235` với `rate: "+0%"`). Câu lỗi mạng tự thử lại; nếu báo "estimated word timing" thì mốc từ là ước lượng — vẫn dùng được, kiểm lại ở QC.
Thu âm thật: đặt `voice.wav` và tạo `timing.json/js` bằng ASR (ví dụ sherpa-onnx trong venv rea-video) — cùng định dạng `{duration, sentences[{id,start,end,text}], words[{text,start,end}]}`.

### Cổng 5 · Dựng cảnh (`scene.js`)
Viết theo mẫu `examples/git-anh-chup/scene.js` (Gen-2 Spotlight) hoặc `examples/redis-mot-luong/scene.js` (Gen-1 Grid). Luật cứng:
* Mọi thời điểm lấy từ `T.s(id)`, `T.e(id)`, `T.ws(id,'cụm từ')` — **không gõ số giây tay**.
* Chỉ dùng thành phần trong `components.js` + ảnh trong assets; màu từ `C.P`. Không tự vẽ hộp chữ kiểu slide.
* Chữ: `C.label` 1–4 từ, xuất hiện ở đúng từ đó (`show(..., 'up')`). Số lớn: `C.bigNumber` + `C.source(...)`.
* Mỗi khu: camera `S.cam` vào trong ~1.2–1.6 s, sau đó `S.drift` nhẹ; chuyển khu = lia sang khu kề; cuối video zoom-out toàn cảnh rồi đẩy vào đạo cụ xương sống.
* `el.at(t, fn)` dùng để đổi trạng thái (đổi nhân vật vui→lo, ô vàng→đỏ). Hàm phải "đặt trọn trạng thái" (idempotent).
* Dây nối: `S.wire({from,to,curve:'h'|'v'|'straight',color})` rồi `.show(t)` để vẽ dần.

### Cổng 6 · QC bằng mắt rồi mới render
1. `python scripts/render.py auto-qc <project> --every 3` → mở **tất cả** ảnh `qc/auto_XX.jpg` bằng `read_file`, soi: chữ tràn/chồng, vật thể ra ngoài khung, khoảng trống < 60 %, khung tĩnh > 6 s, chữ quá nhiều, logo sai. Có lỗi console thì sửa trước.
2. So với bản gốc: `python scripts/render.py qc <project> --times 5,40,80 --orig references/frames/../input.mp4 --orig-times 24,131,250` (hoặc đường dẫn video gốc) → nhìn hai cột cạnh nhau, ghi 3 điểm khác biệt lớn nhất và sửa.
3. Lặp tới khi sạch, rồi `python scripts/render.py video <project> --workers 4` → `out/<slug>.mp4` (1920×1080, 30 fps, AAC 192k). Render thử một đoạn: `--start 0 --end 20`.
4. Chỉnh `thumb.html` theo công thức 50/50 (trái chữ nghịch lý, phải 1 sơ đồ bằng đúng asset của video) rồi chạy `python scripts/render.py thumb <project>` → `out/<slug>_thumb.jpg` (`1280×720`), mở soi bằng `read_file`.
5. Báo người dùng: link MP4, thumbnail 1280×720, ảnh QC so sánh, bảng nguồn, những chỗ còn khác bản gốc.
6. **Tự tiến hóa skill:** Khi người dùng góp ý sửa bất kỳ chi tiết nào sau khi xem clip, ngoài việc sửa clip hiện tại, **ghi thêm 1 dòng bài học vào `references/lessons.md`** để mọi clip sau tự động tránh lỗi đó.

## 5 Căn Bệnh Kinh Điển Của AI (CẤM TUYỆT ĐỐI — từ `jnKCqLEINSs`)
1. **Lắc lư, rung rinh, nhấp nháy liên tục** — chuyển động có chủ đích và dừng đúng lúc mới sang.
2. **Zoom chậm rì kéo dài suốt cảnh** — gây buồn ngủ; không bật `S.drift` vô tội vạ.
3. **Nhồi chữ karaoke** — tối đa `≤ 5` từ/cảnh (trừ thẻ code / thẻ tóm tắt 4 ý); hình tự nói được thì bỏ chữ.
4. **Lạm dụng icon chung chung** — dùng **logo thật, giao diện thật** của sản phẩm đang nhắc tới.
5. **Quên màn hình điện thoại** — chữ phải đủ lớn, nằm gọn vùng an toàn; mỗi khung hình chính phải vượt qua **Poster Test** ("chụp lại có đủ đẹp để in poster không?").

## Thêm tài sản (nhân vật / đạo cụ mới)
Gọi `image-generator` với: *"cute flat vector illustration, thick uniform dark-brown outline (#2a1d1d), flat fills, warm muted palette (rust orange #c96a4a, steel blue #4f7d99, cream #f3e9dc, mustard #e0a83a, sage green #5f8f6a, skin #f1c9a5), no gradients, no text, centered single subject, background solid pure magenta #FF00FF, square"* + tham chiếu `engine/assets/characters/engineer_hardhat.png`. Nhân vật người: chân dung bán thân, cùng khuôn mặt (tóc nâu ngắn, kính đen chữ nhật). Sau đó:
`python scripts/key_assets.py <ảnh...> --out engine/assets/characters` (và copy vào project `engine/assets/characters`).

## Lỗi thường gặp (đã gặp ở bản demo cũ — tránh)
* Làm như slide PowerPoint: hộp có viền chứa câu dài → sai. Dùng logo/đạo cụ + chữ trần.
* Cảnh 30 s chỉ fade-in vài hộp → sai. Mỗi 2–4 s phải có hành động.
* Hình ảnh "minh họa chung chung" (bóng đèn, bánh răng) cho mọi câu → sai. Dùng 2–3 ẩn dụ xuyên suốt.
* Nhạc nền, phụ đề cứng → sai với phong cách này.
* Gõ thời gian tay → lệch tiếng. Luôn neo `T.ws`.
* Con số không nguồn → cấm.

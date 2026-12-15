# Đặc Tả `episode.json` v6.2 — 27 Loại Cảnh, Đạo Diễn Đường Hình Mạch Lạc (`statementCard`), Hệ Thống Video B-Roll 30fps Đa Cảnh & Mở Màn `kineticHook`

## 1. Cấu Trúc Gốc `episode.json`
```json
{
  "meta": {
    "title": "Tiêu đề video",
    "voice": "vieneu:Adam",
    "speed": 1.04,
    "pauseSentence": 0.16,
    "pauseScene": 0.24,
    "bgm": true,
    "bgmBpm": 88,
    "sfx": true
  },
  "sources": [{ "id": "src1", "outlet": "CafeF", "claim": "...", "url": "https://...", "checked": "2026-12-13" }],
  "videoSources": [
    {
      "id": "broll_01",
      "file": "broll_01.mp4",
      "url": "https://www.youtube.com/watch?v=...",
      "window": "15.0s-22.0s",
      "outlet": "VTV24",
      "sourceTag": "Nguồn: VTV24",
      "purpose": "Phóng sự thực tế cửa hàng & dòng khách"
    }
  ],
  "media": [
    { "file": "brand_rider.jpg", "local": "assets/harvest/cand_02.jpg", "caption": "..." },
    { "file": "vn_map.jpg", "map": { "lat": 16.0, "lon": 106.5, "zoom": 6, "theme": "dark_warm" } },
    { "file": "promo.jpg", "wikimedia": "...", "caption": "..." }
  ],
  "thumbnail": {
    "bgPhoto": "brand_street.jpg",
    "insetPhoto": "brand_arch.jpg",
    "rightPhoto": "brand_deal.jpg",
    "stampText": "BÁN THÁO 1/6!",
    "storm": true,
    "topTag": "TÊN THƯƠNG HIỆU",
    "line1": "DÒNG 1 MÀU TRẮNG",
    "line2": "DÒNG 2 MÀU VÀNG CHÓI!",
    "arrow": true
  },
  "scenes": [ ... ]
}
```

## 2. Mốc Thời Gian & Chuyển Cảnh Mặc Định (`cut` vs `flash`)
- **Mốc neo (`at` / `hideAt` / `pillAt` / `rightAt` / `opAt` / `cutAt` / `stampAt` / `start` / `end`):**
  - `"s1.1"`, `"s1.1:end"`, `"s1.1:mid"`, hoặc `"s1.1:cụm từ+0.2"` (khớp chính xác từ trong `say`).
- **Chuyển cảnh (`transition`):**
  - `"cut"` (**mặc định v3.0** — cắt dứt khoát chiếm ~75% video thật).
  - `"flash"` (chọn lọc ~25% ở mở chương, lật báo chí hoặc chuyển hồi căng thẳng).
  - `"zoom"` (zoom-punch + SFX `boom` ở biểu đồ sốc / đóng dấu).

---

## 3. Hệ Thống Video B-Roll Chuyển Động Đa Cảnh (v6.0 — `assets/broll/*.mp4`)
Mọi file `.mp4` đặt trong `assets/broll/` (do `harvest_broll.py` thu hoạch) hoặc `assets/media/` đều được `prepare_clips.py` tự động trích xuất chuỗi khung 30fps deterministic vào `assets/clip_frames/` và phát mượt mà (kèm ping-pong chống giật nếu cảnh dài hơn clip) trên **10 loại cảnh chủ lực**:
- **Trường chung hỗ trợ trên cảnh và phần tử con:**
  - `video`: tên file `.mp4` (ví dụ `"broll_01.mp4"`). Khi có `video`, hệ thống ưu tiên phát video chuyển động 30fps thay cho `photo` tĩnh (`photo` vẫn có thể giữ làm ảnh dự phòng).
  - `clipStart`, `clipEnd`: (tùy chọn, giây) cắt khoảng thời gian con trong file `.mp4`.
  - `sourceTag`: (tùy chọn, ví dụ `"Nguồn: Sunhouse"`, `"Nguồn: VTV"`) hiển thị nhãn ghi nguồn tinh gọn ở góc dưới trái đúng phong cách `@cáibát5.0` 2026.
  - `keepAudio`: (`true` trên `recFootage`) trộn âm thanh gốc của đoạn phỏng vấn/talkshow/thời sự (`clipGain`: `0.75` mặc định) vào bản mix.
- **Trường chuyên biệt theo từng cảnh:**
  - `kineticHook.beats[]`: `video` (`recHero`, `crisisStamp`), `cols[].video` (`triptych`), `leftVideo` / `rightVideo` (`splitClash`), `bgVideo` (`counterCrash`), kèm `sourceTag`.
  - `editorialSplit`: `video` (khung tư liệu chính bên trái) + `secondVideo` / `subVideo` (khung ảnh/video phụ bật chồng) + `sourceTag`.
  - `vsPhotoDuel.columns[]`: `video` + `sourceTag` cho từng phe đối đầu.
  - `browserShowcase.slides[]`: `video` + `sourceTag` phát video ngay bên trong khung trình duyệt 3D.
  - `photoCollage.cards[]`: `video` + `sourceTag` trên từng thẻ Bento/Polaroid.
  - `rapidMontage.shots[]`, `recFootage`, `montageOutro.shots[]`: `video` + `sourceTag`.
  - `chapterBumper`: `heroVideo` (thay cho `heroPhoto`).
  - `pinMap`: `insetVideo` (khung video thực địa ở góc trái dưới bản đồ).

---

## 4. Danh Mục 26 Loại Cảnh (`scene.type` — Chuẩn v6.0)

### Nhóm Mở Màn Đặc Biệt & Tư Liệu HD
0. **`kineticHook`** *(MỚI v4.1 — chuẩn mở đầu 14–18s `@cáibát5.0`)*: Chuỗi `beats[]` kết hợp 5 hiệu ứng điện ảnh sắc nét 1080p:
   - `mode: "recHero"`: ảnh `[HD >= 1200px]` lấy nét snap-focus + khung `● REC` + dải lower-third (`kicker`, `headline`).
   - `mode: "triptych"`: 3 lát cắt dọc trượt lệch pha (`cols: [{ photo, label }]`, `badge`, `subBadge`).
   - `mode: "splitClash"`: màn hình chém chéo đối đầu (`leftPhoto`, `rightPhoto`, `leftLabel`, `rightLabel`, `centerPill`, `wipeAt`).
   - `mode: "counterCrash"`: đồng hồ định giá nhảy số tụt trực tiếp (`fromVal`, `toVal`, `unit`, `crashPill`, `bgPhoto`) + đường lao dốc SVG đỏ.
   - `mode: "crisisStamp"`: ảnh HD đen trắng + 2 dải đen điện ảnh letterbox + đóng dấu đỏ cỡ lớn rung chấn (`photo`, `stamp`, `sub`, `stampAt`).
1. **`statementCard`** *(MỚI v6.2 — Chuẩn hiển thị "Câu Chính" / Luận Điểm Trung Tâm / Trích Dẫn Nhân Vật trên `Y4HSdGsWi20` khung `32.0s` & `56.5s`, thay thế thói quen ghép ảnh rời rạc)*:
   - Dùng khi câu thoại nêu câu hỏi điều tra trung tâm, luận điểm chiến lược, nghịch lý con số hoặc câu đúc kết bài học thương trường.
   - Hỗ trợ 2 chế độ:
     - `mode: "center"` (mặc định): Nền B-roll chuyển động toàn khung (`bgVideo` hoặc `video`, tùy chọn `bgBlur: true`) hoặc `bgPhoto` phủ tối điện ảnh + thẻ luận điểm trung tâm cỡ lớn (`kicker`, `text` hỗ trợ `[[hl:...]]` / `[[oval:...]]` / `[[zoom:...]]`, `sub`, `subAt`, `theme: "dark"|"paper"`, `tone: "red"|"green"`, `quoteStyle: true|false`, `sourceTag`).
     - `mode: "portrait"`: Khung chân dung / video nhân vật bên trái (`video` hoặc `photo` + `photoCaption` + `sourceTag`) trên nền mờ + thẻ câu chính / phát ngôn bên phải.
2. **`photoCollage`** *(Dùng chọn lọc tối đa `2–3` cảnh / tập `<= 10%` — CẤM nhồi ảnh không cùng nhóm!)*: Bảng ghép `3` thẻ ảnh thật **bắt buộc cùng một tập hợp đồng nhất** (ví dụ: 3 nhóm sản phẩm trên cùng quầy kệ):
   - `title`, `layout`: `"fan"` | `"grid"`, `bgPhoto`, `paperDollar`, `footerPill`, `cards: [{ photo, video, title, sub, badge, tone, bw, rotate, at }]`.
2. **`editorialSplit`** *(Thay thế `mascotIntercut` trong Hồ sơ Doanh nghiệp)*: Slide tách đôi giàu thông tin:
   - Trái: khung ảnh thật cỡ lớn (`photo` hoặc `photos[]`, hỗ trợ `subPhoto`/`secondPhoto` + `secondAt`, `stamp`, `photoCaption`).
   - Phải: bảng phân tích tài chính (`theme: "dark"|"paper"`, `kicker`, `metric`, `metricTone`, `metricSub`, `meter: { label, fromPct, toPct, tone }`, `bullets: [{ label, value, tone, at }]`).
3. **`vsPhotoDuel`** *(Thay thế `vsSplit` & `streetStrip`)*: 2 hoặc 3 cột thẻ đối đầu thương hiệu dùng **ảnh thật mặt tiền/sản phẩm** kèm ruy-băng màu, `badge` và từng dòng `stats[]` bật ra theo lời thoại (`columns: [{ name, badge, color, photo, stats: [{ text, tone, at }], at }]`).
4. **`browserShowcase`** *(Chuẩn `d1xw/f_0137`, `ARGEYs1TFbY/f_0069`)*: Cửa sổ trình duyệt 3D chuyển mượt qua `2–3` ảnh/banner/bài báo thật trong cùng 1 cảnh: `slides: [{ photo, url, badge, caption, at }]`.

### Nhóm Mở Màn Nhanh & Tư Liệu Thật
5. **`rapidMontage`**: Chuỗi `4–6` ảnh thương hiệu thật cắt nhanh mỗi `2,2–3,0s`: `shots: [{ photo, at, tone, motion, rec, dateStamp, pill, pillAt }]`.
6. **`recFootage`**: Ảnh thật hoặc clip MP4 (`video`, `clipStart`, `clipEnd`, `keepAudio: true`), `rec: false` mặc định.

### Nhóm Báo Chí & Dữ Liệu Tài Chính
7. **`newsCard`** *(v4.0 thêm 2 cột ảnh)*: Thân chữ báo serif, góc trên trái khung giọt nước chứa `avatarPhoto`, tùy chọn `masthead`, `articlePhoto` + `articleCaption` đặt cột ảnh báo thật bên phải, đánh dấu `[[hl]]`/`[[oval]]`/`[[zoom]]`.
8. **`typewriterBeat`** — Nhịp gõ máy chữ giữa khung trên nền ảnh B&W mờ (`text`, `sub`, `tone`).
9. **`chapterBumper`** — Nên truyền `heroPhoto` (khung ảnh thật nổi 3D + `badgeText`) thay cho hộp SVG; hỗ trợ thêm `isometric` & `wedge`.
10. **`pinMap`** — Hỗ trợ `mapPhoto` (bản đồ Esri tối ghép thực) + `mapCenter` + `pins[]` + **`insetPhoto` / `insetCaption`** (thẻ ảnh thật góc trái dưới bản đồ).
11. **`darkChart`**, **`priceTable`**, **`photoCompare`**, **`verticalChain`**, **`diagramFlow`**, **`phoneShowcase`**, **`mugSpin`**, **`laptopShowcase`**, **`pieSplit`**, **`orgCut`**, **`funnelLadder`**, **`expertQuote`**, **`socialProof`**, **`noticeDoc`**, **`montageOutro`** (khuyên dùng `5–6` cú cắt kết phim).
- *(Lưu ý v4.0: Chỉ dùng `mascotIntercut` / `comicSkit` / `streetStrip` / `outroCard` nếu tập phim bật `"meta": {"allowMascot": true}` cho chuyên mục châm biếm; **cấm dùng** trong Hồ sơ Doanh nghiệp nghiêm túc.)*

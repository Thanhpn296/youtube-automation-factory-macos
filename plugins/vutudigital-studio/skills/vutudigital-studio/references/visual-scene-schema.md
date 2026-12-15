# Đặc Tả 18 Loại Cảnh Neo-Brutalist Của `Misha AI` (`runtime/scenes.js`) — Hướng Dẫn Dành Cho AI Agent

Mọi cảnh đều chạy trên khung dọc **`1080×1920 @ 30fps`** với `meta.hardsub: false` và `meta.showMarquee: false` mặc định.

## Quy Tắc Chung Khi AI Agent Soạn `scenes[]` Trong `episode.json`

1. **Neo Thời Điểm Theo Từ Khóa Thật (`@sid:cụm_từ`):**
   - Mỗi câu trong `narration` có `id` riêng (vd: `"v2a"`). Mọi hiệu ứng xuất hiện (`at`, `starAt`, `checkAt`, `goodAt`, `engageAt`) đều neo trực tiếp vào từ đang đọc: `"@v2a:127.000"`, `"@v3b:lồng tiếng"`, `"@v4b:start"`.
   - Cụm từ sau dấu `:` **bắt buộc phải tồn tại nguyên văn trong `text` của câu `sid` đó**, nếu lệch dù 1 chữ sẽ bị `audit_and_validate.py` báo lỗi `[ANCHOR_MISS]`.
2. **Luật Khớp 1:1 Giữa Chữ Trên Thẻ Và Lời Đang Đọc (`[VISUAL_SPEECH_MISMATCH]`):**
   - Ở tất cả các cảnh (trừ cảnh CTA cuối), ít nhất **`50%+` số từ hiển thị trên thẻ** tại thời điểm `#peak` phải xuất hiện trực tiếp trong `narration` của chính cảnh đó! AI Agent phải rút trích từ khóa trực tiếp từ câu thoại của cảnh để đặt lên `title`, `items`, `slides[].label`, `cards`, `pills`.
3. **Luật Mật Độ Nhịp Hình (`[MAX_WORDS_EXCEEDED]`):**
   - Tổng số từ thoại của 1 cảnh chia cho số sub-beat động (`items`, `pills`, `slides`, `cards`, `tags`, `steps`) phải **`<= 12–15 từ / sub-beat`**. Nếu 1 cảnh có 20 từ thoại mà chỉ có 1 `slides`, hãy thêm 1–2 `pills` neo theo từ khóa để khung hình luôn sinh động.
4. **Thuộc Tính Chung Của Mọi Cảnh:**
   - `id`: Mã cảnh duy nhất (`"sc01_hook"`, `"sc02_github_live"`, `"sc03_repo_ui"`...)
   - `type`: Tên 1 trong 18 renderer bên dưới
   - `transition`: `"cut"` (kèm tiếng `pop`) hoặc `"wipe"` (kích hoạt **Rèm Quét Chéo Pastel** kèm tiếng `whoosh`)
   - `wipeColor`: `"#F7DF4B"` | `"#98E4CC"` | `"#B9AEFA"` | `"#F6AFA2"`
   - `hideHeader`: `true` ở cảnh Hook đầu tiên để ẩn thanh `[ MISHA AI ] [ AI ]`
   - `stepBadge`: Nhãn góc trên phải (`"bước 1/4"`, `"bước 2/4"`...)
   - Markup tiêu đề `title`: hỗ trợ `[[oval:GitHub]]` (vòng oval vàng chữ Serif nghiêng) và `[[hl:3 bước]]` hoặc `[[pill:mint:miễn phí]]`.

---

## 4 Cảnh Trụ Cột Quan Trọng Nhất Khi Giới Thiệu Repo GitHub Trên `Misha AI`

### 1. `vutuHookStack` — Mở Màn 0–7s: Chồng Từ Khóa + Pill Pastel Nghiêng + Mũi Tên Xanh
*(Quy tắc thị giác: Mặc định **KHÔNG gắn `illust`** vào cảnh Hook để chữ to đập thẳng nỗi đau/con số vào mắt người xem trong `0.5s` đầu; chỉ gắn `illust: "video_select_edit"` khi clip chuyên demo công cụ dựng hiệu ứng video!)*
```json
{
  "id": "sc01_hook",
  "type": "vutuHookStack",
  "hideHeader": true,
  "narration": [
    { "id": "v1a", "text": "Không cần tốn 22 đô mỗi tháng thuê ElevenLabs tạo giọng đọc video nữa." },
    { "id": "v1b", "text": "Giờ bạn đã có VoiceStudio chạy miễn phí ngay trên máy tính cá nhân." }
  ],
  "items": [
    { "kind": "pill", "text": "không cần tốn 22 đô thuê ElevenLabs", "color": "coral", "tilt": -1.4, "size": 42, "at": "@v1a:start" },
    { "kind": "word", "text": "tạo giọng đọc video", "size": 58, "at": "@v1a:giọng đọc" },
    { "kind": "arrow", "at": "@v1b:start" },
    { "kind": "pill", "text": "VoiceStudio · chạy miễn phí", "color": "yellow", "tilt": 1.4, "size": 52, "at": "@v1b:VoiceStudio" },
    { "kind": "pill", "text": "ngay trên máy tính cá nhân", "color": "mint", "tilt": -1.1, "size": 45, "at": "@v1b:máy tính" }
  ]
}
```

### 2. `vutuRepoSkillCard` — Cửa Sổ Trình Duyệt Ảnh Chụp Trang Chủ GitHub Live + Kính Lúp Phóng To Nút `☆ Star`
*(Bắt buộc dùng khi `sources[]` có URL `github.com/<owner>/<repo>` — hiển thị ảnh `<slug>_live.png` do `capture_github_repo.py` chụp)*
```json
{
  "id": "sc02_github_live",
  "type": "vutuRepoSkillCard",
  "transition": "wipe",
  "wipeColor": "#F7DF4B",
  "stepBadge": "bước 1/4",
  "title": "trên [[oval:GitHub]] · 646 ngôn ngữ",
  "repo": "debpalash/VoiceStudio",
  "browserUrl": "github.com/debpalash/VoiceStudio",
  "screenshot": "assets/github/voicestudio_live.png",
  "starBadge": "★ 127.281 sao trên GitHub",
  "starAt": "@v2a:127.000",
  "desc": "Toàn bộ dữ liệu giọng nói đều xử lý tại máy, không gửi lên mạng.",
  "tags": [
    { "text": "vượt 127.000 sao · 646 ngôn ngữ", "color": "mint", "at": "@v2a:646" },
    { "text": "xử lý tại máy · không gửi lên mạng", "color": "lavender", "at": "@v2b:xử lý" }
  ],
  "narration": [
    { "id": "v2a", "text": "Trên GitHub, repo này đã vượt 127.000 sao và hỗ trợ 646 ngôn ngữ." },
    { "id": "v2b", "text": "Toàn bộ dữ liệu giọng nói đều xử lý tại máy, không gửi lên mạng." }
  ]
}
```

### 3. `vutuRepoMediaShowcase` — Khung Trình Chiếu Ảnh Giao Diện / Sản Phẩm Thật *(CHỈ DÙNG KHI CẦN HÌNH MINH HỌA!)*
*(Quy tắc quyết định: **CHỈ DÙNG** khi công cụ có ảnh giao diện phần mềm, sản phẩm đầu ra hoặc ảnh Case Study đạt `"usable_for_mobile_reel": true` và đọc rõ trên điện thoại `9:16`. **KHÔNG DÙNG** cho repo CLI/prompt/rút gọn token chỉ có trang báo cáo chữ nhỏ li ti — trường hợp đó hãy dùng `vutu3dBarChart` hoặc `vutuPromptAnatomy4Part`!)*
```json
{
  "id": "sc03_repo_ui",
  "type": "vutuRepoMediaShowcase",
  "transition": "wipe",
  "wipeColor": "#98E4CC",
  "stepBadge": "bước 2/4",
  "title": "giao diện [[hl:phần mềm]] thực tế",
  "windowTitle": "giao diện phần mềm",
  "narration": [
    { "id": "v3a", "text": "Giao diện phần mềm có sẵn tạo giọng đọc và nhân bản giọng từ 10 giây mẫu." },
    { "id": "v3b", "text": "Nó còn có khung tự động lồng tiếng video và gỡ băng cuộc họp." }
  ],
  "slides": [
    {
      "photo": "assets/github/voicestudio_illust_02.png",
      "label": "Tạo giọng đọc & nhân bản giọng từ 10 giây mẫu",
      "color": "yellow",
      "at": "@v3a:tạo giọng"
    },
    {
      "photo": "assets/github/voicestudio_illust_03.png",
      "label": "Tự động lồng tiếng video & gỡ băng cuộc họp",
      "color": "mint",
      "at": "@v3b:lồng tiếng"
    }
  ],
  "pills": []
}
```

### 4. `vutuRepoSearchCta` — Cảnh Kết Chuẩn Kênh `Misha AI` (Tìm Trực Tiếp Tên Repo + Like / Bình Luận / Theo Dõi Nhận Đề Xuất)
*(Cảnh kết bắt buộc — tự gõ trực quan tên `owner/repo` vào ô tìm kiếm GitHub, không bắt comment xin link, kèm 3 nút tương tác)*
```json
{
  "id": "sc05_cta",
  "type": "vutuRepoSearchCta",
  "transition": "wipe",
  "wipeColor": "#F7DF4B",
  "stepBadge": "bước 4/4",
  "handle": "Misha AI",
  "sub": "Khám phá repo & công cụ AI miễn phí mỗi ngày",
  "repoSearch": "debpalash/VoiceStudio",
  "engageAt": "@v5b:like",
  "recommendText": "để được đề xuất thêm nhiều mẹo AI hay mỗi ngày",
  "narration": [
    { "id": "v5a", "text": "Bạn lên GitHub tìm đúng tên repo trên màn hình là tải về miễn phí ngay." },
    { "id": "v5b", "text": "Thấy hữu ích, bạn thả giúp mình 1 like và để lại bình luận nhé." },
    { "id": "v5c", "text": "Nhớ theo dõi Misha AI để được đề xuất thêm nhiều mẹo AI hay mỗi ngày." }
  ]
}
```

---

## 14 Cảnh Chuyên Dụng & Đồ Họa Vector Động Còn Lại Trong Hệ Thống `Misha AI`

4b. **`vutuSvgFlowDiagram` — Sơ Đồ Khối Hình Vẽ Vector Động + Mũi Tên Nét Bút Vẽ Dần (`draw_kit.js`):**
   - Dùng để minh họa trực quan cơ chế hoạt động (thay vì viết chữ khô khan). Hỗ trợ kho 8 hình vẽ vector động `illust`: `"mic_wave"`, `"local_pc"`, `"video_dub"`, `"video_select_edit"`, `"scissors_token"`, `"ui_palette_magic"`, `"web_store_card"`, `"fast_answer_doc"`.
   ```json
   {
     "id": "sc02b_flow",
     "type": "vutuSvgFlowDiagram",
     "stepBadge": "bước 2/5",
     "title": "xử lý [[hl:tại máy]] an toàn",
     "nodes": [
       { "illust": "mic_wave", "badge": "① Dữ liệu giọng nói", "label": "Xử lý trực tiếp tại máy", "color": "yellow", "at": "@v2b:dữ liệu" },
       { "illust": "local_pc", "badge": "② Bảo mật 100%", "label": "Không gửi lên mạng", "color": "mint", "at": "@v2b:không gửi" }
     ],
     "narration": [
       { "id": "v2b", "text": "Toàn bộ dữ liệu giọng nói đều xử lý tại máy, không gửi lên mạng." }
     ]
   }
   ```

4c. **`vutuFilmstripTimeline` — Băng Chuyền Khung Hình Vector Trượt Ngang + Đồng Hồ Đếm Khung (CHỈ Dùng Cho Quy Trình Dựng Video / Chuỗi Khung Hình!):**
   - **Khi nào dùng:** Khi công cụ/chủ đề liên quan trực tiếp đến **dựng video, hoạt cảnh từng khung hình hoặc biến đổi hình ảnh theo bước** (như `HyperFrames`, `lemo-opuscar`).
   - **Khi nào KHÔNG dùng:** Với 3 bước cài đặt chữ đơn giản (*Tải về → Nạp vào Claude → Gõ câu hỏi*), hãy dùng **`vutuChecklistCard` (Mục 5)** thuần chữ tích dấu `✓` để thoáng mắt và đọc nhanh gấp đôi!
   ```json
   {
     "id": "sc04_filmstrip",
     "type": "vutuFilmstripTimeline",
     "transition": "wipe",
     "wipeColor": "#B9AEFA",
     "stepBadge": "bước 4/5",
     "title": "cách dùng [[hl:3 bước]]",
     "frames": [
       { "illust": "local_pc", "tag": "Bước 1", "label": "Tải bộ cài Windows hoặc Mac", "color": "lavender", "at": "@v4b:start" },
       { "illust": "mic_wave", "tag": "Bước 2", "label": "Đưa ghi âm mẫu 10 giây", "color": "yellow", "at": "@v4c:start" },
       { "illust": "video_dub", "tag": "Bước 3", "label": "Dán kịch bản tiếng Việt", "color": "mint", "at": "@v4d:start" }
     ],
     "terminalText": "xuất file âm thanh sắc nét",
     "narration": [...]
   }
   ```

5. **`vutuChecklistCard` — Bảng Checklist 3 Bước Tự Động Tích Dấu `✓` Theo Lời Đọc:**
   - Trường chính: `title`, `headerLabel` (`"• BỘ CÀI CHO WINDOWS HOẶC MAC"`), `items: [{ text, color, at, checkAt }]`.
6. **`vutuPromptAnatomy4Part` — Đối Chiếu Trước / Sau Hoặc Câu Lệnh Sơ Sài vs Câu Lệnh Chuẩn Tô Màu Pastel:**
   - Trường chính: `title`, `parts: [str]`, `badBadge`, `badPrompt`, `badStamp`, `goodAt`, `goodBadge`, `goodSegments: [{ text, color }]`, `goodStamp`.
7. **`vutuPainStrike` — Gạch Đỏ Xóa Bỏ 3 Rào Cản Cũ + Pill Chốt Hạ:**
   - Trường chính: `title`, `pills: [{ text, color, at, strikeAt }]`, `payoff: { text, color, at }`.
8. **`vutuPromptBox` — Ô Chat Claude / ChatGPT Gõ Chữ Trực Tiếp + Nút `[gửi]` Nhấp Nháy:**
   - Trường chính: `title`, `appName`, `tagText`, `promptText`, `typeStartAt`, `typeDuration`, `specChips: [{ text, color, at }]`.
9. **`vutuStyleBentoGrid` — Lưới Bento 2×2 Liệt Kê 4 Khả Năng / Phong Cách Có Thanh Quan Tâm:**
   - Trường chính: `bigStat`, `title`, `cards: [{ tag, color, desc, barPct, at, selectAt }]`.
10. **`vutuCodeTimeline` — Thẻ Cấu Trúc Code + Thanh Timeline 5 Phân Đoạn Pastel:**
    - Trường chính: `title`, `codeLines: [str]`, `segments: [{ label, color, at }]`, `totalLabel`.
11. **`vutuCounterProgress` — Đồng Hồ Đếm Số Lớn (`from -> to`) + Thanh Tiến Độ Vàng + Huy Hiệu Nổ Tia:**
    - Trường chính: `title`, `from`, `to`, `countDuration`, `unitPill`, `formula`, `badgeText`, `doneAt`.
12. **`vutu3dBarChart` — Biểu Đồ Cột 3D Isometric Pastel + Công Tắc Trạng Thái:**
    - Trường chính: `kickerPill`, `highlightPill`, `bars: [{ label, value, color, at }]`, `bottomToggleText`.
13. **`vutuRevenueCalc` — Thẻ Phép Tính Đơn Vị + Băng Vàng Con Số Kết Quả Khổng Lồ:**
    - Trường chính: `label`, `formulaLines: [str]`, `bigAmount`, `amountAt`, `footnote`.
14. **`vutuStepBootstrapper` — Thanh Tiến Trình 3 Bước Ngang + Cửa Sổ Ứng Dụng Minh Họa:**
    - Trường chính: `activeStep` (`1..3`), `stepLabels`, `windowTitle`, `chatBubble`, `skillName`, `skillDesc`, `photo`, `resultBanner`.
15. **`vutuSeriesDayIntro` — Thẻ Mở Tập `Series ... Tập [X]` + Ô Tiến Độ Chuỗi Bài Học:**
    - Trường chính: `seriesName`, `dayNumber`, `totalDays`, `character`, `title`.
16. **`vutuStatementStack` — Chồng Tuyên Ngôn Nhấn Mạnh Kết Quả Nghiêng:**
    - Trường chính: `lines: [{ kind: "text"|"pill", text, color, tilt, at }]`.
17. **`vutuDailyNewsStack` — Bản Tin Điểm Nhanh `3–5 Tin AI` + `1 Việc Áp Dụng Ngay`:**
    - Trường chính: `title`, `newsItems: [{ headline, action, at }]`.
18. **`vutuFollowCommentCta` *(Legacy — Tự động chuyển hướng sang `vutuRepoSearchCta` khi có `repoSearch`)*:**
    - Không sử dụng chế độ bắt comment `keyword` cũ trên kênh `Misha AI` (cổng `audit_and_validate.py` sẽ chặn `[GATEKEEPING_CTA_BLOCKED]`). Luôn dùng `vutuRepoSearchCta`.

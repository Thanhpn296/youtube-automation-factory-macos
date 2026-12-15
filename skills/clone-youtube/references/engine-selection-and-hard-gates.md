# Kiến Trúc Runtime Đa Phương Pháp, Luật Zero-Spoiler Speak-To-Reveal & Cổng Kiểm Duyệt Cứng 8 Lớp (v3.0)

## 1. Hệ Thống 18 Loại Cảnh Thích Ứng Cả `16:9` Lẫn `9:16` (`runtime/scenes.js` v3.0)

Trình biên dịch `scaffold_channel_skill.py build` tự động cấu hình giao diện theo đúng phương pháp đã suy luận của kênh đối thủ:
- **Chế độ `neobrutal_dot_notebook` (`9:16` Reels/Shorts hoặc `16:9` giấy sáng):** Nền sổ tay chấm bi ấm (`#F2EDE2`), thanh Header thương hiệu nổi cố định trên đỉnh, thẻ UI viền đen `4px` bóng cứng `8px` (`brutalistCard`), thẻ chụp Live GitHub/Web kèm huy hiệu số sao thật & ảnh minh họa README (`liveRepoShowcaseCard`), thẻ CTA tìm tên repo trực tiếp (`openSearchCtaCard`), chuyển cảnh màn kéo chéo (`wipe`) và tắt phụ đề đáy mặc định (`hardsub: false`).
- **Chế độ `editorial_dark_canvas` (`16:9` Phim tài liệu / Code Canvas):** Mở đầu 6 bề mặt tràn khung (`coldOpenMontage`), bảng hiển thị câu luận điểm/ẩn dụ (`statementCard`), bảng giải phẫu Domino sống xuyên nhiều câu (`progressiveFlowBoard`), sơ đồ nút & dây Bezier (`codeCanvasDiagram`), khung phân tích tài chính (`editorialSplit`), báo in 2 cột `'Times New Roman'` (`newsPressCard`), biểu đồ cột dương/âm có trục `0` (`dataChart`), đối đầu thương hiệu (`vsDuel`), và khung truyện sạch bóng thoại (`panelStack`).

---

## 2. Luật Sắt "Nói Tới Đâu Bật Tới Đó — Cấm Lộ Trước" (`Zero-Spoiler Speak-To-Reveal`)

Mọi phần tử thứ `2..N` trong danh sách (`items`, `bullets`, `bars`, `steps`, `columns`, `cards`, `comments`, `nodes`, `callouts`) **BẮT BUỘC**:
1. Khai báo mốc từ khóa `"at": "@nX:từ_khóa"` trong `episode.json` (Lớp 2 chặn cứng `[MISSING_SPEAK_TO_REVEAL_CUES]` nếu bỏ trống).
2. Được giữ ở trạng thái **`visibility: hidden; opacity: 0`** tuyệt đối trước khi giọng đọc chạm tới từ khóa (kể cả hiện mờ `opacity: 0.15` cũng bị Lớp 5 quét DOM thật chặn lỗi `[PRE_REVEALED_SPOILER]`!).

---

## 3. Đặc Tả Cổng Chặn Cứng 8 Lớp (`audit_and_validate.py` v3.0)

1. **Lớp 1 — Khóa Bàn Giao Nguyên Văn 100% & Chuẩn Thuật Ngữ (`[VERBATIM_HANDOFF_DRIFT]`, `[WRONG_TERMINOLOGY]`):**
   - Đối chiếu từng từ giữa `spoken_script_lock.txt` (do `<slug>-scriptwriter` xuất) và `episode.json -> narration[].text`.
   - Chặn các cụm dịch gượng hoặc tự chế thiếu tường minh (*"ngôi sao"* cho GitHub Star, *"lượng chữ tiêu tốn"* cho token, *"mẫu việc"*).
2. **Lớp 2 — Khóa Neo Từ Chính Xác & Đủ Cues Bật Dần (`[ANCHOR_MISS]`, `[MISSING_SPEAK_TO_REVEAL_CUES]`):**
   - Kiểm tra 100% mốc `@nX:cụm_từ` khớp với `timing.json`.
3. **Lớp 3 — Mật Độ Nhịp Hình, Cấm Lặp Mở Màn & Cấm Boomerang Tràn Clip (`[MAX_WORDS_EXCEEDED]`, `[OPENING_SOURCE_REPEAT]`, `[BROLL_HOLD_OVERFLOW]`):**
   - Cấm lặp lại bất kỳ video/ảnh nào trong 12 cảnh đầu tiên (hoặc 5 cảnh đầu với clip ngắn `9:16`).
   - Cấm giữ cảnh B-roll lâu hơn thời lượng thật của clip đã cắt (không đứng hình cuối clip, không tua ngược ping-pong).
4. **Lớp 4 — Khóa Tâm Khuôn Mặt Vision & Vệ Sinh Ảnh (`vision_sources.py`):**
   - Gắn `object-position: focalX% focalY%` tự động cho mọi ảnh/B-roll và cảnh báo `[WIDE_SPLIT_TWO_SHOT_RISK]` nếu đưa cảnh talkshow 2 người ngồi sát mép vào thẻ hẹp.
5. **Lớp 5 — Kiểm Tra DOM Thật Chống Lộ Nội Dung Chưa Nói (`[PRE_REVEALED_SPOILER]`):**
   - Mở trình duyệt Chromium thật, đặt đồng hồ ngay sau mục số 1 và kiểm tra `getComputedStyle` của các mục `2..N` chưa tới lượt nói.
6. **Lớp 6 — Diệt Rác Khuôn Mẫu, Kiểm Chứng URL & Ảnh Chụp GitHub Live (`[TEMPLATE_POLLUTION]`, `[FAKE_OR_UNVERIFIED_URL]`, `[MISSING_GITHUB_SCREENSHOT]`):**
   - Mọi URL trên màn hình phải nằm trong `sources[].url`; nếu trích dẫn repo GitHub trên kênh công nghệ thì bắt buộc hiển thị ảnh chụp live thật từ `capture_live_web_proof.py`.
7. **Lớp 7 — Độ Tinh Khiết Phương Pháp Sản Xuất (`[WORKFLOW_VIOLATION]`):**
   - Chặn chèn ảnh báo/B-roll ngoài vào kênh `pure_code_canvas`; khóa trần `<= 5.2s/clip` an toàn ContentID cho `film_footage_recap`.
8. **Lớp 8 — Bảng Ảnh Bằng Chứng Chuẩn Tỷ Lệ Khung `16:9` / `9:16` (`qc/beat_audit_*.jpg`):**
   - Xuất bảng đối chiếu song song `THOẠI:` vs `HÌNH:` không bóp méo khung dọc/ngang để Agent duyệt mắt bằng `read_file` trước khi mở khóa `render.py video`.

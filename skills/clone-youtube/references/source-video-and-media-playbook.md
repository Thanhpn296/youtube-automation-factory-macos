# Cẩm Nang Khai Thác Source Phù Hợp HOẶC Vẽ Hình Phù Hợp Theo Phương Pháp Kênh Gốc (v3.0)

`clone-youtube` v3.0 trang bị 3 nhóm công cụ tạo hình ảnh độc lập tùy theo kết quả suy luận `creator_methodology` của kênh đối thủ:

---

## 1. Nhóm Kênh Vẽ Đồ Họa Code / Vector & Chụp Live Web/GitHub (`prepare_canvas_assets.py` + `capture_live_web_proof.py`)
Áp dụng cho `code_drawn_cards_plus_live_web_capture` (kiểu *Misha AI / VUTU Digital*) và `pure_code_canvas` (kiểu *Kênh Đất*):
1. **Vẽ Hình Minh Họa Vector Tùy Biến (`prepare_canvas_assets.py --draw-vectors` & `--logos`):**
   - Tải Logo SVG chính hãng sắc nét tuyệt đối từ SimpleIcons (`assets/logos/<slug>.svg`).
   - Vẽ trực tiếp các biểu tượng minh họa Flat-Editorial / Neo-Brutalist đồng bộ màu thương hiệu (`factory`, `storefront`, `goldBars`, `rocket`, `terminal`, `chartUp`, `chartCrash`, `githubRepo`, `cpu`, `shield`, `clock`, `globe`...) vào `assets/vectors/<key>.svg`.
2. **Chụp Live Web / GitHub Retina Qua CDP Tức Thì (`capture_live_web_proof.py`):**
   - Truy vấn API + DOM lấy chính xác số sao & lượt fork thời gian thực (`stars_vi_dot`), ẩn thanh cookie/signup và dùng `CDP Page.captureScreenshot` (không bao giờ bị treo timeout 30s bởi ảnh GIF/AVIF động!).
   - Tự động bóc tách tối đa 4 ảnh minh họa giao diện/sơ đồ thật từ README (`*_illust_XX.png`, tự chọn frame sắc nét nhất nếu là GIF/WebP động). **Bắt buộc** mở từng ảnh `*_illust_*.png` bằng `read_file` để lọc bỏ ảnh meme/badge trước khi đưa vào `liveRepoShowcaseCard`.

---

## 2. Nhóm Kênh Phim Tài Liệu Báo Chí & Phóng Sự Đa Chất Liệu (`research_videos.py` + `harvest_sources.py` + `vision_sources.py`)
Áp dụng cho `press_broll_documentary` (kiểu *@cáibát5.0* v6.7):
1. **Pha 2A — Trinh Sát Video Nguồn Đa Thế Giới (`research_videos.py`):**
   - Chia kịch bản thành 6–10 Thế Giới Chất Liệu (vùng nguyên liệu, phố xưa, nhà máy, phóng sự truyền hình, điểm bán đối thủ).
   - Ưu tiên xếp hạng `TIER_1_TV_NEWS_PRESS` (`VTV24`, `VTV Money`, `HTV`, `CafeF`, `VnExpress`, `Bloomberg`, `Reuters`) và `TIER_2_OFFICIAL_BRAND`, chặn cứng mukbang/vlog dạy nấu ăn/reaction, giới hạn `--max-per-channel 3` để kho nguồn đa dạng.
   - Mở `assets/harvest/research_preview_sheet.jpg` bằng `read_file`, lập kế hoạch `video_sources.json` chỉ định đúng mốc giây phần "thịt" thực địa (bỏ đoạn MC ngồi trường quay).
2. **Pha 2B — Cắt B-Roll Sạch & Săn Ảnh Báo HD `vi-VN` (`harvest_sources.py --video-plan`):**
   - Tự truyền `mkt=vi-VN&setlang=vi&cc=VN&ensearch=0` vào Bing Images để tên thương hiệu Việt không bị tự sửa sang tiếng Anh; tự nâng cấp URL CDN báo Việt về ảnh gốc HD `4:4:4` (`subsampling=0`) và hỗ trợ `--append` săn bồi nhiều vòng.
3. **Pha 2C — Khóa Tâm Khuôn Mặt Bằng Vision (`vision_sources.py`):**
   - Dò khuôn mặt đa góc + kiểm chứng sắc tố da/kết cấu để khóa `focalX% focalY%` (không bao giờ cắt cụt trán hay cắt đôi mặt ở mép khung `4:3`) và gắn cờ đỏ `wide_split_two_shot` cho cảnh phỏng vấn 2 người ngồi sát 2 rìa.

---

## 3. Nhóm Kênh Tóm Tắt Manga / Phim / Tự Quay A-Roll / AI Story
- **Manga/Manhwa (`ingest_comic_panels.py`):** Đọc tờ ghép trước -> Viết kịch bản -> Cắt XY-Cut đúng khung đã chọn với `--strict-balance` khóa đều mật độ giữa các chương và tẩy bóng thoại bằng OCR cục bộ.
- **Phim/Anime (`slice_source_footage.py`):** Dò cảnh phim gốc + cắt EDL `<= 5.0s` an toàn ContentID.
- **A-Roll / Screen (`process_aroll_footage.py`):** Whisper VAD cắt gọn khoảng lặng `> 0.35s` và giữ nguyên giọng thu thật.

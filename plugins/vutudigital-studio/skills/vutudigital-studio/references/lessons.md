# Sổ Tay 8 Bài Học Kỹ Thuật Bất Biến Dành Cho AI Agent Khi Sản Xuất Reels `Misha AI`

1. **Cấm dịch gượng thuật ngữ AI/GitHub sang tiếng Việt sai nghĩa:**
   - Tuyệt đối không dịch `GitHub Stars` thành `"ngôi sao"` (phải dùng **`sao trên GitHub`** / **`lượt sao`**), không dịch `token` thành `"lượng chữ tiêu tốn"` (phải giữ nguyên **`token`**), không gọi `skill/prompt template` là `"mẫu việc"` (phải gọi rõ **`mẫu câu lệnh viết sẵn`** / **`bộ quy chuẩn`**), và gọi tự nhiên **`repo`** khi giới thiệu kho mã nguồn trên GitHub.
2. **CTA Mở trao giá trị trực tiếp — Không bao giờ bắt comment từ khóa xin link:**
   - Kênh `Misha AI` hiển thị công khai tên `owner/repo` trên thanh tìm kiếm `vutuRepoSearchCta` để người xem tự lên GitHub tìm tải miễn phí ngay, sau đó thuyết phục người xem thả 1 Like + bình luận + theo dõi `Misha AI` để thuật toán đề xuất thêm nhiều mẹo AI hữu ích.
3. **Bắt buộc duyệt mắt bằng `read_file` trên ảnh minh họa trích xuất từ README của Repo:**
   - `capture_github_repo.py` đã tích hợp bộ chọn khung sắc nét nhất (`ImageFilter.FIND_EDGES` RMS) cho ảnh `.webp`/`.gif` động và loại bỏ huy hiệu/icon vuông. Tuy nhiên README của các repo đôi khi vẫn chèn ảnh meme hoặc ảnh reaction của streamer — AI Agent bắt buộc mở xem từng file `*_illust_*.png` bằng `read_file` để chỉ chọn ảnh giao diện/sơ đồ/báo cáo thật đưa vào `vutuRepoMediaShowcase`.
4. **Chụp GitHub không bị treo timeout 30s:**
   - Nhiều trang GitHub nhúng ảnh động AVIF/GIF lớn khiến `page.screenshot()` của Playwright chờ vô tận. `capture_github_repo.py` giải quyết triệt để bằng giao thức CDP `Page.captureScreenshot` tức thì.
5. **Đối sánh phân biệt hoa-thường cho từ viết tắt IN HOA trong TTS:**
   - Trong `synth_audio.py`, các khóa toàn chữ HOA (`k.isupper()` như `"AI"`, `"MP4"`, `"UI"`, `"UX"`, `"WEB"`) bắt buộc chạy regex có phân biệt hoa-thường để chữ `"ai"` ("bất kỳ ai") trong tiếng Việt không bị đọc nhầm thành `"A I"`.
6. **Chống nuốt phụ âm đầu câu và tiếng `whoosh` đè lời thoại:**
   - `trim_silence` trong `synth_audio.py` giữ ngưỡng `-50.0 dB` kèm đệm đầu/cuối `55ms` (`pad_head=0.055`), âm lượng Foley đặt ở `-27.5 dB` và tiếng chuyển cảnh `whoosh` đặt tại `sc_start - 0.16s` (nằm gọn trong khoảng nghỉ `0.32s` giữa 2 cảnh).
7. **Tắt phụ đề đáy mặc định (`hardsub: false`, `showMarquee: false`):**
   - Toàn bộ ý chính đã hiển thị to rõ trên thẻ Neo-Brutalist giữa màn hình (`.no-hardsub`), giúp khung hình sạch sẽ và không bị đè lên giao diện nút bấm/caption của Facebook Reels, TikTok hay Shorts.
8. **Chuẩn màu `yuv420p` TV-range & xóa cache phân đoạn bằng `--force`:**
   - Luồng ảnh JPEG từ CDP xuất ra `yuvj420p` full-range; `render.py` luôn ép bộ lọc `-vf "scale=in_range=pc:out_range=tv,format=yuv420p" -pix_fmt yuv420p -color_range tv -movflags +faststart` và kiểm tra mtime của toàn bộ tài nguyên (kèm cờ `--force`) để video tương thích 100% mọi thiết bị di động và không bao giờ dính khung hình cũ.
9. **Chống đứng hình tĩnh ("PowerPoint slide") bằng `runtime/draw_kit.js` & Nhịp cắt `4.5–7s / cảnh`:**
   - Rút kinh nghiệm từ giải phẫu khung hình `0.6s` của kênh gốc và bộ công cụ vẽ mã nguồn mở `lemomo-ai/lemo-opuscar` (`living-screencast`, `sketchnote`, `iso-infographic`): mọi thẻ đều phải vào bằng lò xo `DK.spring` + nén-giãn `DK.squash`, trôi nhẹ 2.5D liên tục, có con trỏ chuột `DK.cursorOverlay` lướt tới click tóe tia, nét bút SVG tự vẽ mũi tên/khoanh tròn/dấu tích, linh vật `DK.mascotBot` nháy mắt trên mép cửa sổ, khung Viewfinder 4 góc đỏ ở phần trên (`top: 224px`) và chia nhỏ clip `50s` thành `6–9` hoạt cảnh có hình vẽ SVG động (`vutuSvgFlowDiagram`, `vutuFilmstripTimeline`).

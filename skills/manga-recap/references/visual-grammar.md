# Visual Grammar v5.1 — Chuẩn Hình Ảnh, Cắt Khung & Chuyển Động "Genz Tóm Tắt"

## 1. Cấu Trúc Tổng Thể Khung Hình (16:9 — 1280×720 hoặc 1920×1080 @ 30fps)
- **Không hardsub:** Giữ khung hình sạch 100% để người xem tập trung hoàn toàn vào nét vẽ và biểu cảm nhân vật manga.
- **Watermark kênh (Layer trên cùng):** Chữ trắng đậm viền đen góc trên-trái (`Arial Black`, `font_size_ratio: 0.072`, `stroke_width_ratio: 0.0095`) hoặc logo PNG trong suốt.

## 2. Chuẩn Cắt Khung & Xóa Chữ Bóng Thoại (v4.1 — Script-First On-Demand)
- **Cắt theo đơn kịch bản (`extract_selected_panels.py`):** Chỉ cắt & xóa chữ đúng những khung đã chọn từ trang gốc trong `panel_plan.json` sau khi viết xong `script.md`.
- **Cắt chính xác từng viền đen (Zero-Oversplit Recursive XY-Cut):**
  - Tự nhận diện cả **rãnh trắng** lẫn **rãnh đen** (như trang bìa màu nền đen), yêu cầu rãnh liên tục `>= 99.2%` không cắt xuyên viền đen khung tranh.
  - Thứ tự đọc chuẩn: Nhật Bản `--rtl` (Phải → Trái, Trên → Dưới) hoặc Manhwa `--ltr`.
- **Xóa sạch chữ bóng thoại (`RapidOCR` PP-OCRv4 DBNet + Rec ONNX):**
  - Chỉ xóa vùng đã xác thực là chữ nằm trên nền giấy trắng tinh (`min_ch >= 225`, độ bão hòa thấp) → bóng thoại trắng tinh như bản gốc *Genz Tóm Tắt*, **bảo toàn 100% mắt, mặt và nét vẽ nhân vật**.
  - **Cấm tuyệt đối** để lọt trang QR nhóm dịch, banner web truyện hoặc ảnh nhạy cảm (NSFW).

## 3. Cấu Trúc Hook Mở Đầu Gọn & Cuốn (~6–10 Giây — Ưu Tiên Trang Bìa Màu Truyện)
1. **Tầng 1 — Cover / Color Ken Burns (`type: "hook_kenburns"`):** Ưu tiên lấy **trang bìa màu chính thức của bộ truyện (`cover.jpg`)** hoặc khung màu đẹp nhất, fade-in từ nền đen (`0.30s`), kéo pan/zoom siêu mượt (`1.05 → 1.18`) kèm câu Hook sắc lẹm.
2. **Tầng 2 (Tùy chọn nếu muốn tăng cao trào) — Cận Cảnh Cảm Xúc (`type: "hook_tremble"`):** 1 câu ngắn dẫn thẳng vào nhân vật/biến cố trên bức cận mặt toàn màn hình, zoom chậm (`1.06 → 1.14`) với độ rung thở **rất nhẹ** (`tremble_amp: 0.8–0.9`). Tổng thời lượng Hook giữ gọn trong **`6–10 giây`** (tổng ≤ 32 từ) rồi vào thẳng Scene 1!

## 4. Nền Chủ Đề Khói Fractal HD (`thematic_backdrop`)
- Sau mỗi lần **Board Reset** (`board_reset: true`, Zoom-Blur Wipe `0.34s`), nền trả về ảnh **khói fractal đa tầng HD** (`horror_fog` → `assets/backdrops/horror_fog_hd.png` hoặc `noir_smoke` → `assets/backdrops/noir_smoke_hd.png`).

## 5. Bảng Xếp Lớp Làm Tối — Tràn Viền, Êm Ái & Đa Dạng (CẤM RUNG / CHỚP)
- **Tràn viền không khung hộp (`panel_border_px: 0`):** Không đóng viền Polaroid, không để lộ viền xám ở lớp nền tối.
- **Làm tối đồng bộ:** Trong đúng `0.32s` thẻ mới bay vào, bảng cũ tối mượt xuống **`34%`** (`dim_factor: 0.34`), tạo chiều sâu 3 lớp rõ rệt.
- **Micro-zoom giữ khung nhẹ (`micro_zoom: 0.015`):** Tạo cảm giác khung hình có hơi thở sống động mà êm mắt.
- **6 nhóm / 15 hiệu ứng xuất hiện mượt (`Cubic Ease-Out`, `enter_duration: 0.32s`):**

| Ngữ cảnh / Hình dáng khung tranh | Hiệu ứng nên dùng (`enter`) | Lý do dàn dựng |
|---|---|---|
| Mở bối cảnh mới (sau `board_reset`), tỉnh dậy, hồi tưởng | `blur_fade` hoặc `fade` | Kéo nét từ mờ sang rõ êm ái, chuyển không khí mượt |
| Dải khung ngang liên tiếp / cảnh đối thoại | `wipe_left` (Manga phải→trái) hoặc `wipe_right` | Trải tranh mượt như lật từng khung truyện |
| Nhân vật nhìn từ trên cao, mối đe dọa ập xuống | `from_top` hoặc `from_top_right` | Khớp đúng hướng vật lý của hành động |
| Cột tranh đứng cao (`tall_left`/`tall_right`), cảm xúc dâng trào | `from_bottom` hoặc `wipe_top` | Tôn chiều cao khung tranh đứng |
| Cận mặt giật mình, cú twist, phát hiện bất ngờ | `pop_zoom` hoặc `drop_in` | Đặt gọn tại chỗ, khóa thẳng ánh mắt vào biểu cảm |
| Chuỗi hành động đa khung liên hoàn (`>>`) | Phối `from_left`, `from_right`, `from_top_left`, `from_bottom_right` | Chuyển động sống động như phim hoạt hình, không đơn điệu |

- **Quy tắc chống nhàm:** Không lặp `from_left` ↔ `from_right` liên tục; không dùng cùng 1 hiệu ứng quá 2 khung liền nhau; trong 1 cụm 4–5 khung phải có ít nhất 3 nhóm hiệu ứng khác nhau (hoặc để `enter: "auto"`).
- **CẤM TUYỆT ĐỐI:** Không dùng `shake` rung màn hình và không dùng `flash: "red" | "white"` trên khung kể chuyện thường.

## 6. Kết Phim Điện Ảnh (`outro_scroll`) & Che Kiểm Duyệt (`bright_blur`)
- **Kết phim:** Phá khung thẻ, kéo pan dọc chậm toàn màn hình lên khung kết kinh điển rồi fade-out đen mượt (`0.95s`).
- **Che kiểm duyệt máu me YouTube:** Ưu tiên `censor_mode: "bright_blur"` kèm tọa độ tương đối `censor_boxes=[[x1,y1,x2,y2]]` (elip mờ sáng giữ màu giấy trắng, không tạo vệt xám đục) hoặc `"full_blur"`.

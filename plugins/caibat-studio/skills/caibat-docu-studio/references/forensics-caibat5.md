# Giải Phẫu Trọn Bộ 4 Video Kênh "Cái Bát 5.0" (`@cáibát5.0`) — Chuẩn v3.0

Tổng hợp số liệu đo đạc trực tiếp từ `0:00` đến hết trên **4 video đầy đủ (`45 phút`, `938` khung hình soi mắt)**, báo cáo **`rea-video` 60fps** (`rhythm.md`, `sound.md`), tách stem **UVR MDX-Net** và **12 thumbnail**:

## 1. Bảng Đối Chiếu Toàn Diện 4 Video
| # | Video ID & Chủ đề | Thể loại | Thời lượng | View | Nhịp cắt mở 90s | Nhịp cắt TB toàn tập | Nhịp thoại | RMS tổng |
|---|---|---|---|---|---|---|---|---|
| 1 | `ARGEYs1TFbY` — *Thế Giới Di Động* | Doanh nghiệp / Chiến tranh giá | `10:00` | `324k` | `21` shot (`~4,3s`) | `6,25s` | `239` từ/phút | `-17,5 dB` |
| 2 | `d1xw-fiMq1w` — *Viễn Thông A* | Doanh nghiệp / Sụp đổ | `11:20` | `26,8k` | `19` shot (`~4,7s`) | `6,87s` | `237` từ/phút | `-17,6 dB` |
| 3 | `ZqVeAc7WxeA` — *Tiệm mắt kính* | Bóc ngành hàng | `11:07` | `218k` | Tiểu phẩm `38s` | `7,58s` | `263` từ/phút | `-23,3 dB` |
| 4 | `FooL44bws08` — *Thầy dạy làm giàu* | Bóc phốt xã hội | `12:28` | `188k` | Clip sốc + Bóc giá | `7,12s` | `265` từ/phút | `-17,2 dB` |

## 2. Chi Tiết Ngôn Ngữ Hình Ảnh Chuẩn Xác Ở Mức 1080p (Hiệu Chuẩn Lên v3.0)
1. **Cách lấy nguồn & dùng hình (`harvest_sources.py`):**
   - Trong `90s` mở đầu của `ARGEYs1TFbY` và `d1xw-fiMq1w`, kênh dùng tới `12–16` ảnh/clip **đúng logo, mặt tiền cửa hàng, banner quảng cáo và chân dung CEO thật** (mặt tiền TGDĐ, banner "Giá rẻ quá", CellphoneS, Di Động Việt, Hoàng Hà Mobile, fanpage Viễn Thông A, ông Vương Việt Thường, ông Nguyễn Đức Tài). Tuyệt đối không chèn ảnh stock chung chung thế chỗ thương hiệu chính.
   - Nhịp cắt ở đoạn mở đầu là **`2,0s–4,0s` mỗi shot** (`f_0001 → f_0009 → f_0012 → f_0015 → f_0018 → f_0021`), chuyển cảnh chủ yếu bằng **`cut` dứt khoát (`~75%`)**, chỉ dùng `white flash` ở vài điểm chuyển lớn.
2. **Cách vẽ Mascot & Vector Editorial (`mascot-vectors.js` v3.0):**
   - **Mascot "Thằng Cái Bát" thật (`ARGEYs1TFbY/frames/f_0016.jpg` & `12/12` thumbnails):** **KHÔNG đeo kính**; đầu comic 3/4 tóc đen dựng hất ngược, lông mày rậm cong, mắt hạnh liếc ngang, áo thun xanh dương cổ tròn có túi ngực `#1355EE`, quần đùi xanh lá chấm đen `#2AE82A` có dây rút, tất trắng và giày thể thao xám-đỏ-trắng.
   - **Đồ họa thông tin (`f_0009`, `f_0015`, `f_0028`, `f_0165`):** **KHÔNG có viền đen comic**! Tất cả cửa hàng Isometric trên điện thoại, dãy phố cửa hàng đối thủ có vỉa hè sọc trắng-đen, cánh tay áo vest xanh navy cầm kéo bạc cắt huy hiệu nhân sự tròn không viền, và biểu đồ cột 3D hai tông kèm đường nét đứt trắng đều theo phong cách **Flat Editorial / Isometric tinh sạch**.
3. **Báo chí in & Bản đồ thật (`f_0104`, `f_0138`, `f_0152`, `d1xw/f_0189`):**
   - Tờ báo dùng **thân bài chữ serif báo in**, góc trái là **khung giọt nước đỏ/xanh (`border-radius: 50% 50% 6px 50%`) lồng ảnh thật** của CEO hoặc cửa hàng, tiêu đề báo (`Markettimes`, `CafeF`...), nền `$` làm mờ DOF nông (`blur(1.4px)`) hoặc giấy microfilm xước dọc, thêm nút kính lúp `[[zoom]]`.
   - Bản đồ luôn đặt ghim giọt nước vàng nhân đỏ lên **bản đồ đường phố thực tế tối màu** (`CartoDB @2x`) chứ không vẽ hình chữ S đơn sơ.
4. **Thumbnail (`all_12_thumbs.jpg`):** Ngoài viền vàng `#FFD400`, huy hiệu bát cơm trắng cười góc trái, ảnh thật thương hiệu + ảnh lồng + mũi tên đỏ + Mascot không kính + chữ 2 dòng viền đen dày, còn thường xuyên ghép **mây bão đỏ & tia sét vàng** (`Viễn Thông A`, `Tiki`) để tăng kịch tính click.

# Kinh Thánh Ẩn Dụ & Bảng Beat — `redis-mot-luong`

## 1. Kinh thánh ẩn dụ (Metaphor Bible)
- **Đạo cụ xương sống (Spine Prop):** Chip Redis + nhân vật 1 người làm + băng chuyền lệnh (`GET / SET / INCR`) — xuất hiện ở phần cơ chế và quay lại ở cảnh kết (Full-Circle Callback).
- **Ẩn dụ 1 (Đa luồng & Khóa):** Nhiều lập trình viên xếp hàng nối dây vào 1 ổ khóa bảo vệ ô dữ liệu `42` → người giữ khóa có dấu tick xanh, 4 người còn lại đổi biểu cảm đổ mồ hôi (`dev_stressed`) + đồng hồ chờ + chip CPU rung lắc (`context switch`).
- **Ẩn dụ 2 (Vật lý độ trễ):** Thanh RAM `~100 ns` (6 px) đặt cạnh thanh SSD `~150 µs` (6.000 px) — camera kéo dọc theo thanh đỏ dài ngoằng rồi zoom-out hiện tỷ lệ `chậm hơn ≈ 1.000 lần`.
- **Ẩn dụ 3 (I/O Multiplexing & Giới hạn):** 10 thiết bị nối dây vào hộp Linux `epoll`, chỉ các kết nối sẵn sàng bật viền vàng đẩy sang chip Redis; khi lệnh nặng `KEYS *` màu đỏ chen vào, băng chuyền đóng băng, biểu đồ độ trễ vọt đỉnh.

## 2. Bản đồ Canvas
- **Khu A · Hook `(0, 0)`:** Laptop ứng dụng — `[Redis]` — PostgreSQL + lưới 64 nhân CPU (chỉ 1 nhân sáng vàng).
- **Khu B · Đa luồng & Khóa `(3000, 0)`:** 5 → 9 nhân vật xếp hàng trước ổ khóa & ô `42`.
- **Khu C · Redis & Thang đo RAM/SSD `(6000, 0)` & `(5400, 1500)`:** Chip Redis + 1 người làm + băng chuyền lệnh; xuống dưới là thang đo 6 px vs 6.000 px.
- **Khu D · I/O Multiplexing & Giới hạn `(8800, 0)`:** 10 client → Linux `epoll` → Redis → băng chuyền; tái sử dụng khu này cho cảnh `KEYS *` và `Redis 6 I/O threads`.
- **Khu E · Bằng chứng `(11400, 0)`:** Tài liệu Redis + Linux → số vàng khổng lồ `1.000.000 yêu cầu / giây`.
- **Kết · Zoom-out `(5600, 250, z=0.135)` → đẩy vào Khu C `(5880, -60, z=1.25)`** với dòng chữ nhấn *"loại bỏ mọi lý do phải **chờ đợi**"*.

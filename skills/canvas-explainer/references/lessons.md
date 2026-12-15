# Nhật Ký Tự Tiến Hóa Skill (`lessons.md`)

> Nguyên tắc từ tác giả kênh Đất (`jnKCqLEINSs`): *"Sau mỗi video, tổng kết mọi lỗi người dùng đã bắt sửa và ghi lại vào đây để skill ngày càng sắc hơn."*

- **2026-12-11 (từ demo SQLite cũ):** Tránh dựng kiểu slide PowerPoint (khung hộp chữ dài); luôn dùng logo thật + nhân vật minh họa viền nâu + mật độ micro-beat mỗi 2–4 giây.
- **2026-12-11 (từ demo Redis 1 luồng):** Khi vẽ thang đo cực dài (thanh SSD 6.000 px), đặt `Y` cách xa khu trên (`>= 1.500 px`) và `.hide()` ngay sau khi lia đi để không thò vào khung của khu kế tiếp.
- **2026-12-11 (từ demo Redis thumbnail):** Khi đặt logo có màu (như Redis đỏ) vào trong `C.chip(...)`, thêm `class="keep"` vào thẻ `<img>` nếu không muốn CSS tự động đổi logo sang màu trắng.
- **2026-12-11 (từ `jnKCqLEINSs`):** Không bật `S.drift` (zoom chậm rì) kéo dài suốt cả cảnh — chỉ dùng khi thực sự có chủ đích; giữ chuyển động dứt khoát rồi dừng gọn.
- **2026-12-11 (góp ý từ clip `git-anh-chup` — khoảng dừng nhiều quá):** Edge TTS tự chèn ~1.0s khoảng lặng đầu/cuối mỗi câu khiến khoảng nghỉ thực tế lên tới 1.3–1.9s (bản gốc kênh Đất chỉ nghỉ `0.28–0.52s`). Đã thêm `trim_silence()` tự cắt khoảng lặng thừa vào `scripts/tts.py` (kèm dịch mốc từng từ chuẩn xác) và siết `pause_sentence=0.28s`, `pause_section=0.22s`.

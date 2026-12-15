# Nhật Ký Kỹ Thuật Bất Biến — `volamlanloc-studio` (v3.0)

1. **Zero-Spoiler Speak-To-Reveal:** Không bao giờ hiện trước hoặc hiện mờ ý số 2..N khi giọng đọc mới ở ý số 1.
2. **Phân biệt Hoa–Thường cho từ viết tắt TTS:** Khóa IN HOA (`AI`, `UI`, `CEO`) chạy regex phân biệt hoa-thường để không đọc nhầm chữ `ai` tiếng Việt.
3. **Khóa tâm mặt Vision (`vision_sources.py`):** Tránh đặt cảnh `wide_split_two_shot` vào thẻ hẹp gây cắt mặt ở mép khung.
4. **Chụp Live Web/GitHub qua CDP:** Tránh treo timeout 30s trên trang có ảnh GIF/AVIF lớn và luôn soi mắt ảnh minh họa bằng `read_file`.
5. **TV-range `yuv420p` & `--force`:** Giữ chuẩn màu đồng nhất trên mọi thiết bị di động/trình duyệt.

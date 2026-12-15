# Hồ Sơ Cấu Hình Chuẩn Hóa & Kiến Trúc Sản Xuất Kênh `Misha AI` (`v2.1.0`)

Tài liệu tham chiếu đồng bộ trực tiếp với [channel_profile.json](../channel_profile.json) để AI Agent nắm rõ các khóa thông số kỹ thuật bất biến của kênh **`Misha AI`**:

- **Tên kênh & Nhận diện thương hiệu:** `Misha AI` (`brandName: "MISHA AI"`, `brandTag: "AI"`, nền giấy chấm kem `#F2EDE2`, thẻ `#FFFDF8` viền `#1A1A1A` `3px` bóng cứng `7px 7px 0 #1A1A1A`).
- **Định dạng đầu ra:** Khung dọc `1080×1920 @ 30fps`, `CRF 17`, `H.264 High yuv420p (TV color range) + faststart`.
- **Phụ đề & Chữ chạy đáy:** Mặc định tắt hoàn toàn (`hardsub_enabled: false`, `show_bottom_marquee: false`) để toàn bộ thông tin tập trung trên hệ 18 thẻ Neo-Brutalist căn giữa màn hình.
- **Khung thời lượng vàng:** **`40 – 60 giây`** (`170 – 215 từ` ở tốc độ `+14%`; riêng chuỗi bài học đánh số tập `series_lesson` cho phép `65 – 90 giây` khi bật `meta.allowLongSeries: true`).
- **Giọng đọc & Âm thanh:** `vieneu:Adam bựa` (`temperature: 0.58`, `tts_rate: "+14%"`, hỗ trợ nhân bản giọng cá nhân `vieneu_clone:` qua `enroll_personal_voice.py`), `0% BGM`, 4 tiếng UI Foley 48 kHz (`pop`, `ding`, `whoosh`, `click`) ở `-27.5 dB`, chuẩn hóa tổng thể **`-14.0 LUFS`**.
- **Chuẩn hình ảnh cho Repo GitHub:** Hiển thị đồng thời ảnh chụp trang chủ + kính lúp số sao thực tế (`vutuRepoSkillCard`) và ảnh minh họa giao diện/báo cáo thật trích xuất từ README (`vutuRepoMediaShowcase`).
- **Chuẩn thuật ngữ & CTA Mở:** Dùng tự nhiên **`sao trên GitHub`**, **`token`**, **`repo`** (chặn cứng lỗi dịch gượng `"ngôi sao"`, `"lượng chữ tiêu tốn"`, `"mẫu việc"`). Cuối clip dùng `vutuRepoSearchCta` hướng dẫn tìm trực tiếp theo tên `owner/repo` trên màn hình + thuyết phục thả Like, bình luận và theo dõi `Misha AI` để nhận thêm đề xuất mẹo AI hữu ích.

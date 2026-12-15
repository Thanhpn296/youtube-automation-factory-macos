# Misha AI Reels Studio (`Misha AI` · v2.1.0 — Tối Ưu Toàn Diện Cho AI Agent Tự Làm Nội Dung)

Hệ thống hợp nhất toàn bộ dây chuyền cho **AI Agent** tự động nghiên cứu, viết kịch bản và dựng Reels dọc `1080×1920 @ 30fps` cho kênh **Misha AI**, gồm **2 skill độc lập** phối hợp liền mạch:

1. **`skills/vutudigital-scriptwriter`** — **Skill Dành Cho AI Agent Nghiên Cứu Sự Thật / GitHub Repo & Viết Kịch Bản Nói Tường Minh (`40–60s`):**
   - Tích hợp công cụ quét & chụp live GitHub `capture_github_repo.py` (lấy số sao thực tế + tự động trích xuất ảnh minh họa giao diện sắc nét nhất từ README) và `research_topic_dossier.py` (100% không dùng API key).
   - Có **Bảng quy tắc thuật ngữ AI & GitHub bắt buộc cho AI Agent** (`sao trên GitHub`, `token`, `repo`; chặn cứng lỗi dịch gượng `"ngôi sao"`, `"lượng chữ tiêu tốn"`, `"mẫu việc"`), quy tắc duyệt mắt ảnh minh họa bằng `read_file`, khép kín ví dụ đầu ra và **CTA Mở không giấu link** (hướng dẫn tìm trực tiếp theo tên repo + thuyết phục Like/Bình luận/Theo dõi để nhận đề xuất mẹo AI).
   - Cổng kiểm định 10 trục `audit_vutu_script.py` (`/100 điểm`, bắt buộc `PASS >= 95/100, 0 Errors`).

2. **`skills/vutudigital-studio`** — **Skill Dành Cho AI Agent Dựng Video Reels Dọc `1080×1920 @ 30fps` Bằng Code:**
   - Render 100% bằng HTML/CSS/SVG deterministic qua Chromium CDP đa luồng (`H.264 High yuv420p + faststart`) trên nền Sổ Tay Giấy Chấm Kem `#F2EDE2` thương hiệu **`[ MISHA AI ] [ AI ]`** (`hardsub: false` mặc định).
   - Hệ **18 loại cảnh Neo-Brutalist** bao gồm `vutuRepoSkillCard` (ảnh chụp GitHub live + kính lúp phóng to nút `☆ Star`), `vutuRepoMediaShowcase` (trình chiếu ảnh minh họa giao diện/báo cáo thật từ repo) và `vutuRepoSearchCta` (thanh tìm kiếm trực tiếp tên `owner/repo` + nút Like/Bình luận/Theo dõi).
   - Tổng hợp giọng GPU 48 kHz `vieneu:Adam bựa` (`temp=0.58`, `+14%`) hoặc nhân bản giọng cá nhân thật từ 8 giây ghi âm (`enroll_personal_voice.py`) + 4 tiếng UI Foley (`pop`, `ding`, `whoosh`, `click`), `0% BGM`, chuẩn `-14.0 LUFS` và Cổng chặn cứng 7 lớp `audit_and_validate.py --strict`.

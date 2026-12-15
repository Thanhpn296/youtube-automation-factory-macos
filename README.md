# YouTube Multi-Channel Automation Factory (macOS Apple Silicon / M6 Edition)

Hệ thống sản xuất video đa kênh YouTube & đăng lịch tự động 24/7 dành cho **Antigravity** trên **Mac mini Apple Silicon (M1–M6)**.

---

## Cài Đặt Siêu Nhanh Bằng Antigravity Trên Mac mini M6

Sau khi cài Antigravity trên máy Mac mini mới, bạn chỉ cần mở chat và dán **đúng 1 câu lệnh này**:

> **"Hãy đọc link GitHub `<DÁN_LINK_REPO_CỦA_BẠN>` và làm theo đúng file `AGENT_INSTALL_GUIDE.md` để tự động cài đặt toàn bộ hệ thống làm clip và đăng YouTube 24/7 lên máy Mac mini này giúp tôi."**

---

## Bên Trong Hệ Thống Gồm Những Gì?

### 1. Nhà Máy Đúc Kênh Mới (Reverse-Engineering & Skill Factory)
- `skills/clone-youtube` (v3.0 Dual-Skill Factory): Giải phẫu kênh đối thủ → tự biên dịch ra bộ đôi `<slug>-scriptwriter` + `<slug>-studio`.
- `skills/rea-video`: Giải phẫu từng shot của video tham khảo.

### 2. 5 Dây Chuyền Sản Xuất Video Theo Kênh
1. **Misha Tóm Tắt (Manga Recap 16:9 — Auto 24/7):** `skills/al-anime-scriptwriter` + `skills/manga-recap` + `automation/` + `sidecars/`
2. **Cái Bát 5.0 / Tô Cơm (Phim tài liệu kinh doanh 16:9):** `plugins/caibat-studio`
3. **Võ Lâm Lăn Lóc (Hoạt hình Lật Đật Vector/SVG 16:9):** `plugins/volamlanloc-studio`
4. **Misha AI / VUTU Digital (Shorts/Reels 9:16 Sổ Tay Neo-Brutalist):** `plugins/vutudigital-studio`
5. **Kênh Đất (Tech Explainer 16:9 Infinite Canvas tối):** `skills/canvas-explainer`

### 3. Công Cụ Dựng & Tạo Hình Bổ Trợ
- `skills/muse-us-vpn-video`: Tạo video 3D AI motion ($0 API) qua Muse.ai + US VPN.
- `skills/video-use` & `skills/video-use-remote`: Dựng & chỉnh màu video theo hội thoại (local & remote SSH).

### 4. Lớp Tự Động Hóa 24/7 & Upload YouTube Studio
- `sidecars/misha-daily-manga-producer` (`17:30` VN hằng ngày): Tự lấy truyện, viết kịch bản, render video bằng `h264_videotoolbox`, vẽ thumbnail, upload & hẹn lịch YouTube Studio.
- `sidecars/misha-daily-youtube-publisher` (`11:30` & `19:30` VN hằng ngày): Tự kiểm tra trạng thái Public & bản quyền hoặc đăng gói sẵn sàng.
- `automation/scripts/youtube_cloak_uploader.py`: Upload tự động bằng CloakBrowser (chỉ cần đăng nhập 1 lần duy nhất).

---

## Lưu Ý Bảo Mật
- Repository này **KHÔNG** chứa API key, mật khẩu, cookies hay profile trình duyệt.
- Khuyến nghị để repository ở chế độ **Private** trên GitHub để bảo vệ toàn bộ prompt, cấu trúc kênh và bộ nhận diện thương hiệu của bạn.

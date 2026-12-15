# AGENT_INSTALL_GUIDE — Hướng Dẫn Tự Động Cài Đặt Trên Mac mini M6 (Dành Cho Antigravity AI)

> **Dành cho AI Agent (Antigravity trên macOS Apple Silicon):**
> Khi người dùng đưa bạn link GitHub của repository này và yêu cầu cài đặt toàn bộ hệ thống làm clip & đăng YouTube tự động 24/7 lên máy Mac mini, hãy thực hiện tuần tự đúng **6 bước** dưới đây.

---

## Bước 1: Kiểm Tra Môi Trường macOS
Chạy kiểm tra kiến trúc chip, Homebrew, Python, Git, và quyền ổ đĩa:
```bash
uname -a
sw_vers
which brew git ffmpeg python3 node
```
- Nếu thiếu `brew`, hướng dẫn người dùng cài Homebrew trước (`https://brew.sh`), rồi tiếp tục.
- Kiểm tra Google Chrome đã cài tại `/Applications/Google Chrome.app` chưa (nếu chưa, có thể cài qua `brew install --cask google-chrome` nếu người dùng đồng ý).

---

## Bước 2: Clone Repo & Chạy Trình Cài Đặt Tự Động `install_macos.sh`
```bash
git clone <GITHUB_REPO_URL> "$HOME/youtube-automation-factory-macos"
cd "$HOME/youtube-automation-factory-macos"
chmod +x install_macos.sh
./install_macos.sh
```
Script `install_macos.sh` sẽ tự động làm toàn bộ các việc sau:
1. Cài `ffmpeg`, `python@3.11`, `node`, `tesseract` qua Homebrew.
2. Kiểm tra phần cứng Apple Silicon `h264_videotoolbox`.
3. Tạo 2 môi trường Python độc lập:
   - `~/.gemini/tools/rea-video/.venv` (PyTorch Apple Silicon MPS, `vieneu`, `sherpa-onnx`, `rapidocr-onnxruntime`, `faster-whisper`, `opencv`, `librosa`, `yt-dlp`, `edge-tts`, `playwright`).
   - `~/.gemini/tools/youtube-browser/.venv` (`cloakbrowser`, `playwright`, `pillow`, `yt-dlp`).
4. Copy trọn bộ **3 Plugins** (`caibat-studio`, `volamlanloc-studio`, `vutudigital-studio`) vào `~/.gemini/config/plugins/`.
5. Copy trọn bộ **8 Skills** (`al-anime-scriptwriter`, `manga-recap`, `clone-youtube`, `canvas-explainer`, `rea-video`, `muse-us-vpn-video`, `video-use`, `video-use-remote`) vào `~/.gemini/config/skills/`.
6. Khởi tạo thư mục vận hành tự động tại `~/YouTubeFactory/misha-tom-tat/_automation/` (kèm `scripts/`, `misha_branding/`, `queue.json`, `state.json`).
7. Cài đặt và **TỰ ĐỘNG BẬT SẴN (`enabled: true`)** 3 **Antigravity Sidecars 24/7** + 3 **Plugins** trong `~/.gemini/config/config.json` (mở Antigravity lên là toàn bộ lịch cron đã có sẵn và chạy ngay):
   - `mac-agent-daily-healthcheck` (`08:00` giờ VN hằng ngày — kiểm tra ổ đĩa, hàng đợi, lịch sử đăng)
   - `misha-daily-manga-producer` (`17:30` giờ VN hằng ngày — sản xuất full video & hẹn lịch)
   - `misha-daily-youtube-publisher` (`11:30` & `19:30` giờ VN hằng ngày — xác minh Public & bản quyền)
8. Chạy `optimize_mac_agent_247.sh`: cài **LaunchAgent tự mở Antigravity khi bật máy Mac**, tắt **App Nap**, và chặn **Spotlight** quét thư mục render `~/YouTubeFactory`.

---

## Bước 3: Kiểm Tra Tự Chẩn Đoán (Smoke Test)
Chạy các lệnh sau để xác nhận 100% thành phần hoạt động trên Apple Silicon:
```bash
# 1. Kiểm tra PyTorch Apple Silicon MPS & VieNeu-TTS
"$HOME/.gemini/tools/rea-video/.venv/bin/python" -c "import torch, cv2, PIL, vieneu; print('PyTorch:', torch.__version__, 'MPS:', torch.backends.mps.is_available())"

# 2. Kiểm tra CloakBrowser
"$HOME/.gemini/tools/youtube-browser/.venv/bin/python" -c "import cloakbrowser, playwright; print('CloakBrowser OK')"

# 3. Kiểm tra Queue Manager
"$HOME/.gemini/tools/rea-video/.venv/bin/python" "$HOME/YouTubeFactory/misha-tom-tat/_automation/scripts/queue_manager.py" status

# 4. Kiểm tra Encoder phần cứng Apple Silicon
"$HOME/.gemini/tools/rea-video/.venv/bin/python" -c "import sys; sys.path.insert(0, '$HOME/.gemini/config/skills/manga-recap/scripts'); import render_recap; print('Detected GPU Encoder:', render_recap.detect_gpu_encoder())"
```
Kết quả kỳ vọng:
- `MPS: True`
- `CloakBrowser OK`
- `Detected GPU Encoder: h264_videotoolbox`

---

## Bước 4: Đăng Nhập YouTube Studio 1 Lần Duy Nhất (Cần Người Dùng Thao Tác)
> **Lưu ý bảo mật:** Không bao giờ tự vượt CAPTCHA hay tự nhập mật khẩu hộ người dùng. Hãy chạy lệnh mở cửa sổ CloakBrowser và mời người dùng đăng nhập trực tiếp 1 lần:
```bash
"$HOME/.gemini/tools/youtube-browser/.venv/bin/python" "$HOME/YouTubeFactory/misha-tom-tat/_automation/scripts/youtube_cloak_uploader.py" --login
```
Sau khi người dùng đăng nhập vào YouTube Studio (`Misha Tóm Tắt`) và đóng cửa sổ, toàn bộ cookies/session sẽ được lưu bền vững tại:
`~/YouTubeFactory/misha-tom-tat/_automation/cloak_youtube_profile/`

---

## Bước 5: Cấu Hình Mac mini Chạy 24/7 Không Ngủ (Always-On)
Nhắc người dùng (hoặc chạy nếu được cấp quyền) tắt chế độ sleep của Mac mini:
```bash
sudo pmset -a sleep 0 disksleep 0 displaysleep 10 autorestart 1
```
Và đảm bảo Antigravity được mở tự động khi khởi động máy (**System Settings → General → Login Items**).

---

## Bước 6: Khởi Động Lại Antigravity & Báo Cáo Hoàn Tất
Yêu cầu người dùng **khởi động lại Antigravity** để nạp toàn bộ 3 plugins, 8 skills và 2 sidecars mới cài.
Sau khi hoàn tất, báo cáo ngắn gọn cho người dùng:
- Đường dẫn workspace `~/YouTubeFactory/misha-tom-tat`
- Trạng thái MPS & `h264_videotoolbox`
- Trạng thái đăng nhập CloakBrowser YouTube Studio
- Danh sách 5 dây chuyền kênh đã sẵn sàng (`Misha Tóm Tắt`, `Cái Bát 5.0 / Tô Cơm`, `Võ Lâm Lăn Lóc`, `Misha AI`, `Kênh Đất`).

---

## Ghi Chú Chuyển Đổi Windows → macOS Apple Silicon
- **Video Encoder:** `render_recap.py` đã được nâng cấp tự động nhận diện `h264_videotoolbox` (Apple Media Engine) thay cho `h264_nvenc`.
- **AI Acceleration:** PyTorch dùng `mps` (Metal) thay cho `cuda`.
- **OCR:** Dùng `rapidocr-onnxruntime` (đa nền tảng, không phụ thuộc `winocr` của Windows).
- **Fonts:** `build_youtube_pack.py` ưu tiên dùng font hệ thống macOS hỗ trợ tiếng Việt đầy đủ (`Arial Bold.ttf`, `Tahoma Bold.ttf`, `HelveticaNeue.ttc`, `SFNS.ttf`).
- **Bảo mật:** 100% cục bộ, tuyệt đối không sử dụng hay lưu trữ Gemini API key / mật khẩu / cookies trong repo.

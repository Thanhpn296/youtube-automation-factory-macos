# Cẩm Nang Lời Thoại, Giọng Đọc & Phiên Âm TTS Dành Cho AI Agent — Kênh `Misha AI`

## 1. Cấu Trúc 5 Nhịp Chuẩn Khung Vàng `40 – 60 Giây` (`170 – 215 Từ`)
1. **Nhịp 1 — Hook (`0–7s`, `2 câu`):** Nổ thẳng nỗi đau / chi phí công cụ trả phí cũ + tên giải pháp miễn phí (`0` lời chào mở đầu!).
2. **Nhịp 2 — Bằng Chứng GitHub Live (`7–16s`, `2 câu`):** Nêu số **`sao trên GitHub`** kèm ảnh trang chủ + kính lúp số sao thật (`vutuRepoSkillCard`).
3. **Nhịp 3 — Trình Chiếu Ảnh Minh Họa Repo (`16–27s`, `2–3 câu`):** Mô tả trực quan các tính năng/báo cáo đang hiển thị trên ảnh `assets/github/<slug>_illust_*.png` (`vutuRepoMediaShowcase`).
4. **Nhịp 4 — 3 Bước Thực Hành & Đầu Ra Khép Kín (`27–41s`, `3–5 câu`):** Đọc rõ `Bước 1 → Bước 2 → Bước 3` và chỉ rõ kết quả cụ thể nhận được khác lúc trước ra sao.
5. **Nhịp 5 — CTA Mở Không Giấu Link (`41–52s`, `3 câu ngắn`):** Hướng dẫn tìm trực tiếp theo tên repo đang hiện trên màn hình + thuyết phục thả 1 Like, để lại bình luận và theo dõi `Misha AI` để thuật toán đề xuất thêm nhiều mẹo AI hữu ích (`vutuRepoSearchCta`).

## 2. Quy Tắc Ngôn Ngữ & Thuật Ngữ Bắt Buộc Cho AI Agent
- **Ngôi xưng:** Luôn xưng **`mình`**, gọi người xem là **`bạn`** (cấm `"tôi"`, `"các sếp"`, `"các bro"`, `"anh em"`).
- **Độ dài câu TTS:** `8 – 18 từ / câu` (trần cứng `<= 22 từ`), mỗi câu `1` ý đơn đủ Chủ ngữ + Động từ + Kết quả tường minh.
- **Thuật ngữ AI/GitHub hợp lý:**
  - `GitHub Stars` → **`sao trên GitHub`** / **`lượt sao`** (cấm tuyệt đối `"ngôi sao"`).
  - `Token` → **`token`** / **`lượng token tiêu hao`** (cấm tuyệt đối `"lượng chữ tiêu tốn"`).
  - `Repository` → **`repo`** / **`repo miễn phí`** / **`repo mã nguồn mở`**.
  - Cấm tự bịa danh từ ghép tối nghĩa như `"mẫu việc"`, `"bản mẫu chốt đơn"`, `"khung trò chuyện"`.

## 3. Quy Tắc Phiên Âm TTS (`VieNeu-TTS v3 Turbo` · Giọng `Adam bựa` · `+14%`)
- Các từ viết **IN HOA toàn bộ** trong `channel_profile.json -> script_dna.pronunciation_map` (`"AI": "A I"`, `"MP4": "Mờ Pê bốn"`, `"UI": "U I"`, `"UX": "U Ích"`, `"WEB": "oép"`) được `synth_audio.py` thay thế **phân biệt chữ hoa-thường** để `"AI"` không bao giờ nhận nhầm từ `"ai"` tiếng Việt.
- Các từ tiếng Anh viết thường/riêng (`"GitHub": "Gít Hấp"`, `"repo": "rê pô"`, `"like": "lai"`, `"Cursor": "Cơ Sơ"`, `"Agent": "ây dần"`) được ánh xạ tự động. Riêng `"token"` giữ nguyên vì `VieNeu v3` đọc chữ `"token"` tự nhiên chuẩn 100%.
- Mỗi khi xuất hiện tên riêng repo mới lạ chưa có trong `pronunciation_map`, AI Agent cần kiểm tra `master_audio.wav` qua `faster-whisper` và bổ sung phiên âm tiếng Việt nếu cần.

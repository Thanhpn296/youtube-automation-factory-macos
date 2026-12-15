# Quy Trình Nghiên Cứu Hồ Sơ Sự Thật & Trích Xuất Ảnh Minh Họa Repo Dành Cho AI Agent (`Misha AI`)

Vì toàn bộ nội dung của kênh **`Misha AI`** do **AI Agent** trực tiếp nghiên cứu và biên soạn, quy tắc sống còn số 1 là **Zero-Hallucination Primary Research**: AI Agent tuyệt đối không được đoán mò số sao, bịa tính năng hay miêu tả giao diện khi chưa chạy công cụ thu thập và mở mắt Vision (`read_file`) kiểm chứng trực tiếp.

---

## 1. Cách AI Agent Tự Động Săn Repo AI Mới & Nhiều Sao Trên GitHub (100% Không Dùng API Key)

Khi người dùng yêu cầu: *"Tìm các repo AI gần đây trên GitHub nhiều sao để làm 3–4 clip cho kênh Misha AI"*:
1. **Truy vấn trực tiếp GitHub Public Search API (không cần token/key) hoặc `search_web`:**
   - Lọc repo mới nổi nhiều sao trong 3–12 tháng gần nhất:
     `https://api.github.com/search/repositories?q=topic:ai+created:>2025-06-01&sort=stars&order=desc&per_page=15`
   - Hoặc lọc repo AI được cập nhật sôi động có lượng sao lớn:
     `https://api.github.com/search/repositories?q=ai+stars:>30000+pushed:>2026-01-01&sort=stars&order=desc&per_page=20`
2. **Tiêu chí AI Agent chọn Repo lên sóng `Misha AI` (Loại bỏ thư viện thuần backend khô khan):**
   - **CHỌN:** Repo giải quyết nỗi đau trực diện, dễ hình dung ngay trong 5 giây đầu cho người dùng AI hàng ngày (tạo/nhân bản giọng nói, dựng & sửa video, thiết kế giao diện web đẹp, tiết kiệm 40%+ lượng token tiêu hao, tự động hóa slide/báo cáo, AI Agent làm việc trên máy tính...).
   - **LOẠI:** Các repo chỉ là driver C++/CUDA cấp thấp, kernel biên dịch hoặc framework toán học trừu tượng không có đầu ra trực quan cho người xem Reels.

---

## 2. Quy Trình Bắt Buộc Chụp Live GitHub & Lọc Ảnh Minh Họa Thực Tế Của Repo

Với mỗi repo `https://github.com/<owner>/<repo>` đã chọn, AI Agent thực hiện đúng 3 bước:

### Bước A · Chạy `capture_github_repo.py`
```powershell
python "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-studio\scripts\capture_github_repo.py" "<thu_muc_du_an>" "https://github.com/<owner>/<repo>"
```
Công cụ này tự động thực hiện trong 1 lần chạy:
1. Lấy số `stars`, `forks`, `license`, `description` theo thời gian thực lưu vào `assets/github/<slug>_meta.json`.
2. Chụp ảnh Retina `2x` phần đầu trang GitHub thật (`assets/github/<slug>_live.png`) thấy rõ `owner/repo`, cây thư mục và nút `☆ Star`.
3. Cuộn toàn bộ `README.md` trên trang GitHub, lọc bỏ các huy hiệu `shields.io` / `star-history` / `sponsor` / icon vuông nhỏ, tự động chọn khung hình nét nhất đối với ảnh `.webp`/`.gif` động và lưu tối đa **4 ảnh minh họa lớn** vào `assets/github/<slug>_illust_01.png` .. `_04.png`.

### Bước B · Cây Quyết Định Chọn Hoặc Bỏ Ảnh Minh Họa Khi Xem Bằng `read_file` (BẮT BUỘC!)
Trong `<slug>_meta.json`, `capture_github_repo.py` đã tự động chấm điểm từng ảnh README (`usable_for_mobile_reel: true/false`), tự chụp trang chủ demo `<slug>_homepage.png` nếu cần và gợi ý `"recommended_visual_strategy"`. AI Agent **PHẢI gọi `read_file`** kiểm tra và xử lý theo đúng 3 nhánh sau:

1. **Nhánh 1 — Có ảnh Giao diện App / Studio / Sản phẩm hình ảnh rõ nét (`repo_ui_showcase` hoặc `homepage_live_showcase`):**
   - Đưa `1–2` ảnh tốt nhất vào cảnh `vutuRepoMediaShowcase`.
   - Đọc luôn các con số thật hiển thị to rõ trên ảnh (ví dụ: `57 UI Styles · 95 Color Palettes`) để đưa vào lời thuyết minh khớp `100%` với hình.
2. **Nhánh 2 — Repo là CLI / Bộ kỹ năng `.md` / System Prompt / Tối ưu Token (README không có ảnh UI, hoặc ảnh chỉ là trang báo cáo chữ tiếng Anh trắng đen dày đặc li ti / ảnh meme / biểu đồ sao — `pure_kinetic_cards_no_readme_illust`):**
   - **TUYỆT ĐỐI KHÔNG ĐƯA ảnh chữ li ti hay ảnh meme vào clip!** (Cổng `audit_and_validate.py` sẽ chặn cứng `[ILLEGIBLE_MOBILE_ILLUSTRATION]`).
   - Giữ duy nhất tấm `<slug>_live.png` ở cảnh số sao GitHub (`vutuRepoSkillCard`), sau đó chuyển sang **Biểu đồ cột 3D (`vutu3dBarChart`)** và **Thẻ đối chiếu câu trả lời Trước/Sau (`vutuPromptAnatomy4Part`)** — người xem trên điện thoại đọc hiểu ngay trong `1 giây`!
3. **Nhánh 3 — Clip ngoài GitHub CẦN hình minh họa (Case Study kênh YouTube/Web thực tế, hoặc chủ đề Phong cách mỹ thuật / Hoạt hình):**
   - Nếu có trang Web / Kênh thật: chạy `vutudigital-studio/scripts/capture_web_showcase.py` để chụp ảnh trình duyệt Retina `2x` sạch banner.
   - Nếu minh họa phong cách thị giác sáng tạo (vd: *tranh màu nước, sách pop-up, truyện thiếu nhi*): gọi subagent `image-generator` tạo `1–2` tấm ảnh minh họa `16:10` sắc nét đặt vào khung cửa sổ Neo-Brutalist.
   - Ngược lại, nếu bài chỉ dạy **mẹo viết prompt / tư duy dùng AI / công thức chữ**: **dùng `0%` ảnh ngoài**, dựng hoàn toàn bằng thẻ chữ động sạch sẽ!

### Bước C · Bóc Tách Chi Tiết README & Trang Tài Liệu Qua `research_topic_dossier.py`
Nếu cần trích thêm danh sách tính năng, cách cài đặt trên Windows/Mac/Claude/Cursor hoặc giới hạn bản miễn phí:
```powershell
python "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-scriptwriter\scripts\research_topic_dossier.py" "https://github.com/<owner>/<repo>" -o "<thu_muc_du_an>\research_dossier.json"
```

---

## 3. Bốn Mỏ Neo Sự Thật Phải Có Đủ Trước Khi AI Agent Đặt Bút Viết Kịch Bản

1. **Thông số kiểm chứng của Repo / Công cụ:**
   - Tên chính xác `owner/repo`, số **`sao trên GitHub`** tại thời điểm chụp, giấy phép mã nguồn mở (`MIT`, `Apache-2.0`, `AGPL-3.0` — ghi rõ trong hồ sơ/caption, còn trong lời nói chỉ cần diễn đạt tự nhiên là *"repo miễn phí"* / *"mã nguồn mở miễn phí"*).
2. **Con số định lượng cụ thể (`>= 4` con số thật trong mỗi kịch bản):**
   - Ví dụ: giá gói trả phí đối thủ (`22 đô/tháng`), số sao (`127.000 sao`), quy mô hỗ trợ (`646 ngôn ngữ`, `10 giây mẫu`, `57 phong cách`, `95 bảng màu`, `giảm 43% lượng token tiêu hao`), thời gian thao tác (`3 bước`, `5 giây`).
3. **Thao tác người dùng cuối dễ hiểu (Không đọc mã lệnh CLI):**
   - Quy đổi quá trình cài đặt trong README thành 3 bước rõ ràng ai nghe cũng hình dung được: *Mở/cài ở đâu (Windows, Mac, Claude, ChatGPT, Cursor) → Đưa dữ liệu gì vào → Nhận file/kết quả gì ra*.
4. **Ranh giới trung thực (`Zero-Hype Honesty`):**
   - Nói đúng sự thật của repo (xử lý trực tiếp trên máy không gửi dữ liệu lên mạng, bản Studio miễn phí chạy trên Windows/Mac, giữ nguyên 100% độ chính xác khi rút gọn token, hoặc chỗ nào cần kết nối tài khoản có sẵn).

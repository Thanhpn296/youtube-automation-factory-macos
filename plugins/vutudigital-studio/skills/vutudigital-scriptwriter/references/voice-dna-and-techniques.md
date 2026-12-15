# Kỹ Thuật Viết Lời Thoại Tường Minh, Chuẩn Thuật Ngữ AI & Khép Kín Ví Dụ Cho AI Agent (`Misha AI`)

Tài liệu huấn luyện văn phong dành riêng cho **AI Agent** khi viết kịch bản nói (`Spoken Script`) cho kênh **`Misha AI`** (thu âm bằng giọng nam Creator tự nhiên `vieneu:Adam bựa` ở tốc độ `+14%`).

---

## 1. Hợp Đồng Câu Ngắn Đanh `8 – 18 Từ` ("Một Hơi Thở — Một Ý Đơn — Tự Giải Thích Chính Nó")

Bộ tổng hợp giọng nói TTS tiếng Việt đọc hay và tự nhiên nhất khi câu văn được chia thành từng nhịp thở ngắn gọn, rõ cấu trúc ngữ pháp:
- **Độ dài chuẩn:** Trung vị **`12 – 15 từ / câu`**, trần cứng **`<= 22 từ / câu`** (vượt `22` từ sẽ bị cổng `audit_vutu_script.py` chặn lỗi `[SENTENCE_TOO_LONG]` ngay lập tức!).
- **Cấm viết câu cụt tối nghĩa hoặc mệnh đề lửng lơ:** Mỗi câu phải có đủ **Chủ ngữ + Động từ + Kết quả cụ thể** để người xem dù chỉ nghe thoáng qua 1 lần cũng hiểu ngay 100%:
  - **SAI (cụt, tối nghĩa):** *"53 mẫu việc bán hàng miễn phí, không còn kiểu sách giáo khoa."*
  - **ĐÚNG (tường minh 100%):** *"Bộ công cụ có sẵn 53 mẫu câu lệnh Marketing miễn phí, giúp hết cảnh AI trả lời chung chung, sáo rỗng."*

---

## 2. Quy Tắc Dùng Thuật Ngữ AI & GitHub Tự Nhiên (Cấm Dịch Gượng!)

Khán giả xem kênh **`Misha AI`** muốn nghe cách gọi thuật ngữ **chuẩn xác, hợp lý như người làm AI thực tế tại Việt Nam đang trò chuyện**, tuyệt đối không chấp nhận kiểu dịch máy gượng gạo:

1. **Star trên GitHub:**
   - Luôn viết là **`sao`** / **`sao trên GitHub`** / **`lượt sao`** (*"Trên GitHub, repo này đã vượt 127.000 sao"*).
   - **CẤM TUYỆT ĐỐI** viết là `"ngôi sao"` (*"127.000 ngôi sao"* nghe như ngôi sao trên bầu trời hoặc ngôi sao ca nhạc!).
   - **Mẹo đọc số sao tự nhiên cho TTS:** Trong lời đọc, hãy làm tròn xuống hàng nghìn kèm chữ *"hơn"* hoặc *"vượt mốc"* (*"hơn 163.000 sao"*, *"vượt 102.000 sao"*) để giọng đọc nhanh gọn, bắt tai; đồng thời trên huy hiệu `starBadge` và trong Caption vẫn hiển thị con số lẻ chính xác tới hàng đơn vị (*`★ 163.462 sao trên GitHub`*).
2. **Token của mô hình AI:**
   - Giữ nguyên từ **`token`** (*"vừa mỏi mắt vừa tốn token"*, *"giảm gần 43% lượng token tiêu hao mỗi phiên"*). Giọng `VieNeu v3` phát âm chữ `token` chuẩn xác tự nhiên 100%.
   - **CẤM TUYỆT ĐỐI** dịch gượng thành `"lượng chữ tiêu tốn"` hay `"số chữ hao tốn"`!
3. **Repo trên GitHub:**
   - Giữ nguyên từ **`repo`** (*"Trên GitHub, repo này..."*, *"tìm đúng tên repo trên màn hình"*). Hệ thống đã cấu hình sẵn phiên âm `"repo": "rê pô"` trong `channel_profile.json` để TTS đọc tròn chữ 100%.
4. **Không tự chế danh từ ghép lạ tai:**
   - Không viết `"mẫu việc"` → Viết **`mẫu câu lệnh viết sẵn`** / **`bộ quy chuẩn`** / **`bộ kỹ năng`**.
   - Không viết `"khung trò chuyện"` → Viết **`ô chat của ChatGPT hoặc Claude`**.
   - Không viết `"chạy cục bộ"` → Viết **`chạy trực tiếp ngay trên máy tính cá nhân`**.

---

## 3. Kỹ Thuật Khép Kín Nửa Sau (`Closed-Loop Example` — Chống Hụt Hẫng Trước CTA)

Một lỗi phổ biến của AI Agent khi viết kịch bản ngắn là nửa đầu giới thiệu rất kỹ nhưng đến phần ví dụ lại nói lửng lơ (*"AI sẽ hỏi lại bạn rồi tự làm cho bạn"*) rồi nhảy thẳng sang câu kêu gọi cuối clip khiến người xem hụt hẫng.
- **Quy tắc bắt buộc:** Trước khi bước vào 3 câu CTA cuối bài, Nhịp 4 **phải khép kín đầu ra cụ thể của ví dụ**:
  - *Đầu vào là gì?* (*"Ví dụ hỏi sửa lỗi bảng tính..."* / *"Bước 2: gõ rõ ngành hàng như đặt lịch spa hay bán mỹ phẩm..."*)
  - *Đầu ra nhận về cụ thể ra sao?* (*"...AI bỏ hẳn 3 đoạn giải thích vòng vo. Nó chỉ trả đúng 2 dòng công thức cần dán, đọc 5 giây là xong."* / *"...Bước 3: AI tự phối màu sang trọng và đặt nút mua hàng đẹp như thuê thiết kế."*)

---

## 4. Ngôi Xưng Cố Định `"mình"` – `"bạn"` & Nghệ Thuật Thuyết Phục Ở CTA Mở

1. **Hệ xưng hô duy nhất của `Misha AI`:**
   - Người chia sẻ xưng **`mình`**, gọi người xem là **`bạn`** (hoặc `các bạn`).
   - **CẤM TUYỆT ĐỐI:** `"tôi"`, `"quý vị"`, `"các sếp"`, `"các bro"`, `"anh em"`, `"bà con"`, `"các bác"`.
2. **Triết lý CTA Mở ("Trao Giá Trị Ngay — Thuyết Phục Tương Tác Để Thuật Toán Đề Xuất"):**
   - Kênh **`Misha AI` KHÔNG BAO GIỜ giấu tên công cụ để bắt khán giả `"comment chữ KEYWORD nhận link"`**.
   - Luôn chỉ rõ ngay ở cuối clip: **lên GitHub tìm đúng tên repo đang hiện rõ trên màn hình là tải về dùng miễn phí được ngay**.
   - Ngay sau khi trao giá trị miễn phí không điều kiện đó, thuyết phục người xem một cách chân thành, hợp lý vì lợi ích của chính họ: **thả giúp 1 Like, để lại bình luận và theo dõi Misha AI để thuật toán ghi nhận sở thích và đề xuất thêm nhiều mẹo AI hữu ích mỗi ngày**.

---

## 5. Bảng Khử Sạch Mùi Văn Sách Giáo Khoa & Lỗi Cũ Của AI Agent

| Lỗi AI Agent Hay Mắc (BỊ CHẶN CỨNG) | Văn Nói Chuẩn Kênh `Misha AI` (BẮT BUỘC) |
|---|---|
| *"Xin chào các bạn! Trong kỷ nguyên AI bùng nổ hôm nay mình chia sẻ..."* | *"Không cần tốn 22 đô mỗi tháng thuê ElevenLabs tạo giọng đọc video nữa. Giờ bạn đã có VoiceStudio chạy miễn phí ngay trên máy tính cá nhân."* |
| *"Trên GitHub, kho tài liệu này đã đạt hơn 163.423 ngôi sao."* | *"Trên GitHub, repo này đã thu hút hơn 163.000 sao từ người dùng toàn cầu."* |
| *"Công cụ này giúp giảm gần 43% lượng chữ tiêu tốn mỗi phiên."* | *"Báo cáo thực tế của repo cho thấy giảm gần 43% lượng token tiêu hao mỗi phiên."* |
| *"Bạn mở Terminal gõ lệnh npx hyperframes init --template..."* | *"Bước 1, mở bản miễn phí trên Windows hoặc Mac. Bước 2, thả ảnh sản phẩm vào rồi gõ yêu cầu bố cục."* |
| *"Bấm theo dõi mình và bình luận chữ VOICE bên dưới, mình gửi link tải nhé."* | *"Bạn lên GitHub tìm đúng tên repo trên màn hình là tải về miễn phí ngay. Thấy hữu ích, bạn thả giúp mình 1 like và để lại bình luận nhé. Nhớ theo dõi Misha AI để được đề xuất thêm nhiều mẹo AI hay mỗi ngày."* |

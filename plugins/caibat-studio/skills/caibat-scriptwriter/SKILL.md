---
name: caibat-scriptwriter
description: >-
  Chuyên nghiên cứu hồ sơ sự thật và viết KỊCH BẢN NÓI (voiceover / lời bình thu âm thuần túy,
  không kèm dựng hình hay mã video) theo đúng 100% phong cách, cấu trúc kể chuyện Domino, kỹ thuật
  quy đổi số liệu đời thực và giọng văn thương trường đời thường của kênh YouTube "Cái Bát" (@cáibát5.0).
  Kích hoạt khi người dùng yêu cầu viết kịch bản nói, viết lời bình, soạn script thu âm hoặc lên
  kịch bản nội dung kiểu kênh Cái Bát / Cái Bát 5.0 (hồ sơ doanh nghiệp, giải phẫu sụp đổ/M&A,
  bóc tách giá vốn ngành hàng, hoặc bóc phốt chiêu trò thao túng xã hội).
---

# caibat-scriptwriter — Skill Chuyên Viết Kịch Bản Nói Chuẩn Kênh YouTube "Cái Bát" (`@cáibát5.0`)

Skill độc lập chỉ tập trung vào **nghiên cứu dữ kiện sâu và viết kịch bản nói thuần túy (`kịch bản đọc thu âm`)**, được đúc kết trực tiếp từ **34.450 từ lời thoại nguyên văn của 11 tập tiêu biểu nhất** trên kênh `@cáibát5.0`:
- **Khuôn 1 — Hồ Sơ Đế Chế, Sụp Đổ & Lội Ngược Dòng:** *Shark Phú & Sunhouse* (`Y4HSdGsWi20`), *Viễn Thông A* (`d1xw-fiMq1w`), *Tiki* (`uZCXKerw_EQ`), *Bách Hóa Xanh 2026* (`lyaSmk5zVFk`), *Vinaxuki* (`77lu0bxRtjA`), *Thế Giới Di Động* (`ARGEYs1TFbY`).
- **Khuôn 2 — Giải Phẫu Mô Hình Kiếm Tiền & Bóc Giá Vốn Ngành Hàng:** *Tiệm mắt kính* (`ZqVeAc7WxeA`), *30Shine* (`pmE0C7bCeCU`).
- **Khuôn 3 — Điều Tra Tài Chính, Lách Luật / Chuyển Giá & M&A Tỷ Đô:** *Siêu thị Metro* (`zC8LbmAbhNE`).
- **Khuôn 4 — Bóc Phốt Hiện Tượng Xã Hội, Thao Túng Tâm Lý & Góc Khuất Người Nổi Tiếng:** *Thầy dạy làm giàu* (`FooL44bws08`), *Tuấn Hưng & Đồng hồ lậu* (`KHWW11UhzQI`).

---

## Ranh Giới Cứng Của Skill ("Chỉ Làm Kịch Bản Nói")

1. **Đầu ra 100% là KỊCH BẢN NÓI THUẦN TÚY (Spoken Voiceover Script):**
   - Viết để **miệng đọc trôi chảy và tai nghe cuốn hút từ giây đầu tới giây cuối**, không phải bài báo viết cho mắt đọc lướt và **tuyệt đối không phải file dựng video**.
   - **CẤM TUYỆT ĐỐI** chèn các thẻ chỉ dẫn hình ảnh, góc máy, hiệu ứng âm thanh hay mã JSON cảnh quay vào trong lời kịch bản (ví dụ cấm viết `[Cảnh 1: Chiếu hình cửa hàng]`, `[B-roll]`, `[SFX: tiếng bíp]`, `[Cut to biểu đồ]`). Mọi chuyển ý, định vị chương và dẫn dắt số liệu đều phải được **hóa thân tự nhiên vào chính lời nói của người dẫn** giống hệt bản thu âm của `@cáibát5.0`.
   - Không chạy TTS, không tải ảnh, không render MP4 (trừ khi sau khi chốt kịch bản xong người dùng chủ động yêu cầu chuyển sang skill dựng video `caibat-docu-studio`).
2. **Thông số chuẩn của một Kịch Bản Nói `@cáibát5.0` bản đầy đủ:**
   - **Độ dài chuẩn:** **`2.500 – 3.600 từ` tiếng Việt** (tương đương **`10 – 14,5 phút`** đọc ở nhịp `240–255 từ/phút` đặc trưng của Cái Bát; bản ngắn gọn chỉ dùng khi người dùng yêu cầu rõ thời lượng ngắn hơn).
   - **Mật độ dữ kiện cứng:** Tối thiểu **`3 – 4` mỏ neo sự thật cứng trong mỗi phút đọc** (ngày/tháng/năm cụ thể, số tiền/tỷ lệ cổ phần chính xác, tên người/năm sinh/quê quán/trường học, mã Nghị định/Thông tư/Điều luật, hoặc giai thoại hậu trường có thật).

---

## Cấu Trúc Tài Liệu Tham Chiếu (Đọc Bắt Buộc Trước Khi Viết)

| Tài liệu | Nội dung cốt lõi |
|---|---|
| [references/archetypes-and-structure.md](./references/archetypes-and-structure.md) | Giải phẫu chi tiết **4 Khuôn Kịch Bản Gốc**, **Nghi thức Mở Màn 5 Nhịp (`0:00–0:55`)**, hệ thống **Tiêu đề Chặng đọc thành lời**, công thức đặt tiêu đề YouTube & kết bài chuẩn `@cáibát5.0`. |
| [references/voice-dna-and-techniques.md](./references/voice-dna-and-techniques.md) | **7 Kỹ Thuật Viết Câu Nói Độc Bản** của Cái Bát: 4 thước đo quy đổi số tỷ đồng xuống đời thực, câu chêm hóm hỉnh nửa đùa nửa thật, cầu nối Domino nhân–quả, câu đấm ngắn `5–9 từ`, bình dân hóa thuật ngữ tài chính/pháp lý, bàn cân công bằng 2 mặt, ma trận xoay vòng xưng hô & danh sách đen khử mùi văn AI. |
| [references/verbatim-gold-samples.md](./references/verbatim-gold-samples.md) | Kho trích đoạn nguyên văn chuẩn vàng từ 11 kịch bản thật của `@cáibát5.0` để căn chuẩn nhịp thở, độ gai góc và chất giọng Nam Bộ hiện đại trước khi đặt bút. |
| [scripts/audit_spoken_script.py](./scripts/audit_spoken_script.py) | Công cụ chấm điểm tự động thang `100` trên 10 trục DNA kịch bản nói Cái Bát & chặn cứng văn AI / thẻ dựng hình lạc chỗ. |

---

## Quy Trình 5 Bước Tạo Kịch Bản Nói Chuẩn `@cáibát5.0`

### Bước 1 · Xác Định Đúng Khuôn Kịch Bản (`1 trong 4 Khuôn Gốc`)
Đọc [references/archetypes-and-structure.md](./references/archetypes-and-structure.md) để chọn đúng khuôn phù hợp với chủ đề người dùng đưa ra:
- **Khuôn 1 (Hồ sơ Đế chế / Sụp đổ / Lội ngược dòng):** Mở bằng chuỗi 3–4 nghịch lý số liệu dồn dập; đi theo trục *Khởi nguồn xương thịt nhà sáng lập → Bệ phóng vốn & thời hoàng kim → Đỉnh cao hóa đảo chiều & giải phẫu BCTC → Công thức vi mô & cái bẫy cấu trúc → Bàn cân đối thủ cùng ngành & 2 mặt công bằng → Hiện trạng 2025–2026 & dư vị con người*.
- **Khuôn 2 (Giải phẫu Mô hình Kiếm tiền & Bóc Giá vốn Ngành hàng):** Mở bằng **Tiểu phẩm giả định "Tiệm Cái Bát vs Quán Cái Chén + Cô bán bánh mì"** HOẶC **Đọc nguyên văn 2–3 bình luận chê bai thật của khách rồi lật ngược**; đi theo trục *Phá ảo giác vắng khách = ế → Bóc đường đi giá vốn từ công xưởng/Form E tới quầy kệ → Mồi nhử hòa vốn vs mỏ vàng upsell/nạp thẻ → Kinh tế học hành vi (neo giá, mặt bằng = pano quảng cáo, tên hiệu truyền miệng) → Góc khuất ép KPI/giữ chân thợ & bấm máy tính điểm hòa vốn 1 ngày*.
- **Khuôn 3 (Điều tra Tài chính, Chuyển giá / Lách luật & M&A Tỷ đô):** Mở bằng 2–3 điều bất ngờ trái quy luật kinh tế (*báo lỗ 12 năm nhưng mở rộng không ngừng rồi bán mình gần tỷ đô*); bóc tách khe hở Thông tư/Nghị định, thủ thuật phí bản quyền/dịch vụ vô hình, cuộc đấu trí 3 bên và cú truy thu phút chót.
- **Khuôn 4 (Bóc phốt Hiện tượng Xã hội, Thao túng Tâm lý & Góc khuất Người nổi tiếng):** Mở bằng câu thoại viral / phát ngôn đối lập với thực tại + nhận định thẳng không vòng vo; bóc hồ sơ pháp nhân/lãi lỗ thật từng nhân vật, chân dung "con mồi", từng bước giăng phễu tâm lý / tẩy trắng xuất xứ, và giải thích dưới góc độ Kinh tế học + Bộ luật Hình sự vì sao khó khép tội.

### Bước 2 · Điều Tra Hồ Sơ Sự Thật Cứng Đa Nguồn (`search_web`)
**Tuyệt đối không viết kịch bản từ trí nhớ chung chung.** Dùng `search_web` thu thập đủ **5 rổ dữ kiện cứng**:
1. **Con người & Khởi nguồn xương thịt:** Tên thật nhà sáng lập/nhân vật, năm sinh, quê quán, học trường gì, từng làm thuê ở đâu, gom vốn ban đầu bao nhiêu, ý tưởng ngô nghê đầu tiên hay cú vấp ngày đầu ra sao.
2. **Dòng thời gian & Cấu trúc vốn (`Cap-table` / M&A):** Ngày/tháng/năm thành lập, từng vòng gọi vốn (quỹ nào, bao nhiêu triệu USD, đổi bao nhiêu `%` cổ phần), giá mua danh nghĩa trên giấy tờ vs khoản nợ gánh ngầm phía sau.
3. **Báo cáo tài chính & Kinh tế vi mô:** Doanh thu, lãi/lỗ sau thuế qua các năm bước ngoặt, lỗ lũy kế, tổng tài sản so với nợ ngắn hạn, biên lãi gộp từng nhóm hàng, chi phí thuê mặt bằng / doanh thu hòa vốn mỗi cửa hàng một tháng.
4. **Cơ chế Pháp lý & Nghiệp vụ Ngành:** Số hiệu Nghị định / Thông tư / Điều luật cụ thể (ví dụ `Nghị định 119`, `Nghị định 155/2020`, `Thông tư 66/2010`, `C/O Mẫu D`, `Form E`, `Điều 174 BLHS`), cơ chế `1P vs 3P`, `ESOP`, `ARPU`, `chuyển lỗ gối đầu 5 năm`.
5. **Bàn cân Đối thủ, Dư luận thật & Cập nhật mới nhất (`2025–2026`):** Số liệu đối chiếu của 3–4 đối thủ cùng ngành, 1–2 bình luận/phát ngôn nguyên văn đắt giá trên mạng xã hội, và tình trạng mới nhất tính đến hiện tại.

### Bước 3 · Thiết Kế Khung Domino & Phép Quy Đổi Số Liệu Trước Khi Viết
Đọc [references/voice-dna-and-techniques.md](./references/voice-dna-and-techniques.md) và [references/verbatim-gold-samples.md](./references/verbatim-gold-samples.md), lập nhanh dàn ý gồm:
- **Mở màn 5 nhịp (`~200–260 từ`):** (1) Cú sốc nghịch lý / comment thật / tiểu phẩm Cái Bát → (2) Câu hỏi điều tra trung tâm → (3) Lời mời *"Hãy cùng tôi bóc tách..."* → (4) **Câu Tên Chuyên Đề Tập Phim đọc thành lời** → (5) Câu hiệu lệnh **`"Rồi, bắt đầu cùng tôi luôn các sếp / các bro ơi!"`**.
- **5 – 6 Chặng nội dung có tiêu đề chặng đọc thành tiếng** và nối với nhau bằng **Cầu nối Domino nhân–quả** (*"Nhưng mà chưa kịp vui đâu các sếp..."*, *"Niềm vui chưa dứt thì..."*, *"Nghe trên giấy tờ thì tưởng rẻ, nhưng..."*, *"Đứng giữa ngã ba đường..."*).
- **Ít nhất `4 – 6` phép quy đổi con số khô sang thước đo đời thực:** quy về `100 đồng` (*"bán 100 đồng đút túi 0,6 đồng"*), quy về `mỗi ngày mở mắt` (*"mỗi sáng mở cửa bay đứt 35 triệu"*), quy về `số khách mỗi ngày` (*"chỉ cần 3–4 khách/ngày là sống khỏe"*), hoặc quy về `tháng lương nhịn ăn` (*"bằng 33 tháng đi làm không ăn không tiêu"*).

### Bước 4 · Viết Trọn Vẹn Kịch Bản Nói Thuần Túy (`2.500 – 3.600 từ`)
- Viết liền mạch bằng **100% ngôn ngữ nói tự nhiên của `@cáibát5.0`**:
  - Người dẫn xưng **`tôi`**; xoay vòng tự nhiên **`các sếp`**, **`các bro`**, **`anh em`**, **`các ông`**, **`các bạn`** (trung bình 150–220 từ gọi một lần, không gắn máy móc cuối mọi câu).
  - Xen kẽ các chuỗi phân tích dày dữ kiện với **câu chêm nửa đùa nửa thật** và **câu đấm ngắn `5–9 từ`** (*"Không khớp lệnh thì thua thôi."*, *"Bán một đồng, lỗ bốn đồng."*, *"Một ông thì muốn mua, một ông thì muốn bán."*).
  - Luôn giữ **góc nhìn phân tích công bằng 2 mặt** trước các tranh cãi (*"Câu trả lời nằm ở hai mặt song song cần được nhìn nhận công bằng các sếp. Mặt thứ nhất... Nhưng ở mặt thứ hai..."*).
  - Kết bài bằng 1–2 câu đúc kết sắc lẹm + câu hỏi gắn thẳng với trải nghiệm túi tiền/tiêu dùng của người nghe + câu chào chữ ký: *"Còn các bro / các sếp nghĩ sao về...? Để lại ý kiến bên dưới phần bình luận nha. Còn bây giờ thì bye bye và hẹn gặp lại các sếp trong video lần sau nhé!"*.
- Lưu bản kịch bản ra file `.md` (kèm 3 gợi ý Tiêu đề YouTube chuẩn Cái Bát ở đầu và Phụ lục Nguồn đối chiếu ngắn gọn ở cuối, tách biệt hoàn toàn khỏi phần lời đọc) và/hoặc file `.txt` chỉ chứa nguyên văn lời đọc thu âm nếu người dùng cần đưa thẳng cho voice talent.

### Bước 5 · Kiểm Định Bằng `audit_spoken_script.py` (Bắt Buộc Đạt `>= 90/100`, `0 Lỗi Cấm`)
Chạy bộ kiểm định tự động trước khi bàn giao:
```powershell
python C:\Users\quyen\.gemini\config\plugins\caibat-studio\skills\caibat-scriptwriter\scripts\audit_spoken_script.py <duong_dan_file_kich_ban>
```
- Nếu còn bất kỳ lỗi cứng nào (`[STAGE_DIRECTION_LEAK]` dính thẻ dựng hình, `[AI_TEXTBOOK_TONE]` dính văn AI/sách giáo khoa, `[ROBOTIC_ADDRESS_SPAM]` lặp câu cửa miệng) hoặc điểm `< 90/100`, phải biên tập lại ngay những câu bị chỉ điểm cho tới khi đạt **`PASS (>= 90/100, 0 lỗi cứng)`** rồi mới gửi cho người dùng.

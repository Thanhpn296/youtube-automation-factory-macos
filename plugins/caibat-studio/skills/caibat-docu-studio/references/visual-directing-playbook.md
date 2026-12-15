# Cẩm Nang Tư Duy Đạo Diễn Hình Ảnh, Xử Lý Nguồn Linh Hoạt & Phối Hiệu Ứng (`visual-directing-playbook.md`)

> **Nguyên tắc tối thượng dành cho Agent:**
> Các công cụ Python trong `scripts/` (`research_videos.py`, `harvest_broll.py`, `harvest_sources.py`, `audit_script.py`, `audit_content.py`) chỉ là **trợ lý kỹ thuật và lưới bảo hiểm cuối cùng**. Chúng **KHÔNG BAO GIỜ** thay thế tư duy biên tập của bạn. Mỗi tập phim có một linh hồn, bối cảnh lịch sử, ngành nghề và nhịp cảm xúc hoàn toàn khác nhau — nhiệm vụ của Agent là vào vai **một Đạo diễn Phim tài liệu thực thụ**: linh hoạt đi săn chất liệu riêng cho từng câu chuyện, gạt bỏ mọi khung hình vô hồn "lấp chỗ trống", và chọn đúng hiệu ứng nâng tầm lời kể cho người nghe.

---

## 1. Ba Câu Hỏi Sống Còn Trước Khi Chọn Bất Kỳ Source Hay Cảnh Dựng Nào

Trước khi gắn một video B-roll, một bức ảnh hay một loại cảnh (`scene.type`) vào bất kỳ câu thoại nào, hãy tự hỏi:

1. **Câu thoại này đang mang lại giá trị gì cho người nghe?**
   - Đang đưa người nghe *quay về một không gian/thời đại cũ*?
   - Đang *chứng minh một sự thật mắt thấy tai nghe* (dây chuyền nhà máy, dòng người xếp hàng, đoàn thanh tra, hành vi khách mua hàng)?
   - Đang *giải phẫu một phép tính tài chính phức tạp* cần hình hóa cho dễ nhẩm theo?
   - Hay đang *tung một câu hỏi xoáy / cú bẻ lái Domino / câu đúc kết sắc lẹm* cần khoảng lặng thị giác để lời nói thấm sâu?
2. **Chất liệu nào ở giây này làm người xem thấy "đắt" và tin ngay lập tức?**
   - Tuyệt đối không dùng ảnh/video kiểu "hình nền cho có" chỉ vì trùng từ khóa thương hiệu (ví dụ: đang kể chuyện khủng hoảng lỗ vận hành hay dây chuyền nguyên liệu mà lại chiếu đi chiếu lại cảnh mặt tiền quán đẹp lung linh, hoặc chiếu cảnh MC ngồi đọc bản tin vô hồn trong trường quay).
3. **Khung hình này có mở ra thông tin mới so với những gì người xem vừa thấy trước đó không?**
   - Chống lặp nguồn không phải để đối phó với bộ đếm code, mà vì **câu chuyện luôn tiến về phía trước nên bằng chứng thị giác cũng phải tiến hóa theo từng hồi**.

---

## 2. Lập "Bản Đồ Thế Giới Hình Ảnh" Linh Hoạt Theo Đặc Thù Từng Tập (Trước Khi Chạy Tool Tìm Nguồn)

Đừng bao giờ gõ một lệnh tìm kiếm máy móc kiểu `--queries "Tên thương hiệu"` cho mọi video. Ngay khi nhận kịch bản nói (từ `caibat-scriptwriter` hoặc tự viết), hãy đọc suốt từ đầu đến cuối và chia kịch bản thành **6 – 10 "Thế Giới Chất Liệu" (Visual Worlds)** bám sát đặc thù của đúng đề tài đó:

| Đặc thù đề tài | Chiến lược chất liệu chủ đạo cần chủ động đi săn | Phong cách cảnh & hiệu ứng phù hợp |
|---|---|---|
| **Hồ sơ Đế chế Lịch sử & Thăng trầm dài hạn** *(VD: Phúc Long 1968, Vinaxuki, Sunhouse)* | Tư liệu phố phường thập niên cũ (80s–90s), vùng nguyên liệu/nông trường, dây chuyền nhà máy thật, bản đồ tọa độ khởi nghiệp, cột mốc bùng nổ hiện đại, bàn cờ đối thủ. | Mở đầu tương phản xưa–nay (`kineticHook`); Hồi 1 dùng footage tư liệu đời thực + `pinMap` địa lý; bước ngoặt dùng `flash` + `newsCard`; tài chính dùng `darkChart` (`zoom`) & `editorialSplit`. |
| **Điều tra Tài chính, M&A Ngầm, Chuyển giá & Khủng hoảng Pháp lý** *(VD: Siêu thị Metro, Viễn Thông A, Con Cưng 2018)* | Phóng sự truyền hình hiện trường (`VTV24`, `HTV`, Quản lý thị trường), phát biểu gốc của CEO/cơ quan chức năng (`3–6s` `keepAudio: true`), văn bản Nghị định/Thông tư, báo cáo HNX/BCTC. | Nhiều chất liệu "hồ sơ điều tra": `newsCard` báo in 2 cột, `noticeDoc` trích văn bản luật, `browserShowcase` chụp công bố thông tin thật, `verticalChain` / `diagramFlow` vẽ đường đi dòng tiền, `typewriterBeat` tạo độ căng trước biến cố. |
| **Giải phẫu Giá vốn Ngành hàng & Tâm lý Tiêu dùng** *(VD: Tiệm mắt kính, 30Shine, Ki-ốt siêu thị)* | Cảnh quay hành vi thực tế tại điểm bán (khách ghé mua vội 3 phút vs khách ngồi làm việc 3 tiếng, cảnh thợ tư vấn upsell, công xưởng OEM gốc), bảng giá/hóa đơn thực tế. | Đẩy mạnh trực quan hóa phép tính vi mô: `pieSplit` (mổ 100 đồng doanh thu), `photoCompare` (so sánh 2 mặt bằng / 2 món trên hóa đơn), `editorialSplit` (bấm máy tính điểm hòa vốn từng ngày bật dần theo nhịp nói `at`). |
| **Bóc phốt Hiện tượng Xã hội & Thao túng Tâm lý** *(VD: Thầy dạy làm giàu, KOL hàng lậu)* | Cảnh sân khấu hô hào / khoe hào nhoáng (ưu tiên cắt `3–5s` âm thanh gốc `keepAudio: true` để lật tẩy sự đối lập), bình luận thật của nạn nhân, hồ sơ mã số thuế pháp nhân, điều khoản Bộ luật Hình sự. | Nhịp cắt sắc, châm biếm tỉnh rụi: `recFootage` (`keepAudio: true`) → `statementCard` đấm thẳng luận điểm → `socialProof` hiển thị comment thật → `funnelLadder` bóc từng tầng phễu lùa gà. |

---

## 3. Chiến Thuật Đi Săn & Tuyển Chọn Source Linh Hoạt Nhiều Vòng (Không Chạy 1 Lần Rồi Chấp Nhận Nguồn Yếu)

1. **Săn đa vòng có chọn lọc bằng mắt thật:**
   - Sau vòng quét đầu tiên (`research_videos.py` + `harvest_sources.py`), **bắt buộc mở `research_preview_sheet.jpg` và `candidates_sheet.jpg` lên soi kỹ như một biên tập viên**:
     - Gạt bỏ ngay các đoạn chỉ có **MC ngồi trường quay**, **ảnh dính chữ quảng cáo/khuyến mãi rác**, **ảnh nhầm sang thương hiệu khác trong cùng bài báo**, hoặc **vlog quay dọc rung lắc**.
     - Nhìn vào danh sách "Thế Giới Chất Liệu" của tập phim: nếu thấy đoạn kể về *nhà máy*, *phố xưa*, *siêu thị đối thủ* hay *khách mua hàng* chưa có clip thực địa đắt giá, hãy **chủ động mở vòng tìm kiếm bổ sung** bằng các góc từ khóa thông minh hơn (tên vùng nguyên liệu, phóng sự đài truyền hình tỉnh/ngành, tên khu đô thị/trung tâm thương mại, tên đối thủ cụ thể) rồi cắt ghép bổ sung (`harvest_broll.py --append`).
2. **Khai thác sâu bên trong các phóng sự dài:**
   - Một phóng sự truyền hình dài 2–10 phút thường có 15 giây đầu là MC dẫn trường quay, nhưng từ giây `35s`, `80s`, `160s` trở đi lại chứa những cảnh quay thực địa cực quý (băng chuyền sản xuất, phỏng vấn khách hàng, kiểm tra kho bãi). Hãy đọc mốc phụ đề trong `research_report.md` hoặc soi nhiều mốc thời gian để cắt đúng "phần thịt" thực địa thay vì lấy phần mở đầu rồi bỏ phí.
3. **Sử dụng âm thanh hiện trường gốc (`keepAudio: true`) đúng chỗ đắt giá:**
   - Khi săn được đoạn CEO phát biểu tại họp báo/talkshow, câu khẳng định của cơ quan chức năng trên VTV, hoặc câu hô hào viral có thật (`3 – 6 giây`, âm thanh rõ, không dính nhạc bản quyền gắt), hãy dùng cảnh `recFootage` với `"keepAudio": true` để người nghe được nghe chính giọng nhân vật thật trước khi giọng dẫn Cái Bát phân tích — giá trị thuyết phục tăng gấp bội!

---

## 4. Năm Cách Ứng Biến Tinh Tế Khi Gặp "Ca Khó" Không Có Tư Liệu Trực Diện

Trong thực tế sản xuất, không phải chi tiết nào trong kịch bản cũng có sẵn video HD trên mạng. Một Agent giỏi phải biết **xoay chuyển ngôn ngữ hình ảnh** thay vì lấy đại nguồn xấu hoặc lặp lại nguồn cũ:

1. **Nhà sáng lập / Nhân vật kín tiếng không có ảnh công khai (VD: doanh nhân gốc Hoa đời đầu):**
   - *Tuyệt đối không:* Lấy ảnh người lạ trùng tên hoặc chiếu lặp lại mặt tiền cửa hàng hiện đại.
   - *Cách xử lý đạo diễn:* Dựng bằng **bối cảnh thời đại & nghề thủ công** — cảnh đồi chè/xưởng cơ khí thời kỳ đó + phim tư liệu đường phố nơi họ lập nghiệp + bản đồ `pinMap` đánh dấu những con phố đầu tiên. Người xem cảm nhận được chiều sâu lịch sử còn mạnh hơn một tấm ảnh chân dung tĩnh.
2. **Tư liệu lịch sử quá cũ chỉ có khung hình nhỏ hoặc tỷ lệ `4:3`:**
   - *Tuyệt đối không:* Phóng tràn khung `1920×1080` làm ảnh vỡ bệt.
   - *Cách xử lý đạo diễn:* Đặt trang trọng vào khung tư liệu của `editorialSplit`, cột báo `newsCard`, hoặc khung lồng `insetVideo`/`insetPhoto` trên bản đồ `pinMap` (có thể kết hợp sắc độ đen trắng `bw: true` cho các lát cắt hồi tưởng).
3. **Thương vụ đàm phán kín / Thủ thuật kế toán không thể quay phim:**
   - *Tuyệt đối không:* Chiếu cảnh khách uống nước vô thưởng vô phạt trong lúc lời thoại đang mổ xẻ tỷ lệ cổ phần hay khấu hao.
   - *Cách xử lý đạo diễn:* Đưa thẳng người xem vào **bàn mổ sổ cái** — dùng `editorialSplit` cho từng đợt giải ngân/điểm hòa vốn (các dòng `bullets` bật ra khớp từng vế câu nói qua thuộc tính `at`), `pieSplit` cho cơ cấu 100 đồng, `verticalChain` cho chuỗi cắt phế trung gian, và `darkChart` cho bước ngoặt doanh thu/lợi nhuận.
4. **Câu thoại mang tính ẩn dụ, châm biếm hoặc đúc kết tư duy:**
   - *Ví dụ lời thoại:* *"Nhét quầy trà vào góc siêu thị chật hẹp sát kệ bột giặt chẳng khác nào bán vé rạp chiếu phim hạng sang nhưng bắt khán giả đứng ngoài hành lang!"*
   - *Tuyệt đối không:* Đi tải ảnh "gói bột giặt" + ảnh "rạp chiếu phim" ghép thành lưới `photoCollage` nghĩa đen ngô nghê!
   - *Cách xử lý đạo diễn:* Đưa chính câu ví von sắc lẹm ấy lên **`statementCard`** (nền tối làm mờ nhẹ, highlight cụm từ đắt nhất `[[hl:bán vé xem phim rạp hạng sang]]` và khoanh đỏ cụm ngắn `[[oval:đứng ngoài hành lang]]`). Đường hình vừa sang, vừa mượt, vừa đọng lại câu nói trong đầu khán giả.
5. **Cùng một thương hiệu được nhắc xuyên suốt 12–15 phút:**
   - *Cách chống lặp tự nhiên bằng tiến trình câu chuyện:* Phân vai rõ từng nhóm tư liệu theo đúng giai đoạn nội dung:
     - **Mở màn (`0:00–0:55`):** Dùng 3–4 cú máy ấn tượng nhất làm "trailer" — dùng xong **cất hẳn**, không đem phát lại ngay ở Hồi 1.
     - **Hồi Khởi nguồn:** Vùng nguyên liệu, phố xưa, quy trình làm sản phẩm cốt lõi.
     - **Hồi Bùng nổ:** Đám đông xếp hàng, không gian cửa hàng đầu tiên, shipper vây kín.
     - **Hồi Biến cố / Sai lầm:** Hiện trường điểm bán vắng vẻ, xung đột hành vi mua sắm, bảng tính lỗ mỗi ngày.
     - **Hồi Tái cấu trúc / Hiện tại:** Mô hình cửa hàng mới, sản phẩm cải tiến, biểu đồ hồi phục.
     - **Hồi Toàn cảnh ngành:** Footage thực tế của từng đối thủ cạnh tranh + bảng tổng kết `priceTable`.

---

## 5. Bảng Điều Phối Hiệu Ứng & Nhịp Chuyển Cảnh Có Chủ Đích

Hiệu ứng chỉ hay khi **đặt đúng điểm rơi cảm xúc**, dùng tràn lan sẽ biến phim tài liệu thành clip giật cục rẻ tiền:

- **Chuyển cảnh (`transition`):**
  - `"cut"` (**~75% tổng số cảnh**): Cắt thẳng dứt khoát giữa các cảnh đang trôi cùng một mạch kể — giữ dòng chảy thị giác mượt như nước.
  - `"flash"` (**~20%**): Chỉ dùng khi **mở hồi mới**, **nhảy mốc thập niên**, **lật trang báo điều tra (`newsCard`)**, hoặc **ngay tại câu bẻ lái Domino đảo chiều** (*"Nhưng chưa kịp vui đâu các sếp..."*).
  - `"zoom"` (**~5%**): Dành riêng làm "cú đấm thị giác" khi tung **biểu đồ tài chính gây sốc (`darkChart`)** hoặc con số lao dốc/lập đỉnh.
- **Ngữ pháp Phút Mở Đầu Chuẩn `@cáibát5.0` Gốc (`0:00 – 1:10`, hiệu chuẩn từ *Shark Phú & Sunhouse*, *Bách Hóa Xanh 2026*, *Tiki*, *Viễn Thông A*, *Thế Giới Di Động*):**
  - **Cấm 2 thái cực thất bại:** *(1)* Không lấy 3–4 clip YouTube dài 12–19s không khớp ẩn dụ kèm hộp chữ đen dày dưới đáy; *(2)* Không dựng 1 phút toàn thẻ hộp trắng vẽ icon vector nhỏ (`storyCanvas` `warmPaper`) vì không có độ tương phản thị giác, xem rất nhạt!
  - **Công thức 5 bước mở đầu thật của `@cáibát5.0`:**
    1. **`caibatColdOpen` (`0:00 – 0:55`, 12–15 nhịp × `2,5–4,2s/nhịp`, mở bằng chớp trắng `0,18s`):** Đổi chất liệu liên tục giữa 6 bề mặt tràn khung `1920×1080`:
       - `recShot`: Ảnh/clip thật ngắn (`2,5–4,2s`, không lặp, không tràn độ dài clip) của đúng sản phẩm/nhà máy/nhà sáng lập tràn khung `● REC` + khung ngắm góc (không đè thanh chữ đen đáy!), bật pill số liệu đỏ giữa màn hình kèm làm mờ nhẹ nền (`metricPill`, chuẩn *Bách Hóa Xanh* `0:18`).
       - `blurComposite`: Ảnh thật làm mờ tràn nền (`blur 18px`) + vector biên tập nổi trực tiếp không viền hộp trắng + ảnh Polaroid thật bật nối tiếp (chuẩn *Shark Phú* `0:08, 0:14–0:16`).
       - `darkMetric`: Sân khấu lưới cong xanh đen + dãy cột 3D cam-đỏ tăng vọt + số nhảy sáng rực (chuẩn *TGDĐ* `0:20`).
       - `marketReport`: Bảng nghiên cứu thị phần biểu đồ Donut + khoanh oval đỏ từng chỉ số (chuẩn *Tiki* `0:22–0:30`).
       - `ledgerSnap`: Trang sổ cái nghiêng đóng khung đen quanh dòng số liệu kiểm toán (`subMode: "auditTable"`, chuẩn *Bách Hóa Xanh* `0:04`) hoặc bài báo `CafeF`/`VnExpress` tràn khung tô bút dạ vàng (`subMode: "press"`).
       - `typewriterStamp`: Gõ chữ mốc thời gian bước ngoặt (`"Cuối năm 2026"`, chuẩn *Viễn Thông A* `0:21` & *Bách Hóa Xanh* `0:08`).
    2. **`laptopShowcase` (`~0:55`, câu *"Hãy cùng tôi bóc tách..."*):** MacBook 3D xoay mở trên bàn studio nắng xiên chiếu hình biểu tượng thương hiệu (chuẩn *Shark Phú* `0:44`, *Viễn Thông A* `0:36`, *Tiki* `0:54`).
    3. **`chapterBumper` (`style: "popCurve"`, `~1:00`, câu tiêu đề chính của tập):** Mảng màu xanh hoàng gia + vòng cung cam rực rỡ đặt đối diện khung hình thương hiệu.
    4. **Cú đấm khởi hành `recFootage` (`~1:07`, `2–3s`, câu *"Rồi, bắt đầu cùng tôi luôn các sếp ơi!"*):** Cận cảnh nhà sáng lập tràn khung `● REC` đầy thần thái (chuẩn *Shark Phú* `0:52`), tuyệt đối không xếp 2 cảnh `chapterBumper` liên tiếp!
    5. **Mở Hồi 1 (`~1:10`):** Đi vào bối cảnh nguồn cội bằng sân khấu ảnh tư liệu làm mờ + thẻ trắng nổi trên đỉnh + Polaroid lịch sử (`diagramFlow`) hoặc `typewriterBeat` gõ năm khởi nghiệp.
- **Nhịp thị giác thân bài & Luật Sắt "Nói Tới Đâu Hiện Tới Đó" (Zero-Spoiler Speak-To-Reveal — v6.7):**
  - **Cấm tuyệt đối liệt kê sẵn hoặc hiện mờ trước nội dung chưa nói tới:** Khi dựng bảng tiến trình nhiều cột (`storyCanvas` `progressiveFlow`), bản vẽ giải phẫu (`anatomyBoard`), biểu đồ cột (`darkChart`), bảng so sánh (`priceTable`), biểu đồ tròn (`pieSplit`), khung phân tích (`editorialSplit` `bullets`) hay bản đồ nhiều điểm ghim (`pinMap` `pins`), **tuyệt đối không để khán giả đọc thấy ý số 2, số 3 khi giọng dẫn mới đang nói ý số 1** (kể cả hiện mờ `opacity: 0.15` cũng cấm!).
  - Mọi phần tử thứ `2..N` bắt buộc gắn mốc từ khóa chính xác `"at": "sXX.Y:từ_khóa"` để màn hình hoàn toàn trống ở phần chưa nói — giọng đọc chạm đúng từ khóa nào thì thẻ/cột/dòng/mũi tên đó mới bật ra ngay tại khoảnh khắc ấy.
  - Tuyệt đối không xếp `>= 3` cảnh hộp `storyCanvas` liên tiếp; khi dùng `storyCanvas` trên nền sáng nên truyền `bgPhoto` để có chiều sâu ảnh tư liệu làm mờ phía sau thay vì nền trắng trơn.
  - Đoạn phân tích sâu sổ sách, nhân tình thế thái hoặc hai mặt công bằng: giữ khung hình đĩnh đạc `10 – 16 giây` trên `editorialSplit`, `pieSplit`, `priceTable`, `storyCanvas` (`anatomyBoard` / `progressiveFlow`) hoặc `statementCard`, kết hợp bật dần từng dòng dữ kiện (`at: "sXX.2:từ_khóa"`) và drift máy êm để người nghe kịp tiêu hóa con số mà mắt vẫn luôn thấy chuyển động tinh tế.
- **Điểm nhấn chữ trên màn hình (`[[hl:...]]`, `[[oval:...]]`, `[[zoom:...]]`):**
  - Mỗi thẻ `statementCard` hoặc `newsCard` chỉ đánh dấu **2 – 3 cụm từ đắt giá nhất** (con số tỷ đồng, tỷ lệ `%`, hoặc động từ quyết định).
  - Riêng `[[oval:...]]` **chỉ khoanh cụm ngắn `2 – 4 từ`** để nét khoanh tròn đỏ luôn nằm gọn trên một dòng duy nhất, sắc sảo như bút bi biên tập viên khoanh trên hồ sơ giấy.

---

## 6. Nghi Thức "Đạo Diễn Tự Xem Lại Bản Dựng" Trước Khi Render MP4

Sau khi các công cụ kiểm định tự động (`validate.py`, `audit_script.py`, `audit_content.py --strict-warnings`) đã báo `0 Errors, 0 Warnings`, Agent **vẫn phải mở toàn bộ các bảng `qc/beat_audit_*.jpg` bằng mắt mình** và duyệt lần cuối như một khán giả khó tính:

1. **Kiểm tra 3 phút đầu tiên (`beat_audit_01` → `beat_audit_04`):** Mỗi cảnh chuyển qua có mang lại một góc nhìn mới mẻ, cuốn hút và tuyệt đối không lặp lại hình ảnh vừa chiếu trước đó không?
2. **Kiểm tra "Giá trị thật" của từng khung hình:** Có tấm ảnh hay đoạn B-roll nào bị nhạt, lạc quẻ với cảm xúc câu thoại, che khuất gương mặt nhân vật, hoặc lẫn chữ/logo thương hiệu không liên quan không? Nếu có — **thay ngay bằng nguồn đắt hơn**, dù code không báo lỗi!
3. **Kiểm tra sự ăn khớp Tai Nghe – Mắt Nhìn:** Ở những câu có nhiều con số hoặc so sánh 3–4 đối thủ, mắt người xem nhìn lên màn hình có nắm bắt được cấu trúc ngay trong 2 giây không?

Chỉ khi **cả tiêu chuẩn kỹ thuật (Code = 0 lỗi) LẪN tiêu chuẩn nghệ thuật đạo diễn (Mắt xem = Mượt, giàu giá trị, không lặp nhàm)** đều đạt trọn vẹn thì mới xuất bản file `.mp4` cuối cùng.

---

## 8. Ba Đột Phá Đạo Diễn & Vision Bắt Buộc Của v6.5

1. **1 Phút Đầu (`0:00 – 1:00`) Dựng Bằng Đồ Họa Vẽ Minh Họa + Ảnh Tư Liệu Đa Nhịp (`storyCanvas`):**
   - Đoạn Cold-Open 60 giây đầu dồn 6–10 nghịch lý tốc độ cao; lấy clip YouTube bên ngoài đắp vào sẽ vừa lệch ý vừa bị lặp hình.
   - Bắt buộc đạo diễn bằng **`storyCanvas` (`mode: "stageSwitch"`)** phối hợp vector vẽ minh họa biên tập (`goldBars`, `vintageBicycle`, `ballpointPen`, `parkingTicket`, `midnightClock`, `globeExport`, `japanDeal`, `boardChairs`, ...) với ảnh tư liệu chuẩn Vision — tách mỗi câu dài thành **2–4 nhịp hình** nhảy đúng từ khóa (`at: "s01.2:4.174"`, `at: "s01.3:65,01%"`) rồi chuyển mượt sang tờ báo câu hỏi trung tâm `newsCard` và `chapterBumper`.
2. **Phá Bỏ Lối Dựng Rập Khuôn `"1 Câu Nói = 1 Source = 1 Cảnh"`:**
   - Tuyệt đối không cắt cảnh máy móc theo dấu chấm câu hay bắt mỗi câu ôm cứng 1 thẻ đơn lẻ.
   - Luân phiên tự nhiên: *(1)* **1 câu dài tách 2–4 nhịp hình**; *(2)* **1 bảng vẽ sống (`storyCanvas` `progressiveFlow` / `anatomyBoard` / `diagramFlow`) giữ xuyên suốt 3–5 câu (`22–40s`)** để các mắt xích sáng dần và nối mũi tên ngay trước mắt người xem; *(3)* **B-roll thực địa cắt gọn `4–7,5s`** không bao giờ vượt quá thời lượng gốc của clip (`[BROLL_HOLD_OVERFLOW]`).
3. **Kiểm Duyệt Vision Nguồn & Chống Cắt Đôi Khuôn Mặt Ở Mép Khung (`vision_sources.py`):**
   - Luôn mở xem `qc/vision_sources_sheet.jpg` sau khi tải nguồn để: *(a)* kiểm tra khung xanh nhận diện mặt và khung cắt `4:3` màu lam có giữ trọn đầu–vai nhân vật không; *(b)* loại bỏ ngay ảnh tải nhầm chủ đề hoặc cảnh talkshow 2 người ngồi sát 2 mép khung (`wide_split_two_shot`) trước khi đưa vào `editorialSplit` / `statementCard`.

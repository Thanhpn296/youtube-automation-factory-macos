---
name: volamlanloc-scriptwriter
description: >-
  Skill độc lập chuyên NGHIÊN CỨU NGUYÊN TÁC KIẾM HIỆP KIM DUNG / DÃ SỬ TRUNG QUỐC, KHÓA SỔ CÁI ĐỒNG BỘ NHÂN VẬT
  (`character_cast_ledger.json`) VÀ VIẾT KỊCH BẢN NÓI THUẦN TÚY (voiceover 100%, 0 thẻ chỉ dẫn cảnh) theo đúng 100%
  ADN kênh YouTube "Võ Lâm Lăn Lóc" (@VoLamLanLoc): xưng "mình - bạn", nhịp kể 240 âm tiết/phút, trung vị câu 17 từ,
  pha hài tỉnh bơ đời thường vào cốt truyện nguyên tác chuẩn xác, mật độ đồng đều 1.00:1.00:1.00, kết bằng giải mã ý nghĩa
  + câu hỏi tranh luận mở ("Bình luận cho mình biết nhé") + dư âm cá nhân ("Riêng mình thì..."). Kích hoạt khi người dùng
  yêu cầu viết kịch bản tóm tắt kiếm hiệp, dã sử, giải phẫu môn phái hoặc bảng xếp hạng Top N kiểu Võ Lâm Lăn Lóc.
---

# volamlanloc-scriptwriter — Chuyên Gia Nghiên Cứu Nguyên Tác & Viết Kịch Bản Nói Chuẩn "Võ Lâm Lăn Lóc"

> **Kiến trúc Dual-Skill (Kịch bản riêng · Dựng hình riêng · Đồng bộ Nhân vật xuyên suốt):**
> 1. `volamlanloc-scriptwriter` nghiên cứu nguyên tác & chính sử -> viết kịch bản nói thuần túy `spoken_script.md` -> chạy `extract_character_cast_ledger.py` để **khóa cứng Danh bạ Đồng bộ Nhân vật (`character_cast_ledger.json`)** -> kiểm toán 10 trục `audit_spoken_script.py` (`>= 90/100`, `0` lỗi cứng).
> 2. Sau khi đạt chuẩn `PASS [CERTIFIED_SPOKEN_SCRIPT]`, bàn giao cả `spoken_script.md` và `character_cast_ledger.json` sang `volamlanloc-studio` để dựng Hoạt Hình Lật Đật Vector/SVG `1920x1080 @ 24fps` không lệch một nét nhân vật nào.

---

## 1. Giải Phẫu ADN Kịch Bản Kênh Gốc `@VoLamLanLoc` (Khai Phá Từ 58.777 Từ / 8 Tập Full)

1. **Ngôi kể & Thái độ ("Người bạn kể chuyện kiếm hiệp bên ấm trà"):**
   - Luôn xưng **`"mình"`**, gọi người nghe là **`"bạn"`** (*"Pha một ấm trà đi vì chuyện này dài"*, *"Rồi, vào chuyện luôn."*, *"Bắt đầu thôi."*).
   - **CẤM TUYỆT ĐỐI** giọng văn kiếm hiệp sáo rỗng (*"Tại hạ"*, *"Chư vị bằng hữu"*, *"Bổn tọa"*), giọng review công sở (*"Các sếp"*, *"Các bro"*), hay văn mẫu AI (*"Xin chào quý vị và các bạn"*, *"Trong kỷ nguyên..."*).
2. **Tốc độ & Nhịp câu chuẩn thở (`240` âm tiết/phút · Trung vị câu `17.0` từ):**
   - Dải câu chuẩn: `P25 = 12 từ` · `Median = 17 từ` · `P75 = 22 từ` · Tối đa `<= 35 từ`.
   - Đan xen các câu chốt hài tỉnh bơ ngắn `4–11` từ (*"Nhung lụa thắng máu mủ, chọn phe còn nhanh hơn chọn món."*, *"Ác tới mức quạ ăn cũng không tiêu."*, *"Đúng chuẩn người chơi hệ tôi không vui thì đừng ai vui."*).
3. **Bám Sát Nguyên Tác & Minh Bạch Giữa Truyện – Phim – Chính Sử:**
   - Kể theo **nguyên tác tiểu thuyết** (bản phổ biến nhất ở Việt Nam), chủ động chỉ rõ chỗ nào khác phim truyền hình 8x/9x hoặc lệch chính sử (*"Vậy nên bạn cứ nghe như nghe chuyện, chỗ nào lệch so với sử mình sẽ nói rõ"*).
   - Bảo toàn **tỷ lệ mật độ 3 hồi `1.00 : 1.00 : 1.00`** từ đầu tới cuối — cấm kể kỹ 3 chương đầu rồi tóm lướt đoạn kết!
4. **Bốn Khuôn Mẫu Tập (`Archetypes`) Chuẩn Của Kênh:**
   - `full_novel_chronicle` (`5.800–12.800 từ` · `25–54 phút`): Tóm tắt trọn bộ *Lộc Đỉnh Ký*, *Nhạc Phi Truyện*, *Thần Điêu Đại Hiệp*, *Tiếu Ngạo Giang Hồ*, *Thiên Long Bát Bộ*... (chia 10–16 chương, viết nối cuốn chiếu từng cụm 3–4 chương để giữ đều mật độ `1.00:1.00:1.00`).
   - `sect_or_lore_hierarchy` (`3.200–5.400 từ` · `14–22 phút`): Giải phẫu hệ thống môn phái (*Tất Cả Cấp Bậc Cái Bang – Từ Đệ Tử Không Túi Lên Bang Chủ*), leo từng bậc thang Zero-Spoiler kèm mục bóc tin đồn *"Giang hồ đồn: ...?"*.
   - `top_list_countdown` (`2.100–3.400 từ` · `9–14 phút`): Đếm ngược *Top 10 Ác Nhân / Mỹ Nhân / Cao Thủ Kim Dung* theo 3 tiêu chí rõ ràng, kết bằng tổng kết quy luật tâm lý con người.
   - `focused_arc_or_top3_special` (`340–2.000 từ` · `1.5–8 phút`): Hồ sơ chuyên đề ngắn, Top 3 tinh tuyển hoặc 1 hồi truyện độc lập (*Lâm Xung Lên Lương Sơn*).
5. **Công Thức Kết Bài Thương Hiệu (3 Nhịp):**
   - **Nhịp 1:** Giải mã ý nghĩa tên truyện / quy luật nhân sinh xuyên suốt danh sách / điển tích đời thật (*bánh quẩy Du Tạc Cối*).
   - **Nhịp 2:** **1 câu hỏi tranh luận chọn phe / chọn nhân vật** + **`"Bình luận cho mình biết nhé."`**
   - **Nhịp 3:** **Dư âm cá nhân của người kể** mở đầu bằng **`"Riêng mình thì vẫn nhớ..."`** hoặc **`"Còn mình thì nghĩ..."`**.

---

## 2. Quy Trình 5 Bước Bắt Buộc Khi Soạn Kịch Bản & Khóa Đồng Bộ Nhân Vật

```powershell
$SW = "C:\Users\quyen\.gemini\config\plugins\volamlanloc-studio\skills\volamlanloc-scriptwriter"
$WORK = "$HOME\Downloads\volamlanloc-workspaces\<slug>"

# Bước 1: Nghiên cứu nguyên tác & chính sử (dùng search_web + research_topic_dossier.py)
# Bước 2: Đọc references/verbatim-gold-samples.md và references/canonical_wuxia_characters.json
#   để viết ĐÚNG 100% tên chuẩn Hán-Việt của nhân vật (VD: 'Lệnh Hồ Xung', 'Kim Ngột Thuật', 'Khang Hy').

# Bước 3: Soạn $WORK\spoken_script.md gồm 4 phần chuẩn:
#   ## Chữ bìa / Hook đề xuất
#   ## Kịch bản nói
#   ## Caption đăng bài
#   ## Hồ sơ nguồn & Đồng bộ nhân vật
#   (Với nhân vật phụ mới chưa có trong danh bạ 38 nhân vật gốc, khai báo dòng:
#    CHAR: Tên Nhân Vật | Phe phái / Vai trò | Binh khí đặc trưng)

# Bước 4: Khóa Sổ Cái Đồng Bộ Nhân Vật (sinh character_cast_ledger.json + mã băm dna_sha256)
python "$SW\scripts\extract_character_cast_ledger.py" "$WORK\spoken_script.md" -o "$WORK\character_cast_ledger.json"

# Bước 5: Kiểm toán kịch bản nói 10 trục (BẮT BUỘC đạt >= 90/100 và 0 ERROR!)
python "$SW\scripts\audit_spoken_script.py" "$WORK\spoken_script.md" --archetype auto
```

# Sổ Cái Giữ Chi Tiết (`Story Ledger`), Kỹ Thuật Bắc Cầu Không Cắt Ghép & Định Dạng Xuất Kịch Bản

Tài liệu này quy định cấu trúc bắt buộc của `story_ledger.md` ở **Cổng 2**, bộ ngữ pháp bắc cầu chống cắt ghép ở **Cổng 3**, và mẫu chuẩn cho **2 chế độ xuất kịch bản**.

---

## 1. Cấu Trúc Bắt Buộc Của `story_ledger.md` (Trước Khi Viết Kịch Bản)

Mục đích của `story_ledger.md` là ép quá trình đọc trang truyện diễn ra trung thực 100%, khóa toàn bộ mắt xích logic và chi tiết quan trọng trên từng trang trước khi chuyển sang viết văn kể chuyện.

```markdown
# STORY LEDGER — <Tên Bộ Truyện> (<Phạm vi chương/trang>)

## A. Chiều Đọc & Thể Loại Hiệu Chỉnh
- Chiều đọc đã kiểm tra: RTL (Phải -> Trái) / LTR (Trái -> Phải)
- Thể loại & Tông giọng AL Anime: [Shonen lầy lội / Đấu trí giải luật / Seinen tâm lý châm biếm tinh tế]
- Ngân sách từ mục tiêu: [Số chương × 180–260 từ, hoặc Số trang × 8–12 từ]

## B. Bản Đồ Biệt Danh Nhân Vật (Character Nickname Map)
| Tên Chuẩn ( & Phiên âm nếu khó đọc ) | Vai trò | 2–3 Biệt Danh / Cách Gọi Xoay Vòng Kiểu AL Anime |
|---|---|---|
| Kurose Reiji (`rây-gi`) | Nam chính học sinh cấp 3 | `thanh niên Reiji`, `cậu chàng`, `chàng nam chính cam chịu` |
| Aoe Nagi (`na-ghi`) | Nữ idol bí ẩn | `cô nàng idol`, `nhỏ này`, `cô gái áo mưa` |
| ... | ... | ... |

## C. Sổ Cái Nhân Quả & Chi Tiết Bắt Buộc Theo Từng Chương / Cụm Trang
### [CH 001] (Trang P001 – P052)
- **Mạch nhân quả (A -> B -> C):**
  1. [P001–P014] ... -> dẫn tới ...
  2. [P015–P032] ... -> vì vậy ...
  3. [P033–P052] ... -> khép lại bằng bước ngoặt ...
- **Chi tiết quan trọng CẤM BỎ SÓT (Must-Keep Details — Giữ 100%):**
  - Chi tiết 1 (vật phẩm / con số / luật / lời thoại chốt): ...
  - Chi tiết 2 (động cơ / manh mối cài cắm): ...
- **Chi tiết đệm BẮT BUỘC GỘP/LƯỢC để giữ chất Tóm Tắt 70% (Compress/Trim Fluff):**
  - Gộp cảnh đi lại / hỏi thăm dạo đầu ở [P006–P009] thành 1 vế trạng ngữ; nén 6 bóng thoại tung hứng ở [P011–P012] thành 1 câu tóm ý + 1 câu chốt...
- **Điểm thả miếng hài AL Anime (Comedic Beat):**
  - Tại [P020]: dùng thủ pháp [H1/H3/H5] cà khịa nhẹ chi tiết ...
- **Cầu nối sang [CH 002]:**
  - Nối từ sự kiện cuối P052 (...) thẳng sang hệ quả đầu CH 002 (...) bằng quan hệ nhân quả/thời gian.
```

---

## 2. Bộ Ngữ Pháp Bắc Cầu Chống Cắt Ghép (Zero-Choppy-Cut Transition Grammar)

Một kịch bản bị khán giả chê là **"cắt ghép, rời rạc"** luôn mắc 1 trong 3 lỗi:
1. Đang ở cảnh A nhảy bụp sang cảnh B mà không báo thời gian/không gian hay lý do chuyển cảnh.
2. Lược bỏ mắt xích trung gian khiến nhân vật đổi thái độ đột ngột không rõ nguyên nhân.
3. Chèn tiêu đề kiểu *"Chương 2"*, *"Tập 2"*, *"Cảnh tiếp theo"* làm gãy cảm giác nhập tâm.

Hãy dùng **5 Cây Cầu Chuyển Cảnh Chuẩn `@alanimeofficial`** dưới đây để khâu mọi điểm giao chương/giao cảnh thành một tấm lụa liền mạch:

1. **Cầu Nhân Quả Trực Tiếp (Khi chương/cảnh sau là hệ quả của cảnh trước):**
   - *"Cũng chính vì cú va chạm định mệnh tối hôm đó mà sáng hôm sau, mọi thứ bắt đầu đảo lộn hoàn toàn..."*
   - *"Tưởng đâu làm vậy là êm xuôi rồi, ai ngờ đâu quyết định liều lĩnh này lại kéo theo một rắc rối còn to hơn gấp bội..."*
2. **Cầu Song Hành Không Gian (Khi manga cắt sang tuyến nhân vật khác trong cùng thời điểm):**
   - *"Trong lúc thanh niên của chúng ta còn đang loay hoay chưa biết xử trí ra sao, thì ở một góc khác của thị trấn, một âm mưu ngầm đã bắt đầu chuyển động..."*
   - *"Tạm gác lại chuyện ở cửa hàng một chút, quay sang phía..."*
3. **Cầu Trôi Thời Gian Mượt Mà (Khi manga tua qua vài ngày / vài năm):**
   - *"Bẵng đi vài ngày sau biến cố ấy, bề ngoài thì ai nấy vẫn sinh hoạt như chưa từng có chuyện gì xảy ra, nhưng bên trong thì sóng ngầm đã nổi lên cuồn cuộn..."*
   - *"Thấm thoắt đã trôi qua ba năm kể từ lời hứa ngày hôm đó..."*
4. **Cầu Ra – Vào Hồi Tưởng (Flashback In & Out — Tuyệt đối không để người nghe lạc thời gian!):**
   - **Vào hồi tưởng:** *"Nhắc lại một chút để mấy bạn dễ hình dung vì sao ổng lại hận tới mức đó. Chuyện bắt nguồn từ mười năm về trước, khi mà..."* / *"Hóa ra đằng sau thái độ lạnh lùng kia là một quá khứ chẳng mấy vui vẻ gì..."*
   - **Thoát hồi tưởng về thực tại:** *"Và đó chính là toàn bộ khúc mắc đã biến hắn thành con người như hiện tại. Quay trở lại cuộc đối đầu đang căng như dây đàn trước mắt..."*
5. **Cầu Giải Thích Luật / Suy Luận Đa Tầng (Khi manga có đoạn hội thoại dài giải thích kế hoạch/luật chơi):**
   - Tách thành 3 nhịp rõ ràng: **Nêu luật gốc → Chỉ ra kẽ hở nhân vật phát hiện → Chốt lại bằng 1 câu bình dân**: *"Nói cách khác / Hiểu nôm na cho dễ nhớ là chỉ cần..."*

---

## 3. Hai Định Dạng Xuất Kịch Bản Chuẩn

### Chế Độ A (Mặc Định) — Kịch Bản Đọc Voiceover Độc Lập (`script_al_voiceover.md`)

Dành cho người đọc thu âm trực tiếp hoặc đưa vào bộ đọc TTS đọc liền mạch toàn bài:

```markdown
# <Tiêu Đề Video Hấp Dẫn Chuẩn YouTube>

<!-- METADATA
source_manga: <Tên bộ truyện>
covered_chapters: <ch_001..ch_XXX hoặc Tổng số trang>
style: @alanimeofficial
estimated_duration_min: <Tổng số từ / 265>
-->

<Đoạn 1 — Mở màn Hook + Lời rủ rê thân thiện kiểu AL Anime: Mở bằng 2–3 câu dựng ngay nghịch lý/tình huống gay cấn nhất của câu chuyện để giữ chân khán giả trong 15 giây đầu, sau đó thả câu rủ quen thuộc: "Rốt cuộc chuyện quái gì đang xảy ra ở cái thị trấn này vậy? Lấy cái tô cơm, rót thêm ly nước mát rồi ngồi lại đây để mình kể trọn bộ câu chuyện đầy bất ngờ này cho mấy bạn cùng nghe nghen!">

<Đoạn 2..N — Dòng chảy câu chuyện liền mạch:
- Mỗi đoạn dài 3–6 câu (khoảng 70–130 từ), xuống dòng tự nhiên theo nhịp chuyển ý để dễ đọc thu âm.
- TUYỆT ĐỐI KHÔNG đặt tiêu đề phụ kiểu "## Chương 1", "## Phần 2" chen ngang dòng chảy lời thoại!
- Nếu cần đánh dấu mốc ngầm cho công cụ kiểm toán `audit_al_script.py` đối chiếu mật độ từng chương, CHỈ dùng thẻ chú thích HTML ẩn trên một dòng riêng như `<!-- COVER: ch_001 (P001-P052) -->` — thẻ này vô hình khi đọc và dễ lọc sạch 100% khi đưa vào TTS.>

<Đoạn Kết — Tổng kết dí dỏm + Dư âm chuẩn AL Anime:
- Tổng kết rõ ràng số phận các nhân vật & khép lại mọi nút thắt đã mở.
- Chốt bằng câu nhận định mang dấu ấn kênh ("Tính ra sau tất cả mọi chuyện, người lời nhất chắc là..., còn người cay cú nhất không ai khác ngoài..." hoặc một câu chiêm nghiệm ấm áp, đời thường về thông điệp bộ truyện) + lời chào thân thiện hẹn gặp lại ở video tiếp theo.>

<!-- PRONUNCIATION
Reiji = rây-gi
Nagi = na-ghi
Shibuya = si-bu-gia
-->
```

---

### Chế Độ B — Chuyển Giao Sang Skill Dựng Video (`manga-recap` Handoff Format)

Khi hoàn tất và kiểm toán xong kịch bản thuần văn nói ở **Chế độ A (`stage1_al_script.md`)**, để đưa sang skill `manga-recap` dựng thành video hoàn chỉnh:
1. **Giữ nguyên 100% lời kể, chi tiết và câu pha trò** đã duyệt ở `stage1_al_script.md` (chỉ gọt nhẹ phần chào hỏi "Lấy tô cơm..." nếu người dùng muốn mở màn bằng `[HOOK]` 8 giây của `manga-recap`, hoặc giữ nguyên tùy yêu cầu).
2. Tách mỗi câu trong kịch bản thành các nhịp hình liên tiếp bằng dấu `//` (**mỗi nhịp `10–17 từ`, tối đa `<= 18 từ/khung`**) và lập `panel_plan.json` chọn đúng `(page, panel_index)` theo thứ tự trang truyện:

```markdown
# Vực Thẳm Thiếu Niên — Chương 1
project_name: shounen_no_abyss_ch01_al
watermark: Misha
watermark_logo: E:/Manga Recap Projects/misha_branding/misha_tom_tat_logo.png
thematic_backdrop: horror_fog
tts_engine: vieneu
tts_precision: fp32
ref_audio: E:/Manga Recap/manga-recap/assets/voices/my_voice_profile.json
tts_rate: -3%
sentence_pause_sec: 0.28
clause_pause_sec: 0.09
pronounce: Kurose=cư rô sê | Reiji=rây gi | Aoe=a ô ê | Nagi=na gi

### [HOOK] E:/Manga Recap Projects/shounen-no-abyss/cover.jpg | hook_kenburns | bgm=E:/Manga Recap/manga-recap/assets/bgm/dark_aminor_suspense.wav | bgm_vol=-16.5
Tưởng tượng mới mười bảy tuổi đầu, nửa đêm chạy đi mua hộp gà rán ở cửa hàng tiện lợi mà đụng trúng ngay nữ thần tượng rủ bạn đi đăng xuất chung!

### [SCENE 1] board_reset
- `selected_panels/01_rain_girl.png` >> `selected_panels/02_rain_reiji.png` [left, right | blur_fade, from_right]: Mở đầu câu chuyện là cảnh nhá hàng lạnh sống lưng giữa đêm mưa bên bờ sông, // khi cô gái tóc đen mỉm cười hỏi Reiji sẽ đi cùng cô tới bến bờ bên kia chứ.
```

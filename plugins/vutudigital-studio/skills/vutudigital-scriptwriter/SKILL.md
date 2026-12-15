---
name: vutudigital-scriptwriter
description: >-
  Skill độc lập dành cho AI Agent sản xuất nội dung kênh "Misha AI": tự động NGHIÊN CỨU HỒ SƠ SỰ THẬT
  (tìm repo AI nhiều sao trên GitHub, chụp ảnh trang chủ + trích xuất ảnh minh họa giao diện thật của repo,
  bóc tách công cụ AI miễn phí, case study, phép tính chi phí, tin tức AI mới) và VIẾT KỊCH BẢN NÓI TƯỜNG MINH
  40–60 GIÂY chuẩn thuật ngữ AI/GitHub (sao trên GitHub, token, repo) kèm CTA mở tìm trực tiếp theo tên repo &
  thuyết phục Like/Bình luận/Theo dõi để nhận đề xuất mẹo AI. Kích hoạt khi người dùng yêu cầu tìm repo AI,
  nghiên cứu chủ đề, lập kế hoạch series hoặc viết kịch bản cho kênh Misha AI.
---

# Misha AI Scriptwriter — Quy Trình Chuẩn Cho AI Agent Tự Nghiên Cứu & Viết Kịch Bản Reels (`40–60s`) Kênh `Misha AI`

> [!IMPORTANT]
> ** LƯU Ý BẮT BUỘC CHO AI AGENT LÀM NỘI DUNG:**
> Toàn bộ khâu tìm chủ đề, kiểm chứng số liệu, chọn ảnh minh họa từ repo và viết lời thoại đều do **AI Agent tự động thực hiện**. Vì vậy AI Agent **TUYỆT ĐỐI KHÔNG** viết theo trí nhớ suy đoán, **KHÔNG** dịch máy gượng gạo làm sai thuật ngữ công nghệ (`Star`, `Token`, `Repo`), **KHÔNG** viết câu cụt tối nghĩa và **KHÔNG** dùng CTA giấu link bắt người xem comment từ khóa! Mọi bước phải tuân thủ đúng hợp đồng định lượng dưới đây và vượt qua cổng `scripts/audit_vutu_script.py` (`>= 95/100 điểm, 0 Errors`).

---

## 1. Bảng Quy Tắc Thuật Ngữ AI & GitHub Bắt Buộc Cho AI Agent

AI Agent thường mắc 1 trong 2 lỗi cực đoan: hoặc bê nguyên mã lệnh Terminal khó hiểu vào lời đọc, hoặc dịch máy quá đà những thuật ngữ quen thuộc sang từ ghép vô nghĩa. **Bắt buộc tra đúng bảng này khi viết lời đọc và chữ trên thẻ:**

| Khái niệm gốc | CÁCH VIẾT CHUẨN TRONG LỜI ĐỌC & THẺ HÌNH (`Misha AI`) | CẤM TUYỆT ĐỐI AI AGENT VIẾT THÀNH |
|---|---|---|
| **GitHub Stars** | **`sao trên GitHub`**, **`sao`** hoặc **`lượt sao`** *(vd: "vượt 127.000 sao trên GitHub")* | `"ngôi sao"`, `"127.000 ngôi sao"` *(sai nghĩa hoàn toàn!)* |
| **Tokens (LLM)** | **`token`**, **`lượng token tiêu hao`** *(vd: "giảm 43% lượng token tiêu hao")* | `"lượng chữ tiêu tốn"`, `"chữ tiêu hao"`, `"tốn chữ"` |
| **GitHub Repository** | **`repo`**, **`repo miễn phí`**, **`repo mã nguồn mở`** *(vd: "tìm đúng tên repo trên màn hình")* | Cố né chữ `repo` hoặc đọc lệnh `git clone https://...` |
| **AI Agent** | **`AI Agent`** hoặc **`tác nhân AI`** | `"máy"` trống không hoặc `"con bot tự chạy"` mơ hồ |
| **AI Skill / Prompt Pack** | **`bộ kỹ năng cho AI`**, **`bộ quy chuẩn`**, **`mẫu câu lệnh viết sẵn`** | `"mẫu việc"`, `"bản mẫu chốt đơn"` *(từ tự chế tối nghĩa!)* |
| **Prompt** | **`câu lệnh`**, **`yêu cầu`** hoặc **`prompt`** | `"lời nhắc"` *(lỗi dịch máy từ chữ prompt tiếng Anh)* |
| **Chatbox / Input** | **`ô chat của ChatGPT hoặc Claude`** | `"khung trò chuyện"` |
| **Run Locally** | **`chạy trực tiếp ngay trên máy tính cá nhân`** | `"chạy cục bộ"` *(văn dịch máy khô cứng)* |
| **Lệnh CLI (`npx`, `pip`, `--flag`)** | **Chuyển thành thao tác người dùng cuối** *(vd: "tải bộ cài miễn phí cho Windows hoặc Mac", "cài tiện ích vào Claude hoặc Cursor")* | Đọc từng ký tự `npx`, `pip install`, `--depth 1`, `Terminal` trong voiceover |

---

## 2. Ranh Giới Cứng & Cấu Trúc Bàn Giao 4 Phần Của Skill

1. **Tách biệt rõ với khâu render MP4 (`vutudigital-studio`):**
   - Khi người dùng chỉ yêu cầu tìm chủ đề / viết kịch bản, skill này chỉ xuất hồ sơ dữ kiện + ảnh chụp GitHub/minh họa repo + file kịch bản `.md` đã đạt `PASS` qua `audit_vutu_script.py`.
   - Khi người dùng yêu cầu **làm thành clip/video luôn**, AI Agent thực hiện xong quy trình viết & kiểm định kịch bản tại skill này rồi chuyển thẳng sang skill `vutudigital-studio` để thu âm & kết xuất MP4.
2. **Nhịp Câu Thu Âm Chuẩn TTS (`8 – 18 Từ / Câu`, Trần Cứng `<= 22 Từ`):**
   - Mỗi câu chỉ truyền tải **đúng 1 ý đơn**, đủ **Chủ ngữ + Động từ + Kết quả cụ thể** (tuyệt đối cấm cắt cụt thành cụm lửng lơ kiểu *"không còn kiểu sách giáo khoa"* → phải viết rõ *"hết cảnh AI trả lời chung chung, sáo rỗng"*).
   - Cấm tuyệt đối nhét thẻ chỉ dẫn dựng hình vào phần lời đọc (`[Cảnh 1]`, `[SFX]`, `Scene 1:`).
3. **Khung Thời Lượng Chuẩn Vàng `40 – 60 Giây` (`170 – 215 Từ` ở tốc độ đọc `+14%`):**
   - Đủ thời lượng để giải thích **trọn vẹn đầu–cuối 1 ví dụ thực tế** (không bị hụt hẫng nửa sau) mà vẫn giữ nhịp nhanh gọn trên Reels. *(Riêng khuôn bài giảng đánh số tập `series_lesson` cho phép `65–90 giây` / `250–355 từ`)*.
4. **Định dạng File Kịch Bản Bàn Giao (`script_misha_ai.md` — Đúng 4 Phần):**
   - **Phần 1 · 3 Phương Án Chữ Bìa (`Cover Hook Text`)**
   - **Phần 2 · Kịch Bản Nói Thuần Túy (`Spoken Script`)** — 100% lời thu âm sạch, kết bằng **CTA Mở của Misha AI** (hướng dẫn tìm thẳng tên repo trên GitHub + thuyết phục Like, bình luận, theo dõi để được đề xuất thêm mẹo AI hữu ích).
   - **Phần 3 · Caption Facebook Reels Đi Kèm** — tóm tắt 3 ý dễ Lưu bài, ghi công khai tên `owner/repo`, mời Like/bình luận để nhận thêm đề xuất mẹo AI + 5 hashtag chuẩn ngách (`#mishaai #ai #github ...`, cấm `#fyp`, `#viral`).
   - **Phần 4 · Hồ Sơ Dữ Kiện & Ảnh Minh Họa Repo Đã Kiểm Chứng (`Verified Research Dossier`)**.

---

## 3. Bản Đồ Tài Liệu Tham Chiếu & Công Cụ Trong Skill

| Thành phần | Vai trò bắt buộc đối với AI Agent |
|---|---|
| [references/research-and-fact-protocol.md](./references/research-and-fact-protocol.md) | Quy trình AI Agent tự săn repo AI nhiều sao trên GitHub (không dùng API key), chụp ảnh live + tải ảnh minh họa từ README, **dùng Vision (`read_file`) lọc ảnh giao diện thật** và bóc 4 rổ dữ kiện. |
| [references/archetypes-and-structure.md](./references/archetypes-and-structure.md) | Cấu trúc 5 nhịp khép kín (`40–60s` · `170–215 từ`) cho 5 Khuôn nội dung của `Misha AI`, công thức Chữ Bìa và công thức Caption mở không giấu link. |
| [references/voice-dna-and-techniques.md](./references/voice-dna-and-techniques.md) | Kỹ thuật viết câu ngắn `8–18 từ` cho giọng TTS `Adam bựa`, quy tắc làm tròn số sao khi đọc vs giữ số lẻ trên thẻ, nguyên tắc khép kín nửa sau và bảng khử mùi văn AI. |
| [references/verbatim-gold-samples.md](./references/verbatim-gold-samples.md) | **4 Kịch Bản Chuẩn Vàng `100/100` Của Kênh `Misha AI`** (kèm lưu ý phân biệt với kho kịch bản tham khảo từ kênh đối thủ cũ). |
| [scripts/research_topic_dossier.py](./scripts/research_topic_dossier.py) | CLI bóc nhanh thông số thật từ URL GitHub repo / trang tài liệu công cụ / bài báo ra `research_dossier.json` (100% local/keyless). |
| [scripts/audit_vutu_script.py](./scripts/audit_vutu_script.py) | **Cổng Chặn Cứng 10 Trục (`/100 điểm`)**: tự động bắt lỗi sai thuật ngữ (`"ngôi sao"`, `"lượng chữ tiêu tốn"`, `"mẫu việc"`), câu quá `22` từ, rò rỉ chỉ dẫn cảnh hoặc dùng nhầm CTA bắt comment từ khóa xin link. |

---

## 4. Quy Trình 6 Bước Tác Nghiệp Tự Hành Của AI Agent

### Bước 1 · Xác Định Chủ Đề Hoặc Tự Săn Repo AI Nhiều Sao Trên GitHub
Đọc [references/research-and-fact-protocol.md](./references/research-and-fact-protocol.md) và [references/archetypes-and-structure.md](./references/archetypes-and-structure.md):
- Nếu người dùng yêu cầu *"tìm các repo AI mới / nhiều sao trên GitHub"*: AI Agent truy vấn trực tiếp GitHub Search API công khai (`https://api.github.com/search/repositories?q=...&sort=stars&order=desc`, không cần API key) hoặc `search_web` để chọn các repo có ứng dụng thực tế rõ rệt cho người dùng phổ thông / người làm nội dung / kinh doanh.
- Chọn đúng `--archetype`: `tool_demo` (mặc định cho giới thiệu repo/công cụ AI `40–60s`), `case_study`, `prompt_contrast`, `series_lesson`, hoặc `daily_digest`.

### Bước 2 · Phân Loại Nhu Cầu Hình Minh Họa & Thu Thập Sự Thật Cấp 1 Bằng Vision (`read_file`)
**Không phải clip nào cũng nhét ảnh chụp màn hình, và không phải repo nào cũng có ảnh README đọc được trên điện thoại!** AI Agent bắt buộc phân loại chủ đề vào đúng **1 trong 3 Chế Độ Minh Họa** trước khi viết Nhịp 3 của kịch bản:

| Chế độ | Khi nào áp dụng | Cách AI Agent xử lý nguồn hình & lời thuyết minh |
|---|---|---|
| **Chế độ A — Cần Hình Minh Họa Giao Diện / Sản Phẩm Thật (`Visual UI / Case Study / Style`)** | Phần mềm có giao diện đồ họa (Desktop/Web Studio), công cụ tạo video/ảnh/âm thanh/thiết kế UI, hoặc Case Study bóc tách kênh YouTube/Website thật. | 1. Repo GitHub: chạy `capture_github_repo.py`, mở `read_file` kiểm tra các ảnh có `"usable_for_mobile_reel": true` (hoặc `<slug>_homepage.png` tự chụp từ trang chủ demo).<br>2. Web/Kênh ngoài GitHub: chạy `capture_web_showcase.py` chụp Retina `2x`.<br>3. Chủ đề phong cách nghệ thuật/kể chuyện không có web chụp (vd: *tranh màu nước, kênh thiếu nhi*): dùng subagent `image-generator` tạo `1–2` khung minh họa sắc nét.<br>→ **Lời đọc Nhịp 3** chỉ thẳng vào chi tiết hiển thị thật trên ảnh đó. |
| **Chế độ B — Chỉ Giữ 1 Ảnh Bằng Chứng Sao GitHub, KHÔNG Chiếu Ảnh README (`CLI / Prompt Pack / Token Skill`)** | Repo GitHub là công cụ dòng lệnh, file quy tắc `.md`, bộ mẫu prompt hoặc tiện ích tối ưu token trong ô chat (README không có GUI hoặc chỉ có bảng chữ tiếng Anh li ti / ảnh meme, trường `"recommended_visual_strategy"` báo `"pure_kinetic_cards_no_readme_illust"`). | **CHỈ dùng 1 ảnh chụp trang chủ + số sao live (`<slug>_live.png`) ở Nhịp 2.**<br>**BỎ QUA hoàn toàn ảnh README mờ/chữ nhỏ!**<br>→ **Lời đọc Nhịp 3** viết theo hướng **con số so sánh trực diện** (để dựng Biểu đồ cột 3D `vutu3dBarChart`) hoặc **ví dụ câu trả lời Trước khi bật vs Sau khi bật** (để dựng thẻ `vutuPromptAnatomy4Part`). |
| **Chế độ C — Thuần Chữ Động & Thẻ UI (`0% Ảnh Ngoài`)** | Clip chia sẻ mẹo viết câu lệnh (prompt), tư duy giao việc cho AI, so sánh thói quen dùng Claude vs ChatGPT, hoặc điểm tin AI nhanh (không gắn với 1 repo/app giao diện cụ thể). | **Không chụp và không chèn ảnh ngoài.** Tập trung 100% vào lời thoại sắc gọn để dựng trên thẻ gạch bỏ sai lầm (`vutuPainStrike`), ô gõ chat (`vutuPromptBox`), đối chiếu câu lệnh xấu – chuẩn (`vutuPromptAnatomy4Part`) và bảng tích xanh (`vutuChecklistCard`). |

1. Nếu bài nói về **GitHub repo (`https://github.com/<owner>/<repo>`)**, chạy công cụ chụp trang chủ số sao thực tế (`<slug>_live.png`) kèm bộ chấm điểm độ rõ nét ảnh README/Homepage trên màn hình dọc `9:16`:
   ```powershell
   python "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-studio\scripts\capture_github_repo.py" "<thu_muc_du_an>" "https://github.com/<owner>/<repo>"
   ```
2. **BƯỚC BẮT BUỘC CHO AI AGENT — Mở Xem `<slug>_meta.json` & Duyệt Ảnh Bằng `read_file`:**
   - Đọc `"recommended_visual_strategy"` và `"usable_illustrations"` trong `assets/github/<slug>_meta.json`.
   - Nếu có ảnh đạt chuẩn (`"usable_for_mobile_reel": true`), dùng `read_file` mở xem tận mắt: chỉ chọn `1–2` ảnh giao diện/đầu ra thật rõ nét trên điện thoại; nếu ảnh chỉ là trang báo cáo chữ tiếng Anh dày đặc li ti hoặc ảnh meme → **chuyển ngay sang Chế độ B** (dùng Biểu đồ 3D / Thẻ đối chiếu Trước–Sau thay vì ép chiếu ảnh chữ nhỏ!).
3. Nếu bài nói về công cụ Web / kênh YouTube Case Study ngoài GitHub (Chế độ A), chụp ảnh bằng chứng Retina `2x` bằng `capture_web_showcase.py`; nếu có thêm bài báo số liệu, chạy thêm:
   ```powershell
   python "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-scriptwriter\scripts\research_topic_dossier.py" "<URL_1>" -o "<thu_muc_du_an>\research_dossier.json"
   ```

### Bước 3 · Lập Dàn Ý 5 Nhịp Khép Kín Chuẩn `Misha AI` (`40–60s` · `175–210 Từ`)
Mọi kịch bản giới thiệu repo/công cụ AI đều phải đi trọn vẹn 5 nhịp (xem chi tiết tại [references/archetypes-and-structure.md](./references/archetypes-and-structure.md)):
1. **Nhịp 1 — Hook Nỗi Đau / Chi Phí Cũ (`0–7s`, `2 câu`, `22–30 từ`):** Nổ thẳng nỗi đau hoặc khoản tiền thuê bao đang tốn → đưa tên công cụ/repo miễn phí giải quyết ngay (`0` lời chào!).
2. **Nhịp 2 — Bằng Chứng Số Sao Trên GitHub (`7–16s`, `2 câu`, `24–32 từ`):** Nêu số **`sao trên GitHub`** (trong lời đọc nên nói tròn nghìn cho mượt tai như *"đã vượt 127.000 sao trên GitHub"*, còn trên thẻ `starBadge` ghi số lẻ live chính xác `★ 127.281 sao trên GitHub`) + ưu điểm cốt lõi.
3. **Nhịp 3 — Bằng Chứng Thị Giác Hoặc Phép So Sánh Trực Diện (`16–27s`, `2–3 câu`, `32–45 từ`):**
   - *Nếu thuộc Chế độ A (có ảnh giao diện/sản phẩm rõ nét):* Chỉ thẳng vào giao diện thật (*"Trong giao diện phần mềm..."*) và nêu đúng tính năng/con số nhìn thấy trên ảnh.
   - *Nếu thuộc Chế độ B hoặc C (công cụ dòng lệnh/prompt/token không có ảnh GUI đẹp):* Đưa ngay **con số chênh lệch Trước – Sau** (*"Báo cáo thực tế cho thấy giảm gần 43% lượng token tiêu hao mỗi phiên"*) để bên dựng hình vẽ Biểu đồ cột 3D hoặc Thẻ đối chiếu Trước/Sau rõ gấp 10 lần ảnh chữ nhỏ!
4. **Nhịp 4 — 3 Bước Áp Dụng & Ví Dụ Đầu Ra Khép Kín (`27–41s`, `3–5 câu`, `50–68 từ`):** Đọc rõ `Bước 1... Bước 2... Bước 3...` kèm **1 tình huống đầu vào → kết quả đầu ra cụ thể** (tuyệt đối không dừng lửng lơ ở câu nói chung chung trước khi sang CTA!).
5. **Nhịp 5 — CTA Mở Không Giấu Link Của `Misha AI` (`41–52s`, `3 câu ngắn`, `36–45 từ`):**
   - Câu 1: *"Bạn lên GitHub tìm đúng tên repo trên màn hình là tải về miễn phí ngay."*
   - Câu 2: *"Thấy hữu ích, bạn thả giúp mình 1 like và để lại bình luận nhé."*
   - Câu 3: *"Nhớ theo dõi Misha AI để được đề xuất thêm nhiều mẹo AI hay mỗi ngày."*

### Bước 4 · Viết File `script_misha_ai.md` Đủ 4 Phần Chuẩn Xưng Hô `mình – bạn`
Đọc [references/voice-dna-and-techniques.md](./references/voice-dna-and-techniques.md) và đối chiếu [references/verbatim-gold-samples.md](./references/verbatim-gold-samples.md):
- Luôn xưng **`mình`**, gọi người xem là **`bạn`** (cấm *"tôi"*, *"quý vị"*, *"các sếp"*, *"các bro"*, *"anh em"*).
- Kiểm tra từng câu: dài `8–18 từ` (không câu nào quá `22` từ), đúng bảng thuật ngữ ở Mục 1.

### Bước 5 · Chạy Cổng Kiểm Định Cứng `audit_vutu_script.py` (Bắt Buộc `PASS >= 95/100, 0 Errors`)
```powershell
python "$HOME\.gemini\config\plugins\vutudigital-studio\skills\vutudigital-scriptwriter\scripts\audit_vutu_script.py" "<thu_muc_du_an>\script_misha_ai.md" --archetype tool_demo
```
- Nếu còn bất kỳ `ERROR` nào (`[SENTENCE_TOO_LONG]`, `[DEV_JARGON_BLOCKED]`, `[GATEKEEPING_COMMENT_CTA_FORBIDDEN]`, `[STAGE_DIRECTION_LEAK]`), AI Agent **phải tự gọt lại câu chữ và chạy lại ngay** cho tới khi đạt `PASS [CERTIFIED_MISHA_AI_SCRIPT]` với `0` lỗi cứng.

### Bước 6 · Chuyển Tiếp Liền Mạch Sang `vutudigital-studio` (Nếu Người Dùng Yêu Cầu Dựng Clip)
- Giữ nguyên 100% lời đọc đã đạt `PASS` ở Phần 2 của `script_misha_ai.md` để tách vào các cảnh `narration[]` trong `episode.json` theo đúng Chế độ Minh Họa A / B / C đã chọn (gắn `<slug>_live.png` vào `vutuRepoSkillCard` nếu là bài repo GitHub; **chỉ dùng `vutuRepoMediaShowcase` khi có ảnh đạt chuẩn Chế độ A**, còn Chế độ B/C dùng `vutu3dBarChart` / `vutuPromptAnatomy4Part` / `vutuPromptBox` / `vutuChecklistCard`; chốt bằng `vutuRepoSearchCta`).

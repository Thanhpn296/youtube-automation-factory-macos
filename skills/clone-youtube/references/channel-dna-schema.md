# Đặc Tả Chuẩn `channel_dna.json` v3.0 & Bảng Đối Chứng 4 Bộ Đôi Skill Chuẩn Vàng

Trong `clone-youtube` v3.0, file `channel_dna.json` là bản thiết kế tổng thể điều khiển việc sinh **đồng thời cả 2 skill** (`scriptwriter_skill_name` và `studio_skill_name`).

## 1. Bảng Đối Chứng 4 Bộ Đôi Skill Đã Hiệu Chuẩn Thực Tế

| Trục DNA Suy Luận | Bộ Đôi 1: `@cáibát5.0` v6.7 (`caibat-studio`) | Bộ Đôi 2: `Misha AI` (`vutudigital-studio`) | Bộ Đôi 3: `AL Anime + Manga Recap` | Bộ Đôi 4: `Kênh Đất` *(Dark Code Canvas)* |
|---|---|---|---|---|
| **`workflow_mode`** | `press_broll_documentary` | `code_drawn_cards_plus_live_web_capture` | `comic_panel_recap` | `pure_code_canvas` |
| **Khung hình & Thời lượng** | `1920×1080` (`16:9`), `9–14.5 phút` (`2.400–3.700 từ`) | `1080×1920` (`9:16`), `40–60 giây` (`150–235 từ`) | `1920×1080` (`16:9`), `35–75 phút` (chia chunk 5 chương) | `1920×1080` (`16:9`), `6–12 phút` |
| **Tỷ trọng Vẽ vs Tìm Source** | 40% B-Roll truyền hình/thương hiệu + 30% Ảnh báo HD khóa mặt Vision + 30% Bảng số liệu Code | 80% Vẽ thẻ Neo-Brutalist bóng cứng `#F2EDE2` + 20% Chụp Live GitHub Retina & ảnh README | 100% Trang truyện gốc cắt XY-Cut theo kịch bản & tẩy bóng thoại OCR | 100% Vẽ bằng Code Canvas, dây Bezier & Logo SVG (0 ảnh báo) |
| **Ngữ pháp Mở đầu** | `coldOpenMontage` 6 bề mặt (`2.5–4.2s/nhịp`) → Laptop → Bumper → REC khởi hành | Nổ thẳng kết quả + con số trong `3s` đầu trên thẻ Neo-Brutalist (0 lời chào) | Trang bìa màu Ken Burns `6–9s` (`<= 32 từ`) vào thẳng nghịch lý | Câu hỏi nghịch lý trực giác + đạo cụ xuyên suốt |
| **Luật Bật Nội Dung** | **Zero-Spoiler Speak-To-Reveal** (ẩn 100% dòng/cột `2..N` tới đúng từ khóa `at`) | **Zero-Spoiler Speak-To-Reveal** + màn kéo chéo `wipe`, **`hardsub: false`** | Bay đa khung `<= 18 từ/khung`, tối lớp cũ `34%`, `visual_lead: 0.16s` | Nút & dây Bezier vẽ tới đâu nói tới đó, chữ trần `1–4 từ` |
| **Chuẩn Thuật Ngữ & Câu** | Quy đổi trăm tỷ ra *100 đồng / mỗi ngày*, xoay vòng *các sếp / các bro / anh em* | Câu ngắn `8–16 từ` (`<= 22w`), giữ chuẩn `sao trên GitHub`, `token`, `repo`, xưng *mình – bạn* | Nhịp Đàn Xếp (Hạng S/A/B), cấm hô *Tập/Chương*, cà khịa tỉnh bơ 6–12 chữ | Điềm tĩnh, chính xác, phân biệt HOA-thường cho từ viết tắt (`AI` vs `ai`) |
| **Âm Thanh & Mastering** | `vieneu:Adam` 48kHz + BGM 88 BPM ducking + ~55 Foley thật, **`-16 LUFS`** | `vieneu:Adam` / giọng cá nhân + **`0% BGM`** + 4 UI Foley `-27.5 dB`, **`-14 LUFS`** | `VieNeu-TTS fp32` multi-sample + 1 tiếng `panel_slide` `-32 dB` + BGM A-minor, **`-15 LUFS`** | `0% BGM`, giọng rõ từng khái niệm, **`-16 LUFS`** |
| **Chiến lược CTA** | Câu hỏi thảo luận cá nhân + mời bình luận + *bye bye hẹn gặp lại* | **CTA Mở:** Hiện công khai tên `owner/repo` để tìm tải ngay + mời Like/Bình luận nhận đề xuất | Tổng kết *"Ai lời nhất – Ai cay cú nhất"* + dư âm câu chuyện | Gọi lại đạo cụ mở bài để khép vòng tư duy |

---

## 2. Checklist Kiểm Tra `channel_dna.json` Ở Pha 5 Trước Khi Chạy `build`

1. **`scriptwriter_skill_name` & `studio_skill_name`**: Đảm bảo tách đúng cặp `<slug>-scriptwriter` và `<slug>-studio`.
2. **`creator_methodology`**: Kiểm tra `workflow_mode`, `source_modules`, `zero_spoiler_speak_to_reveal` và `cold_open_is_multi_material` đã khớp 100% với những gì mắt thấy trên `cold_open_0_60s_sheet_*.jpg` và `unique_archetypes_sheet_*.jpg`.
3. **`design_tokens`**: Kiểm tra `theme_surface_style` (`neobrutal_dot_notebook` hay `editorial_dark_canvas`), `hardsub_enabled` (`false` nếu kênh gốc không đốt sub đáy!) và bảng màu Hex.
4. **`script_dna.discovered_archetypes` & `pronunciation_map`**: Kiểm tra dải số từ của từng khuôn mẫu tập và các từ viết tắt IN HOA (`"AI": "A I"`, `"UI": "U I"`...).

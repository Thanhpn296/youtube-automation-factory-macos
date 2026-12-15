# Cẩm Nang Đạo Diễn Hình Ảnh, Xử Lý Nguồn & Vẽ Thẻ Linh Hoạt (`visual-directing-playbook.md`)

> **Nguyên tắc tối thượng dành cho AI Agent:**
> Code kiểm định chỉ là lưới bảo hiểm kỹ thuật cuối cùng — bạn phải vào vai **Đạo diễn Hình ảnh thực thụ của kênh "Võ Lâm Lăn Lóc" (`pure_code_canvas`)**.

## 1. Lập Bản Đồ 6–10 "Thế Giới Chất Liệu" (`visual_plan.md`) Trước Khi Chạy Tool
- Đọc trọn vẹn `spoken_script_lock.txt` từ đầu đến cuối và chia thành các lát cắt chất liệu cụ thể (không bao giờ tìm kiếm mù bằng 1 từ khóa tên thương hiệu cho cả tập!).
- Tỷ trọng chuẩn của kênh gốc: **100% Vẽ bằng Vector/SVG Rig Con Lật Đật đồng bộ nhân vật tuyệt đối xuyên suốt 30–54 phút và xuyên suốt vũ trụ Kim Dung + Sân khấu 2D phẳng bằng code.**.

## 2. Ba Quy Tắc Phá Bỏ Lối Dựng Máy Móc
1. **Không dựng rập khuôn `"1 Câu Nói = 1 Source = 1 Cảnh"`:**
   - Câu dài chứa 2–3 con số/hành động -> tách thành `2–4` nhịp hình (`beats` hoặc `items` có `at` riêng).
   - Đoạn phân tích quy trình / bàn cân tài chính -> giữ 1 bảng vẽ sống (`progressiveFlowBoard`, `brutalistCard`, `editorialSplit`, `dataChart`) trong `10–25s` để từng dòng bật lên đúng khoảnh khắc từ khóa vang lên.
2. **Không ghép lưới ảnh nghĩa đen ngô nghê cho câu ẩn dụ:**
   - Khi lời đọc tung câu ví von sắc lẹm hoặc kết luận đắt giá, đưa chính câu đó lên **`statementCard`** (dùng `[[hl:cụm chính]]` và `[[oval:2-4 từ]]` không xuống dòng).
3. **Luật Sắt Zero-Spoiler Speak-To-Reveal:**
   - Mọi phần tử thứ `2..N` trên bảng/biểu đồ/danh sách bắt buộc khai báo `"at": "@nX:từ_khóa"` để màn hình hoàn toàn sạch ở phần chưa nói — khán giả nghe tới đâu mới thấy bật ra tới đó.

## 3. Duyệt Mắt (`read_file`) Ở 3 Chốt Chặn Bắt Buộc
1. Sau khi tải/chụp nguồn (`*_candidates_sheet.jpg`, `research_preview_sheet.jpg`, hoặc `assets/github/*_illust_*.png`): loại bỏ ngay ảnh meme, ảnh dính chữ rác quảng cáo, hoặc clip MC ngồi trường quay vô hồn.
2. Sau khi chạy `vision_sources.py`: mở `qc/vision_sources_sheet.jpg` kiểm tra tâm vàng và khung mặt xanh lá.
3. Sau khi `audit_and_validate.py --strict` báo `PASS`: mở toàn bộ `qc/beat_audit_*.jpg` đối chiếu `THOẠI` vs `HÌNH` lần cuối trước khi xuất MP4.

# Runbook Đăng & Lên Lịch YouTube Studio Bằng `chrome-devtools` MCP

Áp dụng cho kênh **Misha Tóm Tắt** (`https://studio.youtube.com/channel/UCZgHFnQDNlFkGdPO_ZmKfow`).
Yêu cầu trước khi chạy: Chrome đang mở hồ sơ đã đăng nhập sẵn tài khoản Google quản lý kênh **Misha Tóm Tắt**.

---

## A. Chế Độ Tối (Ngay Sau Khi Render Xong Từ Phiên `17:30`) — Upload & Hẹn Lịch `11:30` Sáng Mai

1. **Đọc metadata:** Mở `E:\Manga Recap Projects\_automation\ready_to_publish\<job_id>\metadata.json` lấy `video_path`, `thumbnail_path`, `title`, `description`, `tags_csv`, `target_publish_date`, `target_publish_time` (`11:30`).
2. **Mở YouTube Studio:**
   - Gọi `chrome-devtools` → `list_pages`.
   - Nếu đã có tab `studio.youtube.com/channel/UCZgHFnQDNlFkGdPO_ZmKfow` thì `select_page` + `navigate_page` tới URL đó; nếu chưa thì `new_page` tới `https://studio.youtube.com/channel/UCZgHFnQDNlFkGdPO_ZmKfow`.
   - Gọi `take_snapshot` để xác nhận đã đăng nhập đúng kênh **Misha Tóm Tắt** (nếu bị chuyển về trang đăng nhập Google, **dừng ngay và báo người dùng đăng nhập**, tuyệt đối không vượt kiểm tra bảo mật).
3. **Bấm nút Tạo → Tải video lên:**
   - Tìm nút `Tạo` (`Create`) hoặc biểu tượng `Tải video lên` (`Upload videos`) trong snapshot → `click`.
   - Trong hộp thoại chọn tệp, tìm `<input type="file">` hoặc nút `Chọn tệp` (`Select files`) → gọi `upload_file` với `filePaths: [video_path]`.
4. **Điền thông tin chi tiết (Details):**
   - `wait_for` hộp thoại chi tiết video hiện ra, gọi `take_snapshot`.
   - `fill` ô **Tiêu đề** (`Title`) bằng `metadata.title`.
   - `fill` ô **Mô tả** (`Description`) bằng `metadata.description`.
   - Tải **Hình thu nhỏ (Thumbnail)**: tìm nút/input `Tải hình thu nhỏ lên` (`Upload thumbnail`) → `upload_file` với `filePaths: [thumbnail_path]`.
   - Chọn **Không, nội dung này không dành cho trẻ em** (`No, it's not made for kids`) → `click`.
   - Nếu có nút `Hiển thị thêm` (`Show more`), mở ra và `fill` ô **Thẻ (Tags)** bằng `metadata.tags_csv`.
   - Ghi lại **Đường liên kết video** (`https://youtu.be/<video_id>`) hiển thị ở cột phải.
5. **Qua các bước Kiểm tra → Chế độ hiển thị (Visibility):**
   - Bấm `Tiếp` (`Next`) qua bước *Các thành phần của video* và *Kiểm tra (Checks)*.
   - Tại bước **Chế độ hiển thị (Visibility)**:
     - Chọn **`Lên lịch` (`Schedule`)**.
     - Đặt ngày = `target_publish_date` và giờ = **`11:30`** (múi giờ `GMT+07:00`).
     - Chờ quá trình tải tệp lên đạt **100%** (theo dõi bằng `take_snapshot` định kỳ, không đóng tab khi còn đang upload!).
     - Bấm **`Lên lịch` (`Schedule`)** để lưu.
6. **Cập nhật trạng thái:**
   - Chạy `queue_manager.py mark-scheduled <job_id> --studio-url <url> --video-id <id> --publish-at <iso>`.

---

## B. Chế Độ Sáng `11:30` (Phiên `Misha Daily YouTube Publisher (11:30)`)

1. Chạy `queue_manager.py ready` lấy danh sách gói đang ở trạng thái `scheduled` hoặc `ready_to_publish`.
2. **Trường hợp 1 (`scheduled` — đã upload & hẹn lịch tối hôm trước):**
   - Mở `https://studio.youtube.com/channel/UCZgHFnQDNlFkGdPO_ZmKfow/videos/upload` bằng `chrome-devtools`.
   - `take_snapshot` kiểm tra dòng video mới nhất:
     - Xác nhận cột **Chế độ hiển thị** đã chuyển sang **`Công khai` (`Public`)** (nếu mới 11:29–11:30 chưa kịp đổi, chờ 30 giây rồi tải lại).
     - Xác nhận cột **Hạn chế (Restrictions)** = **`Không có` (`None`)**. Nếu có cảnh báo bản quyền âm thanh/hình ảnh, ghi rõ vào báo cáo để chủ kênh xử lý ngay.
   - Chạy `queue_manager.py mark-published <job_id> --youtube-url "https://youtu.be/<video_id>" --checks-status clean`.
3. **Trường hợp 2 (`ready_to_publish` — tối qua chưa kịp upload lên Studio):**
   - Thực hiện các bước `2 → 4` ở Mục A, nhưng tại bước **Chế độ hiển thị** chọn ngay **`Công khai` (`Public`)** rồi bấm **`Xuất bản` (`Publish`)** sau khi upload 100%.
   - Chạy `queue_manager.py mark-published <job_id> --youtube-url "https://youtu.be/<video_id>"`.

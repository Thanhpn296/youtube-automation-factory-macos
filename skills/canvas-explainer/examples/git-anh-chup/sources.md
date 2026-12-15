# Hồ Sơ Nguồn Cấp 1 — `git-anh-chup`

| Khẳng định / Con số | Giá trị chính xác | Nguồn cấp 1 (URL) | Vị trí / Trích dẫn | Ngày kiểm |
|---|---|---|---|---|
| Mô hình dữ liệu của Git là ảnh chụp (snapshots), không phải diff | Stream of snapshots, not file-based deltas | https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F | Pro Git Ch. 1: *"Git thinks of its data more like a stream of snapshots"* | 2026-12-11 |
| File không đổi chỉ trỏ lại liên kết cũ | Link to identical previous blob | https://git-scm.com/book/en/v2/Git-Internals-Git-Objects | Pro Git Ch. 10: content-addressable filesystem (`blob`, `tree`, `commit`) | 2026-12-11 |
| Loose objects nén zlib → Packfiles + Delta compression (`git gc`) | Loose objects + `git gc` → `.pack` + delta compression + `zlib` | https://git-scm.com/book/en/v2/Git-Internals-Packfiles | Pro Git Ch. 10.4 Packfiles | 2026-12-11 |
| Quy mô kho `torvalds/linux` | Hơn 40 triệu dòng mã, hơn 1 triệu commit, 2.000+ người góp tay/bản | https://github.com/torvalds/linux & Linux Foundation | Linux 6.14+ (>40M LOC), vượt mốc 1 triệu commit từ 2020 | 2026-12-11 |
| Dung lượng kho nén `.git` của Linux | Khoảng 2,5 đến 3 GB (bare clone / packfiles) | https://github.com/torvalds/linux | Full bare clone packfiles ~2.5–3 GB | 2026-12-11 |
| Điểm yếu của Git với file nhị phân lớn | Delta compression kém hiệu quả trên file nhị phân đã nén → cần Git LFS | https://git-lfs.com/ | Tài liệu chính thức Git Large File Storage | 2026-12-11 |

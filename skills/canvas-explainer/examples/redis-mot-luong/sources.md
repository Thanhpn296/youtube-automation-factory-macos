# Hồ Sơ Nguồn Cấp 1 — Redis Một Luồng (`redis-mot-luong`)

| Khẳng định / Con số | Giá trị chính xác | Nguồn cấp 1 (URL) | Vị trí / Trích dẫn | Ngày kiểm |
|---|---|---|---|---|
| Lõi thực thi lệnh của Redis chạy đơn luồng | Single-threaded command execution | https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/latency/ & https://redis.io/docs/latest/operate/oss_and_stack/reference/faq/ | Redis FAQ: *"Redis is mostly single threaded"* | 2026-12-11 |
| Toàn bộ dữ liệu nằm trong RAM (in-memory) | In-memory data structure store | https://redis.io/docs/latest/ | Tài liệu chính thức Redis Architecture | 2026-12-11 |
| Độ trễ đọc RAM vs đọc ngẫu nhiên SSD | RAM `~100 ns` vs SSD random read `~150 µs` (`≈ 1.000×`) | https://gist.github.com/jboner/2841832 (Jeff Dean / Peter Norvig — *Latency Numbers Every Programmer Should Know*) | Main memory reference `100 ns`; SSD random read `150,000 ns` | 2026-12-11 |
| Cơ chế I/O multiplexing (`epoll` / `kqueue`) | Event loop `ae` + `epoll` (Linux) | https://redis.io/docs/latest/ | Redis Reactor Pattern / `ae_epoll.c` | 2026-12-11 |
| Năng lực xử lý với pipelining | Tới `~1.000.000` yêu cầu / giây trên máy Linux phổ thông | https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/benchmarks/ | Redis Benchmarks (pipelining) | 2026-12-11 |
| Lệnh `KEYS *` chặn toàn bộ hàng đợi | O(N) blocking command | https://redis.io/docs/latest/commands/keys/ | Warning: *"consider KEYS as a command that should only be used in production environments with extreme care"* | 2026-12-11 |
| Redis 6 tách I/O mạng sang luồng phụ | Threaded I/O (socket read/write), command execution vẫn 1 luồng | https://redis.io/blog/redis-6-0-ga/ | Release notes Redis 6.0 (Threaded I/O) | 2026-12-11 |

# Cái Bát 5.0 Studio (`caibat-studio`)

Thư mục quản lý tập trung toàn bộ hệ thống sáng tạo kịch bản và đạo diễn video theo phong cách kênh YouTube **Cái Bát (`@cáibát5.0`)**, được chia thành **2 thư mục skill độc lập** bên trong `skills/`:

```text
caibat-studio/
├── plugin.json                              # Khai báo gom nhóm chuẩn Antigravity
├── README.md                                # Tài liệu tổng quan
├── assets/logo.svg                          # Biểu tượng Cái Bát 5.0 Studio
└── skills/
    ├── caibat-scriptwriter/                 # [1] SKILL CHỈ LÀM KỊCH BẢN NÓI THUẦN TÚY
    │   ├── SKILL.md
    │   ├── references/                      # 4 khuôn kịch bản, 7 kỹ thuật câu nói & kho mẫu nguyên văn
    │   └── scripts/
    │       └── audit_spoken_script.py       # Lưới chấm điểm 100 thang DNA kịch bản nói
    └── caibat-docu-studio/                  # [2] SKILL ĐẠO DIỄN & SẢN XUẤT VIDEO 1080P30 LINH HOẠT (v6.4)
        ├── SKILL.md
        ├── references/
        │   ├── visual-directing-playbook.md # Cẩm nang tư duy đạo diễn nguồn & hiệu ứng linh hoạt theo từng tập
        │   ├── script-voice-playbook.md     # Cấu trúc kịch bản điều tra & phân bổ chất liệu
        │   ├── scene-schema.md              # Đặc tả 27 loại cảnh & B-roll 30fps đa cảnh
        │   ├── forensics-caibat5.md         # Hồ sơ giải phẫu kênh gốc @cáibát5.0
        │   └── lessons.md                   # Nhật ký kinh nghiệm đạo diễn thực chiến
        ├── runtime/                         # Engine HTML/CSS/Canvas/SVG render 27 loại cảnh @ 30fps
        └── scripts/                         # Trợ lý trinh sát/cắt B-roll, VieNeu-TTS 48kHz, QC & Render MP4
```

## Triết Lý Phối Hợp 2 Skill
1. **`skills/caibat-scriptwriter`** — Đóng vai **Biên kịch Điều tra**: nghiên cứu hồ sơ sự thật sâu và viết kịch bản nói thuần túy (`2.500 – 3.600 từ`, chuẩn giọng đời thường Nam Bộ hiện đại, cầu nối Domino, quy đổi số liệu đời thực, bàn cân công bằng 2 mặt).
2. **`skills/caibat-docu-studio` (v6.4)** — Đóng vai **Đạo diễn Hình ảnh Linh hoạt**: không chạy rập khuôn theo công thức cứng, mà đọc linh hồn từng kịch bản để lập `visual_plan.md` riêng, đi săn chất liệu đa vòng (tư liệu lịch sử, dây chuyền thực địa, phóng sự báo đài, soundbite giọng thật, đối thủ), ứng biến tinh tế khi khuyết tư liệu và phối hiệu ứng/chuyển cảnh đúng điểm rơi cảm xúc sao cho mỗi khung hình đều mang lại giá trị thật cho người nghe và không bị lặp nhàm.

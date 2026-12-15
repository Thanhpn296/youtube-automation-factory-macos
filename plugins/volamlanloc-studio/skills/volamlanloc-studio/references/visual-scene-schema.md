# Schema Cảnh Dựng "Hoạt Hình Lật Đật" (`episode.json` — `volamlanloc-studio`)

## 1. Cấu Trúc Tổng Thể `episode.json`

```json
{
  "meta": {
    "title": "Top 3 Ngụy Quân Tử Đáng Sợ Nhất Truyện Kim Dung",
    "voice": "vieneu:Adam",
    "rate": "+6%"
  },
  "characters": {},
  "thumbnail": {
    "topTag": "KIM DUNG ĐẠI BỊP",
    "line1": "TOP 3 NGỤY QUÂN TỬ",
    "line2": "CƯỜI HIỀN GIẤU DAO",
    "characters": ["nhac_bat_quan", "mo_dung_phuc", "duong_khang"],
    "parodyLabels": {
      "nhac_bat_quan": "Nhạc Mất Quần",
      "mo_dung_phuc": "Mộ Dung Phế",
      "duong_khang": "Tiểu Vương Bịp"
    }
  },
  "scenes": []
}
```

## 2. Cấu Trúc Một `actor` Con Lật Đật (Khóa `char_id` Từ `character_bible.json`)

```json
{
  "char_id": "nhac_bat_quan",
  "variant": "",
  "x": 660,
  "y": 968,
  "scale": 1.0,
  "flip": false,
  "expression": "scheming",
  "action": "talk_wobble",
  "speaking": true,
  "showNameplate": true,
  "at": "@n2:nhạc bất quần"
}
```

- `expression`: `"neutral"` | `"happy"` (`^ ^`) | `"angry"` (`\ /`) | `"shocked"` (`O O`) | `"sad"` | `"scheming"` | `"ko_dead"` (`X X`)
- `action`: `"talk_wobble"` | `"enter_left"` | `"enter_right"` | `"fade_in"` | `"ghost_fade"` | `"duel_lunge_right"` | `"duel_lunge_left"` | `"knockdown_90deg"`
- **Cấm tuyệt đối** ghi đè `skin_hex`, `headgear`, `primary_robe_hex`, `signature_prop` trong `actor` (sẽ bị `audit_character_sync.py` chặn lỗi `[CHARACTER_DNA_DRIFT]`).

## 3. Các Mẫu Cảnh Đặc Thù

### A. `rankCountdownCardStage` (Thẻ Xếp Hạng Đếm Ngược)
```json
{
  "id": "sc03",
  "type": "rankCountdownCardStage",
  "mood": "dark_intrigue",
  "char_id": "duong_khang",
  "rankLabel": "Hạng 3",
  "characterAndWork": "Dương Khang · Anh Hùng Xạ Điêu",
  "rankAt": "@n3:hạng ba",
  "narration": [{"id": "n3", "text": "Hạng ba là Dương Khang trong Anh Hùng Xạ Điêu."}]
}
```

### B. `staircaseHierarchyStage` (Bậc Thang Cấp Bậc Zero-Spoiler Dấu `?`)
```json
{
  "id": "sc05",
  "type": "staircaseHierarchyStage",
  "mood": "scheming_pizzicato",
  "topBeat": "Bậc thang dối trá",
  "steps": [
    {"char_id": "duong_khang", "label": "Hạng 3 · Tham phú", "at": "@n5:dương khang"},
    {"char_id": "mo_dung_phuc", "label": "Hạng 2 · Cuồng mộng", "at": "@n5:mộ dung phục"},
    {"char_id": "nhac_bat_quan", "label": "Hạng 1 · Ngụy quân tử", "at": "@n5:nhạc bất quần"}
  ],
  "narration": [{"id": "n5", "text": "..."}]
}
```

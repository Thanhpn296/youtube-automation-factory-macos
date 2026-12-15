"""
AL Anime Manga Scriptwriter — Gate 1: Manga Image Ingestor & Ultra-HD 2x2 Reading Sheet Builder
-----------------------------------------------------------------------------------------------
Accepts manga images from:
  1. A flat folder of page images (*.jpg, *.jpeg, *.png, *.webp)
  2. A multi-chapter folder (e.g. chapters/ch_001/*.jpg OR chapters/ch_001/pages/*.jpg)
  3. A .zip or .cbz manga archive
  4. A single image or comma-separated list of chapter directories

Produces in `-o <workspace>`:
  - reading_sheets/sheet_0001.jpg ... : Ultra-crisp 2x2 HD sheets (1910x2780 px, 940px/page)
    preserving Vietnamese diacritics inside speech bubbles for multimodal agent reading.
  - manga_ledger.json : Structured chapter & page inventory, dialogue bubble counts,
    dense-dialogue zoom flags, and proportional word-budget targets.
  - manga_ledger.md   : Human/Agent reading checklist for Gate 2 (`story_ledger.md`).

Note: Runs 100% locally offline (OpenCV + optional RapidOCR bubble counter). Never calls external APIs.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys
import zipfile
from typing import Any

import cv2
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
IGNORED_DIR_NAMES = {
    "reading_sheets",
    "panels",
    "curated",
    "curated_panels",
    "renders",
    "audio",
    "__pycache__",
    "al_script_workspace",
}
CREDIT_KEYWORDS = (
    "truyenqq",
    "nettruyen",
    "cmanga",
    "blogtruyen",
    "cuutruyen",
    "discord.gg",
    "facebook.com",
    "donate",
    "tuyen nhan su",
    "nhom dich",
)


def natural_key(text: str) -> list[Any]:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", text)]


def imread_unicode(path: pathlib.Path) -> np.ndarray | None:
    try:
        data = np.fromfile(str(path), dtype=np.uint8)
        if data.size == 0:
            return None
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except Exception:
        return None


def imwrite_unicode(path: pathlib.Path, img: np.ndarray, quality: int = 90) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower() or ".jpg"
    params = [int(cv2.IMWRITE_JPEG_QUALITY), quality] if ext in {".jpg", ".jpeg"} else []
    ok, buf = cv2.imencode(ext, img, params)
    if not ok:
        return False
    buf.tofile(str(path))
    return True


def try_load_ocr(disable_ocr: bool):
    """
    Load fast DBNet text-box detector (`use_rec=False`, ~15x faster than full CPU OCR recognition)
    plus lazy full recognizer used ONLY on first/last boundary pages to spot translator credit banners.
    """
    if disable_ocr:
        return None
    try:
        from rapidocr_onnxruntime import RapidOCR
        det_only = RapidOCR(use_det=True, use_cls=False, use_rec=False, box_thresh=0.45)
        rec_boundary = RapidOCR(use_det=True, use_cls=False, use_rec=True, box_thresh=0.45)
        return {"det": det_only, "rec": rec_boundary}
    except Exception:
        return None


def parse_chapter_filter(spec: str | None) -> set[int] | set[str] | None:
    if not spec:
        return None
    spec = spec.strip()
    nums: set[int] = set()
    names: set[str] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        m_range = re.match(r"^(?:ch_?|chap_?|chapter_?)?(\d+)\s*-\s*(?:ch_?|chap_?|chapter_?)?(\d+)$", part, re.I)
        if m_range:
            a, b = int(m_range.group(1)), int(m_range.group(2))
            for n in range(min(a, b), max(a, b) + 1):
                nums.add(n)
            continue
        m_num = re.match(r"^(?:ch_?|chap_?|chapter_?)?(\d+)$", part, re.I)
        if m_num:
            nums.add(int(m_num.group(1)))
            names.add(part.lower())
        else:
            names.add(part.lower())
    if nums and not (names - {n for n in names if re.search(r"\d+", n)}):
        return nums
    return names if names else None


def chapter_matches_filter(ch_id: str, flt: set[int] | set[str] | None) -> bool:
    if flt is None:
        return True
    sample = next(iter(flt))
    if isinstance(sample, int):
        m = re.search(r"(\d+)", ch_id)
        return bool(m and int(m.group(1)) in flt)
    return ch_id.lower() in flt


def list_images_in_dir(folder: pathlib.Path) -> list[pathlib.Path]:
    pages_sub = folder / "pages"
    target = pages_sub if pages_sub.is_dir() else folder
    imgs = [
        p for p in target.iterdir()
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTS
        and not p.name.startswith("_")
        and not p.name.lower().startswith("sheet_")
    ]
    return sorted(imgs, key=lambda p: natural_key(p.name))


def discover_chapters(
    input_path: pathlib.Path,
    out_dir: pathlib.Path,
    chapter_filter: set[int] | set[str] | None = None,
) -> list[tuple[str, list[pathlib.Path]]]:
    if input_path.is_file():
        if input_path.suffix.lower() in {".zip", ".cbz"}:
            extract_root = out_dir / "_extracted_archive"
            extract_root.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(input_path, "r") as zf:
                zf.extractall(extract_root)
            return discover_chapters(extract_root, out_dir, chapter_filter)
        if input_path.suffix.lower() in IMAGE_EXTS:
            return [("ch_001", [input_path])]
        raise ValueError(f"Unsupported input file: {input_path}")

    if not input_path.is_dir():
        raise FileNotFoundError(f"Input path not found: {input_path}")

    # Case 1: folder has `chapters/` child directory
    if (input_path / "chapters").is_dir():
        input_path = input_path / "chapters"

    # Case 2: folder directly has `pages/` child directory (single chapter root)
    if (input_path / "pages").is_dir():
        imgs = list_images_in_dir(input_path)
        ch_name = input_path.name if re.search(r"\d+", input_path.name) else "ch_001"
        return [(ch_name, imgs)] if imgs else []

    # Case 3: check subdirectories as chapters
    subdirs = sorted(
        [
            d for d in input_path.iterdir()
            if d.is_dir() and d.name.lower() not in IGNORED_DIR_NAMES and not d.name.startswith("_")
        ],
        key=lambda d: natural_key(d.name),
    )
    chapters: list[tuple[str, list[pathlib.Path]]] = []
    for sub in subdirs:
        if not chapter_matches_filter(sub.name, chapter_filter):
            continue
        imgs = list_images_in_dir(sub)
        if imgs:
            chapters.append((sub.name, imgs))

    if chapters:
        return chapters

    # Case 4: flat directory of images
    flat_imgs = list_images_in_dir(input_path)
    if flat_imgs:
        ch_name = input_path.name if re.search(r"^(ch|chap|chapter)", input_path.name, re.I) else "ch_001"
        if chapter_matches_filter(ch_name, chapter_filter):
            return [(ch_name, flat_imgs)]
    return []


def analyze_page(
    img: np.ndarray,
    ocr_engine,
    page_idx_in_ch: int,
    total_in_ch: int,
    webtoon: bool = False,
) -> dict[str, Any]:
    h, w = img.shape[:2]
    aspect_hw = h / max(1.0, float(w))
    aspect_wh = w / max(1.0, float(h))

    # Detect obvious separator strips / tiny banner bars
    if h < 220 or aspect_wh > 2.75:
        return {
            "skip": True,
            "skip_reason": f"banner_strip ({w}x{h})",
            "bubble_lines": 0,
            "small_text_lines": 0,
            "dense_dialogue": False,
            "possible_credit_note": False,
        }
    if not webtoon and aspect_hw > 3.6 and (page_idx_in_ch == 1 or page_idx_in_ch == total_in_ch):
        return {
            "skip": True,
            "skip_reason": f"tall_recruitment_ad ({w}x{h})",
            "bubble_lines": 0,
            "small_text_lines": 0,
            "dense_dialogue": False,
            "possible_credit_note": True,
        }

    bubble_lines = 0
    small_text_lines = 0
    possible_credit = False

    if ocr_engine is not None:
        # Downscale slightly for ultra-fast layout scan while preserving small bubble detection
        scale = min(1.0, 1050.0 / max(h, w))
        scan_img = cv2.resize(img, (max(1, int(w * scale)), max(1, int(h * scale)))) if scale < 1.0 else img
        sh = scan_img.shape[0]
        is_boundary = page_idx_in_ch in {1, max(1, total_in_ch - 1), total_in_ch}
        engine = ocr_engine["rec"] if is_boundary else ocr_engine["det"]
        try:
            res, _ = engine(scan_img)
        except Exception:
            res = None

        if is_boundary:
            joined_lower: list[str] = []
            for item in res or []:
                box, txt, conf = item[0], str(item[1]).strip(), float(item[2])
                if conf < 0.45 or len(txt) < 2:
                    continue
                bubble_lines += 1
                ys = [pt[1] for pt in box]
                if (max(ys) - min(ys)) / max(1.0, float(sh)) < 0.019:
                    small_text_lines += 1
                joined_lower.append(txt.lower())
            blob = " ".join(joined_lower)
            if any(k in blob for k in CREDIT_KEYWORDS):
                possible_credit = True
        else:
            # With use_rec=False, RapidOCR returns list of bounding boxes [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
            for box in res or []:
                ys = [pt[1] for pt in box]
                xs = [pt[0] for pt in box]
                bw = max(xs) - min(xs)
                bh = max(ys) - min(ys)
                if bw < 8 or bh < 6:
                    continue
                bubble_lines += 1
                if bh / max(1.0, float(sh)) < 0.019:
                    small_text_lines += 1

    dense_dialogue = (bubble_lines >= 16) or (small_text_lines >= 9)
    return {
        "skip": False,
        "skip_reason": "",
        "bubble_lines": bubble_lines,
        "small_text_lines": small_text_lines,
        "dense_dialogue": dense_dialogue,
        "possible_credit_note": possible_credit,
    }


def render_reading_sheet_2x2(
    cells: list[dict[str, Any]],
    direction: str,
    sheet_index: int,
    total_sheets: int,
) -> np.ndarray:
    """Render an ultra-sharp 2x2 HD reading sheet (1920x2790) so speech bubbles stay crisp."""
    cell_w, cell_h = 940, 1340
    header_h = 52
    top_banner_h = 56
    pad = 12
    cols, rows = 2, 2

    canvas_w = pad + cols * (cell_w + pad)
    canvas_h = top_banner_h + pad + rows * (cell_h + header_h + pad)
    canvas = np.full((canvas_h, canvas_w, 3), 24, dtype=np.uint8)

    dir_text = (
        "MANGA RTL (Trong moi trang doc khung: PHAI -> TRAI, TREN -> DUOI)"
        if direction == "rtl"
        else "MANHWA/LTR (Trong moi trang doc khung: TRAI -> PHAI, TREN -> DUOI)"
    )
    cv2.putText(
        canvas,
        f"AL ANIME READING SHEET {sheet_index:04d}/{total_sheets:04d}  |  {dir_text}",
        (18, 37),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (90, 230, 255),
        2,
        cv2.LINE_AA,
    )

    for idx, item in enumerate(cells[:4]):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cell_w + pad)
        y0 = top_banner_h + pad + r * (cell_h + header_h + pad)

        # Cell header background (orange highlight if dense dialogue!)
        is_dense = item["dense_dialogue"]
        hdr_color = (25, 85, 195) if is_dense else (52, 58, 70)
        cv2.rectangle(canvas, (x0, y0), (x0 + cell_w, y0 + header_h), hdr_color, -1)

        badge = f"#{idx + 1} [{item['chapter_id']} | P{item['page_num']:03d}] {item['file_name']}"
        meta = f"Lines:{item['bubble_lines']}"
        if is_dense:
            meta += " [DENSE-ZOOM!]"
        elif item["possible_credit_note"]:
            meta += " [CHECK-COVER/CREDIT]"

        cv2.putText(
            canvas,
            f"{badge}   ({meta})",
            (x0 + 10, y0 + 34),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.60,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        # Page body box
        body_y = y0 + header_h
        cv2.rectangle(canvas, (x0, body_y), (x0 + cell_w, body_y + cell_h), (245, 245, 245), -1)

        img = item["img"]
        ih, iw = img.shape[:2]
        scale = min(cell_w / float(iw), cell_h / float(ih))
        nw = max(1, int(round(iw * scale)))
        nh = max(1, int(round(ih * scale)))
        interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC
        resized = cv2.resize(img, (nw, nh), interpolation=interp)

        ox = x0 + (cell_w - nw) // 2
        oy = body_y + (cell_h - nh) // 2
        canvas[oy:oy + nh, ox:ox + nw] = resized
        cv2.rectangle(canvas, (x0, y0), (x0 + cell_w, body_y + cell_h), (110, 120, 135), 2)

    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare manga page images into 2x2 Ultra-HD reading sheets + story page ledger for AL Anime Scriptwriter."
    )
    parser.add_argument("input_path", help="Folder of manga pages / multi-chapter folder / .cbz / .zip")
    parser.add_argument("-o", "--output", required=True, help="Output workspace directory (e.g. al_script_workspace)")
    parser.add_argument(
        "--direction",
        choices=["rtl", "ltr"],
        default="rtl",
        help="Panel reading direction inside each page: rtl (Japanese manga) or ltr (Manhwa/Manhua/Webtoon)",
    )
    parser.add_argument("--chapters", default=None, help="Optional chapter range filter, e.g. '1-5' or 'ch_001,ch_002'")
    parser.add_argument(
        "--density",
        choices=["balanced", "compact"],
        default="balanced",
        help="Recap compression profile: 'balanced' (70% crisp recap, 20-28 syllables/page, max 30/page) or 'compact' (full long series, 10-16/page, max 18/page)",
    )
    parser.add_argument("--webtoon", action="store_true", help="Keep tall vertical webtoon strips without tall-ad filtering")
    parser.add_argument("--no-ocr", action="store_true", help="Skip RapidOCR speech-bubble density scan")
    args = parser.parse_args()

    in_path = pathlib.Path(args.input_path).resolve()
    out_dir = pathlib.Path(args.output).resolve()
    sheets_dir = out_dir / "reading_sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)

    ch_filter = parse_chapter_filter(args.chapters)
    discovered = discover_chapters(in_path, out_dir, ch_filter)
    if not discovered:
        print(f"[ERROR] No manga images found in: {in_path}", file=sys.stderr)
        sys.exit(1)

    ocr_engine = try_load_ocr(args.no_ocr)
    ocr_status = "enabled (RapidOCR bubble-density detector)" if ocr_engine is not None else "disabled (visual-only mode)"
    print(f"[AL-PREP] Found {len(discovered)} chapter(s) | Direction: {args.direction.upper()} | OCR scan: {ocr_status}")

    chapter_summaries: list[dict[str, Any]] = []
    all_valid_cells: list[dict[str, Any]] = []
    skipped_pages: list[dict[str, str]] = []

    for ch_id, img_paths in discovered:
        valid_in_ch: list[dict[str, Any]] = []
        dense_in_ch: list[dict[str, Any]] = []
        total_raw = len(img_paths)
        for idx, p in enumerate(img_paths, start=1):
            img = imread_unicode(p)
            if img is None:
                skipped_pages.append({"chapter_id": ch_id, "file": str(p), "reason": "unreadable_image"})
                continue
            info = analyze_page(img, ocr_engine, idx, total_raw, webtoon=args.webtoon)
            if info["skip"]:
                skipped_pages.append({"chapter_id": ch_id, "file": p.name, "reason": info["skip_reason"]})
                continue

            page_num = len(valid_in_ch) + 1
            rec = {
                "chapter_id": ch_id,
                "page_num": page_num,
                "raw_index": idx,
                "file_name": p.name,
                "abs_path": str(p.resolve()),
                "width": int(img.shape[1]),
                "height": int(img.shape[0]),
                "bubble_lines": info["bubble_lines"],
                "small_text_lines": info["small_text_lines"],
                "dense_dialogue": info["dense_dialogue"],
                "possible_credit_note": info["possible_credit_note"],
                "img": img,
            }
            valid_in_ch.append(rec)
            all_valid_cells.append(rec)
            if rec["dense_dialogue"]:
                dense_in_ch.append(rec)

        if not valid_in_ch:
            continue

        # Flexible reference pacing guide (advisory, NOT a rigid lock — Agent adapts to genre & viewer UX!)
        n_pages = len(valid_in_ch)
        if args.density == "compact":
            min_wpp, target_wpp, max_wpp = 7.0, 11.5, 16.0
        else:
            # Default viewer-retention sweet spot: ~12-18 syllables/page (expands up to ~24 for rule-heavy mind-games)
            min_wpp, target_wpp, max_wpp = 10.0, 15.0, 24.0

        min_words = max(140, int(round(n_pages * min_wpp))) if n_pages >= 10 else max(80, int(round(n_pages * min_wpp)))
        target_words = max(200, int(round(n_pages * target_wpp))) if n_pages >= 10 else max(120, int(round(n_pages * target_wpp)))
        max_words = max(260, int(round(n_pages * max_wpp))) if n_pages >= 10 else max(160, int(round(n_pages * max_wpp)))

        chapter_summaries.append({
            "chapter_id": ch_id,
            "raw_page_count": total_raw,
            "story_page_count": n_pages,
            "dense_dialogue_count": len(dense_in_ch),
            "min_words": min_words,
            "target_words": target_words,
            "max_words": max_words,
            "pages": [
                {
                    "page_num": r["page_num"],
                    "file_name": r["file_name"],
                    "abs_path": r["abs_path"],
                    "bubble_lines": r["bubble_lines"],
                    "dense_dialogue": r["dense_dialogue"],
                    "possible_credit_note": r["possible_credit_note"],
                }
                for r in valid_in_ch
            ],
        })
        print(
            f"  - {ch_id}: {n_pages} story pages (dense: {len(dense_in_ch)}, recap budget: {min_words}..{max_words} words, target ~{target_words})"
        )

    if not all_valid_cells:
        print("[ERROR] Zero valid story pages remained after filtering.", file=sys.stderr)
        sys.exit(1)

    # Render 2x2 Ultra-HD reading sheets
    total_sheets = math.ceil(len(all_valid_cells) / 4)
    sheet_records: list[dict[str, Any]] = []
    for s_idx in range(total_sheets):
        batch = all_valid_cells[s_idx * 4 : (s_idx + 1) * 4]
        sheet_img = render_reading_sheet_2x2(batch, args.direction, s_idx + 1, total_sheets)
        sheet_name = f"sheet_{s_idx + 1:04d}.jpg"
        sheet_path = sheets_dir / sheet_name
        imwrite_unicode(sheet_path, sheet_img, quality=90)
        sheet_records.append({
            "sheet_index": s_idx + 1,
            "sheet_file": str(sheet_path),
            "items": [
                {
                    "chapter_id": b["chapter_id"],
                    "page_num": b["page_num"],
                    "file_name": b["file_name"],
                    "abs_path": b["abs_path"],
                    "dense_dialogue": b["dense_dialogue"],
                }
                for b in batch
            ],
        })
        # Free raw image arrays progressively
        for b in batch:
            b.pop("img", None)

    total_pages = sum(c["story_page_count"] for c in chapter_summaries)
    total_min_words = sum(c["min_words"] for c in chapter_summaries)
    total_target_words = sum(c["target_words"] for c in chapter_summaries)
    total_max_words = sum(c["max_words"] for c in chapter_summaries)
    dense_pages_all = [
        p
        for c in chapter_summaries
        for p in ([dict(pg, chapter_id=c["chapter_id"]) for pg in c["pages"] if pg["dense_dialogue"]])
    ]

    ledger_data = {
        "source_path": str(in_path),
        "workspace_dir": str(out_dir),
        "reading_direction": args.direction,
        "density_mode": args.density,
        "chapter_count": len(chapter_summaries),
        "total_story_pages": total_pages,
        "total_reading_sheets": total_sheets,
        "total_min_words": total_min_words,
        "total_target_words": total_target_words,
        "total_max_words": total_max_words,
        "estimated_duration_min": round(total_target_words / 265.0, 2),
        "chapters": chapter_summaries,
        "reading_sheets": sheet_records,
        "dense_dialogue_pages": dense_pages_all,
        "skipped_banners": skipped_pages,
    }

    ledger_json_path = out_dir / "manga_ledger.json"
    ledger_json_path.write_text(json.dumps(ledger_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # Build human/agent checklist markdown
    md_lines = [
        "# MANGA READING & DETAIL LEDGER CHECKLIST (`@alanimeofficial` 70% Crisp Recap Pipeline)",
        "",
        f"- **Nguồn ảnh:** `{in_path}`",
        f"- **Chế độ nén tóm tắt:** `{args.density}` | **Chiều đọc:** `{args.direction.upper()}` "
        + ("(Phải → Trái, Trên → Dưới)" if args.direction == "rtl" else "(Trái → Phải, Trên → Dưới)"),
        f"- **Tổng số chương:** `{len(chapter_summaries)}` | **Tổng số trang truyện thật:** `{total_pages}`",
        f"- **Tổng số tờ đọc 2×2 Ultra-HD cần xem (`read_file`):** `{total_sheets}` tờ tại `{sheets_dir}`",
        f"- **Gợi ý nhịp độ tham khảo (Linh hoạt theo thể loại, KHÔNG khóa cứng):** Khoảng **`{total_min_words} – {total_max_words}` từ**, điểm rơi tối ưu trải nghiệm người xem **`~{total_target_words}` từ** (`~{ledger_data['estimated_duration_min']} phút` đọc — co gọn hơn nếu nhiều cảnh hành động/cảnh đệm, giãn thêm nếu nhiều luật đấu trí).",
        "",
        "## 1. Bảng Phân Bổ Trang & Nhịp Độ Tham Khảo Từng Chương",
        "| Chương | Số trang thật | Trang nhiều thoại (`DENSE`) | Nhịp nhanh | Điểm rơi tối ưu UX | Nhịp đấu trí dày chữ | Thẻ đánh dấu ẩn |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for c in chapter_summaries:
        p_end = c["story_page_count"]
        md_lines.append(
            f"| `{c['chapter_id']}` | {p_end} (`P001..P{p_end:03d}`) | {c['dense_dialogue_count']} | "
            f"{c['min_words']} | **{c['target_words']}** | **{c['max_words']}** | `<!-- COVER: {c['chapter_id']} -->` |"
        )

    md_lines.extend([
        "",
        "## 2. Danh Sách Tờ Đọc 2×2 Ultra-HD (Bắt buộc xem hết bằng `read_file`)",
    ])
    for sr in sheet_records:
        labels = ", ".join(
            f"{it['chapter_id']}:P{it['page_num']:03d}{'[DENSE]' if it['dense_dialogue'] else ''}"
            for it in sr["items"]
        )
        md_lines.append(f"- **Sheet {sr['sheet_index']:04d}:** `{sr['sheet_file']}` → ({labels})")

    if dense_pages_all:
        md_lines.extend([
            "",
            "## 3. Trang Nhiều Bóng Thoại / Chữ Nhỏ (`[DENSE-DIALOGUE — ZOOM FULL-RES]`)",
            "> Mở xem trực tiếp file ảnh gốc dưới đây nếu bất kỳ bóng thoại nhỏ nào trên tờ 2×2 chưa rõ chữ (chứa luật lệ, con số, manh mối, tên nhân vật):",
        ])
        for dp in dense_pages_all:
            md_lines.append(
                f"- `[{dp['chapter_id']} | P{dp['page_num']:03d}]` ({dp['bubble_lines']} dòng thoại): `{dp['abs_path']}`"
            )

    if skipped_pages:
        md_lines.extend([
            "",
            f"## 4. Trang Quảng Cáo / Dải Phân Cách Đã Loại Bỏ ({len(skipped_pages)} mục)",
        ])
        for sp in skipped_pages[:20]:
            md_lines.append(f"- `{sp['chapter_id']}/{sp['file']}` — lý do: `{sp['reason']}`")

    ledger_md_path = out_dir / "manga_ledger.md"
    ledger_md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"[AL-PREP] Done! Generated {total_sheets} Ultra-HD 2x2 sheets -> {sheets_dir}")
    print(f"[AL-PREP] Ledger JSON: {ledger_json_path}")
    print(f"[AL-PREP] Ledger MD  : {ledger_md_path}")


if __name__ == "__main__":
    main()

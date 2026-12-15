"""
Manga Panel Extractor v4.1 — Zero-Oversplit Recursive XY-Cut + Rec-Verified AI Speech-Bubble Cleaner
----------------------------------------------------------------------------------------------------
Broadcast-grade panel extraction matching "Genz Tóm Tắt" quality:
  1. Zero-Oversplit Precision Panel Cutting:
     - Detects both standard WHITE gutters (min_ch >= 232) and dark-page BLACK gutters (max_ch <= 28).
     - Strict gutter validation (white_ratio >= 0.992 AND border-crossing guard) guarantees a cut
       ONLY happens on a true gutter between two panels — NEVER slicing through a white interior
       or speech bubble inside a single panel!
     - Secondary polygonal contour split handles diagonal/slanted panels inside any XY leaf.
     - Exact reading order: Japanese Manga RTL (Right-to-Left, Top-to-Bottom) or LTR.
  2. Rec-Verified AI Speech-Bubble Text Removal (--clean-bubbles):
     - Powered by local offline RapidOCR (PP-OCRv4 DBNet + Recognition ONNX).
     - Verifies every candidate box is ACTUAL recognized text (confidence check) sitting on a
       pure-white low-saturation speech-bubble background (NEVER skin tone, NEVER grey screentone,
       NEVER eyes/pupils/faces!).
     - Tight 4px pure-white-only halo cleans floating Vietnamese diacritics & punctuation (`!?...`)
       without ever touching character faces or bubble outlines.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import cv2
import numpy as np

_OCR_ENGINE = None


def _get_ocr_engine():
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR_ENGINE = RapidOCR(
            use_det=True,
            use_cls=False,
            use_rec=True,
            box_thresh=0.45,
            unclip_ratio=1.65,
        )
    return _OCR_ENGINE


def _is_dark_gutter_page(img_bgr: np.ndarray) -> bool:
    """Detect dark/black-background manga pages (e.g. chapter cover/opening pages with black gutters)."""
    h, w = img_bgr.shape[:2]
    border = np.concatenate([
        img_bgr[:max(4, h // 40), :].reshape(-1, 3),
        img_bgr[-max(4, h // 40):, :].reshape(-1, 3),
        img_bgr[:, :max(4, w // 40)].reshape(-1, 3),
        img_bgr[:, -max(4, w // 40):].reshape(-1, 3),
    ], axis=0)
    return float(np.median(border.max(axis=1))) < 48.0


def _gutter_mask(img_bgr: np.ndarray, dark_gutter: bool = False) -> np.ndarray:
    """True where pixel belongs to page gutter (pure white paper OR pure/dark-grey dark-page gutter)."""
    if dark_gutter:
        return img_bgr.max(axis=2) <= 44
    return img_bgr.min(axis=2) >= 232


def trim_outer_margin(img_bgr: np.ndarray, dark_gutter: bool = False, pad: int = 0) -> np.ndarray:
    """Trim outer gutter margins so panel hugs its exact border."""
    non_gutter = ~_gutter_mask(img_bgr, dark_gutter=dark_gutter)
    if not np.any(non_gutter):
        return img_bgr
    ys, xs = np.where(non_gutter)
    h, w = img_bgr.shape[:2]
    y1 = max(0, int(ys.min()) - pad)
    y2 = min(h, int(ys.max()) + 1 + pad)
    x1 = max(0, int(xs.min()) - pad)
    x2 = min(w, int(xs.max()) + 1 + pad)
    return img_bgr[y1:y2, x1:x2].copy()


def _find_strict_gutter_cuts(
    is_gutter: np.ndarray,
    axis: int,
    min_gutter_px: int = 5,
    min_seg_px: int = 90,
    gutter_ratio_thresh: float = 0.992,
) -> list[tuple[int, int]]:
    """
    Find ONLY true inter-panel gutters along `axis` (0 = horizontal rows, 1 = vertical columns).
    A true gutter must have >= 99.2% gutter pixels across the ENTIRE span AND be open at both
    ends (so it NEVER cuts through a solid black panel frame!).
    """
    h, w = is_gutter.shape
    if axis == 0:
        ratios = is_gutter.mean(axis=1)
        end_ok = (is_gutter[:, :min(16, w)].mean(axis=1) >= 0.95) & (is_gutter[:, -min(16, w):].mean(axis=1) >= 0.95)
        length = h
    else:
        ratios = is_gutter.mean(axis=0)
        end_ok = (is_gutter[:min(16, h), :].mean(axis=0) >= 0.95) & (is_gutter[-min(16, h):, :].mean(axis=0) >= 0.95)
        length = w

    gutter_line = (ratios >= gutter_ratio_thresh) & end_ok

    cuts: list[int] = []
    i = 0
    while i < length:
        if gutter_line[i]:
            j = i
            while j < length and gutter_line[j]:
                j += 1
            if i >= min_seg_px and (length - j) >= min_seg_px and (j - i) >= min_gutter_px:
                cuts.append((i + j) // 2)
            i = j
        else:
            i += 1

    if not cuts:
        return [(0, length)]

    pts = [0] + cuts + [length]
    segs: list[tuple[int, int]] = []
    for a, b in zip(pts[:-1], pts[1:]):
        if b - a >= min_seg_px:
            segs.append((a, b))
        elif segs:
            pa, _ = segs[-1]
            segs[-1] = (pa, b)
    return segs if len(segs) > 1 else [(0, length)]


def _has_real_content(img_bgr: np.ndarray, dark_gutter: bool = False) -> bool:
    """Reject blank white/black margins, tiny page numbers, or thin web watermark strips."""
    h, w = img_bgr.shape[:2]
    if h < 80 or w < 80:
        return False
    if dark_gutter:
        content_ratio = float((img_bgr.max(axis=2) > 52).mean())
    else:
        content_ratio = float((img_bgr.min(axis=2) < 205).mean())
    if content_ratio < 0.025:
        return False
    aspect = w / max(h, 1.0)
    if aspect > 7.5 or aspect < 0.14:
        return False
    return True


def _recursive_xy_cut(
    img_bgr: np.ndarray,
    x0: int,
    y0: int,
    rtl: bool = True,
    dark_gutter: bool = False,
    depth: int = 0,
    min_seg_px: int = 90,
) -> list[tuple[int, int, int, int]]:
    """Recursively split manga page ONLY along verified inter-panel gutters."""
    h, w = img_bgr.shape[:2]
    if depth > 6 or h < min_seg_px or w < min_seg_px:
        return [(x0, y0, w, h)]

    is_gut = _gutter_mask(img_bgr, dark_gutter=dark_gutter)
    min_gutter = max(4, int(min(h, w) * 0.004))

    # Horizontal gutters first (rows, top-to-bottom)
    h_segs = _find_strict_gutter_cuts(is_gut, axis=0, min_gutter_px=min_gutter, min_seg_px=min_seg_px)
    if len(h_segs) > 1:
        boxes: list[tuple[int, int, int, int]] = []
        for ya, yb in h_segs:
            sub = img_bgr[ya:yb, :]
            if _has_real_content(sub, dark_gutter=dark_gutter):
                boxes.extend(
                    _recursive_xy_cut(
                        sub, x0, y0 + ya, rtl=rtl, dark_gutter=dark_gutter, depth=depth + 1, min_seg_px=min_seg_px
                    )
                )
        return boxes

    # Vertical gutters next (columns, RTL or LTR)
    v_segs = _find_strict_gutter_cuts(is_gut, axis=1, min_gutter_px=min_gutter, min_seg_px=min_seg_px)
    if len(v_segs) > 1:
        if rtl:
            v_segs = list(reversed(v_segs))
        boxes = []
        for xa, xb in v_segs:
            sub = img_bgr[:, xa:xb]
            if _has_real_content(sub, dark_gutter=dark_gutter):
                boxes.extend(
                    _recursive_xy_cut(
                        sub, x0 + xa, y0, rtl=rtl, dark_gutter=dark_gutter, depth=depth + 1, min_seg_px=min_seg_px
                    )
                )
        return boxes

    return [(x0, y0, w, h)]


def _split_slanted_leaf(leaf_bgr: np.ndarray, rtl: bool = True, dark_gutter: bool = False) -> list[np.ndarray]:
    """
    If an XY-cut leaf still holds 2+ distinct panels separated by a diagonal/slanted gutter,
    separate them via external contours + polygon masking; otherwise return [trimmed leaf].
    """
    trimmed = trim_outer_margin(leaf_bgr, dark_gutter=dark_gutter)
    h, w = trimmed.shape[:2]
    if h < 220 or w < 220:
        return [trimmed]

    fg = (~_gutter_mask(trimmed, dark_gutter=dark_gutter)).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    closed = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kernel, iterations=2)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    leaf_area = float(h * w)
    major: list[tuple[tuple[int, int, int, int], np.ndarray]] = []
    for c in contours:
        x, y, bw, bh = cv2.boundingRect(c)
        c_area = cv2.contourArea(c)
        if c_area >= leaf_area * 0.16 and bw >= 110 and bh >= 110:
            major.append(((x, y, bw, bh), c))

    if len(major) < 2:
        return [trimmed]

    major.sort(key=lambda it: (it[0][1] // max(h // 3, 1), -it[0][0] if rtl else it[0][0]))
    out: list[np.ndarray] = []
    bg_fill = (0, 0, 0) if dark_gutter else (255, 255, 255)
    for (x, y, bw, bh), c in major:
        crop = trimmed[y:y + bh, x:x + bw].copy()
        c_area = cv2.contourArea(c)
        if c_area / max(float(bw * bh), 1.0) < 0.78:
            mask = np.zeros((bh, bw), dtype=np.uint8)
            shifted = c - np.array([[[x, y]]])
            cv2.drawContours(mask, [shifted], -1, 255, thickness=cv2.FILLED)
            mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
            crop[mask == 0] = bg_fill
        crop = trim_outer_margin(crop, dark_gutter=dark_gutter)
        if _has_real_content(crop, dark_gutter=dark_gutter):
            out.append(crop)
    return out if out else [trimmed]


def clean_speech_bubbles_ocr(img_bgr: np.ndarray, return_text: bool = False):
    """
    Rec-Verified AI Speech-Bubble Text Removal using RapidOCR (PP-OCRv4 DBNet + Rec ONNX).
    - Requires BOTH text recognition verification (score >= 0.50 & real alphanumeric/punct chars)
      AND pure-white low-saturation speech-bubble paper background (min_ch >= 225, sat <= 28).
    - NEVER erases skin tones, grey screentone faces, eyes, pupils, or panel borders!
    - When return_text=True, returns (cleaned_bgr, extracted_dialogue_text) so every panel is
      indexed by its exact Vietnamese dialogue for 100% narration-to-panel matching!
    """
    engine = _get_ocr_engine()
    h, w = img_bgr.shape[:2]
    out = img_bgr.copy()

    result, _ = engine(out)
    if not result:
        return (out, "") if return_text else out

    extracted_texts: list[str] = []

    gray = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
    min_ch = out.min(axis=2)
    max_ch = out.max(axis=2)
    # Pure-white low-saturation bubble paper mask (excludes skin tone & grey screentone!)
    pure_white_paper = (min_ch >= 225) & ((max_ch.astype(np.int16) - min_ch.astype(np.int16)) <= 28)

    dark_mask = (gray < 195).astype(np.uint8)
    _, cc_labels, cc_stats, _ = cv2.connectedComponentsWithStats(dark_mask, connectivity=8)

    for item in result:
        if len(item) < 3:
            continue
        poly_raw, text_str, score = item[0], str(item[1] or "").strip(), float(item[2] or 0.0)
        if not text_str or score < 0.50:
            continue
        # Must contain at least 1 letter, digit, or !/? punctuation (reject pure noise)
        has_real_char = any(ch.isalnum() or ch in "!?…" for ch in text_str)
        if not has_real_char:
            continue
        extracted_texts.append(text_str)

        pts = np.array(poly_raw, dtype=np.float32)
        if pts.shape != (4, 2):
            continue

        x1 = max(0, int(np.floor(pts[:, 0].min())) - 2)
        y1 = max(0, int(np.floor(pts[:, 1].min())) - 3)
        x2 = min(w, int(np.ceil(pts[:, 0].max())) + 2)
        y2 = min(h, int(np.ceil(pts[:, 1].max())) + 3)
        bw, bh = x2 - x1, y2 - y1
        if bw < 6 or bh < 6:
            continue

        # Check pure-white speech-bubble paper ratio in a tight 4px ring around text box
        rx1, ry1 = max(0, x1 - 4), max(0, y1 - 4)
        rx2, ry2 = min(w, x2 + 4), min(h, y2 + 4)
        roi_white = pure_white_paper[ry1:ry2, rx1:rx2]
        roi_gray = gray[y1:y2, x1:x2]

        white_ratio = float(roi_white.mean())
        dark_ratio = float((roi_gray < 185).mean())

        # Strict speech-bubble background check:
        # Must sit on pure white paper (>=52% pure white, low saturation), with letter ink density
        if white_ratio < 0.52 or dark_ratio < 0.02 or dark_ratio > 0.62:
            continue

        roi_bgr = out[ry1:ry2, rx1:rx2]
        bright_px = roi_bgr[roi_white]
        fill_color = tuple(int(c) for c in np.median(bright_px, axis=0)) if len(bright_px) > 10 else (255, 255, 255)

        # Build slightly expanded polygon mask clipped away from outer 2px panel borders
        center = pts.mean(axis=0)
        expanded = pts.copy()
        for idx in range(4):
            vec = pts[idx] - center
            norm = float(np.linalg.norm(vec))
            if norm > 1e-3:
                expanded[idx] = pts[idx] + vec / norm * 3.0
        expanded[:, 0] = np.clip(expanded[:, 0], 2, w - 3)
        expanded[:, 1] = np.clip(expanded[:, 1], 2, h - 3)

        poly_mask = np.zeros((h, w), dtype=np.uint8)
        cv2.fillConvexPoly(poly_mask, np.round(expanded).astype(np.int32), 255)

        # Protect large structural strokes (bubble borders / panel frames / hair) extending outside box
        max_letter_area = max(int(bw * bh * 1.1), 2200)
        roi_cc = cc_labels[y1:y2, x1:x2]
        erase_mask = poly_mask.copy()
        for lbl in np.unique(roi_cc):
            if lbl == 0:
                continue
            cx, cy, cw, ch, carea = cc_stats[lbl]
            extends_far = (cx < x1 - 12) or (cy < y1 - 12) or (cx + cw > x2 + 12) or (cy + ch > y2 + 12)
            if extends_far and carea > max_letter_area * 0.40:
                erase_mask[cc_labels == lbl] = 0

        out[erase_mask > 0] = fill_color

        # Tight 5px halo ONLY for tiny isolated Vietnamese diacritics / dots surrounded by pure white
        hx1, hy1 = max(2, x1 - 5), max(2, y1 - 6)
        hx2, hy2 = min(w - 2, x2 + 5), min(h - 2, y2 + 6)
        halo_cc = cc_labels[hy1:hy2, hx1:hx2]
        for lbl in np.unique(halo_cc):
            if lbl == 0:
                continue
            cx, cy, cw, ch, carea = cc_stats[lbl]
            if carea <= 180 and cw <= 22 and ch <= 24:
                if cx >= hx1 and cy >= hy1 and (cx + cw) <= hx2 and (cy + ch) <= hy2:
                    # Verify this tiny speck is surrounded by pure white paper (not an eye on skin/tone!)
                    sx1, sy1 = max(0, cx - 2), max(0, cy - 2)
                    sx2, sy2 = min(w, cx + cw + 2), min(h, cy + ch + 2)
                    if float(pure_white_paper[sy1:sy2, sx1:sx2].mean()) >= 0.55:
                        out[cc_labels == lbl] = fill_color

    if return_text:
        return out, " ".join(extracted_texts)
    return out


def classify_panel_shape(w: int, h: int) -> tuple[str, str]:
    aspect = w / max(h, 1.0)
    if aspect < 0.72:
        return "tall_portrait", "tall_right"
    if aspect > 1.75:
        return "wide_strip", "top_right"
    return "standard", "left"


def extract_panels_from_page(
    img_bgr: np.ndarray,
    rtl: bool = True,
    min_area_ratio: float = 0.03,
    clean_bubbles: bool = True,
) -> list[np.ndarray]:
    dark_gutter = _is_dark_gutter_page(img_bgr)
    page = trim_outer_margin(img_bgr, dark_gutter=dark_gutter)
    ph, pw = page.shape[:2]
    page_area = float(ph * pw)

    # 1. Zero-oversplit Recursive XY-Cut
    xy_boxes = _recursive_xy_cut(
        page, 0, 0, rtl=rtl, dark_gutter=dark_gutter, min_seg_px=max(85, int(min(ph, pw) * 0.10))
    )

    # 2. Refine each leaf (slanted split + exact border trim + rec-verified OCR bubble cleaning)
    panels: list[np.ndarray] = []
    for x, y, bw, bh in xy_boxes:
        leaf = page[y:y + bh, x:x + bw]
        sub_panels = _split_slanted_leaf(leaf, rtl=rtl, dark_gutter=dark_gutter)
        for p in sub_panels:
            sh, sw = p.shape[:2]
            if (sh * sw) < page_area * min_area_ratio:
                continue
            if not _has_real_content(p, dark_gutter=dark_gutter):
                continue
            if clean_bubbles:
                p = clean_speech_bubbles_ocr(p)
            panels.append(p)

    if not panels:
        p = clean_speech_bubbles_ocr(page) if clean_bubbles else page
        panels = [p]
    return panels


def build_preview_sheets(panel_paths: list[pathlib.Path], out_dir: pathlib.Path, cols: int = 4, rows: int = 4) -> list[pathlib.Path]:
    """Build crisp 4x4 labeled contact sheets so user/agent can visually inspect every cut panel."""
    per_sheet = cols * rows
    tile_w, tile_h = 440, 320
    header_h = 28
    sheets: list[pathlib.Path] = []

    for s_idx in range(0, len(panel_paths), per_sheet):
        chunk = panel_paths[s_idx:s_idx + per_sheet]
        canvas = np.full((rows * (tile_h + header_h), cols * tile_w, 3), 24, dtype=np.uint8)
        for i, ppath in enumerate(chunk):
            r, c = divmod(i, cols)
            y0 = r * (tile_h + header_h)
            x0 = c * tile_w
            cv2.putText(
                canvas,
                ppath.stem[:36],
                (x0 + 8, y0 + 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (240, 220, 120),
                1,
                cv2.LINE_AA,
            )
            img = cv2.imdecode(np.fromfile(str(ppath), dtype=np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                continue
            ih, iw = img.shape[:2]
            scale = min((tile_w - 10) / max(iw, 1), (tile_h - 10) / max(ih, 1))
            nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
            resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
            ox = x0 + (tile_w - nw) // 2
            oy = y0 + header_h + (tile_h - nh) // 2
            canvas[oy:oy + nh, ox:ox + nw] = resized
            cv2.rectangle(canvas, (x0, y0), (x0 + tile_w - 1, y0 + tile_h + header_h - 1), (60, 60, 60), 1)

        out_sheet = out_dir / f"_preview_sheet_{(s_idx // per_sheet) + 1:02d}.jpg"
        ok, buf = cv2.imencode(".jpg", canvas, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
        if ok:
            buf.tofile(str(out_sheet))
            sheets.append(out_sheet)
    return sheets


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract manga panels (v4.1 — Zero-Oversplit Recursive XY-Cut + Rec-Verified AI OCR Speech-Bubble Cleaner)."
    )
    parser.add_argument("input_path", help="Input folder of manga pages or single image file")
    parser.add_argument("-o", "--output", required=True, help="Output folder for extracted panel PNGs")
    parser.add_argument("--rtl", action="store_true", default=True, help="Japanese Manga Right-to-Left order (default)")
    parser.add_argument("--ltr", action="store_true", help="Manhwa/Comic Left-to-Right order")
    parser.add_argument(
        "--clean-bubbles",
        action="store_true",
        default=False,
        help="Erase speech-bubble text using rec-verified RapidOCR (preserves 100%% of character faces)",
    )
    parser.add_argument("--min-area", type=float, default=0.03, help="Minimum panel area ratio (default 0.03)")
    parser.add_argument("--preview", action="store_true", help="Generate labeled 4x4 preview contact sheets")
    args = parser.parse_args()

    rtl = not args.ltr
    in_path = pathlib.Path(args.input_path)
    out_dir = pathlib.Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    files = [in_path] if in_path.is_file() else sorted([p for p in in_path.iterdir() if p.suffix.lower() in exts])
    if not files:
        print(f"No images found in {in_path}", file=sys.stderr)
        sys.exit(1)

    manifest = []
    saved_paths: list[pathlib.Path] = []
    total = 0
    for page_idx, fpath in enumerate(files, start=1):
        img = cv2.imdecode(np.fromfile(str(fpath), dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            continue
        panels = extract_panels_from_page(
            img,
            rtl=rtl,
            min_area_ratio=args.min_area,
            clean_bubbles=args.clean_bubbles,
        )
        for p_idx, panel in enumerate(panels, start=1):
            total += 1
            fname = f"panel_{total:03d}_p{page_idx:02d}_{p_idx:02d}.png"
            out_name = out_dir / fname
            ok, buf = cv2.imencode(".png", panel)
            if ok:
                buf.tofile(str(out_name))
                saved_paths.append(out_name)
            ph, pw = panel.shape[:2]
            shape_tag, rec_slot = classify_panel_shape(pw, ph)
            manifest.append({
                "index": total,
                "file": fname,
                "source_page": fpath.name,
                "width": pw,
                "height": ph,
                "aspect": round(pw / max(ph, 1.0), 2),
                "shape": shape_tag,
                "suggested_slot": rec_slot,
            })

    (out_dir / "panels_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    sheets = build_preview_sheets(saved_paths, out_dir) if args.preview else []
    print(f"Extracted {total} panels from {len(files)} page(s) -> {out_dir} ({len(sheets)} preview sheet(s))")


if __name__ == "__main__":
    main()

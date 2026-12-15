"""
On-Demand Script-First Manga Panel Cutter & RapidOCR Bubble Cleaner (Manga Recap v5.0)
--------------------------------------------------------------------------------------
Follows the exact Script-First workflow:
  1. Write the full narration script FIRST (with multi-panel >> sequences like an animated comic).
  2. Pick exact source (page_path, panel_indices) directly from original manga pages in story order.
  3. Run THIS tool to cut ONLY the selected panels (v4.1 Zero-Oversplit XY-Cut) and clean ONLY
     their speech bubbles (rec-verified RapidOCR), outputting:
       - Clean individual panel PNGs ready for render_recap.py
       - A 1-to-1 Visual Storyboard Verification Sheet (`_story_verify_XX.jpg`) pairing each
         cut & cleaned panel with its exact spoken clause!

Plan JSON format (`panel_plan.json`):
[
  {
    "out": "01_tenma_op.png",
    "page": "chapters/ch_001/pages/page_002.jpg",
    "panel_index": 2,          // 1-based RTL panel index on that page (or "all" / list [1,2,3])
    "clean_bubbles": true,     // default true
    "caption": "Tenma mỉm cười sau ca mổ não"
  }
]
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys

import cv2
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from extract_panels import extract_panels_from_page, clean_speech_bubbles_ocr, build_preview_sheets  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Cut & OCR-clean ONLY the panels selected by your finished script.")
    parser.add_argument("plan_json", help="Path to panel_plan.json")
    parser.add_argument("-o", "--output", required=True, help="Output folder for selected clean panels")
    parser.add_argument("--rtl", action="store_true", default=True)
    parser.add_argument("--ltr", action="store_true")
    parser.add_argument("--strict-balance", action="store_true", help="Fail if any source chapter in panel_plan.json is under- or over-represented")
    parser.add_argument("--min-per-chapter", type=int, default=8, help="Min panels per standard chapter when --strict-balance is set (default 8)")
    parser.add_argument("--max-per-chapter", type=int, default=15, help="Max panels per standard chapter when --strict-balance is set (default 15)")
    args = parser.parse_args()

    rtl = not args.ltr
    plan_path = pathlib.Path(args.plan_json).resolve()
    base_dir = plan_path.parent
    out_dir = pathlib.Path(args.output).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))

    # Audit per-chapter panel distribution from source page paths (e.g. .../ch_021/pages/page_003.jpg)
    ch_counts: dict[str, int] = collections.Counter()
    ch_dirs: dict[str, pathlib.Path] = {}
    ch_pat = re.compile(r"(ch_\d+)", re.IGNORECASE)
    for entry in plan:
        pg_raw = str(entry.get("page", ""))
        m_ch = ch_pat.search(pg_raw)
        if m_ch:
            ch_key = m_ch.group(1).lower()
            ch_counts[ch_key] += 1
            if ch_key not in ch_dirs:
                pg_p = pathlib.Path(pg_raw)
                if not pg_p.is_absolute():
                    pg_p = (base_dir / pg_p).resolve()
                ch_dirs[ch_key] = pg_p.parent

    if ch_counts:
        summary_parts = [f"{k}:{ch_counts[k]}p" for k in sorted(ch_counts.keys())]
        print(f"  [CHAPTER DISTRIBUTION] {' | '.join(summary_parts)}", flush=True)
        balance_errors: list[str] = []
        for ch_key in sorted(ch_counts.keys()):
            cnt = ch_counts[ch_key]
            pg_dir = ch_dirs.get(ch_key)
            n_pages = len(list(pg_dir.glob("page_*.*"))) if (pg_dir and pg_dir.exists()) else 24
            # Scale bounds gracefully for short (<15p) or double-sized (>38p) chapters
            scale = max(0.55, min(1.75, n_pages / 24.0)) if (n_pages < 15 or n_pages > 38) else 1.0
            eff_min = max(4, int(round(args.min_per_chapter * scale)))
            eff_max = max(eff_min + 4, int(round(args.max_per_chapter * scale)))
            if cnt < eff_min:
                balance_errors.append(
                    f"  [CHAPTER IMBALANCE] {ch_key} ({n_pages} pages) has only {cnt} panel(s) (< {eff_min} min) -> add more story beats for {ch_key}!"
                )
            elif cnt > eff_max:
                balance_errors.append(
                    f"  [CHAPTER IMBALANCE] {ch_key} ({n_pages} pages) has {cnt} panels (> {eff_max} max) -> trim bloated panels in {ch_key}!"
                )
        if balance_errors:
            for err in balance_errors:
                print(err, file=sys.stderr)
            if args.strict_balance:
                sys.exit(1)
    page_cache: dict[str, list[np.ndarray]] = {}
    saved_paths: list[pathlib.Path] = []

    for idx, entry in enumerate(plan, start=1):
        pg_path = pathlib.Path(entry["page"])
        if not pg_path.is_absolute():
            pg_path = (base_dir / pg_path).resolve()
        key = str(pg_path)
        if key not in page_cache:
            img = cv2.imdecode(np.fromfile(key, dtype=np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                print(f"  [WARN] Could not read {pg_path}", file=sys.stderr)
                continue
            page_cache[key] = extract_panels_from_page(img, rtl=rtl, min_area_ratio=0.025, clean_bubbles=False)

        panels = page_cache[key]
        if not panels:
            continue

        p_idx = entry.get("panel_index", 1)
        do_clean = bool(entry.get("clean_bubbles", True))
        crop_box = entry.get("crop_box")
        if isinstance(p_idx, int):
            chosen = panels[max(0, min(p_idx - 1, len(panels) - 1))]
            if isinstance(crop_box, list) and len(crop_box) == 4:
                ch, cw = chosen.shape[:2]
                cx1 = max(0, min(cw - 1, int(round(float(crop_box[0]) * cw))))
                cy1 = max(0, min(ch - 1, int(round(float(crop_box[1]) * ch))))
                cx2 = max(cx1 + 1, min(cw, int(round(float(crop_box[2]) * cw))))
                cy2 = max(cy1 + 1, min(ch, int(round(float(crop_box[3]) * ch))))
                chosen = chosen[cy1:cy2, cx1:cx2].copy()
            if do_clean:
                chosen = clean_speech_bubbles_ocr(chosen)
            dst = out_dir / entry["out"]
            ok, buf = cv2.imencode(".png", chosen)
            if ok:
                buf.tofile(str(dst))
                saved_paths.append(dst)
        elif p_idx == "all":
            stem = pathlib.Path(entry["out"]).stem
            for si, pan in enumerate(panels, start=1):
                if do_clean:
                    pan = clean_speech_bubbles_ocr(pan)
                dst = out_dir / f"{stem}_{si:02d}.png"
                ok, buf = cv2.imencode(".png", pan)
                if ok:
                    buf.tofile(str(dst))
                    saved_paths.append(dst)
        print(f"  [{idx:02d}/{len(plan):02d}] {entry['out']} <- {pg_path.name} (panel #{p_idx} of {len(panels)})", flush=True)

    if saved_paths:
        sheets = build_preview_sheets(saved_paths, out_dir, cols=4, rows=4)
        print(f"DONE: {len(saved_paths)} script-selected panels cut & cleaned -> {out_dir} ({len(sheets)} sheet(s))")


if __name__ == "__main__":
    main()

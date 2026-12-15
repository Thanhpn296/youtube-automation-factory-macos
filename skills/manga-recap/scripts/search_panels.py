"""
Dialogue-Indexed Panel Search Tool (Manga Recap v4.2)
-----------------------------------------------------
Scans extracted manga chapter folders (or raw pages), indexes panels by their Vietnamese
RapidOCR dialogue text, and lets the editor/agent search for the EXACT panel matching any
spoken narration beat ("Lời dẫn nói gì -> Hình hiện ĐÚNG CÁI ĐÓ") and build a visual
candidate contact sheet for 1-to-1 human/AI visual confirmation!
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import unicodedata

import cv2
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from extract_panels import extract_panels_from_page, clean_speech_bubbles_ocr, build_preview_sheets  # noqa: E402


def norm_vi(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9\s]", " ", s)


def index_chapter_panels(pages_dir: pathlib.Path, out_panels_dir: pathlib.Path) -> list[dict]:
    """Extract all panels in a chapter, OCR-index their dialogue, clean bubbles, and cache index."""
    idx_file = out_panels_dir / "panels_ocr_index.json"
    if idx_file.exists():
        return json.loads(idx_file.read_text(encoding="utf-8"))

    out_panels_dir.mkdir(parents=True, exist_ok=True)
    pages = sorted([p for p in pages_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}])
    entries: list[dict] = []
    total = 0
    for p_idx, ppath in enumerate(pages, start=1):
        img = cv2.imdecode(np.fromfile(str(ppath), dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            continue
        raw_panels = extract_panels_from_page(img, rtl=True, min_area_ratio=0.03, clean_bubbles=False)
        for s_idx, pan in enumerate(raw_panels, start=1):
            total += 1
            cleaned, ocr_txt = clean_speech_bubbles_ocr(pan, return_text=True)
            fname = f"panel_{total:03d}_p{p_idx:02d}_{s_idx:02d}.png"
            dst = out_panels_dir / fname
            ok, buf = cv2.imencode(".png", cleaned)
            if ok:
                buf.tofile(str(dst))
            h, w = cleaned.shape[:2]
            entries.append({
                "file": str(dst),
                "name": fname,
                "page": p_idx,
                "width": w,
                "height": h,
                "ocr_text": ocr_txt,
                "ocr_norm": norm_vi(ocr_txt),
            })
    idx_file.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Index and search manga panels by Vietnamese dialogue text.")
    parser.add_argument("pages_dir", help="Chapter pages folder")
    parser.add_argument("-o", "--panels-dir", required=True, help="Output folder for cleaned & indexed panels")
    parser.add_argument("--query", help="Keywords to search (comma-separated, accent-insensitive)")
    parser.add_argument("--preview", action="store_true", help="Build preview contact sheets of matched/all panels")
    args = parser.parse_args()

    entries = index_chapter_panels(pathlib.Path(args.pages_dir), pathlib.Path(args.panels_dir))
    print(f"Indexed {len(entries)} panels in {args.panels_dir}")

    if args.query:
        kws = [norm_vi(k).strip() for k in args.query.split(",") if k.strip()]
        hits = []
        for e in entries:
            score = sum(1 for k in kws if k in e["ocr_norm"])
            if score > 0:
                hits.append((score, e))
        hits.sort(key=lambda x: (-x[0], x[1]["page"]))
        print(f"Found {len(hits)} matching panel(s) for {kws}:")
        for sc, e in hits[:12]:
            print(f"  [score={sc}] {e['name']} (p{e['page']:02d}): {e['ocr_text'][:100]}")
        if args.preview and hits:
            build_preview_sheets([pathlib.Path(e["file"]) for _, e in hits[:16]], pathlib.Path(args.panels_dir))
    elif args.preview:
        build_preview_sheets([pathlib.Path(e["file"]) for e in entries], pathlib.Path(args.panels_dir))


if __name__ == "__main__":
    main()

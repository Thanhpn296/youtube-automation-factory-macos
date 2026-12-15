"""
Batch AI Speech-Bubble Text Cleaner (RapidOCR v4.1) for Curated Panels
----------------------------------------------------------------------
Runs rec-verified RapidOCR speech-bubble cleaning ONLY on a folder of already-selected
curated panels (10x-20x faster than OCR-ing every unused panel in a 162-chapter manga!).
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import cv2
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from extract_panels import clean_speech_bubbles_ocr, build_preview_sheets  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean speech-bubble text on curated panel PNGs/JPGs.")
    parser.add_argument("input_dir", help="Folder of curated panels")
    parser.add_argument("-o", "--output", help="Output folder (default: overwrite in-place)")
    parser.add_argument("--preview", action="store_true", help="Generate labeled 4x4 preview sheets")
    args = parser.parse_args()

    in_dir = pathlib.Path(args.input_dir)
    out_dir = pathlib.Path(args.output) if args.output else in_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    exts = {".png", ".jpg", ".jpeg", ".webp"}
    files = sorted([p for p in in_dir.iterdir() if p.suffix.lower() in exts and not p.name.startswith("_")])
    saved: list[pathlib.Path] = []
    for idx, fpath in enumerate(files, start=1):
        img = cv2.imdecode(np.fromfile(str(fpath), dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            continue
        cleaned = clean_speech_bubbles_ocr(img)
        dst = out_dir / (fpath.stem + ".png")
        ok, buf = cv2.imencode(".png", cleaned)
        if ok:
            buf.tofile(str(dst))
            saved.append(dst)
        if idx % 10 == 0 or idx == len(files):
            print(f"  Cleaned {idx}/{len(files)} curated panels", flush=True)

    if args.preview and saved:
        sheets = build_preview_sheets(saved, out_dir)
        print(f"Saved {len(sheets)} preview sheet(s) -> {out_dir}")


if __name__ == "__main__":
    main()

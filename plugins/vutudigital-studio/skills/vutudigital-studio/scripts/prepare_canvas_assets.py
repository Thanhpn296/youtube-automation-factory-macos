"""Pure Code Canvas Asset Manager: Fetch Official Brand SVG Logos & Chroma-Key Vector Props/Characters.

Used for `pure_code_canvas` channels (e.g. Kênh Đất, Fireship, 3Blue1Brown, Dan Koe):
  - NEVER scrapes random web photos or B-roll!
  - `logos`: Downloads clean vector brand/tech SVGs from SimpleIcons CDN (`assets/logos/<slug>.svg`).
  - `key`: Removes solid #FF00FF magenta backgrounds from illustration PNGs generated via `image-generator`
    into crisp transparent `assets/characters/<name>.png`.
"""
import argparse
import os
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image


def fetch_logos(proj: Path, slugs: list[str]):
    out_dir = proj / "assets" / "logos"
    out_dir.mkdir(parents=True, exist_ok=True)
    for slug in slugs:
        s = slug.strip().lower()
        dst_svg = out_dir / f"{s}.svg"
        if dst_svg.exists():
            continue
        for url in (f"https://cdn.simpleicons.org/{s}", f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{s}.svg"):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    raw = r.read()
                if b"<svg" in raw[:300]:
                    dst_svg.write_bytes(raw)
                    print(f"  [SVG Ready] assets/logos/{s}.svg")
                    break
            except Exception:
                continue


def chroma_key_magenta(proj: Path, files: list[str]):
    out_dir = proj / "assets" / "characters"
    out_dir.mkdir(parents=True, exist_ok=True)
    for fp in files:
        im = Image.open(fp).convert("RGBA")
        arr = np.array(im, dtype=np.int16)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        is_mag = (r > 190) & (b > 190) & (g < 85) & ((r - g) > 120) & ((b - g) > 120)
        arr[:, :, 3] = np.where(is_mag, 0, arr[:, :, 3])
        out_p = out_dir / (Path(fp).stem + ".png")
        Image.fromarray(arr.astype(np.uint8), "RGBA").save(out_p)
        print(f"  [Keyed Transparent PNG] {out_p}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--logos", nargs="*", default=[], help="SimpleIcons brand/tech slugs (e.g. rust docker linux git)")
    ap.add_argument("--key-images", nargs="*", default=[], help="Magenta-background PNGs from image-generator to make transparent")
    args = ap.parse_args()
    proj = Path(args.project_dir).resolve()
    if args.logos:
        fetch_logos(proj, args.logos)
    if args.key_images:
        chroma_key_magenta(proj, args.key_images)


if __name__ == "__main__":
    main()

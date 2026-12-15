"""
Manga Chapter Page Downloader & Visual Reading Sheet Builder for Manga Recap Skill.
Downloads all sequential manga chapter pages from a chapter URL (with proper Referer),
filters out ads/banners/thumbnails, saves page_001.jpg..page_NNN.jpg, and generates
compact reading contact sheets so the AI agent can read the full chapter visually.
"""
from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
import urllib.parse
import urllib.request
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def fetch_html(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def extract_chapter_image_urls(html: str, page_url: str) -> list[str]:
    raw_urls = re.findall(
        r'(?:data-original|data-src|data-lazy-src|src)=["\']((?:https?:)?//[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']',
        html,
        re.I,
    )
    bad_keywords = ("logo", "avatar", "icon", "banner", "ads", "loading", "thumb", "favicon", "cover_small")
    seen: set[str] = set()
    candidates: list[str] = []
    for u in raw_urls:
        if u.startswith("//"):
            u = "https:" + u
        low = u.lower()
        if any(k in low for k in bad_keywords):
            continue
        if u not in seen:
            seen.add(u)
            candidates.append(u)

    # Prefer URLs belonging to the dominant chapter CDN directory (eliminates stray site UI images)
    if len(candidates) >= 5:
        dir_counts: dict[str, int] = {}
        for u in candidates:
            parent = u.rsplit("/", 1)[0]
            dir_counts[parent] = dir_counts.get(parent, 0) + 1
        top_dir, top_cnt = max(dir_counts.items(), key=lambda kv: kv[1])
        if top_cnt >= 5:
            candidates = [u for u in candidates if u.rsplit("/", 1)[0] == top_dir]

    return candidates


def download_image(url: str, referer: str) -> bytes | None:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Referer": referer,
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read()
    except Exception as exc:
        print(f"  [WARN] Failed {url}: {exc}", file=sys.stderr)
        return None


def build_reading_sheets(page_paths: list[pathlib.Path], out_dir: pathlib.Path, per_sheet: int = 6) -> list[pathlib.Path]:
    """Create readable 3x2 contact sheets (high enough res to read Vietnamese manga bubbles!)."""
    sheets: list[pathlib.Path] = []
    cw, ch, hdr = 520, 740, 26
    cols, rows = 3, 2
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
    except Exception:
        font = ImageFont.load_default()

    n_sheets = math.ceil(len(page_paths) / per_sheet)
    for si in range(n_sheets):
        batch = page_paths[si * per_sheet : (si + 1) * per_sheet]
        sheet = Image.new("RGB", (cols * cw, rows * (ch + hdr)), (22, 22, 26))
        draw = ImageDraw.Draw(sheet)
        for bi, pp in enumerate(batch):
            r, c = divmod(bi, cols)
            x0, y0 = c * cw, r * (ch + hdr)
            draw.rectangle([x0, y0, x0 + cw, y0 + hdr], fill=(16, 16, 22))
            draw.text((x0 + 8, y0 + 4), pp.name, font=font, fill=(255, 225, 110))
            im = Image.open(pp).convert("RGB")
            scale = min(cw / max(im.width, 1), ch / max(im.height, 1))
            nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
            im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
            px = x0 + (cw - nw) // 2
            py = y0 + hdr + (ch - nh) // 2
            sheet.paste(im_r, (px, py))
        sp = out_dir / f"reading_sheet_{si+1:02d}.jpg"
        sheet.save(str(sp), quality=88)
        sheets.append(sp)
    return sheets


def extract_cover_image_url(html: str) -> str | None:
    """Extract official manga cover image URL from og:image / twitter:image meta tags for Hook."""
    for pat in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']((?:https?:)?//[^"\']+)["\']',
        r'<meta[^>]+content=["\']((?:https?:)?//[^"\']+)["\'][^>]+property=["\']og:image["\']',
        r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']((?:https?:)?//[^"\']+)["\']',
    ):
        m = re.search(pat, html, re.I)
        if m:
            u = m.group(1)
            return ("https:" + u) if u.startswith("//") else u
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Download manga chapter pages & build visual reading sheets.")
    parser.add_argument("url", help="Chapter URL (e.g. https://truyenqq.com.vn/monster-deluxe-edition/chapter-1)")
    parser.add_argument("-o", "--output", required=True, help="Output folder for downloaded pages")
    parser.add_argument("--min-width", type=int, default=420, help="Skip tiny non-page images narrower than this")
    parser.add_argument("--sheets-dir", default=None, help="Optional folder to save visual reading sheets")
    args = parser.parse_args()

    out_dir = pathlib.Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    parsed = urllib.parse.urlparse(args.url)
    referer = f"{parsed.scheme}://{parsed.netloc}/"

    print(f"Fetching chapter HTML: {args.url}")
    html = fetch_html(args.url)
    cover_url = extract_cover_image_url(html)
    if cover_url:
        cdata = download_image(cover_url, referer=referer)
        if cdata:
            cimg = cv2.imdecode(np.frombuffer(cdata, dtype=np.uint8), cv2.IMREAD_COLOR)
            if cimg is not None and cimg.shape[0] >= 250 and cimg.shape[1] >= 180:
                ok_c, buf_c = cv2.imencode(".jpg", cimg, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
                if ok_c:
                    cover_p = out_dir.parent / "cover.jpg"
                    buf_c.tofile(str(cover_p))
                    print(f"Saved official manga cover for Hook -> {cover_p}")
    urls = extract_chapter_image_urls(html, args.url)
    if not urls:
        print("No chapter images found (site may require login or browser rendering).", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(urls)} chapter image(s). Downloading...")
    saved: list[pathlib.Path] = []
    for idx, u in enumerate(urls, start=1):
        data = download_image(u, referer=referer)
        if not data:
            continue
        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            continue
        h, w = img.shape[:2]
        if w < args.min_width or h < 300:
            continue
        out_p = out_dir / f"page_{len(saved)+1:03d}.jpg"
        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 94])
        if ok:
            buf.tofile(str(out_p))
            saved.append(out_p)

    print(f"Downloaded {len(saved)} valid manga page(s) -> {out_dir}")
    if saved and args.sheets_dir:
        sdir = pathlib.Path(args.sheets_dir)
        sdir.mkdir(parents=True, exist_ok=True)
        sheets = build_reading_sheets(saved, sdir)
        print(f"Built {len(sheets)} reading sheet(s) -> {sdir}")


if __name__ == "__main__":
    main()

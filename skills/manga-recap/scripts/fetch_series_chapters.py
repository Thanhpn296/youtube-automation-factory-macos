"""
Manga Full-Series Chapter Fetcher v1.1 (Manga Recap Skill Upgrade)
------------------------------------------------------------------
Discovers all chapter URLs of a manga series from a chapter/series page on truyenqq / standard
manga sites and downloads a selected list (or range) of chapters with polite HTML pacing
(auto-retry on HTTP 429) + multi-threaded CDN image downloading + 3x2 visual reading sheets.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import pathlib
import re
import sys
import time
import urllib.error

import cv2
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import fetch_manga_chapter as fmc  # noqa: E402


def fetch_html_polite(url: str, retries: int = 4) -> str:
    delay = 3.0
    for attempt in range(retries):
        try:
            return fmc.fetch_html(url)
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < retries - 1:
                print(f"  [429] Rate-limited on {url}, waiting {delay:.0f}s...", flush=True)
                time.sleep(delay)
                delay *= 2.0
                continue
            raise
        except Exception:
            if attempt < retries - 1:
                time.sleep(2.0)
                continue
            raise
    raise RuntimeError(f"Failed to fetch {url}")


def discover_chapters(seed_url: str) -> dict[int, str]:
    html = fetch_html_polite(seed_url)
    m = re.match(r"^(https?://[^/]+)(/[^/]+)/chapter-", seed_url)
    if not m:
        raise RuntimeError(f"Could not parse series base from URL: {seed_url}")
    origin, series_path = m.group(1), m.group(2)

    pattern = re.escape(series_path) + r"/chapter-(\d+(?:\.\d+)?)"
    found: dict[int, str] = {}
    for ch_str in re.findall(pattern, html):
        if "." in ch_str:
            continue
        ch_num = int(ch_str)
        if ch_num not in found:
            found[ch_num] = f"{origin}{series_path}/chapter-{ch_num}"
    return dict(sorted(found.items()))


def _save_page(idx: int, img_url: str, referer: str, pages_dir: pathlib.Path) -> pathlib.Path | None:
    data = fmc.download_image(img_url, referer=referer)
    if not data or len(data) < 6000:
        return None
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None or img.shape[0] < 250 or img.shape[1] < 250:
        return None
    out_path = pages_dir / f"page_{idx:03d}.jpg"
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
    if ok:
        buf.tofile(str(out_path))
        return out_path
    return None


def download_one_chapter(
    ch_num: int,
    url: str,
    out_root: pathlib.Path,
    make_sheets: bool = True,
    img_workers: int = 6,
) -> dict:
    ch_dir = out_root / f"ch_{ch_num:03d}"
    pages_dir = ch_dir / "pages"
    sheets_dir = ch_dir / "reading_sheets"
    manifest_file = ch_dir / "chapter_manifest.json"

    if manifest_file.exists() and pages_dir.exists() and len(list(pages_dir.glob("page_*.jpg"))) >= 5:
        data = json.loads(manifest_file.read_text(encoding="utf-8"))
        return {"chapter": ch_num, "pages": len(data.get("pages", [])), "cached": True, "ok": True}

    pages_dir.mkdir(parents=True, exist_ok=True)
    if make_sheets:
        sheets_dir.mkdir(parents=True, exist_ok=True)

    try:
        html = fetch_html_polite(url)
        img_urls = fmc.extract_chapter_image_urls(html, url)
        if not img_urls:
            return {"chapter": ch_num, "pages": 0, "ok": False, "error": "no images"}

        saved_map: dict[int, pathlib.Path] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=img_workers) as pool:
            futs = {
                pool.submit(_save_page, i, u, url, pages_dir): i
                for i, u in enumerate(img_urls, start=1)
            }
            for fut in concurrent.futures.as_completed(futs):
                idx = futs[fut]
                p = fut.result()
                if p is not None:
                    saved_map[idx] = p

        saved = [saved_map[i] for i in sorted(saved_map.keys())]
        sheets = fmc.build_reading_sheets(saved, sheets_dir) if (make_sheets and saved) else []
        manifest_file.write_text(
            json.dumps(
                {
                    "chapter": ch_num,
                    "source_url": url,
                    "pages": [p.name for p in saved],
                    "reading_sheets": [s.name for s in sheets],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return {"chapter": ch_num, "pages": len(saved), "sheets": len(sheets), "cached": False, "ok": True}
    except Exception as exc:
        return {"chapter": ch_num, "pages": 0, "ok": False, "error": str(exc)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Download multiple manga chapters politely & concurrently.")
    parser.add_argument("seed_url", help="Any chapter URL of the series (e.g. .../chapter-1)")
    parser.add_argument("-o", "--output", required=True, help="Root output directory for chapters")
    parser.add_argument("--chapters", required=True, help="Comma-separated chapter numbers, e.g. 1,2,4,8 or 'all'")
    parser.add_argument("--delay", type=float, default=1.2, help="Polite delay (seconds) between chapter HTML fetches")
    parser.add_argument("--img-workers", type=int, default=6, help="Parallel image downloads per chapter (default 6)")
    parser.add_argument("--no-sheets", action="store_true", help="Skip building reading sheets")
    args = parser.parse_args()

    out_root = pathlib.Path(args.output)
    out_root.mkdir(parents=True, exist_ok=True)

    all_chaps = discover_chapters(args.seed_url)
    print(f"Discovered {len(all_chaps)} chapters (ch {min(all_chaps)} .. ch {max(all_chaps)})", flush=True)

    if args.chapters.strip().lower() == "all":
        targets = sorted(all_chaps.keys())
    else:
        targets = [int(x.strip()) for x in args.chapters.split(",") if x.strip()]
        targets = [c for c in targets if c in all_chaps]

    print(f"Downloading {len(targets)} target chapter(s) (polite delay={args.delay}s, img_workers={args.img_workers})...", flush=True)
    results = []
    for idx, ch in enumerate(targets):
        res = download_one_chapter(
            ch, all_chaps[ch], out_root, make_sheets=not args.no_sheets, img_workers=args.img_workers
        )
        results.append(res)
        status = "CACHED" if res.get("cached") else ("OK" if res.get("ok") else f"ERR:{res.get('error')}")
        print(f"  [{idx+1:02d}/{len(targets):02d}] ch_{ch:03d}: {res['pages']} pages [{status}]", flush=True)
        if not res.get("cached") and idx < len(targets) - 1:
            time.sleep(args.delay)

    (out_root / "series_manifest.json").write_text(
        json.dumps({"seed_url": args.seed_url, "total_available": len(all_chaps), "downloaded": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    ok_cnt = sum(1 for r in results if r.get("ok"))
    total_pages = sum(r.get("pages", 0) for r in results)
    print(f"DONE: {ok_cnt}/{len(targets)} chapters ready ({total_pages} pages total) -> {out_root}", flush=True)


if __name__ == "__main__":
    main()

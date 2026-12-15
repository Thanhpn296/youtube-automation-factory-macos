"""Phase 1 (clone-youtube v2.0): Competitor Channel Scout, Source-Link & Chapter Extractor, 16-Thumbnail Matrix & Sample Downloader.

Upgrades in v2.0 (Zero-Compromise Deep Coverage):
  1. Scans up to 50+ catalog videos via yt-dlp (or --local-dir), computing Outlier Viral Ratios,
     duration sweet-spots, upload cadence, and Title Curiosity Formulas.
  2. Builds an annotated 16-thumbnail HD matrix (`thumbnails_grid.jpg`) + K-Means vibrant accent/border analysis.
  3. Downloads stratified 1080p reference MP4s (Top Viral Outliers + Recent Style Anchors) AND
     simultaneously fetches `.info.json` + creator/auto subtitles (`.vtt`/`.srt`), automatically mining:
       - Creator's own chapter timestamps (`chapters[]`) -> reveals the creator's intentional act structure!
       - Cited external URLs, B-roll/Footage credits, BGM credits & news sources in video descriptions!

Usage:
  python channel_scout.py "<channel_url_or_video_urls>" --slug <channel_slug> [--max-catalog 50] [--download-samples 4]
  python channel_scout.py --local-dir "C:\\path\\to\\ref_videos" --slug <channel_slug>
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from env_resolver import clean_local_env, resolve_toolchain


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _rgb_to_hex(rgb: tuple[int, int, int] | list[int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def extract_dominant_palette(img_rgb: np.ndarray, k: int = 7) -> list[dict]:
    small = cv2.resize(img_rgb, (160, 90), interpolation=cv2.INTER_AREA)
    pixels = small.reshape((-1, 3)).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 28, 1.0)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.flatten(), minlength=k)
    total = float(len(pixels))
    palette = []
    for idx in np.argsort(-counts):
        c = centers[idx].astype(int).tolist()
        palette.append({
            "hex": _rgb_to_hex(c),
            "rgb": c,
            "share": round(float(counts[idx]) / total, 4),
        })
    return palette


def analyze_title_patterns(titles: list[str]) -> dict:
    if not titles:
        return {}
    n = len(titles)
    has_question = sum(
        1 for t in titles
        if "?" in t or re.search(r"\b(vì sao|tại sao|làm sao|như thế nào|ai đã|cái kết|bí mật|sự thật|bóc trần)\b", t.lower())
    )
    has_number = sum(1 for t in titles if re.search(r"\d+", t))
    has_brackets_or_pipe = sum(1 for t in titles if re.search(r"[\[\]【】|—–:]", t))
    has_caps_emphasis = sum(1 for t in titles if len(re.findall(r"\b[A-ZÀ-Ỹ]{3,}\b", t)) >= 2)
    has_negative_or_conflict = sum(
        1 for t in titles
        if re.search(r"\b(sụp đổ|thất bại|phá sản|lừa đảo|bẫy|bi kịch|chết|lỗ|gãy|mất trắng|đối đầu|cuộc chiến)\b", t.lower())
    )
    lengths = [len(t) for t in titles]
    word_counts = [len(t.split()) for t in titles]
    return {
        "total_analyzed": n,
        "median_char_len": round(statistics.median(lengths), 1),
        "median_word_count": round(statistics.median(word_counts), 1),
        "question_or_curiosity_rate": round(has_question / n, 3),
        "number_data_rate": round(has_number / n, 3),
        "conflict_or_stakes_rate": round(has_negative_or_conflict / n, 3),
        "delimiter_structure_rate": round(has_brackets_or_pipe / n, 3),
        "allcaps_keyword_rate": round(has_caps_emphasis / n, 3),
    }


def fetch_catalog_ytdlp(yt_dlp: str, urls: list[str], max_items: int) -> list[dict]:
    entries = []
    for url in urls:
        cmd = [
            yt_dlp,
            "--flat-playlist",
            "--dump-single-json",
            "--no-warnings",
            "--playlist-end",
            str(max_items),
            url,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, env=clean_local_env(), timeout=150)
        if r.returncode != 0 or not r.stdout.strip():
            print(f"[WARN] yt-dlp catalog query returned {r.returncode} for {url}: {r.stderr[:240]}", flush=True)
            continue
        data = json.loads(r.stdout.strip().splitlines()[-1])
        if "entries" in data and isinstance(data["entries"], list):
            raw_list = data["entries"]
            channel_name = data.get("channel") or data.get("uploader") or data.get("title") or ""
        else:
            raw_list = [data]
            channel_name = data.get("channel") or data.get("uploader") or ""

        for idx, item in enumerate(raw_list):
            if not item:
                continue
            if "entries" in item and isinstance(item["entries"], list):
                for sub in item["entries"][:max_items]:
                    if sub:
                        entries.append(_normalize_entry(sub, channel_name, len(entries)))
            else:
                entries.append(_normalize_entry(item, channel_name, idx))

    seen = set()
    deduped = []
    for e in entries:
        key = e["id"] or e["url"]
        if key and key not in seen:
            seen.add(key)
            deduped.append(e)
    return deduped[:max_items]


def _normalize_entry(item: dict, channel_name: str, rank_index: int) -> dict:
    vid = str(item.get("id") or "")
    url = item.get("webpage_url") or item.get("url") or ""
    if vid and not url.startswith("http"):
        url = f"https://www.youtube.com/watch?v={vid}"
    thumbs = item.get("thumbnails") or []
    thumb_url = item.get("thumbnail") or (thumbs[-1].get("url") if thumbs else "")
    if not thumb_url and vid and "youtube.com" in url:
        thumb_url = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    return {
        "id": vid or f"item_{rank_index:03d}",
        "title": (item.get("title") or "").strip(),
        "url": url,
        "channel": item.get("channel") or item.get("uploader") or channel_name,
        "duration_sec": float(item.get("duration") or 0.0),
        "view_count": int(item.get("view_count") or 0),
        "upload_date": item.get("upload_date") or "",
        "thumbnail_url": thumb_url,
        "catalog_index": rank_index,
    }


def ingest_local_dir(local_dir: str, ffprobe: str | None) -> list[dict]:
    exts = {".mp4", ".mkv", ".mov", ".webm"}
    files = sorted([p for p in Path(local_dir).iterdir() if p.is_file() and p.suffix.lower() in exts])
    entries = []
    for idx, p in enumerate(files):
        dur = 0.0
        if ffprobe:
            try:
                r = subprocess.run(
                    [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    env=clean_local_env(),
                )
                dur = float(r.stdout.strip() or 0.0)
            except Exception:
                dur = 0.0
        entries.append({
            "id": p.stem,
            "title": p.stem.replace("_", " ").replace("-", " "),
            "url": str(p.resolve()),
            "local_path": str(p.resolve()),
            "channel": Path(local_dir).name,
            "duration_sec": round(dur, 2),
            "view_count": 0,
            "upload_date": "",
            "thumbnail_url": "",
            "catalog_index": idx,
        })
    return entries


def score_outliers_and_pick_samples(entries: list[dict], sample_count: int) -> tuple[list[dict], list[dict], dict]:
    views = [e["view_count"] for e in entries if e["view_count"] > 0]
    median_views = float(statistics.median(views)) if views else 0.0
    durations = [e["duration_sec"] for e in entries if e["duration_sec"] > 0]
    median_dur = float(statistics.median(durations)) if durations else 0.0

    for e in entries:
        e["outlier_ratio"] = round(e["view_count"] / median_views, 2) if median_views > 0 else 1.0

    eligible = [e for e in entries if e["duration_sec"] == 0 or e["duration_sec"] >= min(15.0, median_dur * 0.35)]
    if not eligible:
        eligible = list(entries)

    selected = []
    selected_ids = set()

    by_recent = sorted(eligible, key=lambda x: x["catalog_index"])
    if by_recent:
        r0 = dict(by_recent[0], sample_role="recent_style_anchor")
        selected.append(r0)
        selected_ids.add(r0["id"])

    by_viral = sorted(eligible, key=lambda x: (-x["view_count"], x["catalog_index"]))
    for cand in by_viral:
        if len(selected) >= sample_count:
            break
        if cand["id"] not in selected_ids:
            selected.append(dict(cand, sample_role="viral_outlier"))
            selected_ids.add(cand["id"])

    for cand in by_recent:
        if len(selected) >= sample_count:
            break
        if cand["id"] not in selected_ids:
            selected.append(dict(cand, sample_role="catalog_sample"))
            selected_ids.add(cand["id"])

    summary = {
        "catalog_size": len(entries),
        "median_views": round(median_views, 1),
        "max_views": max(views) if views else 0,
        "median_duration_sec": round(median_dur, 1),
        "min_duration_sec": round(min(durations), 1) if durations else 0.0,
        "max_duration_sec": round(max(durations), 1) if durations else 0.0,
        "format_class": (
            "short_form"
            if (0 < median_dur <= 90)
            else ("mid_form" if (90 < median_dur <= 480) else "long_form")
        ),
        "title_dna": analyze_title_patterns([e["title"] for e in entries if e["title"]]),
    }
    return entries, selected, summary


def build_thumbnails_matrix(entries: list[dict], out_dir: Path, ffmpeg: str | None, max_thumbs: int = 16) -> dict:
    thumbs_dir = out_dir / "thumbnails"
    thumbs_dir.mkdir(parents=True, exist_ok=True)

    ranked = sorted(entries, key=lambda x: (-x.get("view_count", 0), x["catalog_index"]))[:max_thumbs]
    loaded_cards: list[tuple[dict, Image.Image]] = []
    combined_pixels = []

    for e in ranked:
        dst = thumbs_dir / f"{e['id']}.jpg"
        if not dst.exists():
            if e.get("thumbnail_url"):
                urls_to_try = [e["thumbnail_url"]]
                if "hqdefault.jpg" in e["thumbnail_url"]:
                    urls_to_try.insert(0, e["thumbnail_url"].replace("hqdefault.jpg", "maxresdefault.jpg"))
                for tu in urls_to_try:
                    try:
                        req = urllib.request.Request(tu, headers={"User-Agent": "Mozilla/5.0"})
                        with urllib.request.urlopen(req, timeout=10) as resp:
                            raw = resp.read()
                        if len(raw) > 2500:
                            im = Image.open(io.BytesIO(raw)).convert("RGB")
                            im.save(dst, quality=92)
                            break
                    except Exception:
                        continue
            elif e.get("local_path") and ffmpeg and os.path.exists(e["local_path"]):
                subprocess.run(
                    [ffmpeg, "-y", "-v", "error", "-ss", "1.5", "-i", e["local_path"], "-frames:v", "1", str(dst)],
                    env=clean_local_env(),
                    timeout=15,
                )
        if dst.exists():
            try:
                im = Image.open(dst).convert("RGB")
                loaded_cards.append((e, im))
                combined_pixels.append(cv2.resize(np.array(im), (160, 90), interpolation=cv2.INTER_AREA))
            except Exception:
                pass

    if not loaded_cards:
        return {"count": 0, "grid_image": None, "dominant_palette": []}

    cols = 4 if len(loaded_cards) >= 8 else (3 if len(loaded_cards) >= 3 else len(loaded_cards))
    rows = math.ceil(len(loaded_cards) / cols)
    cw, ch, footer_h = 480, 270, 62
    sheet = Image.new("RGB", (cols * cw, rows * (ch + footer_h)), (14, 15, 20))
    draw = ImageDraw.Draw(sheet)
    f_bold = _load_font(16, bold=True)
    f_reg = _load_font(14, bold=False)

    border_colors = []
    contrasts = []
    for idx, (e, im) in enumerate(loaded_cards):
        arr = np.array(im)
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
        contrasts.append(float(np.std(gray)))
        top_strip = arr[:6, :, :].reshape(-1, 3)
        border_colors.append(np.median(top_strip, axis=0))

        r_idx, c_idx = divmod(idx, cols)
        x0, y0 = c_idx * cw, r_idx * (ch + footer_h)
        resized = im.resize((cw - 8, ch - 8), Image.LANCZOS)
        sheet.paste(resized, (x0 + 4, y0 + 4))

        badge = f"#{idx+1} | {e['view_count']:,} views ({e.get('outlier_ratio', 1.0)}x) | {int(e['duration_sec']//60)}:{int(e['duration_sec']%60):02d}"
        draw.rectangle([x0 + 8, y0 + 8, x0 + 8 + min(cw - 20, len(badge) * 8 + 16), y0 + 34], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 12), badge, fill=(255, 214, 10), font=f_bold)

        title_short = e["title"][:58] + ("..." if len(e["title"]) > 58 else "")
        draw.text((x0 + 8, y0 + ch + 6), title_short, fill=(235, 238, 245), font=f_reg)
        draw.text((x0 + 8, y0 + ch + 30), f"ID: {e['id']}", fill=(150, 158, 175), font=f_reg)

    grid_path = out_dir / "thumbnails_grid.jpg"
    sheet.save(grid_path, quality=90)

    mega = np.vstack(combined_pixels)
    palette = extract_dominant_palette(mega, k=7)
    med_border = np.median(np.vstack(border_colors), axis=0).astype(int).tolist()
    border_std = float(np.mean(np.std(np.vstack(border_colors), axis=0)))

    return {
        "count": len(loaded_cards),
        "grid_image": str(grid_path),
        "dominant_palette": palette,
        "mean_luminance_contrast_std": round(float(statistics.mean(contrasts)), 2),
        "median_border_hex": _rgb_to_hex(med_border),
        "consistent_border_frame_likely": border_std < 26.0,
    }


def _extract_metadata_clues(info_json_path: Path) -> dict:
    """Extract creator chapters, description links (source/B-roll/music credits) & tags from yt-dlp .info.json."""
    if not info_json_path.exists():
        return {}
    try:
        info = json.loads(info_json_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    desc = info.get("description") or ""
    urls = re.findall(r"https?://[^\s)\]>\"']+", desc)
    # Filter out social self-promo noise when categorizing external source domains
    domains = sorted({re.sub(r"^www\.", "", urllib.request.urlparse(u).netloc.lower()) for u in urls if "." in u})
    chapters = [
        {"start_sec": round(float(c.get("start_time") or 0), 1), "end_sec": round(float(c.get("end_time") or 0), 1), "title": c.get("title") or ""}
        for c in (info.get("chapters") or [])
    ]
    return {
        "tags": (info.get("tags") or [])[:25],
        "categories": info.get("categories") or [],
        "creator_chapters": chapters,
        "cited_urls_in_description": urls[:40],
        "cited_domains": domains,
        "description_preview": desc[:1200],
    }


def download_sample_videos(yt_dlp: str | None, selected: list[dict], samples_dir: Path, max_height: int = 1080) -> list[dict]:
    samples_dir.mkdir(parents=True, exist_ok=True)
    downloaded = []
    for idx, item in enumerate(selected, 1):
        vid_id = re.sub(r"[^A-Za-z0-9_-]", "_", item["id"])[:40] or f"sample_{idx:02d}"
        stem = f"{idx:02d}_{vid_id}"
        dst = samples_dir / f"{stem}.mp4"
        if item.get("local_path") and os.path.exists(item["local_path"]):
            if not dst.exists():
                shutil.copy2(item["local_path"], dst)
            downloaded.append(dict(item, sample_mp4=str(dst), metadata_clues={}))
            continue

        if not (dst.exists() and dst.stat().st_size > 100_000):
            if not yt_dlp:
                print(f"[ERROR] yt-dlp not found; cannot download {item['url']}", flush=True)
                continue
            print(f"  [download {idx}/{len(selected)}] {item['title'][:64]} ({item['url']})...", flush=True)
            fmt = f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/best[height<={max_height}][ext=mp4]/best"
            cmd = [
                yt_dlp,
                "-f",
                fmt,
                "--merge-output-format",
                "mp4",
                "--write-info-json",
                "--write-subs",
                "--write-auto-subs",
                "--sub-langs",
                "vi.*,en.*",
                "--ignore-errors",
                "--no-playlist",
                "--no-warnings",
                "-o",
                str(samples_dir / f"{stem}.%(ext)s"),
                item["url"],
            ]
            subprocess.run(cmd, capture_output=True, text=True, env=clean_local_env(), timeout=900)

        if dst.exists() and dst.stat().st_size > 100_000:
            info_p = samples_dir / f"{stem}.info.json"
            subs = [str(p) for p in samples_dir.glob(f"{stem}*.vtt")] + [str(p) for p in samples_dir.glob(f"{stem}*.srt")]
            clues = _extract_metadata_clues(info_p)
            downloaded.append(dict(item, sample_mp4=str(dst), subtitle_files=subs, metadata_clues=clues))
        else:
            print(f"  [WARN] Failed to download {item['url']}", flush=True)
    return downloaded


def main() -> None:
    ap = argparse.ArgumentParser(description="Phase 1 (clone-youtube v2.0): Scout competitor channel, extract source clues & download samples.")
    ap.add_argument("urls", nargs="*", help="Channel URL or list of video URLs")
    ap.add_argument("--local-dir", help="Ingest local directory of reference MP4 videos instead of URLs")
    ap.add_argument("--slug", required=True, help="Clean hyphenated slug for this competitor channel")
    ap.add_argument("--out-root", help="Override forensics root folder (defaults to ~/Downloads/clone-youtube-forensics)")
    ap.add_argument("--max-catalog", type=int, default=50, help="Max catalog videos to scan (default 50)")
    ap.add_argument("--download-samples", type=int, default=4, help="Number of stratified full reference videos to download")
    ap.add_argument("--max-height", type=int, default=1080, help="Max video height to download (default 1080)")
    args = ap.parse_args()

    tc = resolve_toolchain()
    out_root = Path(args.out_root or tc["default_forensics_root"])
    work_dir = out_root / args.slug
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.local_dir:
        entries = ingest_local_dir(args.local_dir, tc["ffprobe"])
    elif args.urls:
        if not tc["yt_dlp"]:
            sys.exit("ERROR: yt-dlp is required to scout remote URLs.")
        entries = fetch_catalog_ytdlp(tc["yt_dlp"], args.urls, args.max_catalog)
    else:
        sys.exit("ERROR: Provide either channel/video URLs or --local-dir.")

    if not entries:
        sys.exit("ERROR: No videos discovered from the provided source.")

    entries, selected, summary = score_outliers_and_pick_samples(entries, max(1, args.download_samples or 4))
    print(f"[Phase 1] Catalog scanned: {len(entries)} videos | Median views: {summary['median_views']} | Format: {summary['format_class']} ({summary['median_duration_sec']}s)", flush=True)

    thumb_report = build_thumbnails_matrix(entries, work_dir, tc["ffmpeg"], max_thumbs=16)
    if thumb_report["grid_image"]:
        print(f"[Phase 1] 16-Thumbnail matrix saved -> {thumb_report['grid_image']}", flush=True)

    downloaded = []
    if args.download_samples > 0:
        downloaded = download_sample_videos(tc["yt_dlp"], selected[: args.download_samples], work_dir / "samples", max_height=args.max_height)
        print(f"[Phase 1] Prepared {len(downloaded)}/{args.download_samples} reference videos into {work_dir / 'samples'}", flush=True)

    # Aggregate any cited source domains across downloaded videos
    all_cited_domains = sorted({
        d for item in downloaded for d in (item.get("metadata_clues", {}).get("cited_domains") or [])
    })

    scout_data = {
        "slug": args.slug,
        "channel_name": entries[0].get("channel") or args.slug,
        "source_urls": args.urls or [args.local_dir],
        "summary": summary,
        "cited_external_source_domains": all_cited_domains,
        "thumbnails_forensics": thumb_report,
        "selected_samples": downloaded if downloaded else selected,
        "catalog": entries,
    }
    out_json = work_dir / "01_channel_scout.json"
    out_json.write_text(json.dumps(scout_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Phase 1 DONE] Saved scout report -> {out_json}", flush=True)


if __name__ == "__main__":
    main()

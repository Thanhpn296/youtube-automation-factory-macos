"""Multi-Modal Real Source Harvester (Video B-Roll + HD Photos + Verified Press Articles) for clone-youtube v2.0.

Zero external API keys required (100% local CLI + public web/RSS/Wikimedia/yt-dlp):
  1. SOURCE VIDEO B-ROLL HARVESTER (`--video-queries`, `--video-urls`, `--local-videos`):
     - Searches YouTube (`yt-dlp ytsearch:`) & Wikimedia Commons Video API for real HD B-roll clips
       (brand storefronts, factories, street flycams, product shots, historical footage, tech demos).
     - Fast partial download (`--download-sections`) so clips fetch in seconds instead of hundreds of MB.
     - Automated B-Roll Hygiene Scanner (`OpenCV` + local `winocr`):
       * Finds the cleanest, highest-sharpness moving 6-8s window (skipping intro/outro logos).
       * Rejects static slideshows or black frames (`motion_score`).
       * Scans bottom 24% & 4 corners via `winocr` to flag `[BURNED_SUBTITLE!]` or `[WATERMARK!]`.
       * Renders `assets/harvest/video_candidates_sheet.jpg` (3-frame Start/Mid/End strip per video!)
         for mandatory Agent `read_file` selection.
  2. HD PHOTO & VERIFIED PRESS ARTICLE HARVESTER (`--photo-queries`, `--news-queries`):
     - Bing News RSS -> unwraps real press articles (`articles.json` with verified URLs, titles, dates).
     - Auto-upgrades CDN thumbnail URLs (`upgrade_cdn_url`), scrapes Playwright Bing HD Images + Wikimedia,
       deduplicates via perceptual `dHash`, applies subtle `UnsharpMask` + JPEG `4:4:4` (`subsampling=0`),
       scans `winocr` to flag dense-text infographics, and renders `assets/harvest/photo_candidates_sheet.jpg`.

Usage:
  python harvest_sources.py <project_dir> --video-queries "Jollibee Vietnam store" "fast food kitchen broll" --photo-queries "Jollibee 매장" --news-queries "Jollibee lãi kỷ lục"
"""
from __future__ import annotations

import argparse
import asyncio
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except Exception:
    HAS_PLAYWRIGHT = False

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
}
BLOCKED_DOMAINS = (
    "rfa.org", "voanews.com", "bbc.com", "bbc.co.uk", "pinterest.com", "pinimg.com",
    "shutterstock.com", "istockphoto.com", "dreamstime.com", "123rf.com", "alamy.com", "depositphotos.com", "vecteezy.com",
)
BAD_IMG_PARTS = (
    "logo", "avatar", "icon", "banner", "ads", "100x", "50x",
    "zoom/220", "zoom/180", "common/", "favicon", "sprite", "placeholder", "pixel",
)
NOISY_VIDEO_TITLE_TOKENS = (
    "mukbang", "asmr", "eating challenge", "thử thách ăn", "bếp nhà", "cách nấu",
    "dạy nấu ăn", "karaoke", "reaction", "tiktok compilation", "nhạc chế", "parody",
)
TIER1_OUTLET_TOKENS = (
    "vtv", "vtv24", "vtv money", "vtc", "htv", "fbnc", "thời sự", "cafef", "vnexpress",
    "vietcetera", "shark tank", "bloomberg", "cnbc", "reuters", "dw", "wsj", "ft", "forbes",
)


def _load_font(size: int, bold: bool = False):
    cands = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in cands:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _find_tool(name: str, fallbacks: list[str]) -> str | None:
    w = shutil.which(name)
    if w:
        return w
    for p in fallbacks:
        if os.path.exists(p):
            return p
    return None


def http_get(url: str, timeout: int = 10) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def compute_dhash_pil(im: Image.Image) -> int:
    g = np.array(im.convert("L").resize((9, 8), Image.BILINEAR))
    diff = g[:, 1:] > g[:, :-1]
    bits = 0
    for b in diff.flatten():
        bits = (bits << 1) | int(bool(b))
    return bits


def upgrade_cdn_url(url: str) -> str:
    u = str(url).replace("&amp;", "&")
    low = u.lower()
    if "vnn-imgs" in low or "vnncdn.net" in low:
        u = re.sub(r"([?&])width=\d+", r"\1width=0", u)
    elif "vnecdn.net" in low:
        u = re.sub(r"([?&])w=\d+", r"\1w=1600", u)
        u = re.sub(r"([?&])h=\d+", "", u)
    else:
        u = re.sub(r"/thumb_w/\d+/", "/", u)
        u = re.sub(r"/zoom/\d+_\d+/", "/", u)
        u = re.sub(r"([?&])(?:width|w)=\d+(&|$)", lambda m: m.group(1) if m.group(2) else "", u).rstrip("?&")
    return u


def _ocr_pil_sync(im: Image.Image) -> list[tuple[str, float, float]]:
    """Return list of (line_text, x_center_norm, y_center_norm) via local winocr."""
    if not HAS_WINOCR:
        return []
    w_im, h_im = max(1, im.width), max(1, im.height)

    async def _go():
        for lang in ("vi", "en"):
            try:
                return await winocr.recognize_pil(im, lang=lang)
            except Exception:
                continue
        return None

    try:
        res = asyncio.run(_go())
    except Exception:
        return []
    if not res:
        return []
    out = []
    for ln in (getattr(res, "lines", None) or []):
        txt = (getattr(ln, "text", "") or "").strip()
        if not txt:
            continue
        words = getattr(ln, "words", None) or []
        rects = [getattr(w, "bounding_rect", None) for w in words if getattr(w, "bounding_rect", None) is not None]
        if rects:
            xc = sum((r.x + r.width * 0.5) / w_im for r in rects) / len(rects)
            yc = sum((r.y + r.height * 0.5) / h_im for r in rects) / len(rects)
        else:
            xc, yc = 0.5, 0.5
        out.append((txt, xc, yc))
    return out


# ==============================================================================
# 1. SOURCE VIDEO B-ROLL HARVESTER & HYGIENE SCANNER
# ==============================================================================

def search_wikimedia_videos(query: str, limit: int = 3) -> list[dict]:
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": f"{query} filetype:video",
        "gsrlimit": str(limit * 2),
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "format": "json",
    })
    try:
        data = json.loads(http_get("https://commons.wikimedia.org/w/api.php?" + params, timeout=12).decode("utf-8"))
    except Exception:
        return []
    found = []
    for p in (data.get("query", {}).get("pages") or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        mime = ii.get("mime") or ""
        w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
        if ("video/" in mime or str(ii.get("url", "")).lower().endswith((".webm", ".mp4", ".ogv"))) and w >= 960:
            found.append({
                "title": p.get("title", "").replace("File:", ""),
                "url": ii.get("url"),
                "source_type": "wikimedia_cc_video",
                "query": query,
            })
        if len(found) >= limit:
            break
    return found


def search_ytdlp_broll_candidates(yt_dlp: str, query: str, per_query: int = 4, max_per_channel: int = 2) -> list[dict]:
    cmd = [
        yt_dlp,
        "--flat-playlist",
        "--dump-single-json",
        "--no-warnings",
        f"ytsearch{max(6, per_query * 3)}:{query}",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
    if r.returncode != 0 or not r.stdout.strip():
        return []
    data = json.loads(r.stdout.strip().splitlines()[-1])
    scored = []
    for item in (data.get("entries") or []):
        if not item:
            continue
        title = str(item.get("title") or query)
        ch_name = str(item.get("channel") or item.get("uploader") or "unknown").strip()
        blob_low = f"{title} {ch_name}".lower()
        if any(bad in blob_low for bad in NOISY_VIDEO_TITLE_TOKENS):
            continue
        dur = float(item.get("duration") or 0)
        if dur > 0 and (dur < 8 or dur > 1800):
            continue
        vid = item.get("id") or ""
        url = item.get("url") or item.get("webpage_url") or (f"https://www.youtube.com/watch?v={vid}" if vid else "")
        if not url:
            continue
        tier_bonus = 2 if any(t1 in blob_low for t1 in TIER1_OUTLET_TOKENS) else (1 if "official" in blob_low or "vietnam" in blob_low else 0)
        scored.append((tier_bonus, {
            "id": vid,
            "title": title,
            "channel": ch_name,
            "tier": "TIER_1_TV_PRESS" if tier_bonus == 2 else ("TIER_2_BRAND_OFFICIAL" if tier_bonus == 1 else "TIER_3_GENERAL"),
            "url": url,
            "duration_sec": dur,
            "source_type": "youtube_broll",
            "query": query,
        }))
    scored.sort(key=lambda x: -x[0])
    out = []
    ch_counts: dict[str, int] = {}
    for _, cand in scored:
        ck = cand["channel"].lower()
        if ch_counts.get(ck, 0) >= max_per_channel:
            continue
        ch_counts[ck] = ch_counts.get(ck, 0) + 1
        out.append(cand)
        if len(out) >= per_query:
            break
    return out


def download_and_sanitize_video_clip(
    cand: dict,
    raw_dir: Path,
    out_mp4: Path,
    yt_dlp: str | None,
    ffmpeg: str,
    clip_len: float = 7.0,
    clean_crop: float = 1.0,
) -> dict | None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    tmp_src = raw_dir / f"raw_{out_mp4.stem}.mp4"

    if cand.get("local_path") and os.path.exists(cand["local_path"]):
        tmp_src = Path(cand["local_path"])
    elif cand.get("source_type") == "wikimedia_cc_video":
        try:
            raw_bytes = http_get(cand["url"], timeout=35)
            ext = Path(urllib.parse.urlparse(cand["url"]).path).suffix or ".webm"
            tmp_src = raw_dir / f"raw_{out_mp4.stem}{ext}"
            tmp_src.write_bytes(raw_bytes)
        except Exception:
            return None
    else:
        if not yt_dlp:
            return None
        dur_hint = float(cand.get("duration_sec") or 60.0)
        if cand.get("plan_start") is not None:
            t_start = max(0.0, float(cand["plan_start"]) - 0.5)
            t_end = float(cand.get("plan_end") or (t_start + clip_len + 1.5)) + 0.5
        else:
            t_start = max(4.0, min(25.0, round(dur_hint * 0.16, 1)))
            t_end = t_start + max(clip_len * 2.4, 18.0)
        cmd = [
            yt_dlp,
            "-f", "bestvideo[height<=1080][height>=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best",
            "--download-sections", f"*{t_start:.1f}-{t_end:.1f}",
            "--merge-output-format", "mp4",
            "--no-playlist", "--no-warnings",
            "-o", str(tmp_src),
            cand["url"],
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=150)
        if r.returncode != 0 or not tmp_src.exists():
            return None

    # Scan candidate windows inside tmp_src with OpenCV to pick the sharpest, cleanest moving segment
    cap = cv2.VideoCapture(str(tmp_src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    w_src = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    h_src = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    dur_src = total_f / max(1.0, fps)
    if dur_src < 1.8 or w_src < 640:
        cap.release()
        return None

    actual_len = min(clip_len, max(2.0, dur_src - 0.4))
    win_starts = np.linspace(
        min(0.5, dur_src * 0.08),
        max(0.5, dur_src - actual_len - 0.2),
        num=min(4, max(1, int(dur_src // actual_len))),
    )

    best_win = 0.0
    best_quality = -1e9
    best_metrics = {}

    for ws in win_starts:
        sample_ts = [ws + 0.2, ws + actual_len * 0.5, ws + actual_len - 0.25]
        grays, pils = [], []
        for st in sample_ts:
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(total_f - 1, max(0, int(round(st * fps)))))
            ok, bgr = cap.read()
            if ok:
                grays.append(cv2.cvtColor(cv2.resize(bgr, (320, 180)), cv2.COLOR_BGR2GRAY))
                pils.append(Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
        if len(grays) < 2:
            continue

        luma_mean = float(np.mean([np.mean(g) for g in grays]))
        sharpness = float(np.mean([cv2.Laplacian(g, cv2.CV_64F).var() for g in grays]))
        motion_diff = float(np.mean([np.mean(np.abs(grays[i + 1].astype(np.int16) - grays[i].astype(np.int16))) for i in range(len(grays) - 1)]))

        # OCR check on middle & start frame for burned-in subtitles or dense overlays
        ocr_lines = _ocr_pil_sync(pils[len(pils) // 2])
        total_words = sum(len(t.split()) for t, _, _ in ocr_lines)
        burned_sub = any(yc >= 0.73 and 0.22 <= xc <= 0.78 and len(t.split()) >= 2 for t, xc, yc in ocr_lines)
        corner_wm = any((yc <= 0.16 or yc >= 0.85) and (xc <= 0.20 or xc >= 0.80) for _, xc, yc in ocr_lines)

        # Penalize black/overexposed frames, zero-motion slideshows, burned subtitles, or heavy text slides
        q_score = (
            min(sharpness, 600.0) * 0.3
            + (45.0 if 2.2 <= motion_diff <= 42.0 else -60.0)
            + (20.0 if 32.0 <= luma_mean <= 225.0 else -120.0)
            - (160.0 if burned_sub else 0.0)
            - (35.0 if corner_wm else 0.0)
            - max(0, total_words - 8) * 6.0
        )
        if q_score > best_quality:
            best_quality = q_score
            best_win = float(ws)
            best_metrics = {
                "motion_score": round(motion_diff, 2),
                "sharpness": round(sharpness, 1),
                "ocr_words": total_words,
                "burned_subtitle_risk": burned_sub,
                "corner_watermark_risk": corner_wm,
                "preview_frames": pils,
            }
    cap.release()
    if not best_metrics:
        return None

    # Normalize chosen segment to crisp 1920x1080 @ 30fps MP4 (optional safe border zoom-crop)
    zoom = max(1.0, float(clean_crop))
    iw_scaled = int(round(1920 * zoom))
    ih_scaled = int(round(1080 * zoom))
    vf = (
        f"scale={iw_scaled}:{ih_scaled}:force_original_aspect_ratio=increase,"
        f"crop=1920:1080,fps=30,format=yuv420p"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-v", "error",
            "-ss", f"{best_win:.2f}", "-t", f"{actual_len:.2f}",
            "-i", str(tmp_src),
            "-vf", vf,
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-c:a", "aac", "-ar", "48000", "-ac", "1", "-b:a", "128k",
            str(out_mp4),
        ],
        check=True,
        timeout=120,
    )

    p_frames = best_metrics.pop("preview_frames")
    return {
        "file": f"assets/harvest/{out_mp4.name}",
        "title": cand.get("title") or out_mp4.stem,
        "source_url": cand.get("url") or cand.get("local_path") or "",
        "source_type": cand.get("source_type") or "local_video",
        "query": cand.get("query") or "",
        "orig_size": f"{w_src}x{h_src}",
        "duration_sec": round(actual_len, 2),
        "clean_broll": not best_metrics["burned_subtitle_risk"] and best_metrics["ocr_words"] <= 10,
        **best_metrics,
        "_preview_pils": p_frames,
    }


def render_video_candidates_sheet(video_records: list[dict], out_jpg: Path) -> None:
    if not video_records:
        return
    cw, ch, row_pad = 420, 236, 56
    sheet = Image.new("RGB", (cw * 3 + 24, len(video_records) * (ch + row_pad) + 16), (13, 15, 20))
    draw = ImageDraw.Draw(sheet)
    f_bold = _load_font(16, bold=True)
    f_reg = _load_font(14, bold=False)

    for r_i, rec in enumerate(video_records):
        y0 = 10 + r_i * (ch + row_pad)
        pils = rec.get("_preview_pils") or []
        labels = ["START", "MID", "END"]
        for c_i in range(min(3, len(pils))):
            x0 = 10 + c_i * cw
            sheet.paste(pils[c_i].resize((cw - 8, ch - 8), Image.LANCZOS), (x0, y0))
            draw.rectangle([x0 + 6, y0 + 6, x0 + 82, y0 + 28], fill=(0, 0, 0))
            draw.text((x0 + 12, y0 + 9), labels[c_i], fill=(255, 214, 10), font=f_reg)

        status = "CLEAN B-ROLL" if rec["clean_broll"] else ("SUBTITLE_RISK!" if rec["burned_subtitle_risk"] else f"TEXT:{rec['ocr_words']}w!")
        st_col = (46, 213, 115) if rec["clean_broll"] else (255, 82, 82)
        info_txt = (
            f"[{rec['file']}]  [{status}]  ({rec['orig_size']} | {rec['duration_sec']}s | motion={rec['motion_score']})  "
            f"{rec['title'][:68]}"
        )
        draw.text((14, y0 + ch + 4), info_txt, fill=st_col, font=f_bold)
        draw.text((14, y0 + ch + 26), f"Query: {rec['query']}  |  URL: {str(rec['source_url'])[:95]}", fill=(165, 175, 190), font=f_reg)

    sheet.save(out_jpg, quality=90)


# ==============================================================================
# 2. HD PHOTO & VERIFIED PRESS ARTICLE HARVESTER
# ==============================================================================

def fetch_bing_news_articles(query: str, mkt: str = "vi-VN", max_arts: int = 6) -> list[dict]:
    rss_url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": query, "format": "rss", "mkt": mkt})
    try:
        root = ET.fromstring(http_get(rss_url, timeout=12))
    except Exception:
        return []
    arts = []
    for it in root.findall(".//item"):
        link = it.findtext("link") or ""
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
        real_url = qs.get("url", [link])[0]
        host = urllib.parse.urlparse(real_url).netloc.lower()
        if not real_url or any(b in host for b in BLOCKED_DOMAINS):
            continue
        if any(seg in real_url.lower() for seg in ("-tag", "/tag/", "/chu-de/")):
            continue
        arts.append({
            "title": (it.findtext("title") or "").strip(),
            "description": re.sub(r"<[^>]+>", " ", it.findtext("description") or "").strip(),
            "url": real_url,
            "pubDate": (it.findtext("pubDate") or "").strip(),
            "outlet": re.sub(r"^www\.", "", host),
            "query": query,
        })
        if len(arts) >= max_arts:
            break
    return arts


def scrape_article_images(art: dict) -> list[tuple[str, str]]:
    try:
        html = http_get(art["url"], timeout=10).decode("utf-8", "ignore")
    except Exception:
        return []
    imgs = []
    m_og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
    if m_og and not any(b in m_og.group(1).lower() for b in BAD_IMG_PARTS):
        imgs.append((upgrade_cdn_url(m_og.group(1)), art["title"]))
    for fm in re.findall(r"<figure[\s\S]*?</figure>", html, re.I)[:8]:
        um = re.search(r'(?:data-src|data-original|src)=["\'](https?://[^"\']+\.(?:jpg|jpeg|png|webp)(?:\?[^"\']*)?)["\']', fm, re.I)
        cm = re.search(r"<figcaption[^>]*>([\s\S]*?)</figcaption>", fm, re.I)
        cap = re.sub(r"<[^>]+>", " ", cm.group(1)).strip() if cm else art["title"]
        if um and not any(b in um.group(1).lower() for b in BAD_IMG_PARTS):
            imgs.append((upgrade_cdn_url(um.group(1)), cap))
    return imgs


def search_bing_hd_images(query: str, limit: int = 8) -> list[tuple[str, str]]:
    if not HAS_PLAYWRIGHT:
        return []
    url = "https://www.bing.com/images/search?" + urllib.parse.urlencode({
        "q": query,
        "qft": "+filterui:imagesize-large",
        "mkt": "vi-VN",
        "setlang": "vi",
        "cc": "VN",
        "ensearch": "0",
    })
    found = []
    try:
        with sync_playwright() as p:
            exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            b = p.chromium.launch(executable_path=exe if os.path.exists(exe) else None, headless=True)
            pg = b.new_page()
            pg.goto(url, wait_until="domcontentloaded", timeout=20000)
            pg.wait_for_timeout(1200)
            items = pg.evaluate("""() => Array.from(document.querySelectorAll('a.iusc')).slice(0, 18).map(a => a.getAttribute('m'))""")
            b.close()
        for raw_m in (items or []):
            if not raw_m:
                continue
            md = json.loads(raw_m)
            murl = md.get("murl") or ""
            host = urllib.parse.urlparse(murl).netloc.lower()
            if murl and not any(b in host for b in BLOCKED_DOMAINS) and not any(b in murl.lower() for b in BAD_IMG_PARTS):
                found.append((upgrade_cdn_url(murl), md.get("t") or query))
            if len(found) >= limit:
                break
    except Exception:
        pass
    return found


def harvest_photos_and_articles(
    harvest_dir: Path,
    photo_queries: list[str],
    news_queries: list[str],
    min_width: int = 1000,
    max_photos: int = 24,
) -> tuple[list[dict], list[dict]]:
    articles = []
    seen_art_urls = set()
    raw_img_candidates: list[tuple[str, str, str]] = []

    for nq in (news_queries or photo_queries):
        for art in fetch_bing_news_articles(nq, max_arts=5):
            if art["url"] not in seen_art_urls:
                seen_art_urls.add(art["url"])
                articles.append(art)
                for iu, cap in scrape_article_images(art):
                    raw_img_candidates.append((iu, cap, art["url"]))

    for pq in photo_queries:
        for iu, cap in search_bing_hd_images(pq, limit=8):
            raw_img_candidates.append((iu, cap, pq))

    saved_photos = []
    seen_hashes: list[int] = []
    for iu, cap, src_ref in raw_img_candidates:
        if len(saved_photos) >= max_photos:
            break
        try:
            raw = http_get(iu, timeout=10)
            im = Image.open(io.BytesIO(raw)).convert("RGB")
        except Exception:
            continue
        if im.width < min_width or im.height < 520:
            continue
        dh = compute_dhash_pil(im)
        if any((dh ^ sh).bit_count() <= 8 for sh in seen_hashes):
            continue
        seen_hashes.append(dh)

        ocr_lines = _ocr_pil_sync(im)
        ocr_words = sum(len(t.split()) for t, _, _ in ocr_lines)
        crisp = im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=65, threshold=3))
        idx = len(saved_photos) + 1
        fn = f"photo_{idx:02d}.jpg"
        dst = harvest_dir / fn
        crisp.save(dst, format="JPEG", quality=95, subsampling=0)

        tier = "HD" if im.width >= 1200 else "CARD_ONLY"
        saved_photos.append({
            "file": f"assets/harvest/{fn}",
            "width": im.width,
            "height": im.height,
            "tier": tier,
            "ocr_words": ocr_words,
            "dense_text_warning": ocr_words > 12,
            "caption": cap[:140],
            "source_ref": src_ref,
            "_pil": crisp,
        })

    if saved_photos:
        cols = 4
        rows = math.ceil(len(saved_photos) / cols)
        cw, ch, pad_h = 460, 260, 52
        sheet = Image.new("RGB", (cols * cw, rows * (ch + pad_h)), (14, 15, 20))
        draw = ImageDraw.Draw(sheet)
        f_b = _load_font(15, bold=True)
        f_r = _load_font(13, bold=False)
        for i, rec in enumerate(saved_photos):
            x, y = (i % cols) * cw, (i // cols) * (ch + pad_h)
            sheet.paste(rec["_pil"].resize((cw - 8, ch - 8), Image.LANCZOS), (x + 4, y + 4))
            flag = f"TEXT:{rec['ocr_words']}w!" if rec["dense_text_warning"] else "CLEAN"
            col = (255, 85, 85) if rec["dense_text_warning"] else (46, 213, 115)
            tag = f"{Path(rec['file']).name} [{rec['tier']} {rec['width']}x{rec['height']}] [{flag}]"
            draw.rectangle([x + 8, y + 8, x + min(cw - 14, 14 + len(tag) * 8), y + 32], fill=(0, 0, 0))
            draw.text((x + 12, y + 11), tag, fill=col, font=f_b)
            draw.text((x + 8, y + ch + 4), rec["caption"][:52], fill=(225, 230, 240), font=f_r)
        sheet.save(harvest_dir / "photo_candidates_sheet.jpg", quality=90)

    for rec in saved_photos:
        rec.pop("_pil", None)
    return saved_photos, articles


def main() -> None:
    ap = argparse.ArgumentParser(description="Harvest clean Source Video B-Roll, HD Photos (4:4:4) & Verified Press Articles.")
    ap.add_argument("project_dir", help="Target episode project directory")
    ap.add_argument("--video-queries", nargs="*", default=[], help="Search queries for real video B-roll clips")
    ap.add_argument("--video-urls", nargs="*", default=[], help="Explicit video URLs to clip & sanitize")
    ap.add_argument("--local-videos", nargs="*", default=[], help="Local MP4 files to clip & sanitize into B-roll")
    ap.add_argument("--max-videos", type=int, default=24, help="Max sanitized B-roll video clips to harvest (default 24 for zero opening repeats)")
    ap.add_argument("--clip-len", type=float, default=6.8, help="Target duration (sec) per harvested B-roll clip")
    ap.add_argument("--clean-crop", type=float, default=1.04, help="Subtle edge zoom-crop factor (e.g. 1.04-1.12) to trim edge tickers")
    ap.add_argument("--video-plan", help="Optional curated video_sources.json plan [{url, start, end, sourceTag, out}] from Phase 2A scout")
    ap.add_argument("--append", action="store_true", help="Append new videos/photos without overwriting existing vid_XX / photo_XX assets")
    ap.add_argument("--photo-queries", nargs="*", default=[], help="Search queries for HD photos (>=1200px)")
    ap.add_argument("--news-queries", nargs="*", default=[], help="Search queries for verified news articles")
    ap.add_argument("--max-photos", type=int, default=32)
    ap.add_argument("--min-width", type=int, default=1000)
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    harvest_dir = proj / "assets" / "harvest"
    harvest_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg = _find_tool("ffmpeg", [r"C:\ffmpeg\bin\ffmpeg.exe"])
    yt_dlp = _find_tool(
        "yt-dlp",
        [
            str(Path(sys.executable).parent / "Scripts" / "yt-dlp.exe"),
            str(Path.home() / ".gemini" / "tools" / "rea-video" / ".venv" / "Scripts" / "yt-dlp.exe"),
        ],
    )
    if not ffmpeg:
        sys.exit("ERROR: ffmpeg is required.")

    # 1. Harvest Source Videos (supports curated --video-plan, multi-round --append & channel diversity)
    vid_candidates = []
    if args.video_plan and os.path.exists(args.video_plan):
        for vp in json.loads(Path(args.video_plan).read_text(encoding="utf-8")):
            vid_candidates.append({
                "url": vp.get("url", ""),
                "local_path": vp.get("local_path", ""),
                "title": vp.get("title") or vp.get("purpose") or vp.get("sourceTag") or "curated_clip",
                "source_type": "curated_plan",
                "query": vp.get("sourceTag") or "curated",
                "plan_start": vp.get("start"),
                "plan_end": vp.get("end"),
                "out_name": vp.get("out"),
            })
    for lv in args.local_videos:
        if os.path.exists(lv):
            vid_candidates.append({"local_path": lv, "title": Path(lv).stem, "source_type": "local_video", "query": "local"})
    for vu in args.video_urls:
        vid_candidates.append({"url": vu, "title": vu, "source_type": "direct_video_url", "query": "direct_url"})
    for vq in args.video_queries:
        vid_candidates.extend(search_wikimedia_videos(vq, limit=2))
        if yt_dlp:
            vid_candidates.extend(search_ytdlp_broll_candidates(yt_dlp, vq, per_query=4, max_per_channel=2))

    existing_man_p = harvest_dir / "harvest_manifest.json"
    prior_videos = []
    if args.append and existing_man_p.exists():
        try:
            prior_videos = json.loads(existing_man_p.read_text(encoding="utf-8")).get("videos", [])
        except Exception:
            prior_videos = []
    seen_v_urls = {str(x.get("source_url") or "") for x in prior_videos if x.get("source_url")}

    video_records = list(prior_videos)
    raw_v_dir = harvest_dir / "_raw_video_cache"
    for cand in vid_candidates:
        if len(video_records) >= args.max_videos:
            break
        u_key = str(cand.get("url") or cand.get("local_path") or "")
        if args.append and u_key and u_key in seen_v_urls and cand.get("source_type") != "curated_plan":
            continue
        idx = len(video_records) + 1
        out_name = cand.get("out_name") or f"vid_{idx:02d}.mp4"
        out_mp4 = harvest_dir / Path(out_name).name
        c_len = args.clip_len
        if cand.get("plan_start") is not None and cand.get("plan_end") is not None:
            c_len = max(2.0, min(14.0, float(cand["plan_end"]) - float(cand["plan_start"])))
        print(f"  [Video B-Roll {idx}] Evaluating '{str(cand.get('title'))[:55]}'...", flush=True)
        rec = download_and_sanitize_video_clip(
            cand, raw_v_dir, out_mp4, yt_dlp, ffmpeg, clip_len=c_len, clean_crop=args.clean_crop
        )
        if rec:
            video_records.append(rec)
            if u_key:
                seen_v_urls.add(u_key)

    if video_records:
        v_sheet = harvest_dir / "video_candidates_sheet.jpg"
        render_video_candidates_sheet(video_records, v_sheet)
        for r in video_records:
            r.pop("_preview_pils", None)
        print(f"[Video Harvester] Saved {len(video_records)} B-roll clip(s) + sheet -> {v_sheet}", flush=True)

    # 2. Harvest HD Photos & Press Articles
    photos, articles = [], []
    if args.photo_queries or args.news_queries:
        photos, articles = harvest_photos_and_articles(
            harvest_dir, args.photo_queries, args.news_queries, min_width=args.min_width, max_photos=args.max_photos
        )
        print(f"[Photo/Press Harvester] Saved {len(photos)} HD photo(s) & {len(articles)} verified article(s).", flush=True)

    if articles:
        (harvest_dir / "articles.json").write_text(json.dumps(articles, indent=2, ensure_ascii=False), encoding="utf-8")

    manifest = {
        "videos": video_records,
        "photos": photos,
        "articles_count": len(articles),
    }
    (harvest_dir / "harvest_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Harvest DONE] Manifest -> {harvest_dir / 'harvest_manifest.json'}", flush=True)


if __name__ == "__main__":
    main()

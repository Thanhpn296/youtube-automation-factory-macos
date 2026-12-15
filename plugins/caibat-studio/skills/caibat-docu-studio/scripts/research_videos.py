"""Online Source Video Researcher & Multi-Timestamp Visual Scout for caibat-docu-studio (v6.1).

Implements the mandatory Web Video Research Phase BEFORE cutting B-roll or editing scenes:
  1. Multi-source web discovery:
     - Bing Web Video Search (Playwright headless Chrome -> YouTube, VTV, VnExpress, Tuoi Tre, CafeF, Dan Tri...)
     - Targeted YouTube Documentary / TV News / Official Brand Search (yt-dlp flat search)
     - Vietnamese News RSS Embedded Video Scraper (.mp4 / youtube embeds inside press articles)
     - Wikimedia Commons Video API (CC documentary footage)
  2. Journalistic Provenance Classifier & Noise Filter:
     - Prioritizes Tier-1 TV/Press (VTV24, VTV Money, VTC, HTV, FBNC, CafeF, VnExpress, Shark Tank, Vietcetera)
       and Tier-2 Official Brand Channels (Official / Vietnam / Group / Corp)
     - Hard-blocks mukbang/eating challenges, home-cooking recipes ("cách làm", "tại nhà", "bếp nhà"),
       reaction, ASMR, karaoke, memes, Shorts, and competitor commentary channels (@cáibát5.0).
  3. Instant 3-Timestamp Visual Scouting (25% / 50% / 75% internal video frames) + Subtitle/Transcript Snippets:
     - Outputs `assets/broll/research_catalog.json`, `assets/broll/research_report.md`, and
       `assets/broll/research_preview_sheet.jpg` so the producer visually inspects real web videos
       and authors a curated `video_sources.json` plan before running `harvest_broll.py --plan`.

Usage:
  python research_videos.py <project_dir> --brands "Lotteria" "Jollibee" --queries "phóng sự gà rán Việt Nam" "cửa hàng Lotteria Việt Nam" [--top 12]
"""
import argparse
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image, ImageDraw, ImageFont

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except Exception:
    HAS_PLAYWRIGHT = False

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
}

BLOCKED_CHANNEL_KEYWORDS = (
    "cái bát",
    "caibat",
    "cai bat",
    "tiktok compilation",
    "karaoke",
    "reaction",
    "asmr",
    "mukbang",
    "bếp nhà",
    "nấu ăn ngon",
    "ẩm thực tại nhà",
)

BLOCKED_NOISE_KEYWORDS = (
    "#shorts",
    "shorts",
    "tiktok",
    "douyin",
    "meme",
    "parody",
    "karaoke",
    "livestream",
    "eating challenge",
    "thử thách ăn",
    "mukbang",
    "asmr",
    "cách làm ",
    "bí quyết làm ",
    "công thức làm ",
    "hướng dẫn làm ",
    "hướng dẫn nấu",
    "ngay tại nhà",
    "tại nhà ngon",
    "theo cách này ngon",
    "bếp nhà ",
    "vào bếp",
    "game ",
    "minecraft",
    "roblox",
)

TIER1_NEWS_MARKERS = (
    "vtv", "vtv24", "vtv money", "vtc", "htv", "thvl", "fbnc", "quốc hội tv",
    "truyền hình", "nhân dân", "vnexpress", "tuổi trẻ", "tuoitre", "thanh niên",
    "thanhnien", "dân trí", "dantri", "cafef", "cafebiz", "vietcetera", "shark tank",
    "forbes", "brandsvietnam", "vietstock", "kinh tế", "bản tin", "thời sự", "tin tức",
)

FIELD_DOCU_MARKERS = (
    "phóng sự", "nhà máy", "dây chuyền", "khai trương", "cửa hàng", "siêu thị",
    "thị trường", "doanh thu", "thương hiệu", "phỏng vấn", "ceo", "chủ tịch",
    "họp báo", "sản xuất", "chuỗi", "tvc", "quảng cáo", "official",
)


def http_get(url, timeout=8):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def extract_yt_id(url):
    m = re.search(r"(?:v=|youtu\.be/|youtube\.com/embed/)([A-Za-z0-9_-]{11})", str(url or ""))
    return m.group(1) if m else None


def parse_duration_str(s):
    if not s:
        return 0.0
    if isinstance(s, (int, float)):
        return float(s)
    s = str(s).strip()
    if re.match(r"^\d+(?:\.\d+)?$", s):
        return float(s)
    parts = [int(p) for p in re.findall(r"\d+", s)]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return float(parts[0]) if parts else 0.0


def is_noisy_candidate(title, channel, dur, url=""):
    low_t = (title or "").lower()
    low_c = (channel or "").lower()
    low_u = (url or "").lower()
    if any(d in low_u for d in ("facebook.com", "fb.watch", "instagram.com", "tiktok.com", "pinterest.com")):
        return True, "login_walled_social"
    if dur > 0 and (dur < 12 or dur > 1800):
        return True, "duration_out_of_bounds"
    for k in BLOCKED_CHANNEL_KEYWORDS:
        if k in low_c:
            return True, f"blocked_channel:{k}"
    for k in BLOCKED_NOISE_KEYWORDS:
        if k in low_t:
            return True, f"noise_title:{k}"
    return False, ""


def score_candidate(cand, brands, queries=None):
    title = (cand.get("title") or "").lower()
    chan = (cand.get("channel") or "").lower()
    url = (cand.get("url") or "").lower()
    brand_lows = [b.lower().strip() for b in (brands or []) if b.strip()]

    score = 10
    tier = "TIER_3_WEB_FOOTAGE"

    # Check Official Brand match
    is_brand_chan = (
        any(b in chan for b in brand_lows)
        and any(x in chan for x in ("vietnam", "việt nam", "official", "group", "corp", "channel", "tv"))
    ) or any(chan == b for b in brand_lows)
    is_news = any(m in chan or m in url for m in TIER1_NEWS_MARKERS)

    if is_news:
        tier = "TIER_1_TV_NEWS_PRESS"
        score += 42
    elif is_brand_chan:
        tier = "TIER_2_OFFICIAL_BRAND"
        score += 38
    elif any(b in chan for b in brand_lows):
        tier = "TIER_2_OFFICIAL_BRAND"
        score += 28

    brand_hits = sum(1 for b in brand_lows if b in title)
    score += brand_hits * 16

    # Topic relevance gate: prevent off-topic VTV news videos from outranking actual subject footage
    stop_toks = {"phóng", "sự", "cửa", "hàng", "việt", "nam", "tvc", "quảng", "cáo", "chuỗi", "thương", "hiệu", "video", "clip"}
    q_toks = set()
    for q in (queries or []):
        for tok in re.findall(r"[0-9a-zA-ZÀ-ỹ]{3,}", q.lower()):
            if tok not in stop_toks:
                q_toks.add(tok)
    tok_hits = sum(1 for t in q_toks if t in title)
    score += min(24, tok_hits * 5)
    if brand_hits == 0 and tok_hits < 2 and not is_brand_chan:
        score -= 48

    for fm in FIELD_DOCU_MARKERS:
        if fm in title:
            score += 6

    dur = float(cand.get("duration") or 0)
    if 20 <= dur <= 600:
        score += 8

    cand["tier"] = tier
    cand["score"] = score
    return cand


def select_diverse_top(candidates, top_n=22, max_per_channel=3):
    """Select top_n videos while ensuring query-bucket coverage and preventing 1 channel from monopolizing."""
    ordered = sorted(candidates, key=lambda x: (-x["score"], x["duration"]))
    selected = []
    seen_u = set()
    chan_counts = {}

    # Pass 1: pick best candidate from each distinct search query first (topic breadth)
    seen_q = set()
    for c in ordered:
        if len(selected) >= top_n:
            break
        q = c.get("query") or ""
        ch_key = (c.get("channel") or "").lower().strip()[:24]
        if q and q not in seen_q and c["score"] >= 25 and chan_counts.get(ch_key, 0) < max_per_channel:
            seen_q.add(q)
            seen_u.add(c["url"])
            chan_counts[ch_key] = chan_counts.get(ch_key, 0) + 1
            selected.append(c)

    # Pass 2: fill up to top_n respecting max_per_channel
    for c in ordered:
        if len(selected) >= top_n:
            break
        if c["url"] in seen_u:
            continue
        ch_key = (c.get("channel") or "").lower().strip()[:24]
        if chan_counts.get(ch_key, 0) >= max_per_channel:
            continue
        seen_u.add(c["url"])
        chan_counts[ch_key] = chan_counts.get(ch_key, 0) + 1
        selected.append(c)

    # Pass 3: if still short, backfill remaining highest-scoring items
    for c in ordered:
        if len(selected) >= top_n:
            break
        if c["url"] not in seen_u:
            seen_u.add(c["url"])
            selected.append(c)

    return selected


def scout_bing_web_videos(queries, per_query=8):
    """Search Bing Web Videos via headless Chrome to discover videos across YouTube + Vietnamese press sites."""
    if not HAS_PLAYWRIGHT:
        return []
    out = []
    seen = set()
    exe = None
    for cand_exe in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(cand_exe):
            exe = cand_exe
            break
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=exe, headless=True, args=["--no-sandbox"]) if exe else p.chromium.launch(headless=True)
            pg = b.new_page(viewport={"width": 1366, "height": 900})
            for q in queries[:14]:
                u = "https://www.bing.com/videos/search?" + urllib.parse.urlencode({"q": q, "mkt": "vi-VN"})
                try:
                    pg.goto(u, wait_until="domcontentloaded", timeout=15000)
                    pg.wait_for_timeout(1100)
                    cards = pg.evaluate("""() => {
                        const res = [];
                        document.querySelectorAll('[vrhm]').forEach(el => {
                            try {
                                const d = JSON.parse(el.getAttribute('vrhm'));
                                res.push({
                                    title: d.vt || el.innerText || '',
                                    url: d.murl || d.pgurl || '',
                                    pageUrl: d.pgurl || '',
                                    duration: d.du || '',
                                    channel: d.ch || d.pu || ''
                                });
                            } catch (e) {}
                        });
                        return res;
                    }""")
                    for c in cards[:per_query]:
                        vurl = (c.get("url") or c.get("pageUrl") or "").strip()
                        if not vurl or vurl in seen:
                            continue
                        seen.add(vurl)
                        yid = extract_yt_id(vurl)
                        if yid:
                            vurl = f"https://www.youtube.com/watch?v={yid}"
                        dur = parse_duration_str(c.get("duration"))
                        dom = urllib.parse.urlparse(vurl).netloc.lower().replace("www.", "")
                        chan = (c.get("channel") or dom or "Web Video").strip()
                        out.append({
                            "source": "bing_web_video",
                            "vid": yid or dom,
                            "url": vurl,
                            "duration": dur,
                            "channel": chan,
                            "title": re.sub(r"\s+", " ", c.get("title") or "").strip(),
                            "query": q,
                        })
                except Exception:
                    continue
            b.close()
    except Exception:
        pass
    return out


def scout_youtube_targeted(queries, per_query=5):
    out = []
    seen = set()

    def _one_q(q):
        loc = []
        try:
            r = subprocess.run(
                [
                    "yt-dlp",
                    "--flat-playlist",
                    "--print",
                    "%(id)s\t%(duration)s\t%(channel)s\t%(title)s",
                    f"ytsearch{per_query}:{q}",
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=22,
            )
            for line in (r.stdout or "").splitlines():
                parts = line.strip().split("\t")
                if len(parts) < 4:
                    continue
                vid, dur_s, chan, title = parts[0], parts[1], parts[2], parts[3]
                if not vid:
                    continue
                loc.append({
                    "source": "youtube_search",
                    "vid": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "duration": parse_duration_str(dur_s),
                    "channel": chan.strip() or "YouTube",
                    "title": title.strip(),
                    "query": q,
                })
        except Exception:
            pass
        return loc

    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_one_q, q) for q in queries]
        for f in as_completed(futs):
            for item in f.result():
                if item["url"] not in seen:
                    seen.add(item["url"])
                    out.append(item)
    return out


def scout_press_embedded_videos(queries):
    """Scan Bing News RSS Vietnamese press articles for direct .mp4 videos or YouTube reportage embeds."""
    out = []
    seen_u = set()
    for q in queries[:10]:
        rss_url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", "mkt": "vi-VN"})
        try:
            root = ET.fromstring(http_get(rss_url, timeout=10))
        except Exception:
            continue
        for it in root.findall(".//item")[:5]:
            link = it.findtext("link") or ""
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
            art_url = qs.get("url", [link])[0]
            title = (it.findtext("title") or "").strip()
            if not art_url or "youtube.com" in art_url:
                continue
            try:
                html = http_get(art_url, timeout=7).decode("utf-8", "ignore")
            except Exception:
                continue
            dom = urllib.parse.urlparse(art_url).netloc.lower().replace("www.", "")
            for mp4_m in re.findall(r'https?://[^"\'\s<>]+\.mp4(?:\?[^"\'\s<>]*)?', html, re.I):
                if any(bad in mp4_m.lower() for bad in ("ads", "banner", "doubleclick", "pixel")):
                    continue
                if mp4_m not in seen_u:
                    seen_u.add(mp4_m)
                    out.append({
                        "source": "press_article_mp4",
                        "vid": dom,
                        "url": mp4_m,
                        "articleUrl": art_url,
                        "duration": 45.0,
                        "channel": dom,
                        "title": title,
                        "query": q,
                    })
                    break
            for yt_m in re.findall(r'youtube\.com/embed/([A-Za-z0-9_-]{11})', html):
                yu = f"https://www.youtube.com/watch?v={yt_m}"
                if yu not in seen_u:
                    seen_u.add(yu)
                    out.append({
                        "source": "press_article_yt",
                        "vid": yt_m,
                        "url": yu,
                        "articleUrl": art_url,
                        "duration": 120.0,
                        "channel": dom,
                        "title": title,
                        "query": q,
                    })
    return out


def fetch_transcript_highlights(url, max_lines=8):
    """Fetch timestamped subtitle/auto-caption lines so the producer knows exact timestamps inside the video."""
    yid = extract_yt_id(url)
    if not yid:
        return []
    tmp_d = tempfile.mkdtemp(prefix="cb_sub_")
    lines_out = []
    try:
        subprocess.run(
            [
                "yt-dlp",
                "--skip-download",
                "--quiet",
                "--no-warnings",
                "--write-subs",
                "--write-auto-subs",
                "--sub-langs",
                "vi.*,vi,en.*",
                "--sub-format",
                "json3",
                "-o",
                os.path.join(tmp_d, "sub.%(ext)s"),
                url,
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=15,
        )
        jfiles = glob.glob(os.path.join(tmp_d, "*.json3"))
        if jfiles:
            data = json.load(open(jfiles[0], encoding="utf-8"))
            bucket = []
            cur_t = 0.0
            for ev in data.get("events", []):
                segs = ev.get("segs")
                if not segs:
                    continue
                txt = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
                if not txt:
                    continue
                t_sec = float(ev.get("tStartMs", 0)) / 1000.0
                if not bucket:
                    cur_t = t_sec
                bucket.append(txt)
                if len(" ".join(bucket)) >= 75:
                    mm, ss = int(cur_t // 60), int(cur_t % 60)
                    lines_out.append({"t": round(cur_t, 1), "stamp": f"{mm:02d}:{ss:02d}", "text": re.sub(r"\s+", " ", " ".join(bucket)).strip()})
                    bucket = []
                    if len(lines_out) >= max_lines:
                        break
    except Exception:
        pass
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)
    return lines_out


def fetch_3_preview_frames(cand):
    """Fetch 3 internal frames (~25%, ~50%, ~75% of video) via YouTube hq1/hq2/hq3 or FFmpeg quick probe."""
    yid = extract_yt_id(cand.get("url", ""))
    frames = []
    dur = float(cand.get("duration") or 60.0)
    ratios = (0.25, 0.50, 0.75)

    if yid:
        for idx, tag in enumerate(("hq1.jpg", "hq2.jpg", "hq3.jpg")):
            try:
                raw = http_get(f"https://i.ytimg.com/vi/{yid}/{tag}", timeout=6)
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                frames.append((round(dur * ratios[idx], 1), im))
            except Exception:
                pass
        if len(frames) == 3:
            return frames

    # Fallback for direct .mp4 press videos
    tmp_d = tempfile.mkdtemp(prefix="cb_prv_")
    try:
        for idx, r in enumerate(ratios):
            ts = max(1.0, round(dur * r, 1))
            out_jpg = os.path.join(tmp_d, f"p_{idx}.jpg")
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", cand["url"], "-frames:v", "1", out_jpg],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=12,
            )
            if os.path.exists(out_jpg):
                frames.append((ts, Image.open(out_jpg).convert("RGB").copy()))
    except Exception:
        pass
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)
    return frames


def build_scout_sheet_and_report(ranked, bdir):
    font_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runtime", "assets", "fonts", "BeVietnamPro-Bold.ttf")
    f_hdr = ImageFont.truetype(font_p, 14) if os.path.exists(font_p) else ImageFont.load_default()
    f_tag = ImageFont.truetype(font_p, 12) if os.path.exists(font_p) else ImageFont.load_default()

    cw, ch = 400, 225
    row_h = ch + 38
    sheet = Image.new("RGB", (cw * 3 + 28, max(80, row_h * len(ranked) + 16)), (12, 15, 24))
    dr = ImageDraw.Draw(sheet)

    tier_color = {
        "TIER_1_TV_NEWS_PRESS": (56, 189, 248),
        "TIER_2_OFFICIAL_BRAND": (74, 222, 128),
        "TIER_3_WEB_FOOTAGE": (250, 204, 21),
    }

    for i, c in enumerate(ranked):
        y = 8 + i * row_h
        frames = c.get("_frames") or []
        for fi in range(3):
            x = 8 + fi * (cw + 6)
            if fi < len(frames):
                ts, im = frames[fi]
                sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + 30))
                dr.rectangle([x, y + 30, x + 106, y + 52], fill=(0, 0, 0))
                dr.text((x + 8, y + 33), f"~{ts:.0f}s ({(fi+1)*25}%)", fill=(255, 212, 0), font=f_tag)
        dr.rectangle([8, y, cw * 3 + 20, y + 28], fill=(22, 28, 42))
        col = tier_color.get(c["tier"], (255, 255, 255))
        hdr = f"[{c['scout_id']}] {c['tier']} (score={c['score']} | {int(c['duration'])}s) · Nguồn: {c['channel'][:24]} · {c['title'][:55]}"
        dr.text((14, y + 5), hdr, fill=col, font=f_hdr)

    sheet_p = os.path.join(bdir, "research_preview_sheet.jpg")
    sheet.save(sheet_p, quality=88)

    # Write Markdown Dossier with ready-to-use video_sources.json template
    md = [
        "# Hồ Sơ Nghiên Cứu Video Nguồn Trên Mạng (`research_report.md`)",
        "",
        f"- Tổng số nguồn video sạch đã xếp hạng: **{len(ranked)}**",
        f"- Bảng soi mắt 3 mốc thời gian (`25% | 50% | 75%`): `assets/broll/research_preview_sheet.jpg`",
        "",
        "## Danh Sách Nguồn Video Đề Xuất Đưa Vào `video_sources.json`",
        "",
    ]
    for c in ranked:
        md.append(f"### `{c['scout_id']}` · [{c['tier']}] {c['title']}")
        md.append(f"- **Kênh / Tờ báo:** `{c['channel']}` (`sourceTag`: `\"Nguồn: {c['channel'][:28]}\"`)")
        md.append(f"- **URL gốc:** {c['url']} · **Thời lượng:** `{int(c['duration'])}s` · **Điểm tin cậy:** `{c['score']}`")
        if c.get("articleUrl"):
            md.append(f"- **Bài báo nhúng video:** {c['articleUrl']}")
        if c.get("transcript_highlights"):
            md.append("- **Mốc lời thoại / phụ đề trong video gốc:**")
            for tl in c["transcript_highlights"][:5]:
                md.append(f"  - `[{tl['stamp']}] (t={tl['t']}s)`: {tl['text']}")
        md.append("")

    rep_p = os.path.join(bdir, "research_report.md")
    open(rep_p, "w", encoding="utf-8").write("\n".join(md))
    return sheet_p, rep_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--brands", nargs="*", default=[])
    ap.add_argument("--queries", nargs="+", required=True)
    ap.add_argument("--top", type=int, default=22)
    ap.add_argument("--max-per-channel", type=int, default=3)
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    bdir = os.path.join(proj, "assets", "broll")
    os.makedirs(bdir, exist_ok=True)

    # Expand queries automatically with journalistic TV/press & official brand intents
    expanded_q = list(a.queries)
    for br in a.brands:
        for suffix in ("phóng sự truyền hình", "cửa hàng nhà máy Việt Nam"):
            q_cand = f"{br} {suffix}"
            if q_cand not in expanded_q:
                expanded_q.append(q_cand)

    print(f">>> [Phase 2A: Web Video Source Research v6.3] brands={a.brands} | queries={len(expanded_q)} | top={a.top}", flush=True)
    raw_pool = []
    raw_pool.extend(scout_bing_web_videos(a.queries, per_query=8))
    raw_pool.extend(scout_youtube_targeted(expanded_q, per_query=6))
    raw_pool.extend(scout_press_embedded_videos(a.queries))

    dedup = {}
    rejected_noise = 0
    for c in raw_pool:
        u = c.get("url", "")
        if not u or u in dedup:
            continue
        noisy, _ = is_noisy_candidate(c.get("title"), c.get("channel"), float(c.get("duration") or 0), u)
        if noisy:
            rejected_noise += 1
            continue
        dedup[u] = score_candidate(c, a.brands, queries=a.queries)

    ranked = select_diverse_top(list(dedup.values()), top_n=a.top, max_per_channel=a.max_per_channel)
    for idx, c in enumerate(ranked, 1):
        c["scout_id"] = f"VID_{idx:02d}"

    print(f"  discovered={len(raw_pool)} | filtered_noise={rejected_noise} | top_curated={len(ranked)}", flush=True)

    # Fetch 3 preview frames + transcript highlights in parallel for top ranked videos
    def _enrich(c):
        c["_frames"] = fetch_3_preview_frames(c)
        c["transcript_highlights"] = fetch_transcript_highlights(c["url"], max_lines=6)
        return c

    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(_enrich, ranked))

    for c in ranked:
        n_sub = len(c.get("transcript_highlights") or [])
        print(f"  * [{c['scout_id']}] {c['tier']:<22s} (score={c['score']:2d}, {int(c['duration']):3d}s, subs={n_sub}) [{c['channel'][:22]}] {c['title'][:52]}", flush=True)

    cat_clean = [{k: v for k, v in c.items() if not k.startswith("_")} for c in ranked]
    cat_p = os.path.join(bdir, "research_catalog.json")
    json.dump(cat_clean, open(cat_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    sheet_p, rep_p = build_scout_sheet_and_report(ranked, bdir)
    print(f"Saved Web Video Research Dossier:\n  - {cat_p}\n  - {rep_p}\n  - {sheet_p}", flush=True)


if __name__ == "__main__":
    main()

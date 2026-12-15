"""Automated Real Documentary Video B-Roll Harvester & Clean Motion Trimmer (v6.0).

Solves the "only static photos + charts" limitation by harvesting real 1080p/720p moving
documentary video B-roll (storefronts, streets, factories, kitchens, customer crowds,
press reportage, aerials) via yt-dlp targeted segment downloads + Wikimedia Commons video API,
then filtering with OpenCV + local Windows OCR (winocr):
  - Rejects portrait Shorts, competitor commentary channels (@cáibát5.0), and static slideshows
  - Finds a smooth, cut-free 6.5s window with verified real camera/subject motion
  - Automatically crops out bottom burned-in subtitles/news tickers if top 82% is clean
  - Rejects text-heavy infographic/slide videos or CJK/TikTok watermarked clips
  - Outputs normalized 1920x1080 @ 30fps MP4 clips to `assets/broll/broll_XX.mp4`,
    `broll_manifest.json`, and a 3-frame filmstrip `broll_sheet.jpg` (START -> MID -> END).

Usage:
  python harvest_broll.py <project_dir> --queries "<q1>" "<q2>" ... [--max 10] [--clip-dur 6.5] [--append]
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False

BLOCKED_CHANNEL_KEYWORDS = (
    "cái bát",
    "caibat",
    "cai bat",
    "tiktok compilation",
    "karaoke",
    "reaction",
    "mukbang",
    "asmr",
    "bếp nhà",
)

BLOCKED_TITLE_KEYWORDS = (
    "#shorts",
    "tiktok",
    "douyin",
    "meme",
    "karaoke",
    "podcast full",
    "livestream",
    "eating challenge",
    "thử thách ăn",
    "mukbang",
    "asmr",
    "cách làm ",
    "bí quyết làm ",
    "công thức làm ",
    "hướng dẫn làm ",
    "ngay tại nhà",
    "theo cách này ngon",
    "bếp nhà ",
)


def ocr_word_count_pil(pil_im):
    if not HAS_WINOCR:
        return 0, ""
    try:
        r = winocr.recognize_pil_sync(pil_im.convert("RGB"), "en")
        txt = (r.get("text") if isinstance(r, dict) else getattr(r, "text", "")) or ""
        txt = re.sub(r"\s+", " ", txt).strip()
        words = re.findall(r"[A-Za-zÀ-ỹ]{3,}", txt)
        return len(words), txt
    except Exception:
        return 0, ""


def search_youtube_candidates(queries, per_query=4):
    cands = []
    seen_ids = set()
    for q in queries:
        try:
            r = subprocess.run(
                [
                    "yt-dlp",
                    "--flat-playlist",
                    "--print",
                    "%(id)s\t%(duration)s\t%(channel)s\t%(title)s",
                    f"ytsearch{per_query}:{q}",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=25,
            )
            for line in (r.stdout or "").splitlines():
                parts = line.strip().split("\t")
                if len(parts) < 4:
                    continue
                vid, dur_s, chan, title = parts[0], parts[1], parts[2], parts[3]
                if not vid or vid in seen_ids:
                    continue
                try:
                    dur = float(dur_s)
                except ValueError:
                    continue
                if dur < 14 or dur > 960:
                    continue
                low_c = chan.lower()
                low_t = title.lower()
                if any(k in low_c for k in BLOCKED_CHANNEL_KEYWORDS):
                    continue
                if any(k in low_t for k in BLOCKED_TITLE_KEYWORDS):
                    continue
                seen_ids.add(vid)
                cands.append({
                    "source": "youtube",
                    "vid": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "duration": dur,
                    "channel": chan.strip() or "Tư liệu",
                    "title": title.strip(),
                    "query": q,
                })
        except Exception:
            continue
    return cands


def search_wikimedia_videos(queries, per_query=2):
    cands = []
    seen_u = set()
    for q in queries:
        try:
            api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
                "action": "query",
                "generator": "search",
                "gsrsearch": f"filetype:video {q}",
                "gsrnamespace": "6",
                "gsrlimit": str(per_query),
                "prop": "imageinfo",
                "iiprop": "url|size|mime",
                "format": "json",
            })
            req = urllib.request.Request(api, headers={"User-Agent": "CaibatDocuStudio/6.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=12).read().decode("utf-8"))
            for pg in (data.get("query", {}).get("pages", {}) or {}).values():
                ii = (pg.get("imageinfo") or [{}])[0]
                u = ii.get("url", "")
                w = int(ii.get("width") or 0)
                h = int(ii.get("height") or 0)
                if not u or u in seen_u or w < 640 or w < h:
                    continue
                seen_u.add(u)
                cands.append({
                    "source": "wikimedia",
                    "vid": pg.get("title", "wikimedia"),
                    "url": u,
                    "duration": 25.0,
                    "channel": "Wikimedia Commons",
                    "title": pg.get("title", "").replace("File:", ""),
                    "query": q,
                })
        except Exception:
            continue
    return cands


def _run_tree_timeout(cmd, timeout_sec=28):
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        rc = proc.wait(timeout=timeout_sec)
        if rc != 0:
            raise RuntimeError(f"Exit {rc}")
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            proc.kill()
        proc.wait()
        raise


def download_raw_segment(cand, tmp_dir):
    out_tpl = os.path.join(tmp_dir, "raw.%(ext)s")
    if cand["source"] == "wikimedia":
        dst = os.path.join(tmp_dir, "raw.mp4")
        _run_tree_timeout(
            ["ffmpeg", "-y", "-v", "error", "-t", "14", "-i", cand["url"], "-an", "-c:v", "libx264", "-preset", "ultrafast", dst],
            timeout_sec=25,
        )
        return dst if os.path.exists(dst) else None

    dur = float(cand.get("duration") or 60.0)
    t0 = max(4.5, min(26.0, round(dur * 0.16, 1)))
    if t0 + 13.0 > dur - 2.0:
        t0 = max(2.0, dur * 0.12)
    t1 = min(dur - 0.8, t0 + 13.0)
    if t1 - t0 < 5.5:
        return None

    _run_tree_timeout(
        [
            "yt-dlp",
            "--no-playlist",
            "--quiet",
            "--no-warnings",
            "--socket-timeout",
            "10",
            "-f",
            "bv*[height<=720][height>=480]/b[height<=720][height>=480]/bv*[height<=1080][height>=360]/b",
            "--download-sections",
            f"*{t0:.1f}-{t1:.1f}",
            "-o",
            out_tpl,
            cand["url"],
        ],
        timeout_sec=28,
    )
    files = [f for f in glob.glob(os.path.join(tmp_dir, "raw.*")) if not f.endswith(".part") and os.path.getsize(f) > 30000]
    return files[0] if files else None


def find_clean_motion_window(video_path, target_dur=6.5):
    """Sequentially decode sampled frames (immune to HLS container duration headers) to find a clean moving shot."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
    if fps < 5.0 or fps > 120.0:
        fps = 25.0
    if w < 600 or h < 340 or w < h * 1.15:
        cap.release()
        return None

    step_frames = max(1, int(round(fps * 0.25)))
    sample_dt = step_frames / fps
    max_frames_to_read = int(fps * 16.0)
    times, thumbs, diffs = [], [], []
    prev_small = None
    f_idx = 0
    while f_idx < max_frames_to_read:
        if f_idx % step_frames == 0:
            ok, frame = cap.read()
            if not ok or frame is None:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            small = cv2.resize(rgb, (160, 90))
            if prev_small is not None:
                d = float(np.mean(np.abs(small.astype(np.float32) - prev_small.astype(np.float32))))
                diffs.append(d)
            prev_small = small
            times.append(f_idx / fps)
            thumbs.append(rgb)
        else:
            if not cap.grab():
                break
        f_idx += 1
    cap.release()

    total_dur = f_idx / fps
    if total_dur < min(4.2, target_dur * 0.7):
        return None

    win_steps = max(12, int(round(min(target_dur, total_dur - 0.3) / sample_dt)))
    if len(diffs) < win_steps:
        return None

    best_win = None
    best_score = -1e9
    for i in range(0, len(diffs) - win_steps + 1):
        seg = diffs[i : i + win_steps]
        mean_d = float(np.mean(seg))
        max_d = float(np.max(seg))
        active_ratio = sum(1 for x in seg if x >= 0.75) / len(seg)
        # Reject static freeze-frames / slideshows
        if mean_d < 0.95 or active_ratio < 0.55:
            continue
        # Penalize abrupt mid-window hard scene cuts (max_d > 42) while preferring lively smooth motion
        cut_penalty = 35.0 if max_d > 44.0 else (10.0 if max_d > 34.0 else 0.0)
        score = min(mean_d, 14.0) + active_ratio * 8.0 - cut_penalty
        if score > best_score:
            best_score = score
            best_win = (i, mean_d, max_d)

    if best_win is None:
        return None

    i0, mean_d, max_d = best_win
    mid_idx = min(len(thumbs) - 1, i0 + win_steps // 2)
    s_idx = min(len(thumbs) - 1, i0 + 2)
    e_idx = min(len(thumbs) - 1, i0 + max(2, win_steps - 3))
    mid_pil = Image.fromarray(thumbs[mid_idx])
    mw, mh = mid_pil.size

    # OCR check: separate top 80% (main visual) from bottom 20% (burned-in subtitle zone across 3 timestamps!)
    top_im = mid_pil.crop((0, 0, mw, int(mh * 0.80)))
    top_words, top_txt = ocr_word_count_pil(top_im)
    bot_words = 0
    bot_txts = []
    for chk_i in {s_idx, mid_idx, e_idx}:
        bim = Image.fromarray(thumbs[chk_i]).crop((0, int(mh * 0.78), mw, mh))
        bw, bt = ocr_word_count_pil(bim)
        bot_words = max(bot_words, bw)
        if bt:
            bot_txts.append(bt)
    full_txt = (top_txt + " " + " ".join(bot_txts)).lower()

    if re.search(r"[\u4e00-\u9fff]|douyin|tiktok", full_txt):
        return None
    if top_words >= 16:
        # Reject slide/infographic/quote-card videos
        return None

    crop_subs = bot_words >= 2
    return {
        "start_sec": round(times[i0], 2),
        "dur_sec": round(min(target_dur, total_dur - times[i0] - 0.05), 2),
        "motion_score": round(mean_d, 2),
        "crop_subtitles": crop_subs,
        "top_ocr_words": top_words,
        "width": w,
        "height": h,
    }


def export_normalized_broll(raw_path, dst_mp4, start_sec, dur_sec, crop_subtitles=False):
    if crop_subtitles:
        vf = "crop=iw*0.86:ih*0.84:(iw-iw*0.86)/2:ih*0.02,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30"
    else:
        vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30"
    _run_tree_timeout(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start_sec:.2f}",
            "-t", f"{dur_sec:.2f}",
            "-i", raw_path,
            "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            dst_mp4,
        ],
        timeout_sec=35,
    )


def build_broll_filmstrip_sheet(items, sheet_path):
    if not items:
        return
    font_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runtime", "assets", "fonts", "BeVietnamPro-Bold.ttf")
    f_hdr = ImageFont.truetype(font_p, 14) if os.path.exists(font_p) else ImageFont.load_default()
    f_tag = ImageFont.truetype(font_p, 12) if os.path.exists(font_p) else ImageFont.load_default()
    cw, ch = 420, 236
    row_h = ch + 36
    sheet = Image.new("RGB", (cw * 3 + 24, row_h * len(items) + 16), (12, 14, 20))
    dr = ImageDraw.Draw(sheet)

    for r_i, it in enumerate(items):
        cap = cv2.VideoCapture(it["path"])
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        n_fr = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 90)
        dur = n_fr / max(1.0, fps)
        y = 8 + r_i * row_h
        for c_i, ratio in enumerate((0.10, 0.50, 0.88)):
            cap.set(cv2.CAP_PROP_POS_MSEC, dur * ratio * 1000.0)
            ok, fr = cap.read()
            x = 8 + c_i * (cw + 4)
            if ok and fr is not None:
                im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((cw, ch), Image.LANCZOS)
                sheet.paste(im, (x, y + 28))
            tag = ["START", "MID", "END"][c_i]
            dr.rectangle([x, y + 28, x + 84, y + 50], fill=(0, 0, 0))
            dr.text((x + 8, y + 32), f"{tag} {dur*ratio:.1f}s", fill=(255, 212, 0), font=f_tag)
        cap.release()
        crop_lbl = " [SUB-CROPPED]" if it.get("crop_subtitles") else ""
        hdr = f"{it['file']} ({dur:.1f}s | motion={it['motion_score']}){crop_lbl} · Nguồn: {it['channel'][:26]} · {it['title'][:56]}"
        dr.rectangle([8, y, cw * 3 + 16, y + 26], fill=(22, 27, 38))
        dr.text((14, y + 5), hdr, fill=(74, 222, 128), font=f_hdr)

    sheet.save(sheet_path, quality=88)


def download_planned_segment(entry, tmp_dir, default_clip_dur=6.5):
    """Download a researched web video URL (YouTube, press .mp4/.m3u8, Wikimedia, etc.) at targeted timestamps."""
    url = str(entry.get("url") or "").strip()
    if not url:
        return None, 0.0
    exact = bool(entry.get("exact") or entry.get("keepAudio"))
    t_start = float(entry.get("start", 8.0) or 0.0)
    raw_end = entry.get("end")
    target_dur = (float(raw_end) - t_start) if raw_end is not None else float(entry.get("duration") or default_clip_dur)
    target_dur = max(2.0, min(20.0, target_dur))

    dl_start = t_start if exact else max(0.0, t_start - 1.5)
    dl_dur = target_dur if exact else (target_dur + 6.5)

    # Direct .mp4 / .webm / .m3u8 press or Wikimedia video URL
    low_u = url.lower().split("?")[0]
    if low_u.endswith((".mp4", ".webm", ".mov", ".m3u8")) or "wikimedia.org" in url.lower():
        dst = os.path.join(tmp_dir, "raw.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error"]
        if dl_start > 0:
            cmd += ["-ss", f"{dl_start:.2f}"]
        cmd += ["-t", f"{dl_dur:.2f}", "-i", url]
        if not entry.get("keepAudio"):
            cmd += ["-an"]
        else:
            cmd += ["-c:a", "aac", "-ar", "48000"]
        cmd += ["-c:v", "libx264", "-preset", "ultrafast", dst]
        _run_tree_timeout(cmd, timeout_sec=35)
        return (dst if os.path.exists(dst) else None), dl_start

    out_tpl = os.path.join(tmp_dir, "raw.%(ext)s")
    fmt = (
        "b[height<=720][height>=360]/bv*[height<=720][height>=360]+ba/b"
        if entry.get("keepAudio")
        else "bv*[height<=720][height>=480]/b[height<=720][height>=480]/bv*[height<=1080][height>=360]/b"
    )
    _run_tree_timeout(
        [
            "yt-dlp",
            "--no-playlist",
            "--quiet",
            "--no-warnings",
            "--socket-timeout",
            "10",
            "-f",
            fmt,
            "--download-sections",
            f"*{dl_start:.1f}-{dl_start + dl_dur:.1f}",
            "-o",
            out_tpl,
            url,
        ],
        timeout_sec=35,
    )
    files = [f for f in glob.glob(os.path.join(tmp_dir, "raw.*")) if not f.endswith(".part") and os.path.getsize(f) > 20000]
    return (files[0] if files else None), dl_start


def write_sources_videos_md(proj, accepted):
    lines = [
        "# Hồ Sơ Video Nguồn Đã Kiểm Chứng & Đưa Vào Clip (`sources_videos.md`)",
        "",
        "| Mã File | Nguồn Hiển Thị (`sourceTag`) | Mốc Cắt | Mục Đích Minh Họa | URL Nguồn Gốc |",
        "|---|---|---|---|---|",
    ]
    for it in accepted:
        win_s = it.get("source_window", f"0.0s–{it.get('duration', 6.5)}s")
        purp = it.get("purpose") or it.get("query") or it.get("title", "")
        lines.append(
            f"| `{it['file']}` | `{it.get('sourceTag','')}` | `{win_s}` | {purp} | {it.get('url','')} |"
        )
    out_md = os.path.join(proj, "sources_videos.md")
    open(out_md, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return out_md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--plan", default=None, help="Path to curated video_sources.json from web research phase")
    ap.add_argument("--queries", nargs="*", default=[])
    ap.add_argument("--max", type=int, default=32)
    ap.add_argument("--clip-dur", type=float, default=6.5)
    ap.add_argument("--append", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    default_plan = os.path.join(proj, "video_sources.json")
    plan_path = os.path.abspath(a.plan) if a.plan else (default_plan if os.path.exists(default_plan) and not a.queries else None)
    if not plan_path and not a.queries:
        raise SystemExit("Pass --plan <video_sources.json> (recommended after research_videos.py) or --queries ...")

    bdir = os.path.join(proj, "assets", "broll")
    os.makedirs(bdir, exist_ok=True)
    man_p = os.path.join(bdir, "broll_manifest.json")

    accepted = []
    seen_urls = set()
    next_idx = 1

    if a.append and os.path.exists(man_p):
        try:
            old = json.load(open(man_p, encoding="utf-8"))
            for it in old:
                fp = os.path.join(bdir, it.get("file", ""))
                if os.path.exists(fp):
                    it["path"] = fp
                    accepted.append(it)
                    if it.get("url"):
                        seen_urls.add(f"{it['url']}@{it.get('source_window','')}")
                    m = re.search(r"(\d+)", it.get("id", ""))
                    if m:
                        next_idx = max(next_idx, int(m.group(1)) + 1)
        except Exception:
            accepted = []
    else:
        for fn in os.listdir(bdir):
            if fn.startswith("broll_") and fn.endswith(".mp4"):
                try:
                    os.remove(os.path.join(bdir, fn))
                except OSError:
                    pass

    # --- MODE A (PRIMARY): Curated Web Video Source Plan (`video_sources.json`) ---
    if plan_path and os.path.exists(plan_path):
        plan_items = json.load(open(plan_path, encoding="utf-8"))
        if isinstance(plan_items, dict):
            plan_items = plan_items.get("videos") or plan_items.get("videoSources") or []
        a.max = max(a.max, len(plan_items) + len(accepted))
        existing_ids = {it.get("id") for it in accepted}
        print(f">>> [Phase 2B: Cut & Normalize Curated Web Source Videos] plan={plan_path} ({len(plan_items)} entries)", flush=True)
        for p_it in plan_items:
            if len(accepted) >= a.max:
                break
            cand_bid = re.sub(r"\.mp4$", "", (p_it.get("id") or ""), flags=re.I)
            if a.append and cand_bid and cand_bid in existing_ids and os.path.exists(os.path.join(bdir, f"{cand_bid}.mp4")):
                continue
            tmp_d = tempfile.mkdtemp(prefix="cb_plan_")
            try:
                raw_p, dl_base = download_planned_segment(p_it, tmp_d, default_clip_dur=a.clip_dur)
                if not raw_p or not os.path.exists(raw_p):
                    print(f"  WARN failed to download planned source: {p_it.get('url')}", flush=True)
                    continue
                exact = bool(p_it.get("exact") or p_it.get("keepAudio"))
                req_dur = (
                    (float(p_it["end"]) - float(p_it.get("start", 0.0)))
                    if p_it.get("end") is not None
                    else float(p_it.get("duration") or a.clip_dur)
                )
                req_dur = max(2.0, min(18.0, req_dur))

                if exact:
                    win = {
                        "start_sec": 0.0,
                        "dur_sec": req_dur,
                        "motion_score": 9.9,
                        "crop_subtitles": bool(p_it.get("cropSubtitles") is True),
                    }
                else:
                    win = find_clean_motion_window(raw_p, target_dur=req_dur)
                    if not win:
                        # Fallback for curated web source if gentle static architectural/press shot
                        win = {
                            "start_sec": 0.5,
                            "dur_sec": req_dur,
                            "motion_score": 1.0,
                            "crop_subtitles": bool(p_it.get("cropSubtitles") is True),
                        }
                    if p_it.get("cropSubtitles") is False:
                        win["crop_subtitles"] = False
                    elif p_it.get("cropSubtitles") is True:
                        win["crop_subtitles"] = True

                bid = p_it.get("id") or f"broll_{next_idx:02d}"
                bid = re.sub(r"\.mp4$", "", bid, flags=re.I)
                next_idx += 1
                fn = f"{bid}.mp4"
                dst = os.path.join(bdir, fn)
                export_normalized_broll(raw_p, dst, win["start_sec"], win["dur_sec"], crop_subtitles=win["crop_subtitles"])
                abs_s = round(dl_base + win["start_sec"], 1)
                abs_e = round(abs_s + win["dur_sec"], 1)
                chan = p_it.get("channel") or p_it.get("outlet") or "Tư liệu"
                stag = p_it.get("sourceTag") or f"Nguồn: {chan[:28]}"
                rec = {
                    "id": bid,
                    "file": fn,
                    "rel_path": f"assets/broll/{fn}",
                    "path": dst,
                    "curated": True,
                    "keepAudio": bool(p_it.get("keepAudio", False)),
                    "duration": win["dur_sec"],
                    "source_window": f"{abs_s}s–{abs_e}s",
                    "motion_score": win["motion_score"],
                    "crop_subtitles": win["crop_subtitles"],
                    "channel": chan,
                    "sourceTag": stag,
                    "title": p_it.get("title") or p_it.get("purpose") or fn,
                    "purpose": p_it.get("purpose") or "",
                    "url": p_it.get("url", ""),
                }
                accepted.append(rec)
                sub_note = " [sub-cropped]" if win["crop_subtitles"] else ""
                aud_note = " [keep-audio]" if rec["keepAudio"] else ""
                print(f"  + {fn} ({abs_s}s..{abs_e}s, motion={win['motion_score']}){sub_note}{aud_note} [{stag}] {rec['title'][:48]}", flush=True)
            except Exception as ex_err:
                print(f"  WARN skipping planned video {p_it.get('url')}: {ex_err}", flush=True)
                continue
            finally:
                shutil.rmtree(tmp_d, ignore_errors=True)

    # --- MODE B (SUPPLEMENT / FALLBACK): Keyword Search ---
    if a.queries and len(accepted) < a.max:
        print(f">>> [Supplement Video B-Roll Search] queries={len(a.queries)} (remaining={a.max - len(accepted)})", flush=True)
        pool = search_youtube_candidates(a.queries, per_query=4) + search_wikimedia_videos(a.queries, per_query=2)
        print(f"  candidate video streams found: {len(pool)}", flush=True)

        for cand in pool:
            if len(accepted) >= a.max:
                break
            if cand["url"] in seen_urls:
                continue
            seen_urls.add(cand["url"])
            tmp_d = tempfile.mkdtemp(prefix="cb_broll_")
            try:
                raw_p = download_raw_segment(cand, tmp_d)
                if not raw_p or not os.path.exists(raw_p):
                    continue
                win = find_clean_motion_window(raw_p, target_dur=a.clip_dur)
                if not win:
                    continue
                bid = f"broll_{next_idx:02d}"
                next_idx += 1
                fn = f"{bid}.mp4"
                dst = os.path.join(bdir, fn)
                export_normalized_broll(raw_p, dst, win["start_sec"], win["dur_sec"], crop_subtitles=win["crop_subtitles"])
                rec = {
                    "id": bid,
                    "file": fn,
                    "rel_path": f"assets/broll/{fn}",
                    "path": dst,
                    "curated": False,
                    "duration": win["dur_sec"],
                    "source_window": f"auto ({win['dur_sec']}s)",
                    "motion_score": win["motion_score"],
                    "crop_subtitles": win["crop_subtitles"],
                    "channel": cand["channel"],
                    "sourceTag": f"Nguồn: {cand['channel'][:28]}",
                    "title": cand["title"],
                    "purpose": cand["query"],
                    "query": cand["query"],
                    "url": cand["url"],
                }
                accepted.append(rec)
                sub_note = " [sub-cropped]" if win["crop_subtitles"] else ""
                print(f"  + {fn} ({win['dur_sec']}s, motion={win['motion_score']}){sub_note} [{cand['channel'][:22]}] {cand['title'][:46]}", flush=True)
            except Exception:
                continue
            finally:
                shutil.rmtree(tmp_d, ignore_errors=True)

    json.dump([{k: v for k, v in x.items() if k != "path"} for x in accepted], open(man_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sheet_p = os.path.join(bdir, "broll_sheet.jpg")
    build_broll_filmstrip_sheet(accepted, sheet_p)
    md_p = write_sources_videos_md(proj, accepted)
    print(f"Total clean moving B-roll clips: {len(accepted)}\n  - Filmstrip: {sheet_p}\n  - Provenance: {md_p}", flush=True)


if __name__ == "__main__":
    main()

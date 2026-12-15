"""High-Speed CDP Deterministic Vertical-9:16 Reels Renderer (`1080x1920 @ 30fps`) with Checkpoints."""
import argparse
import base64
import io
import json
import math
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent


def launch_browser(p):
    for exe in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(
                executable_path=exe,
                headless=True,
                args=["--no-sandbox", "--allow-file-access-from-files", "--force-color-profile=srgb", "--hide-scrollbars"],
            )
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def sync_data_and_clips(proj: Path):
    (proj / "runtime").mkdir(parents=True, exist_ok=True)
    for fn in ("style.css", "draw_kit.js", "scenes.js", "engine.js"):
        src = SKILL_DIR / "runtime" / fn
        if src.exists():
            shutil.copy2(src, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        src = SKILL_DIR / "runtime" / fn
        if src.exists():
            shutil.copy2(src, proj / fn)
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))
    (proj / "episode_data.js").write_text("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "prepare_clips.py"), str(proj)], check=True)


def _is_valid_mp4(p: Path) -> bool:
    if not p.exists() or p.stat().st_size < 4096:
        return False
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)], capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def cmd_auto_qc(proj: Path, every: float, fmt: dict):
    sync_data_and_clips(proj)
    qd = proj / "qc"
    qd.mkdir(parents=True, exist_ok=True)
    is_vert = fmt["height"] > fmt["width"]
    cw, ch = (360, 640) if is_vert else (640, 360)
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=15000)
        dur = float(pg.evaluate("window.__duration"))
        times = [round(i * every + 0.25, 2) for i in range(int(dur / every) + 1) if i * every + 0.25 < dur]
        for s_idx in range(0, len(times), 9):
            chunk = times[s_idx : s_idx + 9]
            sheet = Image.new("RGB", (cw * 3, ch * max(1, math.ceil(len(chunk) / 3))), (18, 18, 22))
            draw = ImageDraw.Draw(sheet)
            for i, t in enumerate(chunk):
                pg.evaluate("t => window.setTime(t)", t)
                im = Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=85))).convert("RGB").resize((cw, ch), Image.LANCZOS)
                x, y = (i % 3) * cw, (i // 3) * ch
                sheet.paste(im, (x, y))
                draw.rectangle([x, y, x + 110, y + 28], fill=(0, 0, 0))
                draw.text((x + 8, y + 6), f"{t:.1f}s", fill=(247, 223, 75))
            out_p = qd / f"auto_{(s_idx // 9) + 1:02d}.jpg"
            sheet.save(out_p, quality=88)
            print(out_p)
        b.close()


def cmd_thumb(proj: Path, fmt: dict):
    sync_data_and_clips(proj)
    (proj / "out").mkdir(parents=True, exist_ok=True)
    out_p = proj / "out" / f"{proj.name}_thumb.jpg"
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "thumb.html").as_posix())
        pg.wait_for_function("window.__thumbReady === true", timeout=10000)
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(out_p), type="jpeg", quality=95)
        b.close()
    print(out_p)


def _render_segment_worker(args_tuple):
    proj_str, seg_idx, f_start, f_end, fps, w, h, crf, seg_mp4_str, ep_mtime = args_tuple
    seg_mp4 = Path(seg_mp4_str)
    if _is_valid_mp4(seg_mp4) and seg_mp4.stat().st_mtime >= ep_mtime:
        return seg_idx, seg_mp4_str, True

    tmp_mp4 = seg_mp4.with_suffix(".tmp.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
        "-preset", "fast", "-crf", str(crf), "-threads", "1",
        "-pix_fmt", "yuv420p", "-color_range", "tv", "-movflags", "+faststart",
        str(tmp_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto("file:///" + (Path(proj_str) / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=20000)
        cdp = pg.context.new_cdp_session(pg)
        for f in range(f_start, f_end):
            pg.evaluate("t => window.setTime(t)", f / float(fps))
            res = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 92, "optimizeForSpeed": True})
            proc.stdin.write(base64.b64decode(res["data"]))
        b.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Segment {seg_idx} ffmpeg exited with {rc}")
    os.replace(tmp_mp4, seg_mp4)
    return seg_idx, seg_mp4_str, False


def cmd_video(proj: Path, workers: int, fmt: dict, force: bool = False):
    audit_p = proj / "qc" / "audit_status.json"
    if not audit_p.exists():
        sys.exit("HARD GATE BLOCKED: Run `audit_and_validate.py` first before rendering video!")
    audit = json.loads(audit_p.read_text(encoding="utf-8"))
    if not audit.get("passed"):
        sys.exit(f"HARD GATE BLOCKED: audit_status.json has {audit.get('error_count')} error(s). Fix them first!")

    sync_data_and_clips(proj)
    seg_dir = proj / "render_parts"
    if force and seg_dir.exists():
        shutil.rmtree(seg_dir, ignore_errors=True)

    mtime_sources = [
        proj / "episode.json",
        proj / "runtime" / "draw_kit.js",
        proj / "runtime" / "scenes.js",
        proj / "runtime" / "engine.js",
        proj / "runtime" / "style.css",
        proj / "timing_data.js",
        proj / "master_audio.wav",
    ]
    ep_mtime = max(p.stat().st_mtime for p in mtime_sources if p.exists())
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=15000)
        dur = float(pg.evaluate("window.__duration"))
        b.close()

    fps = int(fmt["fps"])
    total_frames = max(1, int(math.ceil(dur * fps)))
    seg_dir.mkdir(parents=True, exist_ok=True)
    n_segs = max(1, min(max(workers * 2, 4), math.ceil(total_frames / (fps * 7))))
    chunk_sz = math.ceil(total_frames / n_segs)

    jobs = []
    for i in range(n_segs):
        f0, f1 = i * chunk_sz, min(total_frames, (i + 1) * chunk_sz)
        if f0 < f1:
            jobs.append((str(proj), i, f0, f1, fps, fmt["width"], fmt["height"], fmt.get("crf", 17), str(seg_dir / f"part_{i:03d}.mp4"), ep_mtime))

    done_segs = {}
    with ProcessPoolExecutor(max_workers=max(1, min(workers, len(jobs)))) as ex:
        futs = [ex.submit(_render_segment_worker, j) for j in jobs]
        for fut in as_completed(futs):
            idx, mp4_s, was_cached = fut.result()
            done_segs[idx] = mp4_s
            print(f"  [Part {len(done_segs)}/{len(jobs)}] {'cached' if was_cached else 'rendered'}", flush=True)

    concat_txt = seg_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{Path(done_segs[k]).as_posix()}'" for k in sorted(done_segs)) + "\n", encoding="utf-8")

    (proj / "out").mkdir(parents=True, exist_ok=True)
    out_mp4 = proj / "out" / f"{proj.name}.mp4"
    audio_p = proj / "master_audio.wav"
    if audio_p.exists():
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-i", str(audio_p),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", "-shortest",
            str(out_mp4),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:v", "copy", "-movflags", "+faststart",
            str(out_mp4),
        ]
    subprocess.run(cmd, check=True)
    print(f"Rendered final 1080x1920 Reel -> {out_mp4}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["auto-qc", "thumb", "video"])
    ap.add_argument("project_dir")
    ap.add_argument("--every", type=float, default=2.5)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="Purge cached render_parts and render every frame fresh")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    fmt = profile["format"]
    if args.mode == "auto-qc":
        cmd_auto_qc(proj, args.every, fmt)
    elif args.mode == "thumb":
        cmd_thumb(proj, fmt)
    elif args.mode == "video":
        cmd_video(proj, args.workers, fmt, force=args.force)


if __name__ == "__main__":
    main()

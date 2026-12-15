"""Deterministic multi-worker Playwright -> FFmpeg renderer for caibat-docu-studio.

Usage:
  python render.py auto-qc <project> [--every 4.0]
  python render.py thumb   <project>
  python render.py video   <project> [--workers 4] [--fps 30]
"""
import argparse
import base64
import io
import json
import math
import os
import shutil
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

W, H = 1920, 1080


def sync_episode_data(proj, prepare_video=True):
    import sys as _sys
    _sc_dir = os.path.dirname(os.path.abspath(__file__))
    if _sc_dir not in _sys.path:
        _sys.path.insert(0, _sc_dir)
    try:
        import build as _build
        _build.sync_runtime(proj)
    except Exception:
        pass
    ep = os.path.join(proj, "episode.json")
    if os.path.exists(ep):
        spec = json.load(open(ep, encoding="utf-8"))
        with open(os.path.join(proj, "episode_data.js"), "w", encoding="utf-8") as f:
            f.write("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n")
    if prepare_video:
        import prepare_clips
        prepare_clips.prepare_project_clips(proj, fps=30)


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


def render_auto_qc(proj, every=4.0):
    sync_episode_data(proj)
    qd = os.path.join(proj, "qc")
    os.makedirs(qd, exist_ok=True)
    for fn in os.listdir(qd):
        if fn.startswith("auto_") and fn.endswith(".jpg"):
            os.remove(os.path.join(qd, fn))

    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file:///" + os.path.join(proj, "index.html").replace("\\", "/"))
        pg.wait_for_function("window.__ready === true", timeout=25000)
        pg.wait_for_timeout(250)
        dur = float(pg.evaluate("window.__duration"))
        times = [round(i * every + 0.4, 2) for i in range(int(dur / every) + 1) if i * every + 0.4 < dur]

        cw, ch = 640, 360
        for s_idx in range(0, len(times), 9):
            chunk = times[s_idx : s_idx + 9]
            sheet = Image.new("RGB", (cw * 3, ch * 3), (10, 10, 14))
            draw = ImageDraw.Draw(sheet)
            for idx, t in enumerate(chunk):
                pg.evaluate("t => window.setTime(t)", t)
                jpg = pg.screenshot(type="jpeg", quality=84)
                im = Image.open(io.BytesIO(jpg)).convert("RGB").resize((cw, ch), Image.LANCZOS)
                x, y = (idx % 3) * cw, (idx // 3) * ch
                sheet.paste(im, (x, y))
                draw.rectangle([x, y, x + 132, y + 30], fill=(0, 0, 0))
                draw.text((x + 10, y + 7), f"{t:.1f}s", fill=(255, 212, 0))
            out_p = os.path.join(qd, f"auto_{(s_idx // 9) + 1:02d}.jpg")
            sheet.save(out_p, quality=88)
            print(out_p)
        b.close()


def render_thumb(proj):
    sync_episode_data(proj)
    os.makedirs(os.path.join(proj, "out"), exist_ok=True)
    slug = os.path.basename(proj.rstrip("\\/"))
    out_p = os.path.join(proj, "out", f"{slug}_thumb.jpg")
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pg.goto("file:///" + os.path.join(proj, "thumb.html").replace("\\", "/"))
        pg.wait_for_function("window.__ready === true", timeout=20000)
        pg.wait_for_timeout(250)
        pg.screenshot(path=out_p, type="jpeg", quality=96)
        b.close()
    print(out_p)


def _is_valid_mp4(path):
    if not os.path.exists(path) or os.path.getsize(path) < 4096:
        return False
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True,
        text=True,
    )
    return r.returncode == 0 and bool(r.stdout.strip())


def _render_chunk(args):
    proj, part_idx, f0, f1, fps = args
    parts_dir = os.path.join(proj, "render_parts")
    os.makedirs(parts_dir, exist_ok=True)
    part_mp4 = os.path.join(parts_dir, f"part_{part_idx:02d}.mp4")
    if _is_valid_mp4(part_mp4):
        return part_idx, part_mp4, True

    tmp_mp4 = os.path.join(parts_dir, f"part_{part_idx:02d}.tmp.mp4")
    if os.path.exists(part_mp4):
        try:
            os.remove(part_mp4)
        except OSError:
            pass

    last_err = None
    for attempt in range(2):
        if os.path.exists(tmp_mp4):
            try:
                os.remove(tmp_mp4)
            except OSError:
                pass
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
                "-c:v", "libx264", "-preset", "superfast", "-crf", "17", "-threads", "1",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp_mp4,
            ],
            stdin=subprocess.PIPE,
        )
        try:
            with sync_playwright() as p:
                b = launch_browser(p)
                pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
                pg.goto(
                    "file:///" + os.path.join(proj, "index.html").replace("\\", "/"),
                    wait_until="domcontentloaded",
                    timeout=60000,
                )
                pg.wait_for_function("window.__ready === true", timeout=60000)
                pg.wait_for_timeout(150)
                cdp = pg.context.new_cdp_session(pg)
                for fi in range(f0, f1):
                    t = fi / fps
                    pg.evaluate("t => window.setTime(t)", t)
                    res = cdp.send(
                        "Page.captureScreenshot",
                        {"format": "jpeg", "quality": 92, "optimizeForSpeed": True},
                    )
                    ff.stdin.write(base64.b64decode(res["data"]))
                b.close()
            ff.stdin.close()
            ff.wait()
            if ff.returncode != 0:
                raise RuntimeError(f"FFmpeg chunk {part_idx} failed ({ff.returncode})")
            os.replace(tmp_mp4, part_mp4)
            return part_idx, part_mp4, False
        except Exception as e:
            last_err = e
            try:
                ff.stdin.close()
            except Exception:
                pass
            try:
                ff.kill()
                ff.wait()
            except Exception:
                pass
            time.sleep(1.0)
    raise last_err


DEFAULT_WORKERS = min(12, max(4, (os.cpu_count() or 8) - 4))


def render_video(proj, workers=DEFAULT_WORKERS, fps=30, skip_content_gate=False):
    sync_episode_data(proj)
    if not skip_content_gate:
        ep_p = os.path.join(proj, "episode.json")
        ca_p = os.path.join(proj, "qc", "content_audit.json")
        need_run = True
        if os.path.exists(ca_p) and os.path.exists(ep_p):
            try:
                ca_data = json.load(open(ca_p, encoding="utf-8"))
                if abs(float(ca_data.get("episode_mtime", 0)) - os.path.getmtime(ep_p)) < 1.0:
                    need_run = False
                    if not ca_data.get("passed"):
                        raise SystemExit(
                            f"BLOCKED BY CONTENT AUDIT GATE: {len(ca_data.get('errors', []))} screen/script mismatch errors in qc/content_audit.md. Fix them before rendering video!"
                        )
            except SystemExit:
                raise
            except Exception:
                need_run = True
        if need_run:
            import sys as _sys
            _sc_dir = os.path.dirname(os.path.abspath(__file__))
            if _sc_dir not in _sys.path:
                _sys.path.insert(0, _sc_dir)
            import audit_content
            ca_rep = audit_content.run_audit(proj)
            if not ca_rep.get("passed"):
                raise SystemExit(
                    f"BLOCKED BY CONTENT AUDIT GATE: {len(ca_rep.get('errors', []))} screen/script mismatch errors in qc/content_audit.md. Fix them before rendering video!"
                )
    timing = json.load(open(os.path.join(proj, "timing.json"), encoding="utf-8"))
    dur = float(timing["duration"])
    total_frames = int(math.ceil(dur * fps))
    num_chunks = max(workers, int(math.ceil(total_frames / 540)))
    print(f"Rendering {total_frames} frames ({dur:.1f}s @ {fps}fps) across {num_chunks} chunks with {workers} workers ...", flush=True)

    t0 = time.time()
    step = int(math.ceil(total_frames / num_chunks))
    jobs = []
    for c_i in range(num_chunks):
        f0 = c_i * step
        f1 = min(total_frames, f0 + step)
        if f0 < f1:
            jobs.append((proj, c_i, f0, f1, fps))

    parts_map = {}
    done_cnt = 0
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as ex:
        futs = {ex.submit(_render_chunk, jb): jb[1] for jb in jobs}
        for fut in as_completed(futs):
            p_idx, p_path, cached = fut.result()
            parts_map[p_idx] = p_path
            done_cnt += 1
            tag = "cached" if cached else f"{time.time() - t0:.0f}s"
            print(f"  [{done_cnt}/{len(jobs)}] part_{p_idx:02d}.mp4 ready ({tag})", flush=True)

    parts = [parts_map[jb[1]] for jb in jobs]

    parts_dir = os.path.join(proj, "render_parts")
    lst = os.path.join(parts_dir, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for pp in parts:
            f.write(f"file '{os.path.basename(pp)}'\n")

    audio_p = os.path.join(proj, "audio_mix.wav")
    if not os.path.exists(audio_p):
        audio_p = os.path.join(proj, "voice.wav")

    os.makedirs(os.path.join(proj, "out"), exist_ok=True)
    slug = os.path.basename(proj.rstrip("\\/"))
    out_mp4 = os.path.join(proj, "out", f"{slug}.mp4")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", lst,
            "-i", audio_p,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", out_mp4,
        ],
        check=True,
    )
    shutil.rmtree(parts_dir, ignore_errors=True)
    print(f"Rendered in {time.time() - t0:.1f}s -> {out_mp4}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["auto-qc", "thumb", "video"])
    ap.add_argument("project")
    ap.add_argument("--every", type=float, default=4.0)
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--skip-content-gate", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    if a.mode == "auto-qc":
        render_auto_qc(proj, a.every)
    elif a.mode == "thumb":
        render_thumb(proj)
    elif a.mode == "video":
        render_video(proj, a.workers, a.fps, skip_content_gate=a.skip_content_gate)


if __name__ == "__main__":
    main()

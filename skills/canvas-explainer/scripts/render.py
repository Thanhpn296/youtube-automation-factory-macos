"""canvas-explainer renderer: deterministic frame capture of index.html via Playwright + ffmpeg.

  python render.py qc    <project> --times 3,8.5,14 [--orig ref.mp4 --orig-times 3,8,14]  -> qc/qc_sheet.jpg
  python render.py auto-qc <project> [--every 4]           -> qc/auto_sheet_XX.jpg (a frame every N s, for self-review)
  python render.py video <project> [--workers 4] [--start 0 --end 30] [--fps 30] -> out/<slug>.mp4
  python render.py thumb <project>                         -> out/<slug>_thumb.jpg (1280x720 YouTube thumbnail)
"""
import argparse, json, math, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

W, H = 1920, 1080


def chrome(p):
    for exe in [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]:
        if os.path.exists(exe):
            return p.chromium.launch(executable_path=exe, headless=True, args=["--no-sandbox", "--allow-file-access-from-files", "--force-color-profile=srgb", "--hide-scrollbars"])
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def open_page(p, project):
    b = chrome(p)
    pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
    pg.goto("file:///" + os.path.join(project, "index.html").replace("\\", "/"))
    pg.wait_for_function("window.__ready === true", timeout=30000)
    pg.wait_for_timeout(300)  # let images decode
    return b, pg, errs


def duration(pg):
    return float(pg.evaluate("window.__duration"))


def shot(pg, t, path=None, fmt="png"):
    pg.evaluate("t => window.setTime(t)", float(t))
    return pg.screenshot(path=path, type=fmt, **({"quality": 92} if fmt == "jpeg" else {}))


def sheet(images, out, cols=3, labels=None, cell=(640, 360)):
    from PIL import Image, ImageDraw, ImageFont
    rows = math.ceil(len(images) / cols)
    sh = Image.new("RGB", (cell[0] * cols, cell[1] * rows), (0, 0, 0))
    d = ImageDraw.Draw(sh)
    try:
        f = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        f = None
    for i, im in enumerate(images):
        im = im.convert("RGB").resize(cell)
        x, y = (i % cols) * cell[0], (i // cols) * cell[1]
        sh.paste(im, (x, y))
        if labels:
            d.rectangle([x, y, x + 260, y + 30], fill=(0, 0, 0)); d.text((x + 8, y + 4), labels[i], fill=(255, 220, 80), font=f)
    sh.save(out, quality=90)
    return out


def cmd_qc(a):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    P = os.path.abspath(a.project); qd = os.path.join(P, "qc"); os.makedirs(qd, exist_ok=True)
    times = [float(x) for x in a.times.split(",")]
    imgs, labels = [], []
    otimes = [float(x) for x in a.orig_times.split(",")] if a.orig_times else None
    with sync_playwright() as p:
        b, pg, errs = open_page(p, P)
        for i, t in enumerate(times):
            png = shot(pg, t)
            im = Image.open(io.BytesIO(png)); im.save(os.path.join(qd, f"qc_{t:07.2f}.png"))
            imgs.append(im); labels.append(f"NEW {t:.2f}s")
            if a.orig:
                ot = otimes[i] if otimes else t
                op = os.path.join(qd, f"orig_{ot:07.2f}.png")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ot), "-i", a.orig, "-frames:v", "1", op])
                imgs.append(Image.open(op)); labels.append(f"ORIGINAL {ot:.2f}s")
        b.close()
    out = sheet(imgs, os.path.join(qd, a.name or "qc_sheet.jpg"), cols=2 if a.orig else 3, labels=labels)
    if errs:
        print("PAGE ERRORS:\n  " + "\n  ".join(errs[:20]))
    print(out)


def cmd_auto(a):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    P = os.path.abspath(a.project); qd = os.path.join(P, "qc"); os.makedirs(qd, exist_ok=True)
    with sync_playwright() as p:
        b, pg, errs = open_page(p, P)
        dur = duration(pg)
        ts = [round(x * a.every, 2) for x in range(int(dur / a.every) + 1)]
        imgs = [Image.open(io.BytesIO(shot(pg, t, fmt="jpeg"))) for t in ts]
        b.close()
    outs = []
    for k in range(0, len(imgs), 9):
        outs.append(sheet(imgs[k:k + 9], os.path.join(qd, f"auto_{k // 9 + 1:02d}.jpg"), labels=[f"{t:.1f}s" for t in ts[k:k + 9]]))
    if errs:
        print("PAGE ERRORS:\n  " + "\n  ".join(errs[:20]))
    print("\n".join(outs))


def worker(args):
    P, i, f0, f1, fps, part = args
    from playwright.sync_api import sync_playwright
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(fps), part], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg, errs = open_page(p, P)
        for f in range(f0, f1):
            ff.stdin.write(shot(pg, f / fps))
        b.close()
    ff.stdin.close(); ff.wait()
    return part


def cmd_video(a):
    from playwright.sync_api import sync_playwright
    P = os.path.abspath(a.project)
    with sync_playwright() as p:
        b, pg, errs = open_page(p, P); dur = duration(pg); b.close()
    if errs:
        print("PAGE ERRORS:\n  " + "\n  ".join(errs[:20]))
    start = a.start or 0.0; end = min(a.end or dur, dur)
    fps = a.fps; F0, F1 = int(round(start * fps)), int(round(end * fps))
    n = max(1, a.workers); step = math.ceil((F1 - F0) / n)
    pd = os.path.join(P, "render_parts"); os.makedirs(pd, exist_ok=True)
    jobs = [(P, i, F0 + i * step, min(F1, F0 + (i + 1) * step), fps, os.path.join(pd, f"part_{i:02d}.mp4")) for i in range(n) if F0 + i * step < F1]
    t0 = time.time(); print(f"rendering {F1 - F0} frames ({end - start:.1f}s) with {len(jobs)} workers ...", flush=True)
    with ProcessPoolExecutor(len(jobs)) as ex:
        parts = list(ex.map(worker, jobs))
    lst = os.path.join(pd, "list.txt")
    open(lst, "w").write("\n".join(f"file '{x.replace(chr(92), '/')}'" for x in parts))
    od = os.path.join(P, "out"); os.makedirs(od, exist_ok=True)
    slug = os.path.basename(P.rstrip("\\/"))
    out = os.path.join(od, f"{slug}{'_%gs-%gs' % (start, end) if (a.start or a.end) else ''}.mp4")
    voice = os.path.join(P, "voice.wav")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst]
    if os.path.exists(voice):
        cmd += ["-ss", str(start), "-t", str(end - start), "-i", voice, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(f"done in {time.time() - t0:.0f}s -> {out}")


def cmd_thumb(a):
    from playwright.sync_api import sync_playwright
    P = os.path.abspath(a.project)
    th = os.path.join(P, "thumb.html")
    if not os.path.exists(th):
        raise FileNotFoundError(f"Missing {th}")
    od = os.path.join(P, "out"); os.makedirs(od, exist_ok=True)
    slug = os.path.basename(P.rstrip("\\/"))
    out = os.path.join(od, f"{slug}_thumb.jpg")
    with sync_playwright() as p:
        b = chrome(p)
        pg = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        pg.goto("file:///" + th.replace("\\", "/"), wait_until="networkidle")
        pg.evaluate("() => document.fonts.ready")
        pg.wait_for_timeout(200)
        pg.screenshot(path=out, type="jpeg", quality=94)
        b.close()
    print(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("qc"); q.add_argument("project"); q.add_argument("--times", required=True); q.add_argument("--orig"); q.add_argument("--orig-times"); q.add_argument("--name")
    au = sp.add_parser("auto-qc"); au.add_argument("project"); au.add_argument("--every", type=float, default=4)
    v = sp.add_parser("video"); v.add_argument("project"); v.add_argument("--workers", type=int, default=4); v.add_argument("--fps", type=int, default=30)
    v.add_argument("--start", type=float); v.add_argument("--end", type=float)
    th = sp.add_parser("thumb"); th.add_argument("project")
    a = ap.parse_args()
    {"qc": cmd_qc, "auto-qc": cmd_auto, "video": cmd_video, "thumb": cmd_thumb}[a.cmd](a)

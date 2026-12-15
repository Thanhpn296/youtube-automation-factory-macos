"""One-command build orchestrator for caibat-docu-studio v2.0 (@cáibát5.0 format).

Pipeline:
  0. sync_runtime    -> refresh project/runtime + index.html clip_manifest loader
  1. fetch_media.py  -> download/cache real documentary photos from URL / Wikimedia / Openverse
  2. synth_audio.py  -> voice (245 syl/min, 0.16s pauses, -17.4 dB) + 88 BPM auto-ducked BGM + SFX + clip audio
  2b. prepare_clips  -> extract deterministic 30fps JPEG frames for any scene using local MP4 B-roll/AI clips
  3. validate.py     -> headless Playwright DOM, anchor, clipping & static-hold QC
  4. render.py auto-qc -> 3x3 contact sheets for visual Poster Test review
  5. render.py thumb -> 1280x720 yellow-bordered Cái Bát YouTube thumbnail
  6. render.py video -> parallel 1080p30 H.264 + AAC 192k MP4 (unless --qc-only)

Usage:
  python build.py <project_dir> [--qc-only] [--skip-audio] [--workers 4] [--every 4.0]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
RUNTIME_SRC = os.path.join(os.path.dirname(SCRIPTS), "runtime")


def sync_runtime(proj):
    dst = os.path.join(proj, "runtime")
    os.makedirs(dst, exist_ok=True)
    for fn in os.listdir(RUNTIME_SRC):
        sp = os.path.join(RUNTIME_SRC, fn)
        if os.path.isfile(sp):
            shutil.copy2(sp, os.path.join(dst, fn))
    # Ensure index.html includes clip_manifest.js + vision_manifest.js
    cm = os.path.join(proj, "clip_manifest.js")
    if not os.path.exists(cm):
        open(cm, "w", encoding="utf-8").write("window.CLIP_MANIFEST = {};\n")
    vm = os.path.join(proj, "vision_manifest.js")
    if not os.path.exists(vm):
        open(vm, "w", encoding="utf-8").write("window.VISION_MANIFEST = {};\n")
    idx_p = os.path.join(proj, "index.html")
    if os.path.exists(idx_p):
        txt = open(idx_p, encoding="utf-8").read()
        if "clip_manifest.js" not in txt:
            txt = txt.replace('<script src="timing.js"></script>', '<script src="clip_manifest.js"></script>\n  <script src="timing.js"></script>')
        if "vision_manifest.js" not in txt:
            txt = txt.replace('<script src="clip_manifest.js"></script>', '<script src="vision_manifest.js"></script>\n  <script src="clip_manifest.js"></script>')
        open(idx_p, "w", encoding="utf-8").write(txt)
    # Keep thumb.html synced with latest init_episode THUMB_HTML template
    try:
        import init_episode as _ie
        open(os.path.join(proj, "thumb.html"), "w", encoding="utf-8").write(_ie.THUMB_HTML)
    except Exception:
        pass


import prepare_clips


def step(title, cmd):
    print(f"\n>>> [{title}]", flush=True)
    r = subprocess.run([sys.executable] + cmd)
    if r.returncode != 0:
        raise SystemExit(f"Step failed: {title} (exit {r.returncode})")


DEFAULT_WORKERS = min(8, max(4, (os.cpu_count() or 8) // 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--qc-only", action="store_true")
    ap.add_argument("--skip-audio", action="store_true")
    ap.add_argument("--voice-file", default=None)
    ap.add_argument("--bgm", default=None)
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    ap.add_argument("--every", type=float, default=4.0)
    ap.add_argument("--allow-short", action="store_true")
    ap.add_argument("--allow-no-video", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    sync_runtime(proj)
    step("1/6 Fetch Real Documentary Media", [os.path.join(SCRIPTS, "fetch_media.py"), proj])
    step("1b/6 Vision Face & Subject Framing Analysis", [os.path.join(SCRIPTS, "vision_sources.py"), proj])
    if not a.skip_audio:
        acmd = [os.path.join(SCRIPTS, "synth_audio.py"), proj]
        if a.voice_file:
            acmd += ["--voice-file", a.voice_file]
        if a.bgm:
            acmd += ["--bgm", a.bgm]
        step("2/6 Synthesize Voice + 88 BPM BGM + SFX Mix", acmd)
    print("\n>>> [2b/6 Prepare Multi-Scene 30fps MP4 B-Roll Clips]", flush=True)
    prepare_clips.prepare_project_clips(proj, fps=30)
    vcmd = [os.path.join(SCRIPTS, "validate.py"), proj]
    if a.allow_short:
        vcmd.append("--allow-short")
    if a.allow_no_video:
        vcmd.append("--allow-no-video")
    step("3/6 Automated DOM, OCR & Script-Content Alignment Audit", vcmd)
    step("4/6 Generate Auto-QC Contact Sheets", [os.path.join(SCRIPTS, "render.py"), "auto-qc", proj, "--every", str(a.every)])
    step("5/6 Render Yellow-Border YouTube Thumbnail (1280x720)", [os.path.join(SCRIPTS, "render.py"), "thumb", proj])
    if not a.qc_only:
        step("6/6 Render 1080p30 MP4 Video", [os.path.join(SCRIPTS, "render.py"), "video", proj, "--workers", str(a.workers)])
    else:
        print("\n>>> [6/6 Skipped MP4 render (--qc-only). Inspect qc/auto_*.jpg then run build.py without --qc-only.]")


if __name__ == "__main__":
    main()

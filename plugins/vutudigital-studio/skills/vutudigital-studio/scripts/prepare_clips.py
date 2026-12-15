"""Deterministic Frame-Exact Video Clip Extractor (`prepare_clips.py`) for clone-youtube v2.0.

Why this exists:
  Seeking HTML5 `<video>` tags inside headless Chromium during multi-worker frame-stepping causes
  black frames, asynchronous decode lag, and non-deterministic jitter.
  Instead, `prepare_clips.py` scans `episode.json` for every `video` reference (across scenes, beats,
  cards, and columns), extracts crisp FPS-locked JPEG sequences into `assets/clip_frames/<clip_key>/f_00001.jpg`,
  and writes `clip_manifest.js` (`window.CLIP_MANIFEST`).
  During rendering, `window.setTime(t)` maps `localT * fps` directly to `f_000fi.jpg` with 0ms lag
  and 100% deterministic frame accuracy!

Usage:
  python prepare_clips.py <project_dir> [--fps 30]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def collect_video_specs(obj, specs: list[dict] | None = None) -> list[dict]:
    if specs is None:
        specs = []
    if isinstance(obj, dict):
        v = obj.get("video")
        if isinstance(v, str) and v.strip():
            specs.append({
                "video": v.strip(),
                "clipStart": float(obj.get("clipStart") or 0.0),
                "clipEnd": float(obj.get("clipEnd") or 0.0),
            })
        for val in obj.values():
            if isinstance(val, (dict, list)):
                collect_video_specs(val, specs)
    elif isinstance(obj, list):
        for item in obj:
            collect_video_specs(item, specs)
    return specs


def clip_key_for(video_rel: str, clip_start: float, clip_end: float) -> str:
    raw = f"{video_rel}|{clip_start:.2f}|{clip_end:.2f}"
    return "clip_" + hashlib.md5(raw.encode("utf-8")).hexdigest()[:10]


def main() -> None:
    ap = argparse.ArgumentParser(description="Pre-extract deterministic FPS-locked frames for all video B-roll clips in episode.json.")
    ap.add_argument("project_dir")
    ap.add_argument("--fps", type=int, default=0, help="Override FPS (defaults to channel_profile.json format.fps)")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    ep_path = proj / "episode.json"
    if not ep_path.exists():
        sys.exit(f"ERROR: {ep_path} not found.")

    fps = args.fps
    prof_p = Path(__file__).resolve().parent.parent / "channel_profile.json"
    w_out, h_out = 1920, 1080
    if prof_p.exists():
        prof = json.loads(prof_p.read_text(encoding="utf-8"))
        fps = fps or int(prof.get("format", {}).get("fps") or 30)
        w_out = int(prof.get("format", {}).get("width") or 1920)
        h_out = int(prof.get("format", {}).get("height") or 1080)
    fps = fps or 30

    ffmpeg = shutil.which("ffmpeg") or r"C:\ffmpeg\bin\ffmpeg.exe"
    spec = json.loads(ep_path.read_text(encoding="utf-8"))
    v_specs = collect_video_specs(spec)

    frames_root = proj / "assets" / "clip_frames"
    frames_root.mkdir(parents=True, exist_ok=True)
    manifest = {}

    for vs in v_specs:
        v_rel = vs["video"]
        c_start = vs["clipStart"]
        c_end = vs["clipEnd"]
        ckey = clip_key_for(v_rel, c_start, c_end)
        if ckey in manifest:
            continue

        src_p = proj / v_rel
        if not src_p.exists():
            raise FileNotFoundError(f"Video source '{v_rel}' referenced in episode.json does not exist at {src_p}")

        out_dir = frames_root / ckey
        existing = sorted(out_dir.glob("f_*.jpg")) if out_dir.exists() else []
        if not existing:
            out_dir.mkdir(parents=True, exist_ok=True)
            cmd = ["ffmpeg", "-y", "-v", "error"]
            if c_start > 0:
                cmd += ["-ss", f"{c_start:.3f}"]
            if c_end > c_start:
                cmd += ["-t", f"{(c_end - c_start):.3f}"]
            vf = f"fps={fps},scale={w_out}:{h_out}:force_original_aspect_ratio=increase,crop={w_out}:{h_out}"
            cmd += ["-i", str(src_p), "-vf", vf, "-q:v", "2", str(out_dir / "f_%05d.jpg")]
            subprocess.run(cmd, check=True, timeout=180)
            existing = sorted(out_dir.glob("f_*.jpg"))

        manifest[ckey] = {
            "video": v_rel,
            "clipStart": c_start,
            "clipEnd": c_end,
            "fps": fps,
            "count": len(existing),
            "dir": f"assets/clip_frames/{ckey}",
        }
        print(f"  [Clip Ready] {v_rel} -> {ckey} ({len(existing)} frames @ {fps}fps)", flush=True)

    js_text = "window.CLIP_MANIFEST = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n"
    (proj / "clip_manifest.js").write_text(js_text, encoding="utf-8")
    print(f"[prepare_clips DONE] {len(manifest)} unique video clip(s) indexed -> {proj / 'clip_manifest.js'}", flush=True)


if __name__ == "__main__":
    main()

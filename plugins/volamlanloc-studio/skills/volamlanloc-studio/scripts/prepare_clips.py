"""Deterministic Frame-Exact Non-Boomerang Video Clip Extractor (`prepare_clips.py`) for clone-youtube v3.0.

v3.0 Upgrades:
  1. Indexes ALL video slot keys (`video`, `leftVideo`, `rightVideo`, `bgVideo`, `heroVideo`, `insetVideo`, `secondVideo`).
  2. Applies `vision_manifest.json` face-safe focal cropping (`focalX`, `focalY`) when aspect-cropping clips into target canvas.
  3. Records exact `duration` (`frames / fps`) in `clip_manifest.json` & `clip_manifest.js` so `audit_and_validate.py`
     blocks `[BROLL_HOLD_OVERFLOW]` (preventing short clips from freezing or boomeranging!).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_KEYS = ("video", "leftVideo", "rightVideo", "bgVideo", "heroVideo", "insetVideo", "secondVideo")


def collect_video_specs(obj, specs: list[dict] | None = None) -> list[dict]:
    if specs is None:
        specs = []
    if isinstance(obj, dict):
        for vk in VIDEO_KEYS:
            v = obj.get(vk)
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
    ap = argparse.ArgumentParser(description="Pre-extract deterministic FPS-locked non-boomerang frames for all video clips in episode.json.")
    ap.add_argument("project_dir")
    ap.add_argument("--fps", type=int, default=0, help="Override FPS (defaults to channel_profile.json format.fps)")
    ap.add_argument("--force", action="store_true", help="Re-extract clip frames even if cached")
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

    vision_man = {}
    vman_p = proj / "vision_manifest.json"
    if vman_p.exists():
        try:
            vision_man = json.loads(vman_p.read_text(encoding="utf-8"))
        except Exception:
            vision_man = {}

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
        if args.force and out_dir.exists():
            shutil.rmtree(out_dir, ignore_errors=True)
        existing = sorted(out_dir.glob("f_*.jpg")) if out_dir.exists() else []
        if not existing:
            out_dir.mkdir(parents=True, exist_ok=True)
            vmeta = vision_man.get(v_rel) or vision_man.get(Path(v_rel).name) or {}
            fx = float(vmeta.get("focalX", 50.0)) / 100.0
            fy = float(vmeta.get("focalY", 48.0)) / 100.0
            cmd = [ffmpeg, "-y", "-v", "error"]
            if c_start > 0:
                cmd += ["-ss", f"{c_start:.3f}"]
            if c_end > c_start:
                cmd += ["-t", f"{(c_end - c_start):.3f}"]
            vf = (
                f"fps={fps},"
                f"scale={w_out}:{h_out}:force_original_aspect_ratio=increase,"
                f"crop={w_out}:{h_out}:(iw-{w_out})*{fx:.3f}:(ih-{h_out})*{fy:.3f}"
            )
            cmd += ["-i", str(src_p), "-vf", vf, "-q:v", "2", str(out_dir / "f_%05d.jpg")]
            subprocess.run(cmd, check=True, timeout=180)
            existing = sorted(out_dir.glob("f_*.jpg"))

        dur_sec = round(len(existing) / float(max(1, fps)), 3)
        manifest[ckey] = {
            "video": v_rel,
            "clipStart": c_start,
            "clipEnd": c_end,
            "fps": fps,
            "count": len(existing),
            "duration": dur_sec,
            "dir": f"assets/clip_frames/{ckey}",
        }
        print(f"  [Clip Ready] {v_rel} -> {ckey} ({len(existing)} frames / {dur_sec:.2f}s @ {fps}fps)", flush=True)

    (proj / "clip_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    js_text = "window.CLIP_MANIFEST = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n"
    (proj / "clip_manifest.js").write_text(js_text, encoding="utf-8")
    print(f"[prepare_clips DONE] {len(manifest)} unique video clip(s) indexed -> {proj / 'clip_manifest.js'}", flush=True)


if __name__ == "__main__":
    main()

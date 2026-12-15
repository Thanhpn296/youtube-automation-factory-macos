"""Enroll a Personal Human Voice Sample (`8s` clean speech) as the permanent signature voice of `vutudigital-studio`.

Usage:
  python enroll_personal_voice.py <input_voice_recording.wav|.mp3|.m4a|.mp4> [--start 0.0] [--set-default]

Automatically:
  1. Denoises, trims long pauses, and extracts an optimal 8.0-second 24 kHz mono reference clip into:
     `<skill_dir>/assets/voices/personal_voice_8s.wav`
  2. If `--set-default` is passed (default True), updates `channel_profile.json -> audio_locks.default_voice`
     to `vieneu_clone:<absolute_or_skill_relative_path>` so every future Reel speaks in the owner's real personal voice!
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_media", help="Path to an 8–20s clean voice recording (.wav, .mp3, .m4a, .mp4)")
    ap.add_argument("--start", type=float, default=0.0, help="Start offset in seconds")
    ap.add_argument("--name", default="personal_voice_8s", help="Saved profile stem under assets/voices/")
    ap.add_argument("--no-set-default", action="store_true", help="Do not set as default_voice in channel_profile.json")
    args = ap.parse_args()

    src = Path(args.input_media).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input recording not found: {src}")

    out_dir = SKILL_DIR / "assets" / "voices"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_wav = out_dir / f"{args.name}.wav"

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{args.start:.2f}",
        "-t", "12.0",
        "-i", str(src),
        "-af", "highpass=f=85,lowpass=f=11000,silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:stop_duration=0.30:stop_threshold=-42dB, loudnorm=I=-16:TP=-1.5:LRA=9",
        "-t", "8.0",
        "-ar", "24000", "-ac", "1",
        str(out_wav),
    ]
    subprocess.run(cmd, check=True)
    print(f"  [Personal Voice Enrolled] -> {out_wav}")

    if not args.no_set_default:
        prof_p = SKILL_DIR / "channel_profile.json"
        prof = json.loads(prof_p.read_text(encoding="utf-8"))
        prof["audio_locks"]["default_voice"] = f"vieneu_clone:{out_wav.as_posix()}"
        prof_p.write_text(json.dumps(prof, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"  [Default Voice Updated] channel_profile.json -> vieneu_clone:{out_wav.as_posix()}")


if __name__ == "__main__":
    main()

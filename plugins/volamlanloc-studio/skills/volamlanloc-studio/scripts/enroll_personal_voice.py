"""Personal Voice Cloning Reference Preparation (`enroll_personal_voice.py`).

Extracts a crystal-clear 48 kHz mono clean reference voice clip (`assets/voices/<name>_ref.wav`, 5-8s)
from a user's own recording (filtering background noise & picking the cleanest continuous spoken phrase)
for `voice: "vieneu_clone:<path>"` in `episode.json`.
"""
import argparse
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_audio_or_video")
    ap.add_argument("-o", "--out-wav", required=True)
    ap.add_argument("--start", type=float, default=0.0, help="Start timestamp (sec) of clean speech window")
    ap.add_argument("--duration", type=float, default=6.0, help="Clean reference duration (5.0 - 8.0s ideal)")
    args = ap.parse_args()

    out_p = Path(args.out_wav).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    dur = max(4.2, min(9.0, float(args.duration)))
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{float(args.start):.2f}", "-t", f"{dur:.2f}",
        "-i", str(Path(args.input_audio_or_video).resolve()),
        "-af", "highpass=f=80,lowpass=f=12000,loudnorm=I=-18:TP=-1.5:LRA=9",
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
        str(out_p),
    ], check=True)
    print(f"[Personal Voice Enrolled] -> {out_p} (set meta.voice = 'vieneu_clone:{out_p.as_posix()}')")


if __name__ == "__main__":
    main()

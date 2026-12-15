"""
Seamless Multi-Arc Video Concatenator for Full-Series Manga Recaps
------------------------------------------------------------------
Concatenates rendered arc MP4 files (arc_01.mp4 .. arc_NN.mp4) into one single seamless
broadcast-grade full-series recap MP4 with zero audio pops, plus generates a master
visual QC contact sheet sampling across the entire full-length video.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import cv2
import numpy as np


def probe_duration(mp4: pathlib.Path) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(mp4),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out) if out else 0.0


def build_master_qc_sheet(mp4: pathlib.Path, out_jpg: pathlib.Path, cols: int = 4, rows: int = 4) -> None:
    dur = probe_duration(mp4)
    n = cols * rows
    times = [max(0.5, dur * (i + 0.5) / n) for i in range(n)]
    tw, th, hdr = 480, 270, 26
    canvas = np.full((rows * (th + hdr), cols * tw, 3), 18, dtype=np.uint8)

    cap = cv2.VideoCapture(str(mp4))
    for i, t in enumerate(times):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
        ok, frame = cap.read()
        r, c = divmod(i, cols)
        x0, y0 = c * tw, r * (th + hdr)
        mm, ss = divmod(int(t), 60)
        cv2.putText(
            canvas,
            f"Full #{i+1:02d} @ {mm:02d}:{ss:02d}",
            (x0 + 8, y0 + 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 220, 100),
            1,
            cv2.LINE_AA,
        )
        if ok and frame is not None:
            resized = cv2.resize(frame, (tw, th), interpolation=cv2.INTER_AREA)
            canvas[y0 + hdr:y0 + hdr + th, x0:x0 + tw] = resized
    cap.release()
    ok, buf = cv2.imencode(".jpg", canvas, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
    if ok:
        buf.tofile(str(out_jpg))


def audit_pacing_uniformity(files: list[pathlib.Path], max_third_drift: float = 0.20, strict: bool = False) -> None:
    """Verify 1/3 Start vs 1/3 Middle vs 1/3 End pacing uniformity (normalized per chapter if storyboard.json exists)."""
    if len(files) < 3:
        return
    rates: list[float] = []
    unit_label = "s/chunk"
    has_ch_meta = True
    temp_ch_rates: list[float] = []

    for f in files:
        dur = probe_duration(f)
        # Check matching ../<stem>/storyboard.json for chapters_count
        sb_cand = f.parent.parent / f.stem / "storyboard.json"
        ch_cnt = 0
        if sb_cand.exists():
            try:
                sd = json.loads(sb_cand.read_text(encoding="utf-8"))
                ch_cnt = int(sd.get("density_meta", {}).get("chapters_count") or 0)
            except Exception:
                ch_cnt = 0
        if ch_cnt > 0:
            temp_ch_rates.append(dur / float(ch_cnt))
        else:
            has_ch_meta = False
        rates.append(dur)

    if has_ch_meta and temp_ch_rates:
        rates = temp_ch_rates
        unit_label = "s/ch"

    n = len(rates)
    q = max(1, n // 3)
    t1 = sum(rates[:q]) / q
    t2 = sum(rates[q : 2 * q]) / max(1, (2 * q - q))
    t3 = sum(rates[2 * q :]) / max(1, (n - 2 * q))
    overall = sum(rates) / n
    d1 = (t1 - overall) / max(0.1, overall)
    d2 = (t2 - overall) / max(0.1, overall)
    d3 = (t3 - overall) / max(0.1, overall)
    worst = max(abs(d1), abs(d2), abs(d3))
    print(
        f"[UNIFORMITY] 1/3 Đầu: {t1:.1f}{unit_label} ({d1:+.1%}) | "
        f"1/3 Giữa: {t2:.1f}{unit_label} ({d2:+.1%}) | "
        f"1/3 Cuối: {t3:.1f}{unit_label} ({d3:+.1%}) | "
        f"Max drift: {worst:.1%} (limit ±{max_third_drift:.0%})",
        flush=True,
    )
    if worst > max_third_drift:
        msg = (
            f"[UNIFORMITY VIOLATION] Pacing across thirds drifts by {worst:.1%} (> ±{max_third_drift:.0%} allowed)! "
            f"Re-balance thin/bloated chunks before publishing."
        )
        print(msg, file=sys.stderr)
        if strict:
            sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Concatenate arc MP4s into one full-series recap MP4.")
    parser.add_argument("inputs", nargs="+", help="Ordered list of arc MP4 files")
    parser.add_argument("-o", "--output", required=True, help="Output full-series MP4 path")
    parser.add_argument("--qc-sheet", help="Optional master 4x4 QC contact sheet path")
    parser.add_argument("--strict-uniformity", action="store_true", help="Fail if 1/3 Start, Middle, or End pacing drifts > --max-third-drift")
    parser.add_argument("--max-third-drift", type=float, default=0.20, help="Max allowed 3-thirds pacing drift from overall mean (default 0.20 = ±20%%)")
    args = parser.parse_args()

    files = [pathlib.Path(p).resolve() for p in args.inputs]
    for f in files:
        if not f.exists():
            print(f"Missing input: {f}", file=sys.stderr)
            sys.exit(1)

    audit_pacing_uniformity(files, max_third_drift=args.max_third_drift, strict=args.strict_uniformity)

    out_mp4 = pathlib.Path(args.output).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    concat_txt = out_mp4.parent / "_concat_list.txt"
    lines = [f"file '{str(f).replace(chr(92), '/')}'" for f in files]
    concat_txt.write_text("\n".join(lines), encoding="utf-8")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-af", "aresample=async=1:first_pts=0",
        "-movflags", "+faststart", str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    dur = probe_duration(out_mp4)
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"Concatenated {len(files)} arcs -> {out_mp4} ({dur/60:.2f} min, {size_mb:.1f} MB)", flush=True)

    if args.qc_sheet:
        qc_path = pathlib.Path(args.qc_sheet).resolve()
        build_master_qc_sheet(out_mp4, qc_path)
        print(f"Master QC sheet saved -> {qc_path}", flush=True)


if __name__ == "__main__":
    main()

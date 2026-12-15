"""
Multi-Sample Voice Cloning & Denoising Builder for VieNeu-TTS v3 Turbo
======================================================================
Instead of cloning from a single short (often BGM-contaminated) clip, this tool:
  1. Accepts one or more long audio/video files (or a folder of clips).
  2. Decodes to 44.1 kHz mono (highpass 80 Hz) and denoises in 22s overlapping chunks
     using VieNeu's built-in resemble-enhance OnnxDenoiser (strips BGM/music cleanly).
  3. Cuts complete-sentence segments (4.5s - 6.8s) strictly at real inter-sentence pauses
     (zero mid-word cuts) and measures raw BGM floor & denoised SNR.
  4. Extracts 192-d speaker x-vectors across all clean segments, rejects outliers via
     cosine consensus (cos >= 0.84), and computes a norm-preserving Multi-Sample Centroid
     `speaker_emb` (up to 40 segments).
  5. Picks the cleanest complete-sentence 4.8s - 6.0s anchor for `ref_codes` (`codes`).
  6. Exports a fast, reusable `.json` voice profile (`speaker_emb` + `codes`) plus the
     clean denoised anchor `.wav`, and optionally runs a 6-tone Vietnamese stress test.

Usage:
    python scripts/clone_voice_multisample.py source1.m4a source2.m4a \\
        -o assets/voices/my_voice_profile.json \\
        --anchor-wav assets/voices/my_voice_ref.wav \\
        --benchmark out_test.wav
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import tempfile
import time
import numpy as np
import soundfile as sf


STRESS_TEST_LINES = [
    "Bác sĩ cứu người thì ai cũng khen, nhưng lỡ cứu sống một con quái vật thì sao.",
    "Đứng lặng giữa hành lang nhớ lại tiếng gào khóc đòi chồng đầy uất ức, anh bất chấp tất cả lao thẳng vào phòng mổ.",
    "Nỗi sợ hãi tột cùng trước cái chết khiến gã trộm run rẩy quỳ gối van xin trong bóng tối.",
    "Những nỗi dằn vặt cũ kỹ vẫn mãi ám ảnh gã bác sĩ trẻ giữa hành lang lạnh lẽo.",
]


def frame_rms_db(x: np.ndarray, sr: int, hop_ms: float = 20.0) -> np.ndarray:
    hop = max(1, int(round(sr * hop_ms / 1000.0)))
    n = len(x) // hop
    if n <= 0:
        return np.array([-80.0], dtype=np.float32)
    f = x[: n * hop].reshape(n, hop)
    rms = np.sqrt(np.mean(f * f, axis=1) + 1e-12)
    return (20.0 * np.log10(rms)).astype(np.float32)


def cos_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-9))


def decode_to_mono44(src: pathlib.Path, tmp_dir: pathlib.Path) -> tuple[np.ndarray, int]:
    dst = tmp_dir / f"{src.stem}_{abs(hash(str(src))) % 100000}.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "44100", "-af", "highpass=f=80", str(dst)],
        check=True,
    )
    wav, sr = sf.read(str(dst), dtype="float32")
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    return wav, sr


def denoise_long_audio(raw_wav: np.ndarray, sr: int, denoiser) -> np.ndarray:
    chunk_n = 22 * sr
    ov_n = 1 * sr
    out = np.zeros_like(raw_wav)
    wsum = np.zeros_like(raw_wav)
    pos = 0
    while pos < len(raw_wav):
        end = min(len(raw_wav), pos + chunk_n)
        part = raw_wav[pos:end]
        if len(part) < sr:
            break
        dpart = denoiser.denoise(part, sr)[: len(part)]
        win = np.ones(len(dpart), dtype=np.float32)
        if pos > 0:
            fi = min(ov_n, len(dpart) // 3)
            win[:fi] = np.linspace(0.0, 1.0, fi, dtype=np.float32)
        if end < len(raw_wav):
            fo = min(ov_n, len(dpart) // 3)
            win[-fo:] = np.linspace(1.0, 0.0, fo, dtype=np.float32)
        out[pos:end] += dpart * win
        wsum[pos:end] += win
        if end >= len(raw_wav):
            break
        pos += chunk_n - ov_n
    return np.where(wsum > 1e-6, out / np.maximum(wsum, 1e-6), raw_wav).astype(np.float32)


def segment_clean_utterances(raw_wav: np.ndarray, den_wav: np.ndarray, sr: int, label: str) -> list[dict]:
    hop_ms = 20.0
    hop = int(round(sr * hop_ms / 1000.0))
    den_db = frame_rms_db(den_wav, sr, hop_ms)
    raw_db = frame_rms_db(raw_wav, sr, hop_ms)

    is_pause = den_db < -32.0
    bounds = []
    i, n = 0, len(is_pause)
    while i < n:
        if is_pause[i]:
            j = i
            while j < n and is_pause[j]:
                j += 1
            if (j - i) >= 3:
                bounds.append((i + j) // 2)
            i = j
        else:
            i += 1

    segs: list[dict] = []
    bi = 0
    while bi < len(bounds) - 1:
        st = bounds[bi]
        best = None
        for k in range(bi + 1, len(bounds)):
            dur = (bounds[k] - st) * (hop_ms / 1000.0)
            if 4.5 <= dur <= 6.8:
                best = k
            elif dur > 6.8:
                break
        if best is not None:
            en = bounds[best]
            s_den = den_db[st:en]
            s_raw = raw_db[st:en]
            voiced = s_den > -31.0
            paused = s_den < -33.0
            sr_ratio = float(np.mean(voiced))
            if 0.65 <= sr_ratio <= 0.95 and np.sum(paused) >= 4:
                raw_bgm = float(np.percentile(s_raw[paused], 50))
                den_flr = float(np.percentile(s_den[paused], 50))
                sp_db = float(np.percentile(s_den[voiced], 70))
                w = den_wav[st * hop : min(len(den_wav), en * hop)].copy()
                pk = float(np.max(np.abs(w)))
                if 0.04 < pk < 0.995:
                    segs.append({
                        "source": label,
                        "start": round(st * hop_ms / 1000.0, 2),
                        "dur": round((en - st) * hop_ms / 1000.0, 2),
                        "raw_bgm": round(raw_bgm, 2),
                        "raw_snr": round(sp_db - raw_bgm, 2),
                        "den_snr": round(sp_db - den_flr, 2),
                        "wav": w,
                    })
            bi = best
        else:
            bi += 1
    return segs


def collect_inputs(paths: list[str]) -> list[pathlib.Path]:
    exts = {".wav", ".m4a", ".mp3", ".webm", ".ogg", ".flac", ".mp4", ".mkv"}
    out: list[pathlib.Path] = []
    for p_str in paths:
        p = pathlib.Path(p_str)
        if p.is_dir():
            out.extend(sorted([f for f in p.iterdir() if f.is_file() and f.suffix.lower() in exts]))
        elif p.is_file():
            out.append(p)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a multi-sample denoised VieNeu-TTS v3 Turbo voice profile (.json)")
    ap.add_argument("inputs", nargs="+", help="Source audio/video files or folder(s)")
    ap.add_argument("-o", "--output", required=True, help="Output multi-sample voice profile (.json)")
    ap.add_argument("--anchor-wav", default=None, help="Optional path to also save the cleanest denoised anchor .wav")
    ap.add_argument("--name", default="custom_multisample", help="Profile display name")
    ap.add_argument("--max-segments", type=int, default=32, help="Max clean segments averaged into speaker centroid (default: 32)")
    ap.add_argument("--min-cos", type=float, default=0.84, help="Outlier rejection cosine threshold (default: 0.84)")
    ap.add_argument("--benchmark", default=None, help="Optional output .wav path for a 6-tone Vietnamese stress test")
    args = ap.parse_args()

    t0 = time.time()
    src_files = collect_inputs(args.inputs)
    if not src_files:
        raise FileNotFoundError(f"No valid audio/video inputs found in: {args.inputs}")

    from vieneu import Vieneu

    print(f"[1/4] Loading VieNeu-TTS v3 Turbo (backend=auto, precision=fp32)...")
    tts = Vieneu(backend="auto", precision="fp32")
    eng = tts.engine
    den = eng.denoiser
    spk_enc = eng._ensure_speaker_encoder()

    all_segs: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="vieneu_ms_") as td:
        tmp_dir = pathlib.Path(td)
        print(f"[2/4] Decoding, denoising & pause-segmenting {len(src_files)} source file(s)...")
        for sf_path in src_files:
            raw_w, sr = decode_to_mono44(sf_path, tmp_dir)
            den_w = denoise_long_audio(raw_w, sr, den) if den is not None else raw_w
            segs = segment_clean_utterances(raw_w, den_w, sr, sf_path.stem)
            print(f"      {sf_path.name}: {len(raw_w)/sr:.1f}s -> {len(segs)} clean complete-sentence segments")
            all_segs.extend(segs)

        if not all_segs:
            raise RuntimeError("No clean segments found! Ensure source audio contains clear speech.")

        print(f"[3/4] Extracting 192-d x-vectors across {len(all_segs)} segments & building outlier-rejected centroid...")
        for s in all_segs:
            s["emb"] = spk_enc.embed(s["wav"], 44100)
            s["norm"] = float(np.linalg.norm(s["emb"]))

        u1 = np.mean([s["emb"] / (s["norm"] + 1e-9) for s in all_segs], axis=0)
        u1 /= (np.linalg.norm(u1) + 1e-9)

        inliers = [s for s in all_segs if cos_sim(s["emb"], u1) >= args.min_cos]
        if len(inliers) < 3:
            inliers = sorted(all_segs, key=lambda s: cos_sim(s["emb"], u1), reverse=True)[: max(3, len(all_segs) // 2)]

        inliers.sort(key=lambda s: s["raw_snr"] * 0.5 + s["den_snr"] * 0.25 + cos_sim(s["emb"], u1) * 25.0, reverse=True)
        selected = inliers[: min(args.max_segments, len(inliers))]

        med_norm = float(np.median([s["norm"] for s in selected]))
        u2 = np.mean([s["emb"] / (s["norm"] + 1e-9) for s in selected], axis=0)
        u2 /= (np.linalg.norm(u2) + 1e-9)
        master_emb = (u2 * med_norm).astype(np.float32)

        for s in selected:
            s["cos_master"] = cos_sim(s["emb"], master_emb)

        # Pick cleanest 4.8s - 6.0s anchor for ref_codes (matches studio preset 50-75 frame sweet spot)
        short_pool = [s for s in selected if 4.6 <= s["dur"] <= 6.2] or selected
        best_anchor = max(
            short_pool,
            key=lambda s: s["raw_snr"] + 20.0 * s["cos_master"] + 0.12 * min(s["den_snr"], 80.0),
        )
        aw = best_anchor["wav"].copy()
        rms = float(np.sqrt(np.mean(aw * aw) + 1e-12))
        if rms > 1e-4:
            aw = np.clip(aw * (0.11 / rms), -0.95, 0.95).astype(np.float32)

        anchor_tmp = pathlib.Path(args.anchor_wav) if args.anchor_wav else (tmp_dir / "best_anchor.wav")
        anchor_tmp.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(anchor_tmp), aw, 44100)
        _, ref_codes = eng.prepare_reference(str(anchor_tmp), denoise=False, use_ref_codes=True)

        print(f"      Centroid: {len(selected)} segments | norm={np.linalg.norm(master_emb):.3f}")
        print(
            f"      Anchor: {best_anchor['source']}@{best_anchor['start']}s ({best_anchor['dur']}s, "
            f"raw_SNR={best_anchor['raw_snr']}dB, den_SNR={best_anchor['den_snr']}dB, "
            f"cos={best_anchor['cos_master']:.4f}, codes={ref_codes.shape})"
        )

        bench_cos = None
        if args.benchmark:
            print(f"[4/4] Running 6-tone Vietnamese stress test -> {args.benchmark} ...")
            np.random.seed(42)
            vdict = {"speaker_emb": master_emb, "codes": ref_codes}
            pause = np.zeros(int(48000 * 0.24), dtype=np.float32)
            parts = []
            for line in STRESS_TEST_LINES:
                parts.append(tts.infer(line, voice=vdict, use_ref_codes=True, temperature=0.45, top_k=10, top_p=0.82, repetition_penalty=1.15))
                parts.append(pause)
            full = np.concatenate(parts)
            bp = pathlib.Path(args.benchmark)
            bp.parent.mkdir(parents=True, exist_ok=True)
            tts.save(full, str(bp))
            bench_cos = round(cos_sim(spk_enc.embed(full, 48000), master_emb), 4)
            print(f"      Stress-test similarity cos(gen, master_centroid) = {bench_cos:.4f}")

        profile = {
            "name": args.name,
            "description": f"Multi-sample {len(selected)}-segment centroid + clean {best_anchor['dur']}s anchor",
            "recommended_sampling": {
                "precision": "fp32",
                "temperature": 0.45,
                "top_k": 10,
                "top_p": 0.82,
                "repetition_penalty": 1.15,
            },
            "metrics": {
                "centroid_segments": len(selected),
                "centroid_norm": round(float(np.linalg.norm(master_emb)), 4),
                "anchor_source": f"{best_anchor['source']}@{best_anchor['start']}s",
                "anchor_duration_sec": best_anchor["dur"],
                "anchor_codes_shape": list(ref_codes.shape),
                "benchmark_cos_similarity": bench_cos,
            },
            "speaker_emb": [round(float(x), 6) for x in master_emb.reshape(-1)],
            "codes": ref_codes.tolist(),
        }
        out_p = pathlib.Path(args.output)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
        print(f"DONE in {time.time() - t0:.1f}s -> {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()

"""Phase 2 & 3 (clone-youtube v3.0): Deep Reference-Method Deduction, Cold-Open vs Body Grammar, Visual Drawing/Sourcing Physics, OCR & 3-Stem Audio Forensics.

v3.0 Upgrades Learned from Production Dual-Skill Suites (`caibat-studio` v6.7, `vutudigital-studio`, `al-anime + manga-recap`):
  1. Multi-Layer Reference Production-Method Reasoning (`diagnose_creator_production_method`):
     Deduces HOW the reference creator actually produces every layer:
       - Visual Creation vs Sourcing Physics: separates Camera Photo/B-Roll sensor texture from Drawn Flat/Vector/Neo-Brutalist UI Cards,
         detects Neo-Brutalist hard offset shadows & notebook surfaces, detects live GitHub/Web/Press captures via OCR, and classifies across 9 archetypes
         (including `code_drawn_cards_plus_live_web_capture` and multi-material `press_broll_documentary`).
  2. Dedicated Cold-Open (`0:00–60s`) vs Body Grammar Separation (`cold_open_dna` + `cold_open_0_60s_sheet.jpg`):
     Measures material-switching frequency & pacing in the opening 60s separately from the main body so generated skills never flatten a 6-surface documentary cold-open into monotonous white boxes or raw long clips.
  3. Progressive Intra-Scene Speak-To-Reveal Forensics (`progressive_reveal_dna`):
     Detects step-by-step sub-element reveals (`MG_BEAT` chains on locked canvases) + directional `WIPE` transitions, automatically activating Zero-Spoiler Speak-To-Reveal (`visibility: hidden` until spoken cue).
  4. Native Aspect-Ratio Contact Sheets (`9:16` vertical `360x640` 4x2 grids vs `16:9` landscape `640x360` 3x3 grids) + dHash Unique Archetype Sheets.
  5. 3-Stem UVR MDX-Net Acoustic Forensics (`vocals.wav`, `music.wav`, `effects.wav`):
     Measures Voice F0, 5-band EQ, 3-tier micro-pauses, BGM BPM/Key/Ducking (including 0% BGM detection), Foley density, and broadcast LUFS (`-14` Reels vs `-16` YouTube).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path

import cv2
import librosa
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from env_resolver import assert_local_only_args, clean_local_env, resolve_toolchain

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False

KRUMHANSL_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KRUMHANSL_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
PITCH_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _rgb_hex(rgb: list[int] | np.ndarray) -> str:
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def _compute_dhash_gray(gray_small: np.ndarray) -> int:
    resized = cv2.resize(gray_small, (9, 8), interpolation=cv2.INTER_AREA)
    diff = resized[:, 1:] > resized[:, :-1]
    bits = 0
    for b in diff.flatten():
        bits = (bits << 1) | int(bool(b))
    return bits


def _hamming64(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def probe_media_info(ffprobe: str, video_path: Path) -> dict:
    cmd = [ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video_path)]
    r = subprocess.run(cmd, capture_output=True, text=True, env=clean_local_env(), timeout=20)
    data = json.loads(r.stdout or "{}")
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    w = int(v_stream.get("width") or 0)
    h = int(v_stream.get("height") or 0)
    # Respect rotation tags on mobile/Reels MP4s
    rot = 0
    for sd in v_stream.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    tags_rot = (v_stream.get("tags") or {}).get("rotate")
    if tags_rot and str(tags_rot).lstrip("-").isdigit():
        rot = abs(int(tags_rot))
    if rot in (90, 270) and w > h:
        w, h = h, w

    fps_raw = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1"
    num, den = (fps_raw.split("/") + ["1"])[:2]
    fps = round(float(num) / max(1.0, float(den)), 3)
    dur = float(data.get("format", {}).get("duration") or v_stream.get("duration") or 0.0)
    ratio = round(w / h, 4) if h > 0 else 1.7778
    orientation = "landscape_16_9" if ratio >= 1.25 else ("vertical_9_16" if ratio <= 0.80 else "square_or_4_5")
    return {
        "file": str(video_path),
        "width": w,
        "height": h,
        "aspect_ratio": ratio,
        "orientation": orientation,
        "fps": fps,
        "duration_sec": round(dur, 2),
        "video_codec": v_stream.get("codec_name"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "audio_codec": a_stream.get("codec_name"),
        "audio_sample_rate": int(a_stream.get("sample_rate") or 0),
        "bitrate_kbps": round(int(data.get("format", {}).get("bit_rate") or 0) / 1000.0, 1),
    }


def run_rea_video_local(rea_cli: str | None, video_path: Path, sample_out: Path, skip_decompose: bool = False, fast_stems: bool = False) -> dict:
    if fast_stems or not rea_cli or not os.path.exists(rea_cli):
        return {"available": False, "fast_stems_fallback": bool(fast_stems)}

    rea_dir = sample_out / "rea"
    rea_dir.mkdir(parents=True, exist_ok=True)
    stems_dir = rea_dir / "stems"
    breakdown_path = rea_dir / "breakdown.json"

    try:
        if not skip_decompose and not breakdown_path.exists():
            cmd = [rea_cli, "decompose", str(video_path), "-o", str(rea_dir), "--lang", "en", "--no-asr"]
            assert_local_only_args(cmd)
            print(f"    [rea-video local] Decomposing 11-class shots & UVR 3-stems for {video_path.name}...", flush=True)
            subprocess.run(cmd, capture_output=True, text=True, env=clean_local_env(), timeout=1200)
        elif skip_decompose and not (stems_dir / "vocals.wav").exists():
            cmd = [rea_cli, "stems", str(video_path), "-o", str(rea_dir)]
            assert_local_only_args(cmd)
            print(f"    [rea-video local] Separating UVR 3-stems for {video_path.name}...", flush=True)
            subprocess.run(cmd, capture_output=True, text=True, env=clean_local_env(), timeout=120)
    except subprocess.TimeoutExpired:
        print(f"    [rea-video local] UVR timeout on {video_path.name}; falling back to fast STFT vocal/music stem estimator.", flush=True)

    summary = {"available": True, "rea_dir": str(rea_dir)}
    for cand_dir in (stems_dir, stems_dir / "stems"):
        if (cand_dir / "vocals.wav").exists():
            summary["vocals_wav"] = str(cand_dir / "vocals.wav")
        if (cand_dir / "music.wav").exists():
            summary["music_wav"] = str(cand_dir / "music.wav")
        if (cand_dir / "effects.wav").exists():
            summary["effects_wav"] = str(cand_dir / "effects.wav")
    if (rea_dir / "storyboard.jpg").exists():
        summary["storyboard_jpg"] = str(rea_dir / "storyboard.jpg")

    if breakdown_path.exists():
        try:
            bd = json.loads(breakdown_path.read_text(encoding="utf-8"))
            shots = bd.get("shots") or []
            tax_counts: dict[str, int] = {}
            trans_counts: dict[str, int] = {}
            for s in shots:
                lbl = s.get("label") or s.get("top_label") or "unknown"
                tax_counts[lbl] = tax_counts.get(lbl, 0) + 1
                tr = (s.get("transition") or {}).get("type") or "cut"
                trans_counts[tr] = trans_counts.get(tr, 0) + 1
            total_s = max(1, len(shots))
            summary["rea_shot_count"] = len(shots)
            summary["taxonomy_distribution"] = {k: round(v / total_s, 3) for k, v in sorted(tax_counts.items(), key=lambda x: -x[1])}
            summary["rea_transitions"] = {k: round(v / total_s, 3) for k, v in sorted(trans_counts.items(), key=lambda x: -x[1])}
        except Exception as e:
            summary["parse_warning"] = str(e)
    return summary


def ensure_audio_stems(ffmpeg: str, video_path: Path, sample_out: Path, rea_info: dict) -> tuple[Path, Path, Path]:
    audio_dir = sample_out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    orig_wav = audio_dir / "original_24k.wav"
    if not orig_wav.exists():
        subprocess.run(
            [ffmpeg, "-y", "-v", "error", "-i", str(video_path), "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", str(orig_wav)],
            check=True,
            env=clean_local_env(),
            timeout=180,
        )

    uvr_voc = rea_info.get("vocals_wav")
    uvr_mus = rea_info.get("music_wav")
    if uvr_voc and uvr_mus and os.path.exists(uvr_voc) and os.path.exists(uvr_mus):
        return orig_wav, Path(uvr_voc), Path(uvr_mus)

    voc_fallback = audio_dir / "vocals_est.wav"
    mus_fallback = audio_dir / "music_est.wav"
    if not voc_fallback.exists() or not mus_fallback.exists():
        y, sr = librosa.load(str(orig_wav), sr=24000, mono=True)
        S = librosa.stft(y, n_fft=1024, hop_length=256)
        freqs = librosa.fft_frequencies(sr=sr, n_fft=1024)
        vocal_mask = ((freqs >= 85) & (freqs <= 4200)).astype(np.float32)[:, None]
        sf.write(str(voc_fallback), librosa.istft(S * vocal_mask, hop_length=256), sr)
        sf.write(str(mus_fallback), librosa.istft(S * (1.0 - 0.85 * vocal_mask), hop_length=256), sr)
    return orig_wav, voc_fallback, mus_fallback


def measure_broadcast_loudness(ffmpeg: str, video_path: Path) -> dict:
    cmd = [ffmpeg, "-hide_banner", "-nostats", "-i", str(video_path), "-af", "ebur128=peak=true", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, env=clean_local_env(), timeout=180)
    txt = r.stderr or ""
    m_i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", txt)
    m_lra = re.findall(r"LRA:\s*(-?\d+(?:\.\d+)?)\s*LU", txt)
    m_tp = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", txt)
    return {
        "integrated_lufs": float(m_i[-1]) if m_i else None,
        "lra_lu": float(m_lra[-1]) if m_lra else None,
        "true_peak_dbtp": float(m_tp[-1]) if m_tp else None,
    }


def _ocr_sample_frames_local(video_path: Path, sample_times: list[float]) -> dict:
    """Use local winocr across sampled frames to measure on-screen text density, layout zones, hardsub & UI/press clues."""
    if not HAS_WINOCR or not sample_times:
        return {
            "ocr_available": False,
            "hardsub_detected": False,
            "median_words_on_screen": None,
            "live_repo_or_web_ui_hits": 0,
            "press_or_source_tag_hits": 0,
            "numbered_step_card_hits": 0,
        }

    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
    h_vid = max(1, int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080))
    w_vid = max(1, int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920))

    pil_frames = []
    for t in sample_times[:24]:
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(total - 1, max(0, int(round(t * fps)))))
        ok, bgr = cap.read()
        if ok:
            pil_frames.append(Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
    cap.release()

    if not pil_frames:
        return {
            "ocr_available": True,
            "hardsub_detected": False,
            "median_words_on_screen": 0,
            "live_repo_or_web_ui_hits": 0,
            "press_or_source_tag_hits": 0,
            "numbered_step_card_hits": 0,
        }

    async def _run_batch():
        out = []
        for im in pil_frames:
            for lang_tag in ("vi", "en"):
                try:
                    res = await winocr.recognize_pil(im, lang=lang_tag)
                    out.append(res)
                    break
                except Exception:
                    continue
        return out

    try:
        results = asyncio.run(_run_batch())
    except Exception:
        return {
            "ocr_available": False,
            "hardsub_detected": False,
            "median_words_on_screen": None,
            "live_repo_or_web_ui_hits": 0,
            "press_or_source_tag_hits": 0,
            "numbered_step_card_hits": 0,
        }

    word_counts = []
    bottom_sub_band_hits = 0
    bottom_texts = []
    zone_counts = {"top_header": 0, "center_stage": 0, "bottom_lower_third_or_sub": 0}
    web_repo_hits = 0
    press_source_hits = 0
    step_card_hits = 0
    top_header_texts = []

    repo_pat = re.compile(r"\b(github|stars?|forks?|readme|mit\s+license|https?://|www\.|[a-z0-9_-]+/[a-z0-9_.-]+|chatgpt|claude|prompt|token|repo)\b", re.I)
    press_pat = re.compile(r"\b(nguồn\s*:|vnexpress|cafef|tuổi\s*trẻ|thanh\s*niên|forbes|bloomberg|reuters|vtv\d*|vietcetera|báo\s*cáo|thị\s*phần|tỷ\s*đồng)\b", re.I)
    step_pat = re.compile(r"\b(bước\s*[1-9]|step\s*[1-9]|câu\s*[1-9]|#[1-9]\b|0[1-6]\b|hồi\s*[1-6]|chặng\s*[1-6])\b", re.I)

    for res in results:
        lines = getattr(res, "lines", []) or []
        frame_words = 0
        has_bottom_centered_line = False
        frame_txt_parts = []
        for ln in lines:
            txt = (getattr(ln, "text", "") or "").strip()
            if not txt:
                continue
            frame_txt_parts.append(txt)
            words = getattr(ln, "words", []) or []
            frame_words += max(1, len(txt.split()))
            if words:
                rects = [getattr(w, "bounding_rect", None) for w in words if getattr(w, "bounding_rect", None) is not None]
                if rects:
                    yc = statistics.mean([(r.y + r.height * 0.5) / float(h_vid) for r in rects])
                    xc = statistics.mean([(r.x + r.width * 0.5) / float(w_vid) for r in rects])
                    if yc < 0.20:
                        zone_counts["top_header"] += 1
                        top_header_texts.append(txt.lower())
                    elif yc > 0.74:
                        zone_counts["bottom_lower_third_or_sub"] += 1
                        if 0.22 <= xc <= 0.78 and 2 <= len(txt.split()) <= 14:
                            has_bottom_centered_line = True
                            bottom_texts.append(txt.lower())
                    else:
                        zone_counts["center_stage"] += 1

        joined = " ".join(frame_txt_parts)
        if repo_pat.search(joined):
            web_repo_hits += 1
        if press_pat.search(joined):
            press_source_hits += 1
        if step_pat.search(joined):
            step_card_hits += 1
        word_counts.append(frame_words)
        if has_bottom_centered_line:
            bottom_sub_band_hits += 1

    n_f = max(1, len(results))
    sub_hit_rate = bottom_sub_band_hits / float(n_f)
    unique_bottom_ratio = len(set(bottom_texts)) / float(max(1, len(bottom_texts)))
    hardsub_detected = bool(sub_hit_rate >= 0.42 and unique_bottom_ratio >= 0.55 and len(bottom_texts) >= 4)
    tot_z = max(1, sum(zone_counts.values()))

    # Persistent brand header badge check (e.g., [ MISHA AI ] or recurring top badge)
    persistent_header_badge = False
    if len(top_header_texts) >= max(3, int(n_f * 0.35)):
        most_common_hdr = max(set(top_header_texts), key=top_header_texts.count)
        if top_header_texts.count(most_common_hdr) >= max(2, int(n_f * 0.25)):
            persistent_header_badge = True

    return {
        "ocr_available": True,
        "frames_scanned": len(results),
        "median_words_on_screen": round(float(statistics.median(word_counts)), 1) if word_counts else 0.0,
        "p90_words_on_screen": round(float(np.percentile(word_counts, 90)), 1) if word_counts else 0.0,
        "hardsub_detected": hardsub_detected,
        "bottom_caption_hit_rate": round(sub_hit_rate, 3),
        "persistent_top_brand_header_detected": persistent_header_badge,
        "live_repo_or_web_ui_hits": web_repo_hits,
        "press_or_source_tag_hits": press_source_hits,
        "numbered_step_card_hits": step_card_hits,
        "spatial_text_zones_share": {k: round(v / float(tot_z), 3) for k, v in zone_counts.items()},
    }


def _detect_flat_drawn_and_neobrutal_card(small_bgr: np.ndarray, gray: np.ndarray, luma: float, sat: float) -> tuple[bool, bool]:
    """Distinguish code/AE-drawn flat graphics & Neo-Brutalist hard-shadow cards from camera photos.

    - `is_flat_drawn`: high share of zero-gradient solid-fill pixels (>= 54%) combined with crisp vector/text edges.
    - `is_neobrutal_card`: warm cream/pastel background + crisp dark interior card border & hard dark offset shadow.
    """
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    flat_ratio = float(np.mean(mag < 6.5))
    crisp_edge_ratio = float(np.mean(mag > 85.0))

    # Quantize RGB into 4x4x4 = 64 bins to measure solid palette dominance
    q = (small_bgr.astype(np.int32) // 64)
    bins = q[:, :, 0] * 16 + q[:, :, 1] * 4 + q[:, :, 2]
    counts = np.bincount(bins.ravel(), minlength=64)
    top3_share = float(np.sum(np.sort(counts)[-3:])) / float(bins.size)

    is_flat_drawn = bool(flat_ratio >= 0.54 and top3_share >= 0.56 and crisp_edge_ratio >= 0.012)

    # Neo-Brutalist signature: bright paper/pastel outer margin + dark border/hard shadow pixels inside central stage
    h, w = gray.shape[:2]
    border_ring = np.concatenate([
        gray[: max(2, int(h * 0.08)), :].ravel(),
        gray[min(h - 1, int(h * 0.92)) :, :].ravel(),
        gray[:, : max(2, int(w * 0.07))].ravel(),
        gray[:, min(w - 1, int(w * 0.93)) :].ravel(),
    ])
    ring_bright = float(np.mean(border_ring > 188))
    core = gray[int(h * 0.14) : int(h * 0.86), int(w * 0.08) : int(w * 0.92)]
    dark_ink_share = float(np.mean(core < 42))
    # Offset shadow check: dark horizontal & vertical bars thicker than 1px line art
    is_neobrutal = bool(
        is_flat_drawn
        and ring_bright >= 0.58
        and luma >= 165.0
        and sat <= 92.0
        and 0.025 <= dark_ink_share <= 0.34
        and crisp_edge_ratio >= 0.022
    )
    return is_flat_drawn, is_neobrutal


def _detect_directional_wipe(prev_rgb: np.ndarray, cur_rgb: np.ndarray) -> bool:
    """Detect left/right/diagonal wipe curtain transitions between consecutive 10Hz samples."""
    diff = np.max(np.abs(cur_rgb.astype(np.int16) - prev_rgb.astype(np.int16)), axis=2) > 28
    tot = float(np.mean(diff))
    if not (0.22 <= tot <= 0.78):
        return False
    col_profile = np.mean(diff, axis=0)
    row_profile = np.mean(diff, axis=1)
    # One half mostly changed (>0.65) while opposite third mostly unchanged (<0.15)
    w = len(col_profile)
    h = len(row_profile)
    horiz_asym = abs(float(np.mean(col_profile[: w // 3])) - float(np.mean(col_profile[-w // 3 :])))
    vert_asym = abs(float(np.mean(row_profile[: h // 3])) - float(np.mean(row_profile[-h // 3 :])))
    return bool(max(horiz_asym, vert_asym) >= 0.56)


def analyze_visual_forensics(video_path: Path, sample_out: Path, max_sheets: int = 14) -> tuple[dict, list[dict]]:
    """Scan video at ~10 Hz with native aspect awareness to deduce cuts, wipes, reveals, drawing vs B-roll physics & Cold-Open grammar."""
    cap = cv2.VideoCapture(str(video_path))
    native_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    raw_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920)
    raw_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080)
    is_vertical = raw_h > raw_w
    probe_size = (180, 320) if is_vertical else (320, 180)
    flow_size = (90, 160) if is_vertical else (160, 90)

    dur = total_frames / max(1.0, native_fps)
    step = max(1, int(round(native_fps / 10.0)))

    events: list[dict] = []
    palette_samples = []
    lum_means, sat_means = [], []
    dark_frame_share, light_paper_share, sampled_count = 0, 0, 0
    flat_drawn_hits, neobrutal_card_hits = 0, 0
    large_face_hits, comic_ink_hits, face_checked_count = 0, 0, 0

    face_cascade = None
    try:
        fc_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
        if os.path.exists(fc_path):
            face_cascade = cv2.CascadeClassifier(fc_path)
    except Exception:
        face_cascade = None

    # Per-shot motion, surface & reveal accumulators: (start_t, end_t, motion_class, surface_class, mg_beats_inside)
    shot_records: list[dict] = []
    cur_shot_start = 0.0
    cur_shot_flows: list[tuple[float, float]] = []
    cur_shot_frozen_ratios: list[float] = []
    cur_shot_lumas: list[float] = []
    cur_shot_flat_flags: list[bool] = []
    cur_shot_mg_beats = 0

    prev_small = None
    prev_gray = None
    prev_hist = None
    prev_luma = None
    last_cut_t = -1.0
    last_beat_t = -1.0

    frame_idx = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if frame_idx % step != 0:
            frame_idx += 1
            continue

        t = frame_idx / native_fps
        sampled_count += 1
        small_bgr = cv2.resize(bgr, probe_size, interpolation=cv2.INTER_AREA)
        small_rgb = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2RGB)
        hsv = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2GRAY)
        dh = _compute_dhash_gray(gray)

        if not events:
            events.append({"time": 0.0, "kind": "START", "score": 1.0, "dhash": dh})
            last_cut_t = 0.0
            last_beat_t = 0.0
            cur_shot_start = 0.0

        luma = float(np.mean(gray))
        sat = float(np.mean(hsv[:, :, 1]))
        lum_means.append(luma)
        sat_means.append(sat)
        if luma < 58:
            dark_frame_share += 1
        elif luma > 180 and sat < 62:
            light_paper_share += 1

        is_flat, is_neobrutal = _detect_flat_drawn_and_neobrutal_card(small_bgr, gray, luma, sat)
        if is_flat:
            flat_drawn_hits += 1
        if is_neobrutal:
            neobrutal_card_hits += 1

        cur_shot_lumas.append(luma)
        cur_shot_flat_flags.append(is_flat)

        if sampled_count % 12 == 1:
            palette_samples.append(cv2.resize(small_rgb, (72, 72), interpolation=cv2.INTER_AREA))
            face_checked_count += 1
            if face_cascade is not None:
                faces = face_cascade.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=4, minSize=(32, 32))
                area_tot = float(probe_size[0] * probe_size[1])
                if any((fw * fh) / area_tot >= 0.045 for (_, _, fw, fh) in faces):
                    large_face_hits += 1
            edges = cv2.Canny(gray, 80, 180)
            edge_density = float(np.mean(edges > 0))
            if sat < 34.0 and edge_density >= 0.065 and float(np.std(gray)) >= 52.0 and not is_neobrutal:
                comic_ink_hits += 1

        hist = cv2.calcHist([hsv], [0, 1], None, [24, 16], [0, 180, 0, 256])
        cv2.normalize(hist, hist)

        if prev_small is not None and prev_gray is not None and prev_hist is not None and prev_luma is not None:
            diff = np.abs(small_rgb.astype(np.int16) - prev_small.astype(np.int16))
            max_ch_diff = np.max(diff, axis=2)
            changed_area = float(np.mean(max_ch_diff > 28))
            frozen_area = float(np.mean(max_ch_diff <= 3))
            hist_dist = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
            luma_jump = luma - prev_luma

            is_new_cut = False
            if luma > 225 and luma_jump > 45 and (t - last_cut_t) >= 0.32:
                events.append({"time": round(t, 2), "kind": "FLASH", "score": round(changed_area, 3), "dhash": dh})
                last_cut_t = t
                last_beat_t = t
                is_new_cut = True
            elif (t - last_cut_t) >= 0.32 and _detect_directional_wipe(prev_small, small_rgb) and hist_dist >= 0.16:
                events.append({"time": round(t, 2), "kind": "WIPE", "score": round(changed_area, 3), "dhash": dh})
                last_cut_t = t
                last_beat_t = t
                is_new_cut = True
            elif ((changed_area >= 0.28 and hist_dist >= 0.22) or changed_area >= 0.46) and (t - last_cut_t) >= 0.28:
                events.append({"time": round(t, 2), "kind": "CUT", "score": round(changed_area, 3), "dhash": dh})
                last_cut_t = t
                last_beat_t = t
                is_new_cut = True
            elif 0.018 <= changed_area < 0.28 and (t - last_beat_t) >= 0.52:
                events.append({"time": round(t, 2), "kind": "MG_BEAT", "score": round(changed_area, 3), "dhash": dh})
                last_beat_t = t
                if frozen_area >= 0.55:
                    cur_shot_mg_beats += 1
            else:
                g1 = cv2.resize(prev_gray, flow_size)
                g2 = cv2.resize(gray, flow_size)
                flow = cv2.calcOpticalFlowFarneback(g1, g2, None, 0.5, 2, 13, 2, 5, 1.1, 0)
                mag = np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)
                flow_std = float(np.std(flow[..., 0]) + np.std(flow[..., 1]))
                flow_mean = float(np.mean(mag))
                cur_shot_flows.append((flow_mean, flow_std))
                cur_shot_frozen_ratios.append(frozen_area)

            if is_new_cut:
                if cur_shot_flows or cur_shot_lumas:
                    m_cls = _classify_shot_source_physics(cur_shot_flows, cur_shot_frozen_ratios, cur_shot_flat_flags)
                    med_l = float(statistics.median(cur_shot_lumas)) if cur_shot_lumas else 128.0
                    s_cls = (
                        "dark_code_canvas"
                        if (m_cls == "code_graphic" and med_l < 78)
                        else ("light_paper_or_card" if (m_cls == "code_graphic" and med_l >= 165) else m_cls)
                    )
                    shot_records.append({
                        "start": round(cur_shot_start, 2),
                        "end": round(t, 2),
                        "motion_class": m_cls,
                        "surface_material": s_cls,
                        "mg_beats": cur_shot_mg_beats,
                    })
                cur_shot_start = t
                cur_shot_flows, cur_shot_frozen_ratios = [], []
                cur_shot_lumas, cur_shot_flat_flags = [], []
                cur_shot_mg_beats = 0

        prev_small = small_rgb
        prev_gray = gray
        prev_hist = hist
        prev_luma = luma
        frame_idx += 1

    if cur_shot_flows or cur_shot_lumas:
        m_cls = _classify_shot_source_physics(cur_shot_flows, cur_shot_frozen_ratios, cur_shot_flat_flags)
        med_l = float(statistics.median(cur_shot_lumas)) if cur_shot_lumas else 128.0
        s_cls = (
            "dark_code_canvas"
            if (m_cls == "code_graphic" and med_l < 78)
            else ("light_paper_or_card" if (m_cls == "code_graphic" and med_l >= 165) else m_cls)
        )
        shot_records.append({
            "start": round(cur_shot_start, 2),
            "end": round(dur, 2),
            "motion_class": m_cls,
            "surface_material": s_cls,
            "mg_beats": cur_shot_mg_beats,
        })
    cap.release()

    tot_rec = max(1, len(shot_records))
    source_mix = {
        "video_broll_share": round(sum(1 for x in shot_records if x["motion_class"] == "video_broll") / float(tot_rec), 3),
        "still_ken_burns_share": round(sum(1 for x in shot_records if x["motion_class"] == "still_ken_burns") / float(tot_rec), 3),
        "locked_code_graphic_share": round(sum(1 for x in shot_records if x["motion_class"] == "code_graphic") / float(tot_rec), 3),
        "flat_drawn_frame_share": round(flat_drawn_hits / max(1, sampled_count), 3),
        "neobrutal_hard_shadow_card_share": round(neobrutal_card_hits / max(1, sampled_count), 3),
    }

    # Progressive Intra-Scene Speak-To-Reveal Forensics
    progressive_shots = sum(1 for x in shot_records if x["mg_beats"] >= 2)
    mg_n = sum(1 for e in events if e["kind"] == "MG_BEAT")
    progressive_reveal_dna = {
        "progressive_reveal_shots": progressive_shots,
        "progressive_reveal_shot_share": round(progressive_shots / float(tot_rec), 3),
        "total_intra_shot_sub_reveals": mg_n,
        "zero_spoiler_speak_to_reveal_recommended": bool(progressive_shots >= 1 or mg_n >= 3 or source_mix["locked_code_graphic_share"] >= 0.22),
    }

    # Cold-Open (0:00 - min(60s, 35% dur)) vs Body Material Alternation Forensics
    cold_end = min(60.0, max(12.0, dur * 0.35)) if dur >= 75.0 else min(12.0, dur * 0.30)
    cold_shots = [s for s in shot_records if s["start"] < cold_end]
    body_shots = [s for s in shot_records if s["start"] >= cold_end]
    cold_mats = [s["surface_material"] for s in cold_shots]
    cold_switches = sum(1 for i in range(len(cold_mats) - 1) if cold_mats[i] != cold_mats[i + 1])
    cold_open_dna = {
        "window_sec": round(cold_end, 1),
        "shot_count": len(cold_shots),
        "distinct_surface_materials": sorted(set(cold_mats)),
        "material_switch_rate": round(cold_switches / max(1, len(cold_mats) - 1), 3) if len(cold_mats) >= 2 else 0.0,
        "is_multi_material_cold_open": bool(len(set(cold_mats)) >= 3 and cold_switches >= 3),
        "body_shot_count": len(body_shots),
    }

    hard_cuts = [e["time"] for e in events if e["kind"] in ("START", "CUT", "FLASH", "WIPE")]
    all_beats = [e["time"] for e in events]
    hard_cuts_end = hard_cuts + ([dur] if dur > hard_cuts[-1] + 0.3 else [])
    all_beats_end = all_beats + ([dur] if dur > all_beats[-1] + 0.3 else [])

    def _interval_stats(ts: list[float], t0: float, t1: float) -> dict:
        pts = [t for t in ts if t0 <= t <= t1]
        if len(pts) < 2:
            return {"count": max(0, len(pts) - 1), "median_sec": round(max(0.0, t1 - t0), 2), "max_hold_sec": round(max(0.0, t1 - t0), 2)}
        gaps = [pts[i + 1] - pts[i] for i in range(len(pts) - 1) if (pts[i + 1] - pts[i]) >= 0.18]
        if not gaps:
            return {"count": 0, "median_sec": 0.0, "max_hold_sec": 0.0}
        return {
            "count": len(gaps),
            "median_sec": round(float(statistics.median(gaps)), 2),
            "mean_sec": round(float(statistics.mean(gaps)), 2),
            "p25_sec": round(float(np.percentile(gaps, 25)), 2),
            "p75_sec": round(float(np.percentile(gaps, 75)), 2),
            "max_hold_sec": round(float(max(gaps)), 2),
        }

    outro_start = max(0.0, dur - min(35.0, dur * 0.15))
    body_start = min(cold_end, dur * 0.25)

    palette = []
    if palette_samples:
        mega = np.vstack(palette_samples).reshape((-1, 3)).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 25, 1.0)
        k = 8
        _, labels, centers = cv2.kmeans(mega, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
        counts = np.bincount(labels.flatten(), minlength=k)
        for idx in np.argsort(-counts):
            c = centers[idx].astype(int).tolist()
            palette.append({"hex": _rgb_hex(c), "rgb": c, "share": round(float(counts[idx]) / len(mega), 4)})

    cut_n = sum(1 for e in events if e["kind"] == "CUT")
    flash_n = sum(1 for e in events if e["kind"] == "FLASH")
    wipe_n = sum(1 for e in events if e["kind"] == "WIPE")
    trans_total = max(1, cut_n + flash_n + wipe_n)

    sheets_dir = sample_out / "visual_sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    per_sheet = 8 if is_vertical else 9

    # 1. Dedicated Cold-Open Sheet (0:00 - cold_end)
    cold_events = [e for e in events if e["time"] <= min(dur, max(15.0, cold_end))][: (per_sheet * 2)]
    cold_open_sheets = _render_event_sheets(video_path, cold_events, sheets_dir, prefix="cold_open_0_60s_sheet", is_vertical=is_vertical)

    # 2. Chronological Full-Coverage Sheets
    max_frames_to_draw = max_sheets * per_sheet
    if len(events) <= max_frames_to_draw:
        chosen_events = events
    else:
        idxs = np.linspace(0, len(events) - 1, max_frames_to_draw, dtype=int)
        chosen_events = [events[i] for i in idxs]
    sheet_paths = _render_event_sheets(video_path, chosen_events, sheets_dir, prefix="visual_beats_sheet", is_vertical=is_vertical)

    # 3. Unique Visual Archetype Discovery via Perceptual dHash
    unique_events = []
    seen_hashes: list[int] = []
    for ev in events:
        dh = ev.get("dhash", 0)
        if all(_hamming64(dh, sh) >= 12 for sh in seen_hashes):
            seen_hashes.append(dh)
            unique_events.append(ev)
        if len(unique_events) >= 54:
            break
    archetype_sheets = _render_event_sheets(video_path, unique_events, sheets_dir, prefix="unique_archetypes_sheet", is_vertical=is_vertical)

    # 4. Local OCR On-Screen Text Density, Hardsub & Web/Press UI Probe
    ocr_times = [ev["time"] + 0.25 for ev in unique_events[:24]]
    ocr_dna = _ocr_sample_frames_local(video_path, ocr_times)

    clean_exact_events = [{"time": ev["time"], "kind": ev["kind"], "score": ev["score"]} for ev in events]

    visual_report = {
        "duration_sec": round(dur, 2),
        "event_counts": {
            "hard_cuts": cut_n,
            "flash_transitions": flash_n,
            "wipe_transitions": wipe_n,
            "intra_shot_mg_beats": mg_n,
            "total_visual_events": len(events),
            "unique_visual_archetypes_discovered": len(unique_events),
        },
        "source_mix_dna": source_mix,
        "progressive_reveal_dna": progressive_reveal_dna,
        "cold_open_dna": cold_open_dna,
        "onscreen_ocr_dna": ocr_dna,
        "transition_mix": {
            "hard_cut_share": round(cut_n / trans_total, 3),
            "flash_share": round(flash_n / trans_total, 3),
            "wipe_share": round(wipe_n / trans_total, 3),
        },
        "pacing_by_zone": {
            "hook_0_15s_beats": _interval_stats(all_beats_end, 0.0, min(15.0, dur)),
            "opening_0_45s_beats": _interval_stats(all_beats_end, 0.0, min(45.0, dur)),
            "full_video_hard_cuts": _interval_stats(hard_cuts_end, 0.0, dur),
            "full_video_visual_beats": _interval_stats(all_beats_end, 0.0, dur),
            "body_visual_beats": _interval_stats(all_beats_end, body_start, max(body_start + 5.0, outro_start)),
            "outro_visual_beats": _interval_stats(all_beats_end, outro_start, dur),
        },
        "color_and_surface": {
            "mean_luma_0_255": round(float(statistics.mean(lum_means)), 1) if lum_means else 0.0,
            "mean_saturation_0_255": round(float(statistics.mean(sat_means)), 1) if sat_means else 0.0,
            "dark_surface_frame_share": round(dark_frame_share / max(1, sampled_count), 3),
            "light_paper_frame_share": round(light_paper_share / max(1, sampled_count), 3),
            "large_talking_face_frame_share": round(large_face_hits / max(1, face_checked_count), 3),
            "comic_lineart_frame_share": round(comic_ink_hits / max(1, face_checked_count), 3),
            "dominant_palette": palette,
        },
        "cold_open_sheets": cold_open_sheets,
        "visual_beats_sheets": sheet_paths,
        "unique_archetypes_sheets": archetype_sheets,
        "exact_events": clean_exact_events,
    }
    return visual_report, clean_exact_events


def _classify_shot_source_physics(
    flows: list[tuple[float, float]],
    frozen_ratios: list[float],
    flat_flags: list[bool] | None = None,
) -> str:
    flat_share = (sum(1 for f in (flat_flags or []) if f) / float(len(flat_flags))) if flat_flags else 0.0
    if not flows:
        return "code_graphic" if flat_share >= 0.5 else "still_ken_burns"
    med_frozen = float(statistics.median(frozen_ratios))
    med_mean = float(statistics.median([f[0] for f in flows]))
    med_std = float(statistics.median([f[1] for f in flows]))
    if med_frozen >= 0.50 or med_mean < 0.085 or (flat_share >= 0.65 and med_std < 0.45):
        return "code_graphic"
    if med_std >= 0.42 and med_frozen < 0.38 and flat_share < 0.55:
        return "video_broll"
    return "still_ken_burns"


def _render_event_sheets(
    video_path: Path,
    chosen_events: list[dict],
    sheets_dir: Path,
    prefix: str,
    is_vertical: bool = False,
) -> list[str]:
    if not chosen_events:
        return []
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
    if is_vertical:
        cols, per_sheet = 4, 8
        cw, ch = 360, 640
    else:
        cols, per_sheet = 3, 9
        cw, ch = 640, 360

    f_bold = _load_font(17, bold=True)
    saved = []

    for s_idx in range(0, len(chosen_events), per_sheet):
        chunk = chosen_events[s_idx : s_idx + per_sheet]
        n_rows = max(1, math.ceil(len(chunk) / float(cols)))
        sheet = Image.new("RGB", (cw * cols, ch * n_rows), (12, 13, 18))
        draw = ImageDraw.Draw(sheet)
        for i, ev in enumerate(chunk):
            target_frame = min(total_frames - 1, max(0, int(round((ev["time"] + 0.18) * fps))))
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
            ok, bgr = cap.read()
            if not ok:
                continue
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(rgb).resize((cw - 4, ch - 4), Image.LANCZOS)
            x0, y0 = (i % cols) * cw, (i // cols) * ch
            sheet.paste(im, (x0 + 2, y0 + 2))
            tag = f"{int(ev['time']//60)}:{ev['time']%60:05.2f} [{ev['kind']}]"
            color = (
                (255, 90, 90)
                if ev["kind"] == "FLASH"
                else ((186, 130, 255) if ev["kind"] == "WIPE" else ((80, 220, 255) if ev["kind"] == "MG_BEAT" else (255, 214, 10)))
            )
            draw.rectangle([x0 + 6, y0 + 6, x0 + 18 + len(tag) * 10, y0 + 34], fill=(0, 0, 0))
            draw.text((x0 + 12, y0 + 10), tag, fill=color, font=f_bold)
        out_p = sheets_dir / f"{prefix}_{(s_idx // per_sheet) + 1:02d}.jpg"
        sheet.save(out_p, quality=88)
        saved.append(str(out_p))
    cap.release()
    return saved


def analyze_audio_and_sync_dna(
    orig_wav: Path,
    vocals_wav: Path,
    music_wav: Path,
    loudness: dict,
    visual_beat_times: list[float],
    effects_wav: str | None = None,
) -> dict:
    y_voc, sr_v = librosa.load(str(vocals_wav), sr=24000, mono=True)
    y_mus, sr_m = librosa.load(str(music_wav), sr=24000, mono=True)
    dur = len(y_voc) / float(sr_v)

    hop = int(sr_v * 0.01)
    n_frames = len(y_voc) // hop
    voc_frames = y_voc[: n_frames * hop].reshape((n_frames, hop))
    voc_rms = np.sqrt(np.mean(voc_frames ** 2, axis=1) + 1e-12)
    voc_db = 20.0 * np.log10(voc_rms + 1e-12)

    p95_voc = float(np.percentile(voc_db, 95))
    has_speech = p95_voc > -40.0
    speech_thresh = max(-45.0, p95_voc - 22.0)
    active_mask = voc_db > speech_thresh if has_speech else np.zeros_like(voc_db, dtype=bool)
    speech_ratio = round(float(np.mean(active_mask)), 3)

    pauses, speech_onsets = [], []
    in_speech = False
    gap_start = None
    for idx, is_sp in enumerate(active_mask):
        t = idx * 0.01
        if is_sp and not in_speech:
            in_speech = True
            speech_onsets.append(t)
            if gap_start is not None:
                g = t - gap_start
                if 0.05 <= g <= 3.0:
                    pauses.append(g)
                gap_start = None
        elif not is_sp and in_speech:
            in_speech = False
            gap_start = t

    clause_pauses = [p for p in pauses if 0.05 <= p < 0.14]
    sentence_pauses = [p for p in pauses if 0.14 <= p <= 0.45]
    scene_swells = [p for p in pauses if 0.45 < p <= 2.5]

    f0_stats = {"median_hz": None, "p10_hz": None, "p90_hz": None, "voice_archetype": "no_voice"}
    eq_bands = {}
    if has_speech and speech_ratio > 0.08:
        active_samples = y_voc[: n_frames * hop][np.repeat(active_mask, hop)]
        clip_samples = active_samples[: sr_v * 180]
        if len(clip_samples) > sr_v * 2:
            f0 = librosa.yin(clip_samples, fmin=65, fmax=340, sr=sr_v, frame_length=1024, hop_length=256)
            valid_f0 = f0[(f0 > 68) & (f0 < 325)]
            if len(valid_f0) > 20:
                med_f0 = float(np.median(valid_f0))
                arch = (
                    "male_deep_warm_southern_or_narrator"
                    if med_f0 < 122
                    else ("male_mid_energetic_broadcaster" if med_f0 < 168 else ("female_warm_mid" if med_f0 < 220 else "female_bright_high"))
                )
                f0_stats = {
                    "median_hz": round(med_f0, 1),
                    "p10_hz": round(float(np.percentile(valid_f0, 10)), 1),
                    "p90_hz": round(float(np.percentile(valid_f0, 90)), 1),
                    "voice_archetype": arch,
                }
            S = np.abs(librosa.stft(clip_samples, n_fft=2048, hop_length=512)) ** 2
            freqs = librosa.fft_frequencies(sr=sr_v, n_fft=2048)
            tot_e = float(np.sum(S)) + 1e-12
            for b_name, f_lo, f_hi in [
                ("sub_low_under_120hz", 20, 120),
                ("chest_body_120_350hz", 120, 350),
                ("core_mid_350_2000hz", 350, 2000),
                ("presence_clarity_2k_5khz", 2000, 5000),
                ("air_sibilance_5k_11khz", 5000, 11500),
            ]:
                mask = (freqs >= f_lo) & (freqs < f_hi)
                eq_bands[b_name] = round(float(np.sum(S[mask, :])) / tot_e, 4)

    n_m = min(n_frames, len(y_mus) // hop)
    mus_frames = y_mus[: n_m * hop].reshape((n_m, hop))
    mus_rms = np.sqrt(np.mean(mus_frames ** 2, axis=1) + 1e-12)
    mus_db = 20.0 * np.log10(mus_rms + 1e-12)

    sp_m = active_mask[:n_m]
    bgm_under_voice_db = float(np.median(mus_db[sp_m])) if np.any(sp_m) else float(np.median(mus_db))
    bgm_solo_db = float(np.percentile(mus_db[~sp_m], 80)) if np.any(~sp_m) else bgm_under_voice_db
    # Stricter BGM check so pure-voice + light UI Foley Reels (e.g. Misha AI) are accurately detected as `has_bgm: False`
    has_bgm = bool(np.percentile(mus_db, 85) > -43.5 and bgm_under_voice_db > -52.0)

    bpm_val, musical_key = None, None
    if has_bgm:
        y_mus_clip = y_mus[: sr_m * 180]
        tempo, _ = librosa.beat.beat_track(y=y_mus_clip, sr=sr_m)
        bpm_scalar = float(np.asarray(tempo).flatten()[0]) if np.size(tempo) > 0 else 0.0
        if bpm_scalar > 30:
            bpm_val = round(bpm_scalar, 1)
        chroma = librosa.feature.chroma_cqt(y=y_mus_clip, sr=sr_m)
        chroma_mean = np.mean(chroma, axis=1)
        best_corr, best_key = -2.0, "Unknown"
        for i in range(12):
            maj_c = float(np.corrcoef(chroma_mean, np.roll(KRUMHANSL_MAJOR, i))[0, 1])
            min_c = float(np.corrcoef(chroma_mean, np.roll(KRUMHANSL_MINOR, i))[0, 1])
            if maj_c > best_corr:
                best_corr, best_key = maj_c, f"{PITCH_NAMES[i]} major"
            if min_c > best_corr:
                best_corr, best_key = min_c, f"{PITCH_NAMES[i]} minor"
        musical_key = best_key

    lead_offsets = []
    if visual_beat_times and speech_onsets:
        vb_arr = np.array(visual_beat_times)
        for onset in speech_onsets:
            idx = int(np.argmin(np.abs(vb_arr - onset)))
            delta = onset - float(vb_arr[idx])
            if -0.35 <= delta <= 0.45:
                lead_offsets.append(delta)

    sfx_dna = {"effects_stem_available": False, "estimated_sfx_hits_per_min": None, "sfx_peak_dbfs": None}
    if effects_wav and os.path.exists(effects_wav):
        try:
            y_fx, sr_fx = librosa.load(effects_wav, sr=24000, mono=True)
            fx_peak = float(20.0 * np.log10(np.max(np.abs(y_fx)) + 1e-12))
            onsets = librosa.onset.onset_detect(y=y_fx, sr=sr_fx, units="time", delta=0.18, wait=12)
            sfx_dna = {
                "effects_stem_available": True,
                "sfx_hits_count": int(len(onsets)),
                "estimated_sfx_hits_per_min": round(len(onsets) / max(0.1, dur / 60.0), 1),
                "sfx_peak_dbfs": round(fx_peak, 1),
            }
        except Exception:
            pass

    return {
        "duration_sec": round(dur, 2),
        "loudness": loudness,
        "voice_dna": {
            "has_speech": has_speech,
            "speech_activity_ratio": speech_ratio,
            "pitch": f0_stats,
            "eq_energy_share": eq_bands,
            "pause_architecture": {
                "clause_pause_median_sec": round(float(statistics.median(clause_pauses)), 3) if clause_pauses else 0.08,
                "sentence_pause_median_sec": round(float(statistics.median(sentence_pauses)), 3) if sentence_pauses else 0.22,
                "scene_or_swell_pause_median_sec": round(float(statistics.median(scene_swells)), 3) if scene_swells else 0.45,
                "max_observed_pause_sec": round(float(max(pauses)), 2) if pauses else 0.0,
            },
        },
        "bgm_and_ducking_dna": {
            "has_bgm": has_bgm,
            "estimated_bpm": bpm_val,
            "estimated_musical_key": musical_key,
            "bgm_under_voice_dbfs": round(bgm_under_voice_db, 1),
            "bgm_during_pauses_dbfs": round(bgm_solo_db, 1),
            "auto_ducking_depth_db": round(max(0.0, bgm_solo_db - bgm_under_voice_db), 1) if has_bgm else 0.0,
        },
        "sfx_foley_dna": sfx_dna,
        "av_sync_dna": {
            "median_visual_lead_before_voice_sec": round(float(statistics.median(lead_offsets)), 3) if lead_offsets else 0.0,
            "tight_sync_within_350ms_share": round(len(lead_offsets) / max(1, len(speech_onsets)), 3),
        },
    }


def probe_single_video(video_path: Path, sample_out: Path, tc: dict, max_sheets: int, skip_rea_decompose: bool, fast_stems: bool = False) -> dict:
    sample_out.mkdir(parents=True, exist_ok=True)
    print(f"  [Probe] Deep-scanning {video_path.name} (max_sheets={max_sheets})...", flush=True)
    media_info = probe_media_info(tc["ffprobe"], video_path)
    rea_info = run_rea_video_local(tc["rea_video_cli"], video_path, sample_out, skip_decompose=skip_rea_decompose, fast_stems=fast_stems)
    orig_wav, vocals_wav, music_wav = ensure_audio_stems(tc["ffmpeg"], video_path, sample_out, rea_info)
    loudness = measure_broadcast_loudness(tc["ffmpeg"], video_path)
    visual_dna, exact_events = analyze_visual_forensics(video_path, sample_out, max_sheets=max_sheets)
    audio_dna = analyze_audio_and_sync_dna(
        orig_wav,
        vocals_wav,
        music_wav,
        loudness,
        [e["time"] for e in exact_events],
        effects_wav=rea_info.get("effects_wav"),
    )

    result = {
        "video_id": video_path.stem,
        "media_info": media_info,
        "rea_local": rea_info,
        "stems": {
            "original_wav": str(orig_wav),
            "vocals_wav": str(vocals_wav),
            "music_wav": str(music_wav),
            "effects_wav": rea_info.get("effects_wav"),
        },
        "visual_forensics": visual_dna,
        "audio_forensics": audio_dna,
    }
    (sample_out / "probe_report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def diagnose_creator_production_method(reports: list[dict], scout_data: dict | None = None) -> dict:
    """v3.0 Multi-Layer Reference Production-Method Reasoning Engine.

    Deduces HOW the reference channel produces:
      1. Research & Scriptwriting layer (`scriptwriter_method`)
      2. Visual Creation (Code/AE Drawing vs Live Web/Repo Capture vs Curated B-Roll/Photo vs Panel/Film/A-Roll)
      3. Cold-Open vs Body Choreography & Zero-Spoiler Speak-To-Reveal behavior
      4. Audio / Voice / Foley / BGM architecture
    """
    if not reports:
        return {}

    def _avg(vals: list[float]) -> float:
        return float(statistics.mean(vals)) if vals else 0.0

    broll = _avg([r["visual_forensics"]["source_mix_dna"]["video_broll_share"] for r in reports])
    still = _avg([r["visual_forensics"]["source_mix_dna"]["still_ken_burns_share"] for r in reports])
    code_g = _avg([r["visual_forensics"]["source_mix_dna"]["locked_code_graphic_share"] for r in reports])
    flat_sh = _avg([r["visual_forensics"]["source_mix_dna"].get("flat_drawn_frame_share", 0.0) for r in reports])
    neobrutal_sh = _avg([r["visual_forensics"]["source_mix_dna"].get("neobrutal_hard_shadow_card_share", 0.0) for r in reports])
    face_sh = _avg([r["visual_forensics"]["color_and_surface"].get("large_talking_face_frame_share", 0.0) for r in reports])
    comic_sh = _avg([r["visual_forensics"]["color_and_surface"].get("comic_lineart_frame_share", 0.0) for r in reports])
    dark_sh = _avg([r["visual_forensics"]["color_and_surface"]["dark_surface_frame_share"] for r in reports])
    paper_sh = _avg([r["visual_forensics"]["color_and_surface"]["light_paper_frame_share"] for r in reports])
    onscreen_w = _avg([r["visual_forensics"]["onscreen_ocr_dna"].get("median_words_on_screen") or 0.0 for r in reports])
    wipe_sh = _avg([r["visual_forensics"]["transition_mix"].get("wipe_share", 0.0) for r in reports])
    web_ui_hits = sum(int(r["visual_forensics"]["onscreen_ocr_dna"].get("live_repo_or_web_ui_hits") or 0) for r in reports)
    press_hits = sum(int(r["visual_forensics"]["onscreen_ocr_dna"].get("press_or_source_tag_hits") or 0) for r in reports)
    step_hits = sum(int(r["visual_forensics"]["onscreen_ocr_dna"].get("numbered_step_card_hits") or 0) for r in reports)
    persistent_hdr = any(r["visual_forensics"]["onscreen_ocr_dna"].get("persistent_top_brand_header_detected") for r in reports)
    is_vertical = reports[0]["media_info"]["orientation"] == "vertical_9_16"
    avg_dur = _avg([r["media_info"]["duration_sec"] for r in reports])
    multi_mat_cold = any(r["visual_forensics"].get("cold_open_dna", {}).get("is_multi_material_cold_open") for r in reports)
    speak_reveal = any(r["visual_forensics"].get("progressive_reveal_dna", {}).get("zero_spoiler_speak_to_reveal_recommended") for r in reports)

    tax_agg: dict[str, float] = {}
    for r in reports:
        td = r.get("rea_local", {}).get("taxonomy_distribution") or {}
        for k, v in td.items():
            tax_agg[k] = tax_agg.get(k, 0.0) + float(v) / len(reports)

    titles_blob = " ".join([str(e.get("title") or "") for e in ((scout_data or {}).get("catalog") or [])[:30]]).lower()
    domains_blob = " ".join((scout_data or {}).get("cited_external_source_domains") or []).lower()

    scores: dict[str, float] = {
        "code_drawn_cards_plus_live_web_capture": 0.06,
        "pure_code_canvas": 0.08,
        "comic_panel_recap": 0.05,
        "film_footage_recap": 0.05,
        "ai_generative_story": 0.07,
        "aroll_talking_head_hybrid": 0.07,
        "screen_tutorial_workflow": 0.05,
        "social_thread_commentary": 0.05,
        "press_broll_documentary": 0.12,
    }
    evidence = []

    # 1A. Bespoke Code-Drawn Neo-Brutalist / Editorial Cards + Live Web/GitHub Proof Capture (e.g. Misha AI / VUTU Digital)
    if (
        (neobrutal_sh >= 0.16 or (is_vertical and flat_sh >= 0.45 and broll <= 0.18))
        and face_sh < 0.20
        and comic_sh < 0.20
    ):
        scores["code_drawn_cards_plus_live_web_capture"] += 0.72
        evidence.append(
            f"Phát hiện thẻ đồ họa vẽ phẳng/Neo-Brutalist ({flat_sh:.0%} flat-drawn, {neobrutal_sh:.0%} hard-shadow cards, wipe={wipe_sh:.0%}) "
            f"+ chữ thẻ bước/công cụ ({web_ui_hits} khung Web/Repo UI, {step_hits} khung đánh số bước) -> Chủ kênh DỰNG BẰNG THẺ CODE/UI VẼ RIÊNG kết hợp CHỤP LIVE TRANG WEB/GITHUB & ẢNH MINH HỌA SẢN PHẨM THẬT."
        )
    if web_ui_hits >= 2 and (flat_sh >= 0.35 or code_g >= 0.45):
        scores["code_drawn_cards_plus_live_web_capture"] += 0.24
    if persistent_hdr and flat_sh >= 0.35:
        scores["code_drawn_cards_plus_live_web_capture"] += 0.14

    # 1B. Pure Code / Infinite Canvas / Vector Diagram Explainer (e.g. Kênh Đất, Fireship, 3Blue1Brown)
    if code_g >= 0.65 and broll <= 0.10 and (dark_sh >= 0.58 or (paper_sh >= 0.58 and neobrutal_sh < 0.14 and not is_vertical)):
        scores["pure_code_canvas"] += 0.68
        evidence.append(
            f"Nền canvas đồng nhất ({max(dark_sh, paper_sh):.0%}) + đồ họa vector khóa khung ({code_g:.0%}, flat={flat_sh:.0%}) + gần như 0% video quay ngoài ({broll:.0%}) "
            f"-> Chủ kênh VẼ 100% BẰNG CODE CANVAS / SƠ ĐỒ VECTOR / LOGO SVG, tuyệt đối không cào ảnh báo hay B-roll."
        )
    if tax_agg.get("code_render", 0) >= 0.60 and not is_vertical:
        scores["pure_code_canvas"] += 0.22
    if any(d in domains_blob for d in ("arxiv.org", "rust-lang", "docs.")) and dark_sh >= 0.45:
        scores["pure_code_canvas"] += 0.18

    # 2. Comic / Manga / Manhwa / Webtoon Recap
    if comic_sh >= 0.28 or any(k in titles_blob for k in ("manga", "manhwa", "chap ", "truyện", "tóm tắt truyện", "manhua", "webtoon")):
        scores["comic_panel_recap"] += 0.82
        evidence.append(
            f"Phát hiện tranh nét mực/khung truyện ({comic_sh:.0%}) hoặc tiêu đề truyện tranh -> Chủ kênh đọc trang truyện gốc lập Sổ cái Nhân–Quả (Script-First + Accordion Pacing), sau đó cắt panel XY-Cut & xóa bóng thoại bằng OCR."
        )

    # 3. Movie / Anime / Series / Game Lore Footage Recap
    if tax_agg.get("film_footage", 0) >= 0.35 or (
        broll >= 0.55 and any(k in titles_blob for k in ("tóm tắt phim", "review phim", "ending explained", "tập ", "movie recap", "anime", "phân tích phim"))
    ):
        scores["film_footage_recap"] += 0.76
        evidence.append("Tỷ lệ cảnh phim/video liên tục cao -> Chủ kênh cắt theo Timecode EDL <= 5s từ file Phim/Anime gốc + phụ đề .srt.")

    # 4. Self-Filmed A-Roll / Talking-Head / Vlog + Overlay
    if face_sh >= 0.25 or tax_agg.get("live_action", 0) >= 0.35 or tax_agg.get("avatar", 0) >= 0.28:
        scores["aroll_talking_head_hybrid"] += 0.74
        evidence.append(
            f"Khuôn mặt người nói chiếm khung hình ở {face_sh:.0%} mẫu -> Chủ kênh tự quay A-Roll trước camera (hoặc Avatar), cắt Jump-Cut khoảng lặng rồi đè chữ nhấn/B-roll lên từ khóa."
        )

    # 5. Live Screen Capture / Software Tutorial
    if tax_agg.get("screen_capture", 0) >= 0.40 or (
        onscreen_w >= 28 and code_g >= 0.50 and not is_vertical and any(k in titles_blob for k in ("hướng dẫn", "tutorial", "cách dùng", "setup", "demo", "code"))
    ):
        scores["screen_tutorial_workflow"] += 0.68
        evidence.append("Giao diện phần mềm màn hình rộng mật độ chữ cao -> Chủ kênh quay màn hình thao tác thật kết hợp phóng zoom vùng con trỏ.")

    # 6. Generative AI Visuals / AI 3D Animation
    if tax_agg.get("ai_video", 0) >= 0.30 or tax_agg.get("cg_3d", 0) >= 0.35:
        scores["ai_generative_story"] += 0.74
        evidence.append("Phát hiện tỷ trọng lớn cảnh AI Video / 3D Render -> Chủ kênh sinh hình/video AI theo Bảng Thiết Kế Nhân Vật (Character Bible).")

    # 7. Social Post / Reddit / Threads Commentary
    if any(k in titles_blob for k in ("reddit", "drama", "bóc phốt", "cộng đồng mạng", "netizen", "threads", "confession")) and onscreen_w >= 16 and broll < 0.25:
        scores["social_thread_commentary"] += 0.58
        evidence.append("Chủ đề bình luận MXH + thẻ bài đăng nhiều chữ -> Chủ kênh dựng thẻ UI bài đăng/comment bật từng dòng theo lời đọc.")

    # 8. Multi-Layer Press + Real Brand Photos + Curated Video B-Roll + Editorial Boards Documentary (e.g. @cáibát5.0)
    if (still >= 0.14 or broll >= 0.14 or press_hits >= 2) and (code_g >= 0.12 or flat_sh >= 0.12) and face_sh < 0.22 and comic_sh < 0.22 and not (is_vertical and neobrutal_sh >= 0.18):
        scores["press_broll_documentary"] += 0.58 + (0.14 if multi_mat_cold else 0.0) + (0.10 if press_hits >= 2 else 0.0)
        evidence.append(
            f"Phối hợp đa chất liệu phim tài liệu: Đồ họa/Bảng số liệu biên tập ({code_g:.0%}) + Ảnh tư liệu thật ({still:.0%}) + Video B-Roll chuyển động ({broll:.0%}) "
            f"+ {press_hits} khung trích nguồn báo chí/BCTC (Cold-Open đa chất liệu={multi_mat_cold}) -> Chủ kênh TRINH SÁT VIDEO PHÓNG SỰ/THƯƠNG HIỆU 2 PHA + SĂN ẢNH BÁO HD KHÓA TÂM MẶT VISION + VẼ BẢNG SỐ LIỆU BẬT THEO TỪ KHÓA."
        )

    ranked = sorted(scores.items(), key=lambda x: -x[1])
    top_mode, top_val = ranked[0]
    total_s = sum(scores.values()) or 1.0

    WORKFLOW_BLUEPRINTS = {
        "code_drawn_cards_plus_live_web_capture": {
            "scriptwriter_method": "Nghiên cứu hồ sơ cấp 1 (chạy `research_topic_dossier.py` lấy số sao GitHub, tính năng, chi phí thật & giới hạn Free/Paid) -> Phân loại khuôn mẫu (Tool Demo / Case Study / Prompt Contrast / Digest) -> Viết kịch bản nói ngắn 8–16 từ/câu, đúng thuật ngữ chuyên ngành tự nhiên (`sao trên GitHub`, `token`, `repo`) + CTA mở giá trị trực tiếp.",
            "how_creator_produces": "Vẽ 100% hệ thống thẻ UI/Neo-Brutalist bằng Code HTML/CSS/SVG (bóng cứng, lưới giấy chấm, thanh header thương hiệu) KẾT HỢP chụp trực tiếp màn hình Retina trang chủ Web/GitHub (`capture_live_web_proof.py`) & trích xuất ảnh minh họa giao diện thật (duyệt mắt `read_file`), bật từng ý theo giọng đọc (Zero-Spoiler), tắt hardsub đáy.",
            "visual_drawing_vs_sourcing": "80% Vẽ thẻ Code/SVG tùy biến + 20% Chụp Live Web/GitHub Retina & trích ảnh giao diện sản phẩm thật (0% cào B-roll rác).",
            "expected_user_input": "Chủ đề hoặc URL công cụ / GitHub Repo / bài Case Study cần lên clip.",
            "source_modules": ["primary_research_ledger", "svg_logo_and_vector_cast_pack", "live_web_or_repo_proof_capture"],
        },
        "pure_code_canvas": {
            "scriptwriter_method": "Đào tài liệu gốc cấp 1 (paper, docs, benchmark) -> Viết kịch bản giải thích nghịch lý kỹ thuật từ câu hỏi trực giác đến cơ chế lõi, 100% lời thu âm thuần túy.",
            "how_creator_produces": "Dựng 100% bằng Code Canvas / Sơ đồ kiến trúc SVG / Logo SVG thật & Dàn nhân vật vector cố định (`prepare_canvas_assets.py`), bật từng nút sơ đồ đúng từ khóa đang đọc (Zero-Spoiler Speak-To-Reveal), TUYỆT ĐỐI KHÔNG cào ảnh báo hay B-roll ngoài.",
            "visual_drawing_vs_sourcing": "100% Vẽ bằng Code Canvas, SVG Diagrams & Vector Cast.",
            "expected_user_input": "Chủ đề / Khái niệm / Hệ thống cần giải thích.",
            "source_modules": ["primary_research_ledger", "svg_logo_and_vector_cast_pack"],
        },
        "press_broll_documentary": {
            "scriptwriter_method": "Nghiên cứu 5 nhóm sự thật (Tiểu sử nhà sáng lập, Biên niên sử năm/tháng, BCTC & quy đổi kinh tế vi mô ra 100 đồng / mỗi ngày, Biến cố Domino, Bàn cờ 3–4 đối thủ) -> Viết kịch bản nói thuần túy có nghi thức mở màn nghịch lý, xoay vòng xưng hô tự nhiên & góc nhìn 2 chiều công bằng.",
            "how_creator_produces": "Đạo diễn đa chất liệu: Phút đầu dựng `coldOpenMontage` đổi 6 bề mặt tràn khung (2.5–4.2s/nhịp); phần thân kết hợp Trinh sát & Cắt B-roll truyền hình/thương hiệu 2 pha (`research_videos.py` -> `harvest_sources.py`, không tua boomerang), Ảnh báo HD 4:4:4 khóa tâm mặt (`vision_sources.py`), cùng Bảng mổ sổ cái/Biểu đồ/StatementCard vẽ bằng Code bật từng dòng theo từ khóa (Zero-Spoiler Speak-To-Reveal).",
            "visual_drawing_vs_sourcing": "40% Video B-Roll phóng sự/thương hiệu thật + 30% Ảnh báo chí/nhân vật HD khóa mặt Vision + 30% Đồ họa sổ cái/biểu đồ/bản đồ vẽ bằng Code.",
            "expected_user_input": "Tên thương hiệu / Thương vụ M&A / Ngành hàng / Hiện tượng cần giải phẫu.",
            "source_modules": ["primary_research_ledger", "verified_press_hd_photo_and_clean_broll_harvester", "vision_face_safe_framing", "svg_logo_and_vector_cast_pack"],
        },
        "comic_panel_recap": {
            "scriptwriter_method": "Chuẩn hóa trang truyện thành tờ đọc 2x2 HD -> Đọc thị giác 100% trang theo chiều RTL/LTR & lập Sổ Cái Nhân–Quả (`story_ledger.md`: biệt danh nhân vật, chuỗi sự kiện, luật chơi) -> Viết kịch bản liền mạch không chia Tập/Chương với Nhịp Đàn Xếp (Accordion Pacing Hạng S/A/B).",
            "how_creator_produces": "Bám theo kịch bản đã duyệt (Script-First) chọn đúng khung tranh trên trang gốc -> Cắt Recursive XY-Cut + xóa chữ bóng thoại bằng RapidOCR (`ingest_comic_panels.py`, khóa đều số khung mỗi chương) -> Dựng hoạt hình đa khung <= 18 từ/khung với visual lead 0.16s và tiếng lướt giấy -32 dB.",
            "visual_drawing_vs_sourcing": "100% Trang truyện gốc được cắt khung XY-Cut theo kịch bản & xóa bóng thoại sạch bằng OCR cục bộ.",
            "expected_user_input": "URL chương truyện tranh hoặc thư mục/ZIP chứa các chương truyện gốc.",
            "source_modules": ["comic_chapter_ingestor_and_bubble_cleaner"],
        },
        "film_footage_recap": {
            "scriptwriter_method": "Đọc phụ đề gốc `.srt` + xem mốc cao trào phim -> Lập sổ cái nhân vật & tuyến nhân quả -> Viết kịch bản tóm tắt sắc gọn có hook nghịch lý đầu video.",
            "how_creator_produces": "Cắt phân đoạn <= 5s theo Timecode EDL từ file Phim/Anime gốc (`slice_source_footage.py`, lách ContentID, giữ chọn lọc câu thoại gốc đắt giá).",
            "visual_drawing_vs_sourcing": "90% Cảnh cắt EDL <= 5s từ nguồn Phim/Anime gốc + 10% Thẻ tiêu đề/nhấn câu.",
            "expected_user_input": "File video Phim/Anime/Gameplay gốc + file phụ đề (.srt/.vtt).",
            "source_modules": ["longform_footage_scene_slicer_edl"],
        },
        "aroll_talking_head_hybrid": {
            "scriptwriter_method": "Nghiên cứu luận điểm & ví dụ thực tế -> Viết kịch bản nói chia nhịp thở rõ ràng cho người dẫn đứng máy (hoặc Avatar), đánh dấu câu đinh cần bật bảng số liệu.",
            "how_creator_produces": "Cắt Jump-Cut khoảng lặng trên video A-Roll tự quay (`process_aroll_footage.py`) + đè thẻ đồ họa Code / ảnh chụp minh chứng / B-roll lên đúng từ khóa.",
            "visual_drawing_vs_sourcing": "60% Video A-Roll người dẫn thật + 40% Thẻ đồ họa/B-roll đè lớp (Overlay).",
            "expected_user_input": "File A-Roll tự quay thô của người dùng (hoặc kịch bản để chạy Avatar / Phiếu quay).",
            "source_modules": ["user_aroll_jumpcut_and_overlay_processor", "svg_logo_and_vector_cast_pack"],
        },
        "screen_tutorial_workflow": {
            "scriptwriter_method": "Xác minh từng bước thao tác thật trên phần mềm/repo -> Viết kịch bản hướng dẫn từng bước ngắn gọn, không dùng từ lóng mập mờ.",
            "how_creator_produces": "Quay màn hình thao tác thật hoặc chụp chuỗi giao diện Retina (`capture_live_web_proof.py` + `process_aroll_footage.py`), cắt đoạn chờ tải và phóng zoom mượt vào vùng thao tác.",
            "visual_drawing_vs_sourcing": "75% Quay/Chụp giao diện phần mềm thật + 25% Khung Callout/Bước vẽ bằng Code.",
            "expected_user_input": "File quay màn hình hoặc URL công cụ/phần mềm cần hướng dẫn.",
            "source_modules": ["screen_recording_zoom_and_callout_processor", "live_web_or_repo_proof_capture"],
        },
        "ai_generative_story": {
            "scriptwriter_method": "Xây dựng thế giới, hồ sơ ngoại hình nhân vật cố định & kịch bản kể chuyện giàu hình ảnh thị giác.",
            "how_creator_produces": "Khóa Character & Style Bible (`build_ai_shot_prompts.py`) -> Sinh chuỗi ảnh/video chuyển động AI 3D đồng nhất nhân vật -> Dựng pan/zoom, ánh sáng & Foley.",
            "visual_drawing_vs_sourcing": "100% Hình ảnh / Video chuyển động AI sinh từ Character & Style Bible đồng nhất.",
            "expected_user_input": "Chủ đề / Cốt truyện (kèm ảnh mẫu nhân vật nếu có).",
            "source_modules": ["ai_character_bible_and_visual_generator"],
        },
        "social_thread_commentary": {
            "scriptwriter_method": "Tuyển chọn bài đăng gốc & chuỗi bình luận đối lập cao trào -> Viết kịch bản dẫn dắt bình luận sắc sảo, sạch thông tin cá nhân nhạy cảm.",
            "how_creator_produces": "Chuẩn hóa dữ liệu thread (`ingest_thread_data.py`) -> Vẽ thẻ UI bài đăng/bình luận bằng Code bật ra từng dòng khớp đúng câu đang đọc (Zero-Spoiler).",
            "visual_drawing_vs_sourcing": "85% Vẽ thẻ UI bài đăng/bình luận bằng Code + 15% Ảnh chụp bằng chứng đính kèm.",
            "expected_user_input": "Link hoặc nội dung bài đăng & các bình luận tiêu biểu.",
            "source_modules": ["social_thread_ui_card_builder"],
        },
    }

    bp = WORKFLOW_BLUEPRINTS[top_mode]
    return {
        "primary_workflow_mode": top_mode,
        "confidence": round(top_val / total_s, 3),
        "ranked_candidates": [{"mode": k, "weight": round(v / total_s, 3)} for k, v in ranked[:4]],
        "target_episode_format": "short_vertical_40_65s" if (is_vertical and avg_dur <= 95) else ("midform_3_8m" if avg_dur <= 480 else "longform_9_16m_plus"),
        "scriptwriter_methodology": bp["scriptwriter_method"],
        "how_creator_actually_produces": bp["how_creator_produces"],
        "visual_drawing_vs_sourcing_split": bp["visual_drawing_vs_sourcing"],
        "cold_open_is_multi_material": multi_mat_cold,
        "zero_spoiler_speak_to_reveal": speak_reveal,
        "expected_user_input_for_new_skill": bp["expected_user_input"],
        "recommended_source_modules": bp["source_modules"],
        "diagnostic_evidence": evidence,
        "agent_verification_note": "BẮT BUỘC mở cả cold_open_0_60s_sheet_*.jpg và unique_archetypes_sheet_*.jpg bằng read_file để xác nhận 100% phương pháp lấy source vs vẽ thẻ của kênh gốc trước khi chốt channel_dna.json!",
    }


def aggregate_channel_forensics(reports: list[dict], scout_data: dict | None = None) -> dict:
    if not reports:
        return {}

    def _med(vals: list[float | None]) -> float | None:
        clean = [float(v) for v in vals if v is not None]
        return round(float(statistics.median(clean)), 3) if clean else None

    return {
        "samples_analyzed": len(reports),
        "total_duration_min": round(sum(r["media_info"]["duration_sec"] for r in reports) / 60.0, 2),
        "diagnosed_creator_methodology": diagnose_creator_production_method(reports, scout_data),
        "consensus_format": {
            "width": reports[0]["media_info"]["width"],
            "height": reports[0]["media_info"]["height"],
            "orientation": reports[0]["media_info"]["orientation"],
            "fps": _med([r["media_info"]["fps"] for r in reports]),
            "median_duration_sec": _med([r["media_info"]["duration_sec"] for r in reports]),
        },
        "consensus_source_mix": {
            "video_broll_share": _med([r["visual_forensics"]["source_mix_dna"]["video_broll_share"] for r in reports]),
            "still_ken_burns_share": _med([r["visual_forensics"]["source_mix_dna"]["still_ken_burns_share"] for r in reports]),
            "locked_code_graphic_share": _med([r["visual_forensics"]["source_mix_dna"]["locked_code_graphic_share"] for r in reports]),
            "flat_drawn_frame_share": _med([r["visual_forensics"]["source_mix_dna"].get("flat_drawn_frame_share") for r in reports]),
            "neobrutal_hard_shadow_card_share": _med([r["visual_forensics"]["source_mix_dna"].get("neobrutal_hard_shadow_card_share") for r in reports]),
        },
        "consensus_reveal_and_cold_open": {
            "zero_spoiler_speak_to_reveal": any(
                r["visual_forensics"].get("progressive_reveal_dna", {}).get("zero_spoiler_speak_to_reveal_recommended") for r in reports
            ),
            "multi_material_cold_open": any(
                r["visual_forensics"].get("cold_open_dna", {}).get("is_multi_material_cold_open") for r in reports
            ),
        },
        "consensus_onscreen_ocr": {
            "hardsub_detected": sum(1 for r in reports if r["visual_forensics"]["onscreen_ocr_dna"].get("hardsub_detected")) > (len(reports) / 2.0),
            "persistent_top_brand_header_detected": any(
                r["visual_forensics"]["onscreen_ocr_dna"].get("persistent_top_brand_header_detected") for r in reports
            ),
            "median_words_on_screen": _med([r["visual_forensics"]["onscreen_ocr_dna"].get("median_words_on_screen") for r in reports]),
            "live_repo_or_web_ui_hits": sum(int(r["visual_forensics"]["onscreen_ocr_dna"].get("live_repo_or_web_ui_hits") or 0) for r in reports),
            "press_or_source_tag_hits": sum(int(r["visual_forensics"]["onscreen_ocr_dna"].get("press_or_source_tag_hits") or 0) for r in reports),
        },
        "consensus_pacing": {
            "hook_0_15s_beat_median_sec": _med([r["visual_forensics"]["pacing_by_zone"]["hook_0_15s_beats"]["median_sec"] for r in reports]),
            "opening_0_45s_beat_median_sec": _med([r["visual_forensics"]["pacing_by_zone"]["opening_0_45s_beats"]["median_sec"] for r in reports]),
            "body_visual_beat_median_sec": _med([r["visual_forensics"]["pacing_by_zone"]["body_visual_beats"]["median_sec"] for r in reports]),
            "hard_cut_median_sec": _med([r["visual_forensics"]["pacing_by_zone"]["full_video_hard_cuts"]["median_sec"] for r in reports]),
            "max_static_hold_p75_sec": _med([r["visual_forensics"]["pacing_by_zone"]["full_video_visual_beats"].get("p75_sec") for r in reports]),
            "hard_cut_share": _med([r["visual_forensics"]["transition_mix"]["hard_cut_share"] for r in reports]),
            "flash_transition_share": _med([r["visual_forensics"]["transition_mix"]["flash_share"] for r in reports]),
            "wipe_transition_share": _med([r["visual_forensics"]["transition_mix"].get("wipe_share") for r in reports]),
        },
        "consensus_audio": {
            "integrated_lufs": _med([r["audio_forensics"]["loudness"]["integrated_lufs"] for r in reports]),
            "voice_f0_median_hz": _med([r["audio_forensics"]["voice_dna"]["pitch"]["median_hz"] for r in reports]),
            "voice_archetype": reports[0]["audio_forensics"]["voice_dna"]["pitch"]["voice_archetype"],
            "speech_activity_ratio": _med([r["audio_forensics"]["voice_dna"]["speech_activity_ratio"] for r in reports]),
            "clause_pause_sec": _med([r["audio_forensics"]["voice_dna"]["pause_architecture"]["clause_pause_median_sec"] for r in reports]),
            "sentence_pause_sec": _med([r["audio_forensics"]["voice_dna"]["pause_architecture"]["sentence_pause_median_sec"] for r in reports]),
            "scene_pause_sec": _med([r["audio_forensics"]["voice_dna"]["pause_architecture"]["scene_or_swell_pause_median_sec"] for r in reports]),
            "has_bgm": sum(1 for r in reports if r["audio_forensics"]["bgm_and_ducking_dna"]["has_bgm"]) > (len(reports) / 2.0),
            "bgm_bpm": _med([r["audio_forensics"]["bgm_and_ducking_dna"]["estimated_bpm"] for r in reports]),
            "bgm_key": next((r["audio_forensics"]["bgm_and_ducking_dna"]["estimated_musical_key"] for r in reports if r["audio_forensics"]["bgm_and_ducking_dna"]["estimated_musical_key"]), None),
            "auto_ducking_depth_db": _med([r["audio_forensics"]["bgm_and_ducking_dna"]["auto_ducking_depth_db"] for r in reports]),
            "sfx_hits_per_min": _med([r["audio_forensics"]["sfx_foley_dna"].get("estimated_sfx_hits_per_min") for r in reports]),
            "visual_lead_sec": _med([r["audio_forensics"]["av_sync_dna"]["median_visual_lead_before_voice_sec"] for r in reports]),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Phase 2 & 3 (clone-youtube v3.0): Deep reference-method deduction, Cold-Open/Reveal physics, OCR & 3-stem audio forensics.")
    ap.add_argument("target", help="Forensics directory (containing samples/*.mp4) OR a single .mp4 file")
    ap.add_argument("--out", help="Output folder")
    ap.add_argument("--max-sheets", type=int, default=14, help="Max chronological visual sheets per video (default 14)")
    ap.add_argument("--skip-rea-decompose", action="store_true", help="Run UVR 3-stems + OpenCV/Librosa/winocr probe without full rea-video decompose")
    ap.add_argument("--fast-stems", action="store_true", help="Use fast STFT vocal/music stem estimator instead of CPU UVR ONNX")
    args = ap.parse_args()

    tc = resolve_toolchain()
    if not tc["ffmpeg"] or not tc["ffprobe"]:
        sys.exit("ERROR: ffmpeg and ffprobe are required.")

    target_p = Path(args.target).resolve()
    if target_p.is_file():
        videos = [target_p]
        work_dir = Path(args.out).resolve() if args.out else target_p.parent / f"{target_p.stem}_forensics"
    else:
        samples_dir = target_p / "samples" if (target_p / "samples").exists() else target_p
        videos = sorted([p for p in samples_dir.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".mkv", ".mov", ".webm"}])
        work_dir = Path(args.out).resolve() if args.out else target_p

    if not videos:
        sys.exit(f"ERROR: No video files found in {target_p}")

    probes_root = work_dir / "probes"
    reports = []
    for v in videos:
        rep = probe_single_video(v, probes_root / v.stem, tc, max_sheets=args.max_sheets, skip_rea_decompose=args.skip_rea_decompose, fast_stems=args.fast_stems)
        reports.append(rep)

    scout_p = work_dir / "01_channel_scout.json"
    scout_data = json.loads(scout_p.read_text(encoding="utf-8")) if scout_p.exists() else None
    consensus = aggregate_channel_forensics(reports, scout_data=scout_data)
    diag = consensus.get("diagnosed_creator_methodology", {})
    out_payload = {"consensus": consensus, "per_video_reports": reports}
    out_json = work_dir / "02_03_visual_audio_forensics.json"
    out_json.write_text(json.dumps(out_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[Phase 2 & 3 DONE] Deep-analyzed {len(reports)} video(s) | "
        f"Deduced Reference Method: {diag.get('primary_workflow_mode')} ({int((diag.get('confidence') or 0)*100)}%) | "
        f"Split: {diag.get('visual_drawing_vs_sourcing_split')} -> {out_json}",
        flush=True,
    )


if __name__ == "__main__":
    main()

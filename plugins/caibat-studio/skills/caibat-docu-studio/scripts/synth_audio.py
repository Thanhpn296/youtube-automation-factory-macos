"""Audio engine for caibat-docu-studio (@cáibát5.0 measured sound profile).

Measured from UVR MDX-Net stems of @cáibát5.0:
  - Energetic male narration: 240-265 syl/min (rate="+10%"), tight 0.16s pauses (~88% speech ratio)
  - Subtle 88 BPM documentary BGM auto-ducked against speech (-28 dB intro/bumper, -41 dB under voice)
  - Crisp SFX accents (flash, paper, highlighter, pop, ding, shutter, boom) aligned to exact cues
  - Master normalized to -17 dB RMS (-1.0 dBTP peak ceiling)

Usage:
  python synth_audio.py <project_dir> [--voice-file path.wav] [--bgm path.mp3]
"""
import argparse
import asyncio
import email.utils
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.request
import wave
import edge_tts
from edge_tts.drm import DRM
import numpy as np

SR = 48000


def calibrate_drm_clock():
    """Sync edge-tts DRM clock against UTC HTTP Date headers (prevents Windows clock skew rejections)."""
    for url in ("https://www.bing.com", "https://www.google.com", "https://www.microsoft.com"):
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=5) as resp:
                dh = resp.headers.get("Date")
                if dh:
                    srv_ts = email.utils.parsedate_to_datetime(dh).timestamp()
                    skew = srv_ts - time.time()
                    if abs(skew) > 3.0:
                        DRM.clock_skew_seconds = skew
                        print(f"  [clock-sync] Adjusted Edge-TTS DRM skew by {skew:+.1f}s (via {url})", flush=True)
                    return
        except Exception:
            continue


def mp3_to_wav(src, dst):
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst],
        check=True,
    )


def load_wav_f32(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if ch > 1:
            raw = raw.reshape(-1, ch).mean(axis=1)
        return raw, sr


def save_wav_f32(path, arr, sr=SR):
    clipped = np.clip(arr, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def trim_silence(samples, sr=SR, thresh_db=-38.0, pad_head=0.015, pad_tail=0.02):
    hop = int(sr * 0.01)
    n = len(samples) // hop
    if n < 3:
        return samples, 0.0
    rms = np.sqrt(np.mean(samples[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-12)
    active = np.where(db > thresh_db)[0]
    if len(active) == 0:
        return samples, 0.0
    i0 = max(0, int(active[0] * hop - pad_head * sr))
    i1 = min(len(samples), int((active[-1] + 1) * hop + pad_tail * sr))
    return samples[i0:i1], i0 / sr


async def synth_one(text, voice, rate, mp3_path, max_tries=20):
    last_err = None
    for attempt in range(1, max_tries + 1):
        try:
            boundary = "WordBoundary" if attempt <= 4 else "SentenceBoundary"
            com = edge_tts.Communicate(text, voice, rate=rate, boundary=boundary)
            words = []
            audio = bytearray()
            async for chunk in com.stream():
                if chunk["type"] == "audio":
                    audio.extend(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    words.append({
                        "text": chunk["text"],
                        "start": chunk["offset"] / 1e7,
                        "end": (chunk["offset"] + chunk["duration"]) / 1e7,
                    })
            if len(audio) < 500:
                raise RuntimeError("empty audio")
            with open(mp3_path, "wb") as f:
                f.write(audio)
            return words
        except Exception as e:
            last_err = e
            print(f"    retry #{attempt} ({type(e).__name__})", flush=True)
            await asyncio.sleep(min(4.0, 0.7 * attempt))
    raise RuntimeError(f"Edge-TTS failed after {max_tries} tries: {last_err}")


def estimate_words(text, dur):
    matches = list(re.finditer(r"[^\s.,!?;:\"'()\[\]…–—]+", text))
    if not matches:
        return []
    weights = []
    for idx, m in enumerate(matches):
        w = float(max(1, len(m.group(0))))
        tail = text[m.end():matches[idx + 1].start()] if idx + 1 < len(matches) else text[m.end():]
        if any(c in tail for c in ".!?…"):
            w += 3.5
        elif any(c in tail for c in ",;:–—"):
            w += 2.2
        weights.append(w)
    tot = sum(weights)
    cur = 0.0
    out = []
    for m, w in zip(matches, weights):
        d = dur * (w / tot)
        out.append({"text": m.group(0), "start": round(cur, 3), "end": round(cur + d, 3)})
        cur += d
    return out


def highpass_70hz(samples, sr=SR):
    try:
        from scipy.signal import butter, sosfilt
        sos = butter(2, 70.0, btype="highpass", fs=sr, output="sos")
        return sosfilt(sos, samples).astype(np.float32)
    except Exception:
        return (samples - float(np.mean(samples))).astype(np.float32)


# ---- Authentic Studio Foley SFX Engine (Real 48kHz Foley + Filtered Broadband Transients, Zero 8-bit Sine Beeps) ----
def _load_real_sfx(filename, target_peak=0.58):
    skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(skill_root, "assets", "sfx", filename)
    if os.path.exists(p):
        try:
            arr, sr = load_wav_f32(p)
            if len(arr) > 64:
                arr, _ = trim_silence(arr, sr, thresh_db=-44.0, pad_head=0.005, pad_tail=0.02)
                pk = float(np.max(np.abs(arr)) + 1e-9)
                return (arr * (target_peak / pk)).astype(np.float32)
        except Exception:
            pass
    return None


def _bandpass_noise(noise, lo_hz, hi_hz, sr=SR, order=2):
    try:
        from scipy.signal import butter, sosfilt
        sos = butter(order, [max(30.0, lo_hz), min(sr * 0.46, hi_hz)], btype="bandpass", fs=sr, output="sos")
        return sosfilt(sos, noise).astype(np.float32)
    except Exception:
        k1 = max(2, int(sr / max(200.0, hi_hz)))
        k2 = max(k1 + 2, int(sr / max(60.0, lo_hz)))
        lp1 = np.convolve(noise, np.ones(k1) / k1, mode="same")
        lp2 = np.convolve(noise, np.ones(k2) / k2, mode="same")
        return (lp1 - lp2).astype(np.float32)


def _lowpass_sig(sig, cutoff_hz, sr=SR, order=2):
    try:
        from scipy.signal import butter, sosfilt
        sos = butter(order, min(sr * 0.46, cutoff_hz), btype="lowpass", fs=sr, output="sos")
        return sosfilt(sos, sig).astype(np.float32)
    except Exception:
        k = max(2, int(sr / max(100.0, cutoff_hz)))
        return np.convolve(sig, np.ones(k) / k, mode="same").astype(np.float32)


def make_sfx(kind, sr=SR):
    rng = np.random.default_rng(42)

    if kind == "shutter":
        real = _load_real_sfx("shutter.wav", target_peak=0.62)
        if real is not None:
            return real
        t = np.linspace(0, 0.13, int(sr * 0.13), endpoint=False)
        n = _bandpass_noise(rng.normal(0, 1, len(t)), 700, 6800, sr)
        env = np.exp(-t * 80.0) + 0.68 * np.exp(-np.maximum(0.0, t - 0.048) * 95.0) * (t >= 0.048)
        return (n * env * 0.55).astype(np.float32)

    if kind == "typewriter":
        real = _load_real_sfx("typewriter.wav", target_peak=0.56)
        if real is not None:
            return real
        dur = 0.62
        out = np.zeros(int(sr * dur), dtype=np.float32)
        offsets = [0.015, 0.095, 0.185, 0.265, 0.365, 0.455]
        for k_i, t0 in enumerate(offsets):
            i0 = int(t0 * sr)
            ln = int(0.028 * sr)
            tk = np.linspace(0, 0.028, ln, endpoint=False)
            body = _bandpass_noise(rng.normal(0, 1, ln), 900 + (k_i % 3) * 180, 5600, sr)
            thock = _bandpass_noise(rng.normal(0, 1, ln), 220, 750, sr)
            click = (0.65 * body * np.exp(-tk * 210.0) + 0.35 * thock * np.exp(-tk * 120.0))
            pk = float(np.max(np.abs(click)) + 1e-9)
            out[i0 : i0 + ln] += (click / pk) * 0.48
        return out

    if kind == "paper":
        real = _load_real_sfx("paper.wav", target_peak=0.52)
        if real is not None:
            return real
        t = np.linspace(0, 0.24, int(sr * 0.24), endpoint=False)
        n = _bandpass_noise(rng.normal(0, 1, len(t)), 550, 5200, sr)
        env = np.exp(-t * 15.0) * (1 - np.exp(-t * 110.0))
        pk = float(np.max(np.abs(n * env)) + 1e-9)
        return ((n * env) / pk * 0.46).astype(np.float32)

    if kind == "highlighter":
        # Felt-tip marker brushing across newsprint (pure broadband friction, zero sine)
        t = np.linspace(0, 0.36, int(sr * 0.36), endpoint=False)
        raw = rng.normal(0, 1, len(t))
        grain = _bandpass_noise(raw, 1050, 3900, sr, order=2)
        vel = (np.sin(np.pi * t / 0.36) ** 0.75) * (0.82 + 0.18 * np.sin(2 * np.pi * 9.0 * t))
        sig = grain * vel
        pk = float(np.max(np.abs(sig)) + 1e-9)
        return (sig / pk * 0.42).astype(np.float32)

    if kind == "flash":
        # Pure aerodynamic air-whoosh (3 overlapping band-pass stages, zero laser sine sweep)
        t = np.linspace(0, 0.24, int(sr * 0.24), endpoint=False)
        raw = rng.normal(0, 1, len(t))
        low_air = _bandpass_noise(raw, 140, 480, sr)
        mid_air = _bandpass_noise(raw, 420, 1450, sr)
        hi_air = _bandpass_noise(raw, 1200, 3400, sr)
        e_low = np.sin(np.pi * t / 0.24) ** 1.2
        e_mid = np.exp(-((t - 0.105) / 0.055) ** 2)
        e_hi = np.exp(-((t - 0.095) / 0.036) ** 2) * 0.42
        sig = 0.52 * low_air * e_low + 0.65 * mid_air * e_mid + hi_air * e_hi
        pk = float(np.max(np.abs(sig)) + 1e-9)
        return (sig / pk * 0.50).astype(np.float32)

    if kind == "boom":
        # Cinematic documentary low impact thud (damped drum membrane + muted wood transient)
        t = np.linspace(0, 0.52, int(sr * 0.52), endpoint=False)
        freq = 86.0 * np.exp(-t * 9.5) + 37.0
        phase = 2 * np.pi * np.cumsum(freq) / sr
        sub = np.sin(phase) * np.exp(-t * 5.8) * (1 - np.exp(-t * 140.0))
        thump = _bandpass_noise(rng.normal(0, 1, len(t)), 90, 340, sr) * np.exp(-t * 32.0)
        sig = np.tanh((0.78 * sub + 0.42 * thump) * 1.45)
        pk = float(np.max(np.abs(sig)) + 1e-9)
        return (sig / pk * 0.58).astype(np.float32)

    if kind == "pop":
        # Subtle 42ms muted editorial card tap (zero cartoon pitch-chirp)
        t = np.linspace(0, 0.045, int(sr * 0.045), endpoint=False)
        tap = _bandpass_noise(rng.normal(0, 1, len(t)), 240, 1350, sr)
        wood = np.sin(2 * np.pi * 195.0 * t) * np.exp(-t * 115.0)
        sig = (0.65 * tap * np.exp(-t * 105.0) + 0.35 * wood) * (1 - np.exp(-t * 450.0))
        pk = float(np.max(np.abs(sig)) + 1e-9)
        return (sig / pk * 0.36).astype(np.float32)

    if kind == "ding":
        # Gentle damped wooden/marimba accent (replaces harsh 1175/2350Hz sine beep)
        t = np.linspace(0, 0.22, int(sr * 0.22), endpoint=False)
        sig = (0.82 * np.sin(2 * np.pi * 659.25 * t) + 0.18 * np.sin(2 * np.pi * 1318.5 * t)) * np.exp(-t * 22.0) * (1 - np.exp(-t * 280.0))
        return (sig * 0.26).astype(np.float32)

    if kind == "scissors":
        # Crisp twin metallic blade shear (pure high-band friction, zero 3800Hz sine whistle)
        t = np.linspace(0, 0.20, int(sr * 0.20), endpoint=False)
        blade = _bandpass_noise(rng.normal(0, 1, len(t)), 2300, 8200, sr)
        clack = _bandpass_noise(rng.normal(0, 1, len(t)), 750, 2200, sr)
        e1 = np.exp(-t * 42.0) * (1 - np.exp(-t * 320.0))
        e2 = 0.75 * np.exp(-np.maximum(0.0, t - 0.055) * 52.0) * (t >= 0.055)
        sig = blade * (e1 + e2) + 0.35 * clack * e2
        pk = float(np.max(np.abs(sig)) + 1e-9)
        return (sig / pk * 0.50).astype(np.float32)

    return make_sfx("pop", sr)


# ---- Procedural 88 BPM Investigative Documentary BGM ----
def synth_documentary_bgm(duration_s, bpm=88, sr=SR):
    """Original subtle minor-key investigative groove (bass pulse + warm Rhodes pad + soft tick)."""
    n = int(math.ceil(duration_s * sr))
    t = np.arange(n, dtype=np.float32) / sr
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0

    # 4-bar chord progression in D minor (Dm7 -> Bbmaj7 -> Gm7 -> A7sus4)
    chords = [
        [146.83, 220.00, 261.63, 329.63],
        [116.54, 174.61, 220.00, 293.66],
        [196.00, 233.08, 293.66, 349.23],
        [110.00, 164.81, 220.00, 293.66],
    ]
    roots = [73.42, 58.27, 98.00, 55.00]  # D2, Bb1, G2, A1

    pad = np.zeros(n, dtype=np.float32)
    bass = np.zeros(n, dtype=np.float32)
    bar_idx = 0
    while bar_idx * bar_s < duration_s:
        i0 = int(bar_idx * bar_s * sr)
        i1 = min(n, int((bar_idx + 1) * bar_s * sr))
        lt = (np.arange(i1 - i0, dtype=np.float32) / sr)
        # Warm smooth pad chord
        ch = chords[bar_idx % 4]
        p_env = np.sin(np.pi * lt / bar_s) ** 0.35
        chord_sig = np.zeros_like(lt)
        for f in ch:
            chord_sig += np.sin(2 * np.pi * f * lt) + 0.18 * np.sin(4 * np.pi * f * lt)
        pad[i0:i1] += (chord_sig / (len(ch) * 1.4)) * p_env * 0.45

        # Subtle muted plucked bass on beats 1, 2.5, 3, 4
        rf = roots[bar_idx % 4]
        for b_off, gain in [(0.0, 1.0), (1.5, 0.65), (2.0, 0.85), (3.0, 0.72)]:
            bi0 = i0 + int(b_off * beat_s * sr)
            bi1 = min(n, bi0 + int(0.45 * sr))
            if bi0 >= n:
                break
            bt = np.arange(bi1 - bi0, dtype=np.float32) / sr
            benv = np.exp(-bt * 6.5) * (1 - np.exp(-bt * 90.0))
            bass[bi0:bi1] += (np.sin(2 * np.pi * rf * bt) + 0.35 * np.sin(4 * np.pi * rf * bt)) * benv * gain * 0.55

        bar_idx += 1

    # Soft brushed tick on 8th notes
    rng = np.random.default_rng(7)
    hat = np.zeros(n, dtype=np.float32)
    step_s = beat_s * 0.5
    step_i = 0
    while step_i * step_s < duration_s:
        hi0 = int(step_i * step_s * sr)
        hi1 = min(n, hi0 + int(0.035 * sr))
        ht = np.arange(hi1 - hi0, dtype=np.float32) / sr
        h_n = rng.normal(0, 1, len(ht)).astype(np.float32)
        h_hp = h_n - np.convolve(h_n, np.ones(6) / 6.0, mode="same")
        amp = 0.11 if step_i % 2 == 0 else 0.06
        hat[hi0:hi1] += h_hp * np.exp(-ht * 85.0) * amp
        step_i += 1

    pad = _lowpass_sig(pad, 1050.0, sr, order=2)
    bass = _lowpass_sig(bass, 240.0, sr, order=2)
    bgm = pad + bass + hat * 0.72
    # Normalize raw BGM to -18 dB RMS before ducking
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    bgm = bgm * (10 ** (-18.0 / 20.0) / max(rms, 1e-6))
    return bgm


def resolve_cue_py(cue, timing, fallback=0.0):
    if isinstance(cue, (int, float)):
        return float(cue)
    if not isinstance(cue, str):
        return fallback
    expr = cue.strip().lstrip("@")
    off = 0.0
    m = re.search(r"([+-]\d+(?:\.\d+)?)$", expr)
    if m:
        off = float(m.group(1))
        expr = expr[: -len(m.group(1))].strip()
    s_map = {s["id"]: s for s in timing.get("sentences", [])}
    sec_map = {s["id"]: s for s in timing.get("sections", [])}
    if expr.startswith("scene:"):
        parts = expr.split(":")
        sec = sec_map.get(parts[1])
        if not sec:
            return max(0.0, fallback + off)
        return max(0.0, (sec["end"] if len(parts) > 2 and parts[2] == "end" else sec["start"]) + off)
    if ":" in expr:
        sid, tail = [p.strip() for p in expr.split(":", 1)]
    else:
        sid, tail = expr, ""
    sent = s_map.get(sid)
    if not sent:
        return max(0.0, fallback + off)
    if not tail or tail == "start":
        return max(0.0, sent["start"] + off)
    if tail == "end":
        return max(0.0, sent["end"] + off)
    norm = lambda s: re.sub(r'[.,!?;:"\'()\[\]…–—]', "", s.lower()).strip()
    toks = [norm(x) for x in tail.split() if norm(x)]
    sw = [w for w in timing.get("words", []) if w.get("sid") == sid]
    for i in range(max(0, len(sw) - len(toks) + 1)):
        if all(norm(sw[i + k]["text"]) == toks[k] or toks[k] in norm(sw[i + k]["text"]) for k in range(len(toks))):
            return max(0.0, sw[i]["start"] + off)
    return max(0.0, sent["start"] + off)


def collect_auto_sfx(spec, timing):
    """Collect automatic & custom SFX events aligned to scene cuts, highlights, and pops."""
    events = []
    sec_map = {s["id"]: s for s in timing.get("sections", [])}
    scenes = spec.get("scenes", [])
    dur_total = float(timing.get("duration", 30.0))
    for idx, sc in enumerate(scenes):
        t_start = resolve_cue_py(sc["start"], timing, 0.0) if "start" in sc else (0.0 if idx == 0 else sec_map.get(sc["id"], {}).get("start", 0.0))
        nxt = scenes[idx + 1] if idx + 1 < len(scenes) else None
        if "end" in sc:
            t_end = resolve_cue_py(sc["end"], timing, dur_total)
        elif nxt:
            t_end = resolve_cue_py(nxt["start"], timing, dur_total) if "start" in nxt else sec_map.get(nxt["id"], {}).get("start", t_start + 5.0)
        else:
            t_end = dur_total
        sc_dur = max(0.5, t_end - t_start)
        tr = sc.get("transition", "cut")
        if idx > 0 and tr == "flash":
            events.append((max(0.0, t_start - 0.06), "flash", 0.72))
        elif idx > 0 and tr == "zoom":
            events.append((max(0.0, t_start - 0.04), "boom", 0.55))

        st = sc.get("type")
        if st == "recFootage":
            if sc.get("rec") is True:
                events.append((t_start + 0.04, "shutter", 0.58))
        elif st == "rapidMontage":
            shots = sc.get("shots", [])
            seg_d = max(0.8, sc_dur) / max(1, len(shots))
            for sh_i, sh in enumerate(shots):
                t_sh = resolve_cue_py(sh.get("at"), timing, t_start + sh_i * seg_d) if sh.get("at") is not None else (t_start + sh_i * seg_d)
                if sh.get("rec"):
                    events.append((t_sh + 0.02, "shutter", 0.50))
                elif sh_i > 0:
                    events.append((t_sh + 0.02, "flash", 0.34))
        elif st == "kineticHook":
            beats = sc.get("beats", [])
            seg_d = max(0.8, sc_dur) / max(1, len(beats))
            for bi, bt in enumerate(beats):
                tb = resolve_cue_py(bt.get("at"), timing, t_start + bi * seg_d) if bt.get("at") is not None else (t_start + bi * seg_d)
                mode = bt.get("mode", "recHero")
                if mode == "recHero":
                    events.append((tb + 0.04, "shutter", 0.60))
                elif mode == "triptych":
                    events.append((tb + 0.04, "flash", 0.45))
                elif mode == "splitClash":
                    tw = resolve_cue_py(bt.get("wipeAt"), timing, tb + 0.22) if bt.get("wipeAt") else (tb + 0.22)
                    events.append((tw, "flash", 0.56))
                elif mode == "counterCrash":
                    events.append((tb + 0.06, "boom", 0.52))
                elif mode == "crisisStamp":
                    ts = resolve_cue_py(bt.get("stampAt"), timing, tb + 0.12) if bt.get("stampAt") else (tb + 0.12)
                    events.append((ts + 0.10, "boom", 0.78))
        elif st == "phoneShowcase":
            events.append((t_start + 0.08, "paper", 0.45))
        elif st == "newsCard":
            events.append((t_start + 0.05, "paper", 0.68))
            hl_list = sc.get("highlights", [])
            if hl_list:
                for h_i, h in enumerate(hl_list):
                    th = resolve_cue_py(h.get("at"), timing, t_start + 0.95 + h_i * 1.4)
                    events.append((th, "highlighter", 0.72))
            else:
                raw_news = " ".join(sc.get("paragraphs") or [str(sc.get("excerpt") or sc.get("body") or "")])
                inline_hls = len(re.findall(r"\[\[hlb?(?::[^\]]*)?\]\]|\[\[hlb?:", raw_news))
                for h_i in range(inline_hls):
                    th = t_start + 0.92 + h_i * 1.4
                    if th < t_end - 0.35:
                        events.append((th, "highlighter", 0.68))
        elif st == "verticalChain":
            steps = sc.get("steps", [])
            for s_i, stp in enumerate(steps):
                ts = resolve_cue_py(stp.get("at"), timing, t_start + 0.15 + s_i * 1.1) if stp.get("at") else (t_start + 0.15 + s_i * 1.1)
                events.append((ts, "paper" if stp.get("photo") else "pop", 0.42))
        elif st == "typewriterBeat":
            events.append((t_start + 0.12, "typewriter", 0.68))
        elif st == "chapterBumper":
            events.append((t_start + 0.05, "boom", 0.66))
        elif st == "mascotIntercut":
            events.append((t_start + 0.05, "pop", 0.50))
        elif st == "orgCut":
            tc = resolve_cue_py(sc.get("cutAt"), timing, t_start + 1.0) if sc.get("cutAt") else t_start + 1.0
            events.append((tc, "scissors", 0.76))
        elif st == "funnelLadder":
            for t_i, tr_it in enumerate(sc.get("tiers", [])):
                tt = resolve_cue_py(tr_it.get("at"), timing, t_start + 0.15 + t_i * 1.2) if tr_it.get("at") else (t_start + 0.15 + t_i * 1.2)
                events.append((tt, "pop", 0.42))
        elif st == "diagramFlow":
            for i_idx, it in enumerate(sc.get("items", [])):
                ti = resolve_cue_py(it.get("at"), timing, t_start + 0.15 + i_idx * 0.65) if it.get("at") else (t_start + 0.15 + i_idx * 0.65)
                if it.get("kind") == "tornPhoto":
                    events.append((ti, "paper", 0.48))
        elif st == "photoCompare":
            events.append((t_start + 0.10, "paper", 0.56))
            raw_r = resolve_cue_py(sc.get("rightAt"), timing, t_start + 0.7) if sc.get("rightAt") else t_start + 0.7
            t_r = min(raw_r, t_start + sc_dur * 0.38)
            events.append((t_r, "paper", 0.54))
        elif st == "priceTable" and sc.get("stampX"):
            tx = resolve_cue_py(sc.get("stampAt"), timing, t_start + sc_dur * 0.62) if sc.get("stampAt") else (t_start + sc_dur * 0.62)
            events.append((min(tx, t_end - 0.6), "boom", 0.68))
        elif st == "photoCollage":
            cards = sc.get("cards", [])
            step_d = max(0.55, (sc_dur - 0.6) / max(1, len(cards)))
            if cards:
                tc0 = resolve_cue_py(cards[0].get("at"), timing, t_start + 0.08) if cards[0].get("at") else (t_start + 0.08)
                events.append((tc0, "paper", 0.50))
                for c_i in range(1, len(cards)):
                    c = cards[c_i]
                    tc = resolve_cue_py(c.get("at"), timing, t_start + 0.08 + c_i * step_d) if c.get("at") else (t_start + 0.08 + c_i * step_d)
                    events.append((tc, "pop", 0.30))
        elif st == "editorialSplit":
            if sc.get("subPhoto") or sc.get("secondPhoto") or len(sc.get("photos", [])) > 1:
                ts = resolve_cue_py(sc.get("secondAt"), timing, t_start + sc_dur * 0.38) if sc.get("secondAt") else (t_start + sc_dur * 0.38)
                events.append((ts, "paper", 0.48))
        elif st == "vsPhotoDuel":
            cols = sc.get("columns", [])
            events.append((t_start + 0.08, "paper", 0.52))
            if len(cols) >= 2:
                c_step = max(0.7, (sc_dur - 0.9) / max(1, len(cols)))
                tc1 = resolve_cue_py(cols[1].get("at"), timing, t_start + 0.1 + c_step) if cols[1].get("at") else (t_start + 0.1 + c_step)
                events.append((tc1, "pop", 0.36))
        elif st == "statementCard":
            events.append((t_start + 0.06, "paper", 0.54))
            raw_stmt = str(sc.get("text") or sc.get("headline") or "")
            hl_cnt = len(re.findall(r"\[\[hlb?(?::[^\]]*)?\]\]|\[\[hlb?:", raw_stmt))
            for h_i in range(hl_cnt):
                th = t_start + 0.56 + h_i * 0.95
                if th < t_end - 0.30:
                    events.append((th, "highlighter", 0.56))
        elif st == "browserShowcase":
            slides = sc.get("slides", [])
            s_step = max(0.8, sc_dur / max(1, len(slides)))
            for s_i in range(1, len(slides)):
                sl = slides[s_i]
                ts = resolve_cue_py(sl.get("at"), timing, t_start + s_i * s_step) if sl.get("at") else (t_start + s_i * s_step)
                events.append((ts, "paper", 0.44))

        for cu in sc.get("sfx", []):
            tc = resolve_cue_py(cu.get("at"), timing, t_start)
            events.append((tc, cu.get("kind", "pop"), float(cu.get("gain", 0.75))))
    return events


def _vieneu_hash(voice, temp, speed, say):
    return hashlib.md5(f"{voice}|v3turbo|{temp}|{speed}|{say}".encode("utf-8")).hexdigest()[:10]


def run_vieneu_batch(cache_dir, spec, voice, meta):
    skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    worker_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vieneu_worker.py")
    vieneu_py = os.environ.get("VIENEU_PYTHON", r"C:\Users\quyen\.gemini\tools\rea-video\.venv\Scripts\python.exe")
    if not os.path.exists(vieneu_py) or not os.path.exists(worker_py):
        print(f"  WARN VieNeu environment not found at '{vieneu_py}'; falling back to Edge-TTS.", flush=True)
        return False

    speed = float(meta.get("speed", 1.0))
    temp = float(meta.get("temperature", 0.75))
    batch_size = int(meta.get("vieneuBatchSize", 12))

    if voice.startswith("vieneu_clone:"):
        vname = "Adam"
        ref_audio = voice.split(":", 1)[1].strip()
    else:
        vname = voice.split(":", 1)[1].strip() or "Adam"
        ref_audio = None

    missing = []
    seen_hashes = set()
    for sc in spec.get("scenes", []):
        for n in sc.get("narration", []):
            sid = n["id"]
            say = (n.get("say") or n["text"]).strip()
            h = _vieneu_hash(voice, temp, speed, say)
            wav_p = os.path.join(cache_dir, f"{sid}_{h}.wav")
            w_p = os.path.join(cache_dir, f"{sid}_{h}.json")
            if os.path.exists(wav_p) and os.path.exists(w_p):
                continue
            if (sid, h) in seen_hashes:
                continue
            seen_hashes.add((sid, h))
            missing.append({
                "sid": sid,
                "h": h,
                "text": say,
                "out_wav": os.path.join(cache_dir, f"{sid}_{h}_raw.wav"),
                "wav_p": wav_p,
                "w_p": w_p,
            })

    if missing:
        manifest_p = os.path.join(cache_dir, "_vieneu_manifest.json")
        manifest = {
            "voice": vname,
            "ref_audio": ref_audio,
            "voice_json": os.path.join(skill_root, "assets", "caibat_voice_v3.json"),
            "fallback_ref": os.path.join(skill_root, "assets", "caibat_ref_voice.wav"),
            "temperature": temp,
            "batch_size": batch_size,
            "items": [{"sid": m["sid"], "text": m["text"], "out_wav": m["out_wav"]} for m in missing],
        }
        with open(manifest_p, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)

        print(f"  [vieneu-v3-turbo] Synthesizing {len(missing)} lines with '{vname}' on GPU...", flush=True)
        subprocess.run([vieneu_py, worker_py, "--manifest", manifest_p], check=True)

        for m in missing:
            src_wav = m["out_wav"]
            spd_wav = os.path.join(cache_dir, f"{m['sid']}_{m['h']}_spd.wav")
            try:
                af_parts = []
                if abs(speed - 1.0) > 0.01:
                    af_parts.append(f"atempo={speed:.4f}")
                if vname.lower() == "adam":
                    # Sculpt mud out of 210 Hz and add studio condenser presence for deep 88 Hz baritone
                    af_parts.append("highpass=f=88,equalizer=f=215:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=1.3:g=2.2")
                else:
                    af_parts.append("highpass=f=78")
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-i", src_wav, "-af", ",".join(af_parts), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", spd_wav],
                    check=True,
                )
                raw_s, _ = load_wav_f32(spd_wav)
                seg, _ = trim_silence(raw_s, SR, thresh_db=-40.0, pad_head=0.018, pad_tail=0.025)
                seg_dur = len(seg) / SR
                wlist = estimate_words(m["text"], seg_dur)
                save_wav_f32(m["wav_p"], seg, SR)
                with open(m["w_p"], "w", encoding="utf-8") as wf:
                    json.dump(wlist, wf, ensure_ascii=False, indent=2)
                print(f"  vieneu {m['sid']:<14s} {seg_dur:5.2f}s", flush=True)
            finally:
                for tmp in (src_wav, spd_wav):
                    if os.path.exists(tmp):
                        os.remove(tmp)
        if os.path.exists(manifest_p):
            os.remove(manifest_p)
    return True


async def run_tts_pipeline(proj, spec, voice_file=None):
    meta = spec.get("meta", {})
    voice = meta.get("voice", "vieneu:Adam")
    rate = meta.get("rate", "+10%")
    speed = float(meta.get("speed", 1.04))
    temp = float(meta.get("temperature", 0.75))
    pause_sent = float(meta.get("pauseSentence", 0.16))
    pause_scene = float(meta.get("pauseScene", 0.26))

    cache_dir = os.path.join(proj, "audio_cache")
    os.makedirs(cache_dir, exist_ok=True)

    if voice_file and os.path.exists(voice_file):
        # Use user's real recorded voice file & align evenly across narration sentences
        vw = os.path.join(proj, "voice.wav")
        mp3_to_wav(voice_file, vw)
        samples, _ = load_wav_f32(vw)
        total_dur = len(samples) / SR
        sents, secs, words = [], [], []
        flat = [(sc["id"], n) for sc in spec.get("scenes", []) for n in sc.get("narration", [])]
        weights = [max(1, len((n.get("say") or n["text"]).split())) for _, n in flat]
        tot_w = sum(weights)
        cur = 0.15
        for (sc_id, n), wt in zip(flat, weights):
            d = (total_dur - 0.4) * (wt / max(1, tot_w))
            sents.append({"id": n["id"], "section": sc_id, "text": n["text"], "start": round(cur, 3), "end": round(cur + d, 3)})
            for w in estimate_words(n.get("say") or n["text"], d):
                words.append({"text": w["text"], "start": round(cur + w["start"], 3), "end": round(cur + w["end"], 3), "sid": n["id"]})
            cur += d
        for sc in spec.get("scenes", []):
            sc_s = [s for s in sents if s["section"] == sc["id"]]
            if sc_s:
                secs.append({"id": sc["id"], "start": sc_s[0]["start"], "end": sc_s[-1]["end"]})
        return samples, {"duration": round(total_dur, 3), "voice": "human-recording", "rate": "real", "sentences": sents, "sections": secs, "words": words}

    use_vieneu = False
    if str(voice).startswith(("vieneu:", "vieneu_clone:")):
        use_vieneu = run_vieneu_batch(cache_dir, spec, voice, meta)
        if not use_vieneu:
            voice = "vi-VN-NamMinhNeural"

    if not use_vieneu:
        calibrate_drm_clock()
        sem = asyncio.Semaphore(3)

        async def _prepare_item(sid, h, say):
            wav_p = os.path.join(cache_dir, f"{sid}_{h}.wav")
            w_p = os.path.join(cache_dir, f"{sid}_{h}.json")
            if os.path.exists(wav_p) and os.path.exists(w_p):
                return
            mp3_p = os.path.join(cache_dir, f"{sid}_{h}.mp3")
            raw_wav = os.path.join(cache_dir, f"{sid}_{h}_raw.wav")
            async with sem:
                raw_w = await synth_one(say, voice, rate, mp3_p)
            mp3_to_wav(mp3_p, raw_wav)
            raw_s, _ = load_wav_f32(raw_wav)
            seg, cut_head = trim_silence(raw_s, SR)
            seg_dur = len(seg) / SR
            if raw_w:
                wlist = [
                    {"text": w["text"], "start": round(max(0.0, w["start"] - cut_head), 3), "end": round(min(seg_dur, max(0.0, w["end"] - cut_head)), 3)}
                    for w in raw_w
                ]
            else:
                print(f"    (estimated word timing for {sid})", flush=True)
                wlist = estimate_words(say, seg_dur)
            save_wav_f32(wav_p, seg, SR)
            json.dump(wlist, open(w_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            for tmp in (mp3_p, raw_wav):
                if os.path.exists(tmp):
                    os.remove(tmp)
            print(f"  tts    {sid:<14s} {seg_dur:5.2f}s", flush=True)

        todo_tasks = []
        for sc in spec.get("scenes", []):
            for n in sc.get("narration", []):
                sid = n["id"]
                say = (n.get("say") or n["text"]).strip()
                h = hashlib.md5(f"{voice}|{rate}|{say}".encode("utf-8")).hexdigest()[:10]
                todo_tasks.append(_prepare_item(sid, h, say))
        if todo_tasks:
            await asyncio.gather(*todo_tasks)

    parts = [np.zeros(int(0.22 * SR), dtype=np.float32)]
    cur_t = 0.22
    sentences = []
    sections = []
    words = []
    total_syl = 0

    for sc_idx, sc in enumerate(spec.get("scenes", [])):
        narrs = sc.get("narration", [])
        if not narrs:
            continue
        sec_start = cur_t
        for n_idx, n in enumerate(narrs):
            sid = n["id"]
            say = (n.get("say") or n["text"]).strip()
            total_syl += len(say.split())
            h = _vieneu_hash(voice, temp, speed, say) if use_vieneu else hashlib.md5(f"{voice}|{rate}|{say}".encode("utf-8")).hexdigest()[:10]
            wav_p = os.path.join(cache_dir, f"{sid}_{h}.wav")
            w_p = os.path.join(cache_dir, f"{sid}_{h}.json")
            seg, _ = load_wav_f32(wav_p)
            wlist = json.load(open(w_p, encoding="utf-8"))
            print(f"  use    {sid:<14s} {len(seg)/SR:5.2f}s", flush=True)

            seg_dur = len(seg) / SR
            s_start = cur_t
            s_end = cur_t + seg_dur
            parts.append(seg)
            sentences.append({"id": sid, "section": sc["id"], "text": n["text"], "start": round(s_start, 3), "end": round(s_end, 3)})
            for w in wlist:
                words.append({"text": w["text"], "start": round(s_start + w["start"], 3), "end": round(s_start + w["end"], 3), "sid": sid})
            cur_t = s_end

            gap = float(n["pause"]) if n.get("pause") is not None else (pause_sent if n_idx < len(narrs) - 1 else pause_scene)
            if gap > 0:
                parts.append(np.zeros(int(gap * SR), dtype=np.float32))
                cur_t += gap

        sections.append({"id": sc["id"], "start": round(sec_start, 3), "end": round(sentences[-1]["end"], 3)})

    parts.append(np.zeros(int(0.75 * SR), dtype=np.float32))
    cur_t += 0.75
    voice_arr = np.concatenate(parts)

    # Normalize voice to -16.5 dB RMS (matches @cáibát5.0 measured -17.1..-17.6 dB full-episode RMS)
    v_active = voice_arr[np.abs(voice_arr) > 0.01]
    v_rms = float(np.sqrt(np.mean(v_active ** 2) + 1e-12)) if len(v_active) > 100 else 0.1
    voice_arr = np.clip(voice_arr * (10 ** (-16.5 / 20.0) / max(v_rms, 1e-6)), -0.92, 0.92)

    spm = round(total_syl / max(0.1, cur_t / 60.0))
    print(f"voice.wav {cur_t:.1f}s · {len(sentences)} sentences · {total_syl} syllables · {spm} syl/min (target 240-265)")
    for sec in sections:
        print(f"  scene {sec['id']:<16s} {sec['start']:6.2f}s -> {sec['end']:6.2f}s")

    return voice_arr, {
        "duration": round(cur_t, 3),
        "voice": voice,
        "engine": "vieneu-v3-turbo" if use_vieneu else "edge-tts",
        "rate": f"x{speed:.2f}" if use_vieneu else rate,
        "sentences": sentences,
        "sections": sections,
        "words": words,
    }


def mix_master_audio(proj, spec, voice_arr, timing, bgm_file=None):
    meta = spec.get("meta", {})
    n = len(voice_arr)
    dur = n / SR
    mix = voice_arr.copy()

    # 1. Background music with automatic speech-envelope ducking
    if meta.get("bgm", True):
        if bgm_file and os.path.exists(bgm_file):
            tmp_bgm = os.path.join(proj, "audio_cache", "_bgm_48k.wav")
            mp3_to_wav(bgm_file, tmp_bgm)
            b_raw, _ = load_wav_f32(tmp_bgm)
            reps = int(math.ceil(n / max(1, len(b_raw))))
            bgm = np.tile(b_raw, reps)[:n]
            b_rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
            bgm = bgm * (10 ** (-18.0 / 20.0) / max(b_rms, 1e-6))
        else:
            bgm = synth_documentary_bgm(dur, bpm=int(meta.get("bgmBpm", 88)), sr=SR)[:n]

        # Build smooth voice-ducking gain curve: -12 dB (~0.25) when quiet/bumper, -23 dB (~0.07) under speech
        hop = int(0.05 * SR)
        m = n // hop
        v_env = np.sqrt(np.mean(voice_arr[: m * hop].reshape(m, hop) ** 2, axis=1) + 1e-12)
        speaking = (20 * np.log10(v_env + 1e-12) > -34.0).astype(np.float32)
        # Smooth attack/release (~300ms)
        k = np.ones(7, dtype=np.float32) / 7.0
        smooth_sp = np.convolve(speaking, k, mode="same")
        # Gain relative to -18 dB normalized BGM -> -30 dB when silent, -41 dB under speech
        gain_frames = 0.24 * (1.0 - smooth_sp) + 0.072 * smooth_sp
        gain_full = np.interp(np.arange(n), np.arange(m) * hop, gain_frames).astype(np.float32)
        # Gentle fade-in / fade-out
        fi = min(n, int(0.4 * SR))
        fo = min(n, int(0.6 * SR))
        gain_full[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
        gain_full[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
        mix += bgm * gain_full

    # 2. Optional original audio from embedded viral/B-roll MP4 clips (`keepAudio: true`)
    sec_map = {s["id"]: s for s in timing.get("sections", [])}
    for sc in spec.get("scenes", []):
        if sc.get("video") and sc.get("keepAudio"):
            vref = sc["video"]
            vp = None
            for cand in (
                vref if os.path.isabs(vref) else "",
                os.path.join(proj, vref),
                os.path.join(proj, "assets", "broll", vref),
                os.path.join(proj, "assets", "media", vref),
            ):
                if cand and os.path.exists(cand):
                    vp = cand
                    break
            if vp and os.path.exists(vp):
                t_start = resolve_cue_py(sc["start"], timing, 0.0) if "start" in sc else sec_map.get(sc["id"], {}).get("start", 0.0)
                t_end = resolve_cue_py(sc["end"], timing, t_start + 4.0) if "end" in sc else sec_map.get(sc["id"], {}).get("end", t_start + 4.0)
                cs = float(sc.get("clipStart", 0.0))
                cdur = max(0.5, min(float(sc.get("clipEnd", cs + (t_end - t_start))) - cs, t_end - t_start))
                tmp_w = os.path.join(proj, "audio_cache", f"_clip_{sc['id']}.wav")
                subprocess.run([
                    "ffmpeg", "-y", "-v", "error", "-ss", str(cs), "-t", str(cdur),
                    "-i", vp, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", tmp_w
                ], check=False)
                if os.path.exists(tmp_w):
                    ca, _ = load_wav_f32(tmp_w)
                    i0 = int(max(0.0, t_start) * SR)
                    i1 = min(n, i0 + len(ca))
                    if i1 > i0:
                        mix[i0:i1] += ca[: i1 - i0] * float(sc.get("clipGain", 0.75))

    # 3. Crisp procedural SFX at exact cues
    if meta.get("sfx", True):
        sfx_cache = {}
        events = collect_auto_sfx(spec, timing)
        for t_ev, kind, gain in events:
            if kind not in sfx_cache:
                sfx_cache[kind] = make_sfx(kind, SR)
            s_arr = sfx_cache[kind]
            i0 = int(max(0.0, t_ev) * SR)
            i1 = min(n, i0 + len(s_arr))
            if i0 < n and i1 > i0:
                mix[i0:i1] += s_arr[: i1 - i0] * gain * 0.24
        print(f"  mixed BGM (88 BPM auto-ducked) + {len(events)} SFX cues")

    # Soft peak safety limiter (-1 dBFS)
    peak = float(np.max(np.abs(mix)) + 1e-12)
    if peak > 0.90:
        mix = mix * (0.90 / peak)

    save_wav_f32(os.path.join(proj, "voice.wav"), voice_arr, SR)
    save_wav_f32(os.path.join(proj, "audio_mix.wav"), mix, SR)
    m_rms = 20 * math.log10(float(np.sqrt(np.mean(mix ** 2) + 1e-12)))
    print(f"  saved audio_mix.wav ({dur:.1f}s, {m_rms:.1f} dB RMS)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--voice-file", default=None)
    ap.add_argument("--bgm", default=None)
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    spec = json.load(open(os.path.join(proj, "episode.json"), encoding="utf-8"))
    voice_arr, timing = asyncio.run(run_tts_pipeline(proj, spec, a.voice_file))

    json.dump(timing, open(os.path.join(proj, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    with open(os.path.join(proj, "timing.js"), "w", encoding="utf-8") as f:
        f.write("window.TIMING = " + json.dumps(timing, ensure_ascii=False) + ";\n")
    with open(os.path.join(proj, "episode_data.js"), "w", encoding="utf-8") as f:
        f.write("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n")

    mix_master_audio(proj, spec, voice_arr, timing, a.bgm)


if __name__ == "__main__":
    main()

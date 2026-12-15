"""
Generate clean, royalty-free studio SFX, multi-mood A-minor BGM tracks,
and cinema-grade fractal smoke thematic backdrops for Manga Recap v3.0.
(100% offline, NumPy/OpenCV/Pillow only).
"""
from __future__ import annotations

import math
import pathlib
import wave
import cv2
import numpy as np

SR = 44100


def write_wav_stereo(path: pathlib.Path, left: np.ndarray, right: np.ndarray | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if right is None:
        right = left
    stereo = np.stack([left, right], axis=1)
    peak = float(np.max(np.abs(stereo))) if stereo.size else 1.0
    if peak > 0.96:
        stereo = stereo * (0.96 / peak)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def one_pole_lowpass(x: np.ndarray, cutoff_hz: np.ndarray | float) -> np.ndarray:
    y = np.zeros_like(x, dtype=np.float64)
    if np.isscalar(cutoff_hz):
        fc = np.full(len(x), float(cutoff_hz), dtype=np.float64)
    else:
        fc = np.asarray(cutoff_hz, dtype=np.float64)
    alphas = np.clip(1.0 - np.exp(-2.0 * math.pi * fc / SR), 0.0005, 0.99)
    acc = 0.0
    for i in range(len(x)):
        acc += alphas[i] * (x[i] - acc)
        y[i] = acc
    return y


def make_panel_slide(duration: float = 0.17) -> tuple[np.ndarray, np.ndarray]:
    """
    Ultra-soft, warm, velvety uniform paper-glide SFX for every panel entrance.
    Gentle low-mid air curve (220-1100Hz, zero harsh hiss) designed to feel cohesive
    and unobtrusive even across 60-minute Manga Recap videos.
    """
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    rng = np.random.default_rng(17)
    noise = rng.standard_normal(n)
    # Silky bell envelope peaking smoothly around 38%
    env = np.sin(math.pi * (t / duration) ** 0.78) ** 2.2
    # Warm gentle sweep 300 -> 1050 -> 340 Hz (no harsh sibilance!)
    fc = 300.0 + 750.0 * np.sin(math.pi * (t / duration) ** 0.80) ** 1.6
    lp = one_pole_lowpass(noise, fc)
    lp = one_pole_lowpass(lp, 1200.0)  # extra smooth roll-off
    hp = lp - one_pole_lowpass(lp, 210.0)
    # Tiny warm muted paper body thump (115 -> 75 Hz) barely audible
    f_body = 115.0 * np.exp(-3.2 * t / duration) + 70.0
    body = np.sin(2.0 * math.pi * np.cumsum(f_body) / SR) * np.exp(-20.0 * t) * np.minimum(1.0, t / 0.008) * 0.09
    sig = (hp * env * 0.55 + body) * 0.65
    return sig, sig * 0.98


def make_whoosh(duration: float = 0.28) -> tuple[np.ndarray, np.ndarray]:
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(n)
    env = np.sin(math.pi * (t / duration) ** 0.70) ** 1.8
    fc = 480.0 + 2400.0 * np.sin(math.pi * (t / duration) ** 0.75) ** 1.5
    lp = one_pole_lowpass(noise, fc)
    hp = lp - one_pole_lowpass(lp, 200.0)
    sig = hp * env * 0.62
    pan = np.linspace(0.35, 0.65, n)
    return sig * (1.0 - pan * 0.4), sig * (0.6 + pan * 0.4)


def make_blur_whoosh(duration: float = 0.40) -> tuple[np.ndarray, np.ndarray]:
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    rng = np.random.default_rng(108)
    noise = rng.standard_normal(n)
    env = np.sin(math.pi * (t / duration) ** 0.85) ** 1.6
    fc = 240.0 + 1450.0 * np.sin(math.pi * (t / duration)) ** 1.8
    air = one_pole_lowpass(noise, fc) * env * 0.55
    f_sub = 135.0 * np.exp(-2.3 * t / duration)
    phase = 2.0 * math.pi * np.cumsum(f_sub) / SR
    sub = np.sin(phase) * np.exp(-3.1 * t / duration) * np.minimum(1.0, t / 0.025) * 0.55
    sig = air + sub
    return sig, sig * 0.96


def make_pop(duration: float = 0.13) -> tuple[np.ndarray, np.ndarray]:
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    f = 440.0 * np.exp(-17.0 * t) + 120.0
    phase = 2.0 * math.pi * np.cumsum(f) / SR
    env = np.minimum(1.0, t / 0.004) * np.exp(-29.0 * t)
    sig = np.sin(phase) * env * 0.85
    return sig, sig


def make_ding(duration: float = 0.72) -> tuple[np.ndarray, np.ndarray]:
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    attack = np.minimum(1.0, t / 0.005)
    s1 = np.sin(2 * math.pi * 880.0 * t) * np.exp(-4.6 * t) * 0.55
    s2 = np.sin(2 * math.pi * 1764.0 * t) * np.exp(-8.2 * t) * 0.25
    s3 = np.sin(2 * math.pi * 2637.0 * t) * np.exp(-11.5 * t) * 0.12
    sig = (s1 + s2 + s3) * attack * 0.8
    return sig, sig * 0.95


def make_boom(duration: float = 1.05) -> tuple[np.ndarray, np.ndarray]:
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    f = 108.0 * np.exp(-5.8 * t) + 38.0
    phase = 2.0 * math.pi * np.cumsum(f) / SR
    attack = np.minimum(1.0, t / 0.005)
    sub = np.tanh(1.65 * np.sin(phase)) * attack * np.exp(-3.3 * t) * 0.85
    rng = np.random.default_rng(77)
    hit_noise = one_pole_lowpass(rng.standard_normal(n), 540.0) * np.exp(-14.0 * t) * 0.35
    sig = sub + hit_noise
    return sig, sig


def make_riser(duration: float = 1.10) -> tuple[np.ndarray, np.ndarray]:
    """Creeping horror tension riser right before a dramatic twist/boom."""
    n = int(SR * duration)
    t = np.linspace(0.0, duration, n, endpoint=False)
    prog = t / duration
    rng = np.random.default_rng(303)
    noise = rng.standard_normal(n)
    fc = 180.0 + 3200.0 * (prog ** 2.6)
    air = one_pole_lowpass(noise, fc) * (prog ** 2.1) * 0.50
    f_tone = 110.0 * (2.0 ** (prog * 1.5))
    phase = 2.0 * math.pi * np.cumsum(f_tone) / SR
    tone = np.sin(phase) * (prog ** 1.8) * 0.32
    tail_cut = np.minimum(1.0, (duration - t) / 0.025)
    sig = (air + tone) * tail_cut
    return sig * 0.95, sig


def make_dark_aminor_bgm() -> tuple[np.ndarray, np.ndarray]:
    """Act 1 rhythmic suspense loop in A minor @ 86 BPM (~33.49s)."""
    bpm = 86.0
    beat_sec = 60.0 / bpm
    beats_total = 48
    dur = beats_total * beat_sec
    n = int(round(SR * dur))

    chords = [
        [110.00, 164.81, 220.00, 261.63],  # Am
        [110.00, 164.81, 220.00, 246.94],  # Am(add9)
        [87.31,  130.81, 174.61, 220.00],  # Fmaj7
        [82.41,  123.47, 164.81, 196.00],  # Em
    ] * 3

    pad_l = np.zeros(n, dtype=np.float64)
    pad_r = np.zeros(n, dtype=np.float64)
    bar_samples = int(round(SR * 4.0 * beat_sec))

    for bar_idx, notes in enumerate(chords):
        start = bar_idx * bar_samples
        end = min(n, start + bar_samples)
        seg_n = end - start
        lt = np.linspace(0.0, seg_n / SR, seg_n, endpoint=False)
        fade = min(int(SR * 0.45), seg_n // 4)
        env = np.ones(seg_n, dtype=np.float64)
        env[:fade] = np.linspace(0.0, 1.0, fade)
        env[-fade:] = np.linspace(1.0, 0.0, fade)
        seg_l = np.zeros(seg_n, dtype=np.float64)
        seg_r = np.zeros(seg_n, dtype=np.float64)
        for k, freq in enumerate(notes):
            w = 0.28 if k == 0 else 0.14
            seg_l += w * (np.sin(2 * math.pi * freq * lt) + 0.18 * np.sin(2 * math.pi * (freq * 2.003) * lt))
            seg_r += w * (np.sin(2 * math.pi * (freq * 0.9985) * lt) + 0.18 * np.sin(2 * math.pi * (freq * 1.997) * lt))
        pad_l[start:end] += seg_l * env
        pad_r[start:end] += seg_r * env

    # Rhythmic tense pulse on beats 1, 2.5, 3
    pulse = np.zeros(n, dtype=np.float64)
    for bar in range(12):
        for b_off, gain in [(0.0, 0.34), (1.5, 0.16), (2.0, 0.26)]:
            s_idx = int(round((bar * 4.0 + b_off) * beat_sec * SR))
            p_len = min(int(SR * 0.26), n - s_idx)
            if p_len > 0:
                pt = np.linspace(0.0, p_len / SR, p_len, endpoint=False)
                p_env = np.minimum(1.0, pt / 0.010) * np.exp(-12.0 * pt)
                pf = 74.0 * np.exp(-6.0 * pt) + 46.0
                p_phase = 2.0 * math.pi * np.cumsum(pf) / SR
                pulse[s_idx:s_idx + p_len] += np.sin(p_phase) * p_env * gain

    melody = np.zeros(n, dtype=np.float64)
    motif = [
        (0.0, 440.0), (1.5, 523.25), (3.0, 493.88),
        (4.0, 440.0), (6.5, 329.63),
        (8.0, 349.23), (9.5, 440.0), (11.0, 523.25),
        (12.0, 493.88), (14.5, 329.63),
    ]
    for cycle in range(3):
        base_beat = cycle * 16.0
        for b_off, freq in motif:
            s_idx = int(round((base_beat + b_off) * beat_sec * SR))
            m_len = min(int(SR * 1.4), n - s_idx)
            if m_len > 0:
                mt = np.linspace(0.0, m_len / SR, m_len, endpoint=False)
                m_env = np.minimum(1.0, mt / 0.008) * np.exp(-3.2 * mt)
                note = (np.sin(2 * math.pi * freq * mt) + 0.25 * np.sin(2 * math.pi * freq * 2.0 * mt)) * m_env * 0.16
                melody[s_idx:s_idx + m_len] += note

    delay_s = int(SR * beat_sec * 0.75)
    mel_l = melody.copy()
    mel_r = melody.copy()
    if delay_s < n:
        mel_r[delay_s:] += melody[:-delay_s] * 0.35
        if 2 * delay_s < n:
            mel_l[2 * delay_s:] += melody[:-2 * delay_s] * 0.18

    left = one_pole_lowpass(pad_l + pulse + mel_l, 1750.0)
    right = one_pole_lowpass(pad_r + pulse + mel_r, 1750.0)

    ef = int(SR * 0.025)
    left[:ef] *= np.linspace(0.0, 1.0, ef)
    left[-ef:] *= np.linspace(1.0, 0.0, ef)
    right[:ef] *= np.linspace(0.0, 1.0, ef)
    right[-ef:] *= np.linspace(1.0, 0.0, ef)
    return left * 0.72, right * 0.72


def make_eerie_ambient_pad() -> tuple[np.ndarray, np.ndarray]:
    """
    Act 2 / Outro atmospheric dark cinematic strings & ethereal pad (A minor, ~32s).
    Zero percussion — pure psychological dread & bittersweet emotional swell,
    matching the original video's BGM shift after 3:30 and during the ending scroll.
    """
    dur = 32.0
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)

    # Slow 8-second evolving chords: Am9 -> Fmaj7 -> Dm9 -> Em7
    chords = [
        [55.0, 110.0, 164.81, 246.94, 329.63],
        [43.65, 87.31, 130.81, 220.00, 261.63],
        [73.42, 146.83, 220.00, 261.63, 329.63],
        [41.20, 82.41, 123.47, 196.00, 246.94],
    ]
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    seg_s = n // len(chords)

    for ci, notes in enumerate(chords):
        st = ci * seg_s
        en = n if ci == len(chords) - 1 else (ci + 1) * seg_s
        sn = en - st
        lt = np.linspace(0.0, sn / SR, sn, endpoint=False)
        fade = int(SR * 1.4)
        env = np.ones(sn, dtype=np.float64)
        env[:fade] = np.sin(0.5 * math.pi * np.linspace(0.0, 1.0, fade))
        env[-fade:] = np.cos(0.5 * math.pi * np.linspace(0.0, 1.0, fade))

        # Slow breathing LFO shimmer
        lfo_l = 0.82 + 0.18 * np.sin(2 * math.pi * 0.19 * lt)
        lfo_r = 0.82 + 0.18 * np.cos(2 * math.pi * 0.17 * lt)

        sl = np.zeros(sn, dtype=np.float64)
        sr_a = np.zeros(sn, dtype=np.float64)
        for k, f in enumerate(notes):
            w = 0.25 if k < 2 else 0.12
            sl += w * (np.sin(2 * math.pi * f * lt) + 0.22 * np.sin(2 * math.pi * f * 2.004 * lt))
            sr_a += w * (np.sin(2 * math.pi * f * 0.998 * lt) + 0.22 * np.sin(2 * math.pi * f * 1.996 * lt))
        left[st:en] += sl * env * lfo_l
        right[st:en] += sr_a * env * lfo_r

    # Subtle filtered dark wind air bed
    rng = np.random.default_rng(909)
    wind = one_pole_lowpass(rng.standard_normal(n), 320.0) * 0.08
    left = one_pole_lowpass(left + wind, 1250.0)
    right = one_pole_lowpass(right + wind * 0.9, 1250.0)

    ef = int(SR * 0.05)
    left[:ef] *= np.linspace(0.0, 1.0, ef)
    left[-ef:] *= np.linspace(1.0, 0.0, ef)
    right[:ef] *= np.linspace(0.0, 1.0, ef)
    right[-ef:] *= np.linspace(1.0, 0.0, ef)
    return left * 0.72, right * 0.72


def generate_fractal_smoke_backdrop(out_path: pathlib.Path, w: int = 1920, h: int = 1080, gothic_mist: bool = True) -> None:
    """
    Generate cinema-grade multi-octave fractal smoke/fog atmospheric backdrop (1080p).
    Asymmetric dark chiaroscuro lighting with organic turbulent smoke — zero geometric artifacts.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026 if gothic_mist else 7070)

    # Multi-octave fractal Brownian motion (fBm) value noise via smooth bicubic upsampling
    sw, sh = 480, 270
    fbm = np.zeros((sh, sw), dtype=np.float32)
    octaves = [(6, 4, 0.45), (12, 7, 0.28), (24, 14, 0.16), (48, 27, 0.08), (96, 54, 0.03)]
    for ow, oh, weight in octaves:
        grid = rng.uniform(0.0, 1.0, size=(oh, ow)).astype(np.float32)
        up = cv2.resize(grid, (sw, sh), interpolation=cv2.INTER_CUBIC)
        fbm += up * weight

    # Normalize fbm 0..1
    fbm = (fbm - fbm.min()) / max(fbm.max() - fbm.min(), 1e-5)

    # Asymmetric gothic fog spotlight (luminous mist left-center, deep void right & top-left corner)
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    nx = xx / float(sw)
    ny = yy / float(sh)

    if gothic_mist:
        # Matches Genz asymmetric dark fog: brighter smoky haze around x=0.38..0.52, y=0.45..0.88
        plume1 = np.exp(-(((nx - 0.43) / 0.24) ** 2 + ((ny - 0.62) / 0.46) ** 2))
        plume2 = np.exp(-(((nx - 0.58) / 0.28) ** 2 + ((ny - 0.84) / 0.28) ** 2)) * 0.65
        envelope = np.clip(plume1 + plume2, 0.0, 1.0)
        # Carve deep pitch-black shadows at extreme right and far left
        dark_edges = np.clip(1.0 - 1.35 * ((nx - 0.46) ** 2) - 0.55 * ((ny - 0.60) ** 2), 0.04, 1.0)
        lum = (envelope * (0.48 + 0.52 * fbm) * dark_edges) * 145.0
        # Ultra-soft ghostly organic horizon silhouette along very bottom 8% (heavily fog-dissolved!)
        horizon_wave = 0.90 + 0.035 * np.sin(nx * 19.0) + 0.025 * np.cos(nx * 37.0) + 0.02 * fbm
        sil_mask = np.clip((ny - horizon_wave) * 24.0, 0.0, 1.0)
        lum = lum * (1.0 - 0.82 * sil_mask)
    else:
        # Clean monochrome noir mist
        plume = np.exp(-(((nx - 0.50) / 0.42) ** 2 + ((ny - 0.52) / 0.45) ** 2))
        lum = (plume * (0.40 + 0.60 * fbm)) * 105.0

    # Deep cinema bokeh blur + tiny organic film grain to prevent 8-bit H.264 banding
    lum = cv2.GaussianBlur(lum, (35, 35), 11.5)
    up_full = cv2.resize(lum, (w, h), interpolation=cv2.INTER_CUBIC)
    grain = rng.normal(0.0, 1.35, size=(h, w)).astype(np.float32)
    final_gray = np.clip(up_full + grain, 0.0, 255.0).astype(np.uint8)
    final_bgr = cv2.cvtColor(final_gray, cv2.COLOR_GRAY2BGR)
    ok, buf = cv2.imencode(".png", final_bgr)
    if ok:
        buf.tofile(str(out_path))


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent / "assets"
    sfx_dir = root / "sfx"
    bgm_dir = root / "bgm"
    bg_dir = root / "backdrops"

    write_wav_stereo(sfx_dir / "panel_slide.wav", *make_panel_slide())
    write_wav_stereo(sfx_dir / "whoosh.wav", *make_whoosh())
    write_wav_stereo(sfx_dir / "blur_whoosh.wav", *make_blur_whoosh())
    write_wav_stereo(sfx_dir / "pop.wav", *make_pop())
    write_wav_stereo(sfx_dir / "ding.wav", *make_ding())
    write_wav_stereo(sfx_dir / "boom.wav", *make_boom())
    write_wav_stereo(sfx_dir / "riser.wav", *make_riser())

    write_wav_stereo(bgm_dir / "dark_aminor_suspense.wav", *make_dark_aminor_bgm())
    write_wav_stereo(bgm_dir / "eerie_ambient_pad.wav", *make_eerie_ambient_pad())

    generate_fractal_smoke_backdrop(bg_dir / "horror_fog_hd.png", w=1920, h=1080, gothic_mist=True)
    generate_fractal_smoke_backdrop(bg_dir / "noir_smoke_hd.png", w=1920, h=1080, gothic_mist=False)

    print(f"Generated 6 SFX WAVs, 2 BGM WAVs, and 2 HD fractal backdrops in {root}")


if __name__ == "__main__":
    main()

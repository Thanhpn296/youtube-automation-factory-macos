"""48 kHz GPU VieNeu-TTS v3 Turbo + Case-Sensitive Acronym G2P + 55ms Head-Pad + Organic Foley + EBU R128 Mastering."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_VIENEU_PY = Path.home() / ".gemini" / "tools" / "rea-video" / ".venv" / "Scripts" / "python.exe"


def apply_pronunciation_map(text: str, pmap: dict) -> str:
    """Case-sensitive match for ALL-CAPS keys (so 'AI' -> 'A I', while Vietnamese 'ai' stays 'ai'!)."""
    out = text
    for k, v in (pmap or {}).items():
        if not k or not v:
            continue
        flags = 0 if (k.isupper() and len(k) >= 2) else re.IGNORECASE
        out = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", v, out, flags=flags)
    return out


def trim_silence(samples, sr=SR, thresh_db=-50.0, pad_head=0.055, pad_tail=0.045):
    hop = int(sr * 0.01)
    n = len(samples) // hop
    if n < 3:
        return samples, 0.0
    rms = np.sqrt(np.mean(samples[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    active = np.where(20 * np.log10(rms + 1e-12) > thresh_db)[0]
    if len(active) == 0:
        return samples, 0.0
    i0 = max(0, int(active[0] * hop - pad_head * sr))
    i1 = min(len(samples), int((active[-1] + 1) * hop + pad_tail * sr))
    seg = samples[i0:i1].copy()
    fade = min(int(0.014 * sr), len(seg) // 4)
    if fade > 4:
        ramp = 0.5 * (1 - np.cos(np.linspace(0, np.pi, fade, dtype=np.float32)))
        seg[:fade] *= ramp
        seg[-fade:] *= ramp[::-1]
    return seg, i0 / float(sr)


def estimate_punctuation_weighted_words(text: str, dur_sec: float) -> list[dict]:
    toks = [t for t in text.strip().split() if t]
    if not toks:
        return []
    weights = []
    for tk in toks:
        w = max(0.7, min(2.2, len(re.sub(r"[^\wÀ-ỹ]", "", tk)) * 0.24 + 0.45))
        if tk.endswith((",", ";", ":")):
            w += 0.55
        elif tk.endswith((".", "!", "?", "…")):
            w += 0.75
        weights.append(w)
    tot = sum(weights) or 1.0
    out, cur = [], 0.0
    for tk, w in zip(toks, weights):
        d = dur_sec * (w / tot)
        out.append({"text": tk, "start": round(cur, 3), "end": round(cur + d, 3)})
        cur += d
    return out


def load_wav_f32(path):
    with wave.open(str(path), "rb") as w:
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() > 1:
            raw = raw.reshape(-1, w.getnchannels()).mean(axis=1)
        return raw


def save_wav_f32(path, arr, sr=SR):
    clean = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)
    pcm = (np.clip(clean, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def make_organic_foley(kind: str, sr=SR) -> np.ndarray:
    if kind == "clash":
        dur = 0.24
        n = int(dur * sr)
        t = np.arange(n, dtype=np.float32) / float(sr)
        ring = (
            0.50 * np.sin(2 * np.pi * 1380.0 * t)
            + 0.32 * np.sin(2 * np.pi * 2190.0 * t)
            + 0.18 * np.sin(2 * np.pi * 3410.0 * t)
        )
        rng = np.random.default_rng(77)
        burst = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 42.0)
        out = (ring * np.exp(-t * 14.5) + 0.35 * burst).astype(np.float32)
        return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)
    rng = np.random.default_rng(42 if kind == "paper" else 99)
    dur = 0.11 if kind == "paper" else 0.19
    n = int(dur * sr)
    noise = rng.standard_normal(n).astype(np.float32)
    nyq = 0.5 * sr
    lo, hi = (750 / nyq, 4200 / nyq) if kind == "paper" else (240 / nyq, 2300 / nyq)
    b, a = butter(2, [lo, hi], btype="band")
    shaped = lfilter(b, a, noise).astype(np.float32)
    t = np.linspace(0, 1, n, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * (t ** 0.65))) ** 1.8
    out = shaped * env
    return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)


def _synth_mood_segment(mood: str, n: int, sr=SR) -> np.ndarray:
    """Kevin MacLeod / Wuxia multi-mood procedural accompaniment beds (CC0 local synthesis)."""
    t = np.arange(n, dtype=np.float32) / float(sr)
    if mood == "battle_drums":
        bpm = 132.0
        beat = (t * (bpm / 60.0)) % 1.0
        drum = np.sin(2 * np.pi * (78.0 - 26.0 * beat) * t) * np.exp(-beat * 7.5)
        brass = (0.45 * np.sin(2 * np.pi * 146.83 * t) + 0.35 * np.sin(2 * np.pi * 220.0 * t) + 0.20 * np.sin(2 * np.pi * 293.66 * t))
        return (0.28 * drum + 0.18 * brass).astype(np.float32)
    if mood == "tense_danger":
        bpm = 112.0
        step = (t * (bpm / 30.0)) % 1.0
        ost = np.sin(2 * np.pi * 110.0 * t) * np.exp(-step * 5.0)
        trem = 0.5 * (1.0 + np.sin(2 * np.pi * 9.0 * t)) * np.sin(2 * np.pi * 261.63 * t)
        return (0.22 * ost + 0.14 * trem).astype(np.float32)
    if mood == "dark_intrigue":
        drone = 0.55 * np.sin(2 * np.pi * 73.42 * t) + 0.30 * np.sin(2 * np.pi * 110.0 * t) + 0.15 * np.sin(2 * np.pi * 174.61 * t)
        lfo = 0.72 + 0.28 * np.sin(2 * np.pi * 0.35 * t)
        return (drone * lfo * 0.22).astype(np.float32)
    if mood == "warm_jianghu":
        # Pentatonic guzheng pluck arpeggio (D4, E4, A4, B4)
        notes = [293.66, 329.63, 440.0, 392.0]
        step_dur = 0.55
        out = np.zeros(n, dtype=np.float32)
        idx = (t / step_dur).astype(np.int32)
        local_t = t - idx * step_dur
        freqs = np.array([notes[i % len(notes)] for i in idx], dtype=np.float32)
        pluck = (np.sin(2 * np.pi * freqs * local_t) + 0.35 * np.sin(4 * np.pi * freqs * local_t)) * np.exp(-local_t * 4.2)
        pad = 0.35 * np.sin(2 * np.pi * 146.83 * t)
        out = 0.18 * pluck + 0.12 * pad
        return out.astype(np.float32)
    if mood == "reflective_outro":
        chord = (
            0.42 * np.sin(2 * np.pi * 146.83 * t)
            + 0.32 * np.sin(2 * np.pi * 220.0 * t)
            + 0.20 * np.sin(2 * np.pi * 261.63 * t)
            + 0.14 * np.sin(2 * np.pi * 329.63 * t)
        )
        swell = 0.75 + 0.25 * np.sin(2 * np.pi * 0.22 * t)
        return (chord * swell * 0.22).astype(np.float32)
    # Default: 'scheming_pizzicato' (playful Investigations-style pizzicato walk!)
    notes = [196.0, 233.08, 261.63, 293.66, 261.63, 233.08]
    step_dur = 0.48
    idx = (t / step_dur).astype(np.int32)
    local_t = t - idx * step_dur
    freqs = np.array([notes[i % len(notes)] for i in idx], dtype=np.float32)
    pizz = (np.sin(2 * np.pi * freqs * local_t) + 0.25 * np.sin(6 * np.pi * freqs * local_t)) * np.exp(-local_t * 7.5)
    bass = 0.30 * np.sin(2 * np.pi * 98.0 * t)
    return (0.22 * pizz + 0.11 * bass).astype(np.float32)


def make_subtle_ambient_bgm(duration_sec, bpm=104.0, sr=SR, spec=None, sentences_out=None):
    n_total = int(duration_sec * sr)
    if not spec or not sentences_out:
        return _synth_mood_segment("scheming_pizzicato", n_total, sr=sr)
    sent_map = {s["id"]: s for s in sentences_out}
    bed = np.zeros(n_total, dtype=np.float32)
    scenes = spec.get("scenes") or []
    bounds = []
    cur = 0.0
    for sc in scenes:
        nl = sc.get("narration") or []
        s0 = sent_map[nl[0]["id"]]["start"] if (nl and nl[0]["id"] in sent_map) else cur
        s1 = sent_map[nl[-1]["id"]]["end"] + 0.35 if (nl and nl[-1]["id"] in sent_map) else (s0 + 4.0)
        bounds.append((max(0.0, s0 - 0.15), min(duration_sec, s1), sc.get("mood") or "scheming_pizzicato"))
        cur = s1
    if bounds:
        bounds[0] = (0.0, bounds[0][1], bounds[0][2])
        bounds[-1] = (bounds[-1][0], duration_sec, bounds[-1][2])
    fade_n = int(0.35 * sr)
    for idx_b, (b0, b1, mood) in enumerate(bounds):
        i0 = max(0, int(b0 * sr))
        i1 = min(n_total, int(b1 * sr))
        if idx_b + 1 < len(bounds):
            i1 = min(n_total, max(i1, int(bounds[idx_b + 1][0] * sr) + fade_n))
        if i1 <= i0:
            continue
        seg = _synth_mood_segment(mood, i1 - i0, sr=sr)
        fn = min(fade_n, len(seg) // 3)
        if fn > 8:
            ramp = np.linspace(0.0, 1.0, fn, dtype=np.float32)
            if idx_b > 0:
                seg[:fn] *= ramp
            if idx_b + 1 < len(bounds):
                seg[-fn:] *= ramp[::-1]
        bed[i0:i1] += seg
    return bed


def rate_to_speed(rate_str: str) -> float:
    m = re.match(r"^([+-]?\d+(?:\.\d+)?)%$", str(rate_str or "+0%").strip())
    return max(0.75, min(1.35, 1.0 + float(m.group(1)) / 100.0)) if m else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--bgm", help="Optional custom BGM wav/mp3 file")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    aud_cfg = profile["audio_locks"]
    pmap = profile.get("script_dna", {}).get("pronunciation_map", {})
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))
    ep_pmap = dict(pmap)
    ep_pmap.update(spec.get("meta", {}).get("pronunciation_map") or {})

    voice = spec.get("meta", {}).get("voice") or aud_cfg["default_voice"]
    rate = spec.get("meta", {}).get("rate") or aud_cfg["tts_rate"]
    speed = float(spec.get("meta", {}).get("speed") or rate_to_speed(rate))

    cache_dir = proj / "audio_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    vieneu_py = Path(os.environ.get("VIENEU_PYTHON", str(DEFAULT_VIENEU_PY)))
    worker_py = Path(__file__).resolve().parent / "vieneu_worker.py"

    lines = []
    for sc in spec.get("scenes", []):
        n_list = sc.get("narration", [])
        for idx, line in enumerate(n_list):
            raw_say = (line.get("say") or line.get("text") or "").strip()
            say_txt = apply_pronunciation_map(raw_say, ep_pmap)
            if say_txt:
                lines.append((sc.get("id"), sc.get("transition", "cut"), idx == 0, line["id"], line.get("text", raw_say), say_txt, idx == len(n_list) - 1, line.get("pause")))

    vname = voice.split(":", 1)[1].strip() if ":" in voice else "Adam"
    ref_audio = vname if (voice.startswith("vieneu_clone:") and os.path.exists(vname)) else None
    missing = []
    for _, _, _, nid, _, say_txt, _, _ in lines:
        key = hashlib.md5(f"vieneu_v3|{vname}|{speed:.2f}|{say_txt}".encode("utf-8")).hexdigest()[:16]
        wav_p, raw_p = cache_dir / f"{key}.wav", cache_dir / f"{key}_raw.wav"
        if not wav_p.exists():
            missing.append({"sid": nid, "text": say_txt, "out_wav": str(raw_p), "final_wav": str(wav_p)})
    if missing:
        man_p = cache_dir / "_vieneu_manifest.json"
        man_p.write_text(json.dumps({"voice": "Adam" if ref_audio else vname, "ref_audio": ref_audio, "temperature": 0.45, "batch_size": 8, "items": missing}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  [VieNeu-TTS v3 Turbo GPU] Synthesizing {len(missing)} line(s) @ 48 kHz...", flush=True)
        subprocess.run([str(vieneu_py), str(worker_py), "--manifest", str(man_p)], check=True)
        for m in missing:
            af = [f"atempo={speed:.4f}"] if abs(speed - 1.0) > 0.01 else []
            af.append("highpass=f=80,equalizer=f=3200:t=q:w=1.3:g=1.8")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", m["out_wav"], "-af", ",".join(af), "-ar", str(SR), "-ac", "1", m["final_wav"]], check=True)

    timeline_audio, speech_envelope_segments, sentences_out, words_out, foley_cues = [], [], [], [], []
    cursor = 0.22
    for sc_id, sc_trans, is_first_in_sc, nid, disp_txt, say_txt, is_last_in_sc, custom_pause in lines:
        key = hashlib.md5(f"vieneu_v3|{vname}|{speed:.2f}|{say_txt}".encode("utf-8")).hexdigest()[:16]
        samples, _ = trim_silence(load_wav_f32(cache_dir / f"{key}.wav"))
        dur = len(samples) / float(SR)
        s_start, s_end = cursor, cursor + dur
        sentences_out.append({"id": nid, "start": round(s_start, 3), "end": round(s_end, 3), "text": disp_txt})
        for w in estimate_punctuation_weighted_words(disp_txt, dur):
            words_out.append({"sid": nid, "text": w["text"], "start": round(s_start + w["start"], 3), "end": round(s_start + w["end"], 3)})
        if is_first_in_sc:
            foley_cues.append((max(0.0, s_start - 0.16), "whoosh" if sc_trans in ("flash", "wipe") else "paper"))
        pad_n = max(0, int(round(s_start * SR)) - sum(len(x) for x in timeline_audio))
        if pad_n > 0:
            timeline_audio.append(np.zeros(pad_n, dtype=np.float32))
        timeline_audio.append(samples)
        speech_envelope_segments.append((s_start, s_end))
        pause = float(custom_pause if custom_pause is not None else (aud_cfg["scene_pause_sec"] if is_last_in_sc else aud_cfg["sentence_pause_sec"]))
        cursor = s_end + pause

    timeline_audio.append(np.zeros(int(0.45 * SR), dtype=np.float32))
    voice_track = np.concatenate(timeline_audio) if timeline_audio else np.zeros(SR * 2, dtype=np.float32)
    total_dur = len(voice_track) / float(SR)
    mix = voice_track.copy()

    sfx_gain = 10 ** (float(aud_cfg.get("sfx_volume_db", -27.5)) / 20.0)
    fx_paper = make_organic_foley("paper") * sfx_gain
    fx_whoosh = make_organic_foley("whoosh") * (sfx_gain * 1.15)
    fx_clash = make_organic_foley("clash") * (sfx_gain * 1.35)
    sent_map_fx = {s["id"]: s for s in sentences_out}
    for sc in spec.get("scenes", []):
        if sc.get("duelClash"):
            nl = sc.get("narration") or []
            if nl and nl[0]["id"] in sent_map_fx:
                foley_cues.append((sent_map_fx[nl[0]["id"]]["start"] + 0.45, "clash"))
    for t_fx, kind in foley_cues:
        arr_fx = fx_clash if kind == "clash" else (fx_whoosh if kind == "whoosh" else fx_paper)
        i0 = int(round(t_fx * SR))
        i1 = min(len(mix), i0 + len(arr_fx))
        if i1 > i0:
            mix[i0:i1] += arr_fx[: i1 - i0]

    sent_by_id = {s["id"]: s for s in sentences_out}
    for sc in spec.get("scenes", []):
        amb_db, v_rel = sc.get("keepAmbientDb"), sc.get("video")
        if amb_db is not None and v_rel and (proj / v_rel).exists():
            n_list = sc.get("narration") or []
            if n_list and n_list[0]["id"] in sent_by_id:
                t0, t1 = sent_by_id[n_list[0]["id"]]["start"], sent_by_id[n_list[-1]["id"]]["end"]
                amb_wav = cache_dir / f"_amb_{sc['id']}.wav"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{float(sc.get('clipStart') or 0):.2f}", "-t", f"{max(0.5, t1-t0):.2f}", "-i", str(proj / v_rel), "-ar", str(SR), "-ac", "1", str(amb_wav)], check=False)
                if amb_wav.exists():
                    amb = load_wav_f32(amb_wav) * (10 ** (float(amb_db) / 20.0))
                    i0 = int(round(t0 * SR))
                    i1 = min(len(mix), i0 + len(amb))
                    if i1 > i0:
                        mix[i0:i1] += amb[: i1 - i0]

    if aud_cfg.get("has_bgm", True):
        if args.bgm and os.path.exists(args.bgm):
            tmp_bgm = cache_dir / "_custom_bgm.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", args.bgm, "-t", str(total_dur), "-ar", str(SR), "-ac", "1", str(tmp_bgm)], check=True)
            bgm = load_wav_f32(tmp_bgm)[: len(mix)]
        else:
            bgm = make_subtle_ambient_bgm(total_dur, bpm=aud_cfg.get("bgm_bpm", 104.0), spec=spec, sentences_out=sentences_out)[: len(mix)]
        duck_gain = 10 ** (float(aud_cfg.get("bgm_under_voice_db", -23.5)) / 20.0)
        solo_gain = 10 ** (float(aud_cfg.get("bgm_bumper_db", -12.5)) / 20.0)
        env = np.full(len(mix), solo_gain, dtype=np.float32)
        for s0, s1 in speech_envelope_segments:
            env[max(0, int((s0 - 0.08) * SR)) : min(len(mix), int((s1 + 0.12) * SR))] = duck_gain
        win = int(0.12 * SR)
        if win > 1:
            env = np.convolve(env, np.ones(win, dtype=np.float32) / win, mode="same")
        mix = mix + bgm * env

    raw_mix_p, final_wav_p = proj / "audio_raw.wav", proj / "master_audio.wav"
    save_wav_f32(raw_mix_p, mix, SR)
    target_lufs = float(aud_cfg.get("target_lufs", -16.0))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_mix_p), "-af", f"highpass=f=80,loudnorm=I={target_lufs}:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", str(final_wav_p)], check=True)

    timing_payload = {"duration": round(total_dur, 3), "sentences": sentences_out, "words": words_out}
    (proj / "timing.json").write_text(json.dumps(timing_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "timing_data.js").write_text("window.TIMING_DATA = " + json.dumps(timing_payload, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Synthesized {len(sentences_out)} lines ({total_dur:.2f}s @ {target_lufs} LUFS) -> {final_wav_p}")


if __name__ == "__main__":
    main()

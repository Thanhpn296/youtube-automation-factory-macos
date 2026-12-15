"""VUTU Digital 48 kHz Offline GPU VieNeu-TTS v3 Turbo (`Thiện Minh`) + Clause-Level 4-Tier Natural Breathing + Vietnamese Number Normalizer + 4-Type UI Foley."""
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

_DIGITS_VI = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def _read_two_digits_vi(n: int) -> str:
    if n < 10:
        return _DIGITS_VI[n]
    if n == 10:
        return "mười"
    if n < 20:
        u = n % 10
        return "mười lăm" if u == 5 else f"mười {_DIGITS_VI[u]}"
    t, u = divmod(n, 10)
    base = f"{_DIGITS_VI[t]} mươi"
    if u == 0:
        return base
    if u == 1:
        return f"{base} mốt"
    if u == 4:
        return f"{base} tư"
    if u == 5:
        return f"{base} lăm"
    return f"{base} {_DIGITS_VI[u]}"


def _read_three_digits_vi(n: int, full_hundred: bool = False) -> str:
    h, rem = divmod(n, 100)
    if h == 0 and not full_hundred:
        return _read_two_digits_vi(rem)
    h_str = f"{_DIGITS_VI[h]} trăm"
    if rem == 0:
        return h_str
    if rem < 10:
        return f"{h_str} lẻ {_DIGITS_VI[rem]}"
    return f"{h_str} {_read_two_digits_vi(rem)}"


def int_to_vietnamese(n: int) -> str:
    if n < 0:
        return "âm " + int_to_vietnamese(-n)
    if n < 100:
        return _read_two_digits_vi(n)
    if n < 1000:
        return _read_three_digits_vi(n, full_hundred=False)
    if n < 1_000_000:
        th, rem = divmod(n, 1000)
        th_s = f"{int_to_vietnamese(th)} nghìn"
        return th_s if rem == 0 else f"{th_s} {_read_three_digits_vi(rem, full_hundred=True)}"
    if n < 1_000_000_000:
        m, rem = divmod(n, 1_000_000)
        m_s = f"{int_to_vietnamese(m)} triệu"
        if rem == 0:
            return m_s
        th, r2 = divmod(rem, 1000)
        if th == 0:
            return f"{m_s} không nghìn {_read_three_digits_vi(r2, full_hundred=True)}"
        th_part = f"{_read_three_digits_vi(th, full_hundred=True)} nghìn"
        return f"{m_s} {th_part}" if r2 == 0 else f"{m_s} {th_part} {_read_three_digits_vi(r2, full_hundred=True)}"
    return str(n)


def normalize_numbers_and_symbols_vi(text: str) -> str:
    s = text
    # Ratios like 9:16 -> chín mười sáu, 1/15 -> một phần mười lăm
    s = re.sub(r"\b9\s*:\s*16\b", "chín mười sáu", s)
    s = re.sub(r"\b(\d{1,2})\s*/\s*(\d{1,2})\b", lambda m: f"{int_to_vietnamese(int(m.group(1)))} phần {int_to_vietnamese(int(m.group(2)))}", s)
    # Percentages like 30% -> ba mươi phần trăm
    s = re.sub(r"\b(\d{1,3})\s*%", lambda m: f"{int_to_vietnamese(int(m.group(1)))} phần trăm", s)
    # Thousands formatted with dots like 85.000 or 22.000 or 1.076
    s = re.sub(
        r"\b(\d{1,3}(?:\.\d{3})+)\b",
        lambda m: int_to_vietnamese(int(m.group(1).replace(".", ""))),
        s,
    )
    # Decimal with comma like 63,1 -> sáu mươi ba phẩy một
    s = re.sub(
        r"\b(\d{1,3}),(\d{1,2})\b",
        lambda m: f"{int_to_vietnamese(int(m.group(1)))} phẩy {int_to_vietnamese(int(m.group(2)))}",
        s,
    )
    # Plain integers up to 6 digits
    s = re.sub(r"\b(\d{1,6})\b", lambda m: int_to_vietnamese(int(m.group(1))), s)
    return s


def apply_pronunciation_map(text: str, pmap: dict) -> str:
    out = text
    for k in sorted((pmap or {}).keys(), key=lambda x: -len(x)):
        v = pmap[k]
        if k and v:
            # Uppercase acronyms (e.g. "AI", "MKT", "USD", "MP4") must NOT match lowercase Vietnamese words like "ai" ("who")!
            fl = 0 if k.isupper() else re.IGNORECASE
            out = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", v, out, flags=fl)
    # Replace colons (after numbers/ratios are already normalized) with a spoken comma so TTS pauses naturally in-context without cold-start clipping
    out = normalize_numbers_and_symbols_vi(out)
    out = re.sub(r"\s*:\s*", ", ", out)
    return out


def split_into_breath_clauses(disp_txt: str, say_txt: str, cfg: dict) -> list[tuple[str, str, float]]:
    """Split multi-sentence entries cleanly while keeping <= 22-word sentences intact so TTS preserves natural continuous prosody and never clips cold-start consonants.
    Returns list of (disp_chunk, say_chunk, internal_pause_after_sec).
    """
    p_clause = float(cfg.get("clause_pause_sec", 0.22))
    p_sent = float(cfg.get("sentence_pause_sec", 0.44))
    p_quest = float(cfg.get("question_pause_sec", 0.52))

    # Split on sentence-ending punctuation (. ! ? ;) if multiple sentences exist inside one narration entry
    d_parts = [p.strip() for p in re.split(r"(?<=[.!?;])\s+", disp_txt.strip()) if p.strip()]
    s_parts = [p.strip() for p in re.split(r"(?<=[.!?;])\s+", say_txt.strip()) if p.strip()]
    if len(d_parts) != len(s_parts):
        s_parts = [say_txt.strip()]
        d_parts = [disp_txt.strip()]

    out: list[tuple[str, str, float]] = []
    for idx_p, (dp, sp) in enumerate(zip(d_parts, s_parts)):
        is_last_part = idx_p == len(d_parts) - 1
        end_pause = 0.0 if is_last_part else (p_quest if dp.endswith("?") else (p_quest if len(dp.split()) <= 5 else p_sent))

        # Only split a single sentence at a comma if it exceeds 22 words (avoiding choppy mid-sentence cold starts)
        if len(sp.split()) > 22 and ("," in dp) and (dp.count(",") == sp.count(",")):
            d_sub = [x.strip() for x in dp.split(",") if x.strip()]
            s_sub = [x.strip() for x in sp.split(",") if x.strip()]
            if len(d_sub) == len(s_sub) and all(len(x.split()) >= 5 for x in s_sub):
                for j, (ds, ss) in enumerate(zip(d_sub, s_sub)):
                    is_end_sub = j == len(d_sub) - 1
                    ds_fmt = ds + ("," if not is_end_sub else "")
                    ss_fmt = ss + ("." if not ss.endswith((".", "!", "?")) else "")
                    out.append((ds_fmt, ss_fmt, end_pause if is_end_sub else p_clause))
                continue
        out.append((dp, sp, end_pause))
    return out


def trim_silence(samples, sr=SR, thresh_db=-50.0, pad_head=0.055, pad_tail=0.055):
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
    fade = min(int(0.005 * sr), len(seg) // 8)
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
            w += 0.45
        elif tk.endswith((".", "!", "?", "…")):
            w += 0.65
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
    pcm = (np.clip(np.nan_to_num(arr, nan=0.0), -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def make_vutu_ui_sfx(kind: str, sr=SR) -> np.ndarray:
    rng = np.random.default_rng({"pop": 11, "ding": 22, "whoosh": 33, "click": 44}.get(kind, 55))
    nyq = 0.5 * sr
    if kind == "pop":
        dur = 0.068
        n = int(dur * sr)
        t = np.linspace(0, dur, n, dtype=np.float32)
        freq = 175.0 + 305.0 * np.exp(-t * 42.0)
        phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
        env = (np.maximum(0.0, np.sin(np.pi * np.clip(t / dur, 0, 1))) ** 0.7) * np.exp(-t * 22.0)
        out = np.sin(phase) * env
        return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)
    if kind == "ding":
        dur = 0.36
        n = int(dur * sr)
        t = np.linspace(0, dur, n, dtype=np.float32)
        atk = np.minimum(1.0, t / 0.006)
        tone = (
            0.62 * np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t * 8.5)
            + 0.26 * np.sin(2 * np.pi * 1568.0 * t) * np.exp(-t * 12.0)
            + 0.14 * np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t * 16.0)
        ) * atk
        return (tone / (np.max(np.abs(tone)) + 1e-9)).astype(np.float32)
    if kind == "click":
        dur = 0.032
        n = int(dur * sr)
        noise = rng.standard_normal(n).astype(np.float32)
        b, a = butter(2, [1400 / nyq, 6800 / nyq], btype="band")
        shaped = lfilter(b, a, noise).astype(np.float32)
        t = np.linspace(0, 1, n, dtype=np.float32)
        out = shaped * np.exp(-t * 11.0)
        return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)
    dur = 0.25
    n = int(dur * sr)
    noise = rng.standard_normal(n).astype(np.float32)
    b, a = butter(2, [260 / nyq, 3200 / nyq], btype="band")
    shaped = lfilter(b, a, noise).astype(np.float32)
    t = np.linspace(0, 1, n, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * (t ** 0.72))) ** 1.7
    out = shaped * env
    return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)


def _norm_tok(s: str) -> str:
    return re.sub(r'[.,!?;:"\'()\[\]…–—]', "", str(s or "").lower()).strip()


def resolve_cue_py(cue, fallback: float, sent_map: dict, words_by_sid: dict) -> float:
    if cue is None or cue == "":
        return fallback
    if isinstance(cue, (int, float)):
        return float(cue)
    s = str(cue).strip().lstrip("@")
    offset = 0.0
    m_off = re.search(r"([+-]\d+(?:\.\d+)?)$", s)
    if m_off:
        offset = float(m_off.group(1))
        s = s[: -len(m_off.group(1))].strip()
    if re.match(r"^\d+(?:\.\d+)?$", s):
        return float(s) + offset
    parts = s.split(":", 1)
    sid = parts[0].strip()
    sent = sent_map.get(sid)
    if not sent:
        return fallback
    if len(parts) == 1 or parts[1].strip() == "start":
        return sent["start"] + offset
    tail = parts[1].strip()
    if tail == "end":
        return sent["end"] + offset
    if tail == "mid":
        return (sent["start"] + sent["end"]) * 0.5 + offset
    toks = [_norm_tok(x) for x in tail.split() if _norm_tok(x)]
    sw = words_by_sid.get(sid, [])
    for i in range(0, max(0, len(sw) - len(toks) + 1)):
        if all((_norm_tok(sw[i + k]["text"]) == toks[k] or toks[k] in _norm_tok(sw[i + k]["text"])) for k in range(len(toks))):
            return sw[i]["start"] + offset
    return sent["start"] + offset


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

    voice = spec.get("meta", {}).get("voice") or aud_cfg["default_voice"]
    rate = spec.get("meta", {}).get("rate") or aud_cfg["tts_rate"]
    speed = float(spec.get("meta", {}).get("speed") or rate_to_speed(rate))

    cache_dir = proj / "audio_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    vieneu_py = Path(os.environ.get("VIENEU_PYTHON", str(DEFAULT_VIENEU_PY)))
    worker_py = Path(__file__).resolve().parent / "vieneu_worker.py"

    # Collect lines and decompose into breathable sub-clauses
    narration_entries = []
    for sc in spec.get("scenes", []):
        n_list = sc.get("narration", [])
        for idx, line in enumerate(n_list):
            disp_txt = (line.get("text") or line.get("say") or "").strip()
            raw_say = (line.get("say") or disp_txt).strip()
            say_norm = apply_pronunciation_map(raw_say, pmap)
            if disp_txt:
                clauses = split_into_breath_clauses(disp_txt, say_norm, aud_cfg)
                narration_entries.append((sc, line["id"], disp_txt, clauses, idx == len(n_list) - 1, line.get("pause")))

    vname = voice.split(":", 1)[1].strip() if ":" in voice else "Adam bựa"
    ref_audio = None
    if voice.startswith("vieneu_clone:"):
        cand_ref = Path(vname)
        if not cand_ref.is_absolute():
            for base in (proj, SKILL_DIR):
                if (base / cand_ref).exists():
                    cand_ref = (base / cand_ref).resolve()
                    break
        if cand_ref.exists():
            ref_audio = str(cand_ref)
    tts_temp = float(spec.get("meta", {}).get("temperature") or aud_cfg.get("tts_temperature", 0.58))

    missing = []
    seen_keys = set()
    for _, nid, _, clauses, _, _ in narration_entries:
        for c_i, (_, say_chunk, _) in enumerate(clauses):
            key = hashlib.md5(f"vieneu_v4|{vname}|{tts_temp:.2f}|{speed:.2f}|{say_chunk}".encode("utf-8")).hexdigest()[:16]
            wav_p, raw_p = cache_dir / f"{key}.wav", cache_dir / f"{key}_raw.wav"
            if not wav_p.exists() and key not in seen_keys:
                seen_keys.add(key)
                missing.append({"sid": f"{nid}_{c_i}", "text": say_chunk, "out_wav": str(raw_p), "final_wav": str(wav_p)})

    if missing:
        man_p = cache_dir / "_vieneu_manifest.json"
        man_p.write_text(
            json.dumps({"voice": "Adam bựa" if ref_audio else vname, "ref_audio": ref_audio, "temperature": tts_temp, "batch_size": 8, "items": missing}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"  [VieNeu-TTS v3 Turbo GPU] Synthesizing {len(missing)} breath clause(s) with voice '{vname}' @ 48 kHz (temp={tts_temp:.2f})...", flush=True)
        subprocess.run([str(vieneu_py), str(worker_py), "--manifest", str(man_p)], check=True)
        for m in missing:
            af = [f"atempo={speed:.4f}"] if abs(speed - 1.0) > 0.01 else []
            af.append("highpass=f=85,equalizer=f=3300:t=q:w=1.2:g=1.8")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", m["out_wav"], "-af", ",".join(af), "-ar", str(SR), "-ac", "1", m["final_wav"]], check=True)

    timeline_audio, sentences_out, words_out = [], [], []
    cursor = 0.12
    p_sent = float(aud_cfg.get("sentence_pause_sec", 0.22))
    p_quest = float(aud_cfg.get("question_pause_sec", 0.28))
    p_scene = float(aud_cfg.get("scene_pause_sec", 0.32))

    for sc, nid, disp_txt, clauses, is_last_in_sc, custom_pause in narration_entries:
        sent_start = cursor
        for c_i, (disp_chunk, say_chunk, internal_pause) in enumerate(clauses):
            key = hashlib.md5(f"vieneu_v4|{vname}|{tts_temp:.2f}|{speed:.2f}|{say_chunk}".encode("utf-8")).hexdigest()[:16]
            samples, _ = trim_silence(load_wav_f32(cache_dir / f"{key}.wav"))
            dur = len(samples) / float(SR)
            c_start = cursor
            for w in estimate_punctuation_weighted_words(disp_chunk, dur):
                words_out.append({"sid": nid, "text": w["text"], "start": round(c_start + w["start"], 3), "end": round(c_start + w["end"], 3)})
            pad_n = max(0, int(round(c_start * SR)) - sum(len(x) for x in timeline_audio))
            if pad_n > 0:
                timeline_audio.append(np.zeros(pad_n, dtype=np.float32))
            timeline_audio.append(samples)
            cursor = c_start + dur + internal_pause

        sent_end = cursor
        sentences_out.append({"id": nid, "start": round(sent_start, 3), "end": round(sent_end, 3), "text": disp_txt})

        if custom_pause is not None:
            tail_pause = float(custom_pause)
        elif is_last_in_sc:
            tail_pause = p_scene
        elif disp_txt.endswith("?") or len(disp_txt.split()) <= 5:
            tail_pause = p_quest
        else:
            tail_pause = p_sent
        cursor = sent_end + tail_pause

    timeline_audio.append(np.zeros(int(0.35 * SR), dtype=np.float32))
    voice_track = np.concatenate(timeline_audio) if timeline_audio else np.zeros(SR * 2, dtype=np.float32)
    total_dur = len(voice_track) / float(SR)
    mix = voice_track.copy()

    sent_map = {s["id"]: s for s in sentences_out}
    words_by_sid = {}
    for w in words_out:
        words_by_sid.setdefault(w["sid"], []).append(w)

    foley_cues: list[tuple[float, str]] = []
    sc_cursor = 0.0
    for idx_sc, sc in enumerate(spec.get("scenes", [])):
        n_list = sc.get("narration") or []
        sc_start = resolve_cue_py(sc.get("start"), sent_map[n_list[0]["id"]]["start"] - 0.08 if (n_list and n_list[0]["id"] in sent_map) else sc_cursor, sent_map, words_by_sid)
        sc_end = resolve_cue_py(sc.get("end"), sent_map[n_list[-1]["id"]]["end"] + 0.18 if (n_list and n_list[-1]["id"] in sent_map) else sc_start + 3.5, sent_map, words_by_sid)
        sc_cursor = sc_end

        tr = sc.get("transition", "cut")
        if idx_sc > 0 and tr in ("wipe", "flash"):
            # Place transition whoosh inside the 0.32s inter-scene silence gap BEFORE first consonant
            foley_cues.append((max(0.0, sc_start - 0.16), "whoosh"))
        elif idx_sc > 0:
            foley_cues.append((max(0.0, sc_start - 0.10), "pop"))

        stype = sc.get("type", "")
        for arr_key in ("items", "pills", "specChips", "segments", "cards", "bars", "lines", "newsItems", "beats", "tags", "slides", "nodes", "frames"):
            arr = sc.get(arr_key) or []
            for j, elem in enumerate(arr):
                if isinstance(elem, dict) and elem.get("at") is not None:
                    t_el = resolve_cue_py(elem["at"], sc_start + j * 0.4, sent_map, words_by_sid)
                    foley_cues.append((max(0.0, t_el - 0.04), elem.get("sfx") or "pop"))

        if sc.get("payoff") and isinstance(sc["payoff"], dict):
            t_pay = resolve_cue_py(sc["payoff"].get("at"), sc_end - 0.9, sent_map, words_by_sid)
            foley_cues.append((max(0.0, t_pay - 0.03), "ding"))

        if stype == "vutuPromptBox":
            foley_cues.append((min(total_dur - 0.4, sc_start + float(sc.get("typeDuration", 2.1)) + 0.3), "click"))
        elif stype == "vutuCounterProgress":
            t_done = resolve_cue_py(sc.get("doneAt"), sc_start + float(sc.get("countDuration", 2.2)) + 0.1, sent_map, words_by_sid)
            foley_cues.append((max(0.0, t_done - 0.02), "ding"))
        elif stype == "vutuRevenueCalc":
            t_amt = resolve_cue_py(sc.get("amountAt"), sc_start + 0.55, sent_map, words_by_sid)
            foley_cues.append((max(0.0, t_amt - 0.02), "ding"))
        elif stype in ("vutuFollowCommentCta", "vutuRepoSearchCta"):
            c_off = float(sc.get("followClickOffset", 0.50))
            foley_cues.append((sc_start + c_off, "click"))
            foley_cues.append((min(total_dur - 0.42, sc_start + c_off + 1.15), "ding"))

    sfx_gain = 10 ** (float(aud_cfg.get("sfx_volume_db", -27.5)) / 20.0)
    sfx_bank = {
        "pop": make_vutu_ui_sfx("pop") * sfx_gain,
        "ding": make_vutu_ui_sfx("ding") * (sfx_gain * 1.12),
        "whoosh": make_vutu_ui_sfx("whoosh") * (sfx_gain * 1.08),
        "click": make_vutu_ui_sfx("click") * (sfx_gain * 0.90),
    }
    foley_cues.sort(key=lambda x: x[0])
    last_t = -1.0
    placed = 0
    for t_fx, kind in foley_cues:
        if t_fx - last_t < 0.09 and kind == "pop":
            continue
        arr_fx = sfx_bank.get(kind, sfx_bank["pop"])
        i0 = int(round(t_fx * SR))
        i1 = min(len(mix), i0 + len(arr_fx))
        if i1 > i0 >= 0:
            mix[i0:i1] += arr_fx[: i1 - i0]
            last_t = t_fx
            placed += 1

    raw_mix_p, final_wav_p = proj / "audio_raw.wav", proj / "master_audio.wav"
    save_wav_f32(raw_mix_p, mix, SR)
    target_lufs = float(aud_cfg.get("target_lufs", -14.0))
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw_mix_p), "-af", f"highpass=f=80,loudnorm=I={target_lufs}:TP=-1.2:LRA=11", "-ar", str(SR), "-ac", "1", str(final_wav_p)],
        check=True,
    )

    timing_payload = {"duration": round(total_dur, 3), "sentences": sentences_out, "words": words_out}
    (proj / "timing.json").write_text(json.dumps(timing_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "timing_data.js").write_text("window.TIMING_DATA = " + json.dumps(timing_payload, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Synthesized {len(narration_entries)} entries ({len(missing)} new clauses) + {placed} Foley hits ({total_dur:.2f}s @ {target_lufs} LUFS, voice='{vname}') -> {final_wav_p}")


if __name__ == "__main__":
    main()

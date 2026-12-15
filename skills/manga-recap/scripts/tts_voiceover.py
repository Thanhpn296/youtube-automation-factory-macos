"""
Vietnamese TTS, Instant Voice Cloning (VieNeu-TTS v3 Turbo 48kHz) & SRT Aligner v5.1
------------------------------------------------------------------------------------
v5.1 Studio Click-Free Audio Engine:
  - Pure NumPy float32 silence trimmer + internal pause compressor (preserves natural
    comma breaths up to 0.18s; compresses any awkward dead gap > 0.18s smoothly using
    14ms raised-cosine crossfades!)
  - Smooth 15ms raised-cosine fade-in & 22ms fade-out on EVERY segment boundary
    -> MATHEMATICALLY ZERO clicks, pops, or stutter artifacts!
  - Natural storytelling rhythm: rate=+5%, clause=0.07s, sentence=0.24s, scene=0.36s
  - Engine priority in "auto": vieneu (48kHz offline local + instant voice cloning) -> edge -> gtts
"""
from __future__ import annotations

import asyncio
import gc
import json
import pathlib
import re
import subprocess
import wave
import numpy as np

try:
    from vieneu import Vieneu
except ImportError:
    Vieneu = None

try:
    import edge_tts
except ImportError:
    edge_tts = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None


def wav_duration(path: pathlib.Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def write_stereo_wav_f32(path: pathlib.Path, mono_f32: np.ndarray, sr: int = 44100) -> None:
    stereo = np.stack([mono_f32, mono_f32], axis=1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def read_mono_wav_f32(path: pathlib.Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        raw = raw.reshape(-1, ch).mean(axis=1)
    return raw, sr


def parse_srt_file(srt_path: pathlib.Path) -> list[dict]:
    raw = srt_path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n\r?\n+", raw.strip())
    cues: list[dict] = []
    ts_re = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
    for b in blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        m = ts_re.search(lines[1] if len(lines) > 1 else lines[0])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        st = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000.0
        en = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000.0
        idx = int(lines[0]) if lines[0].isdigit() else len(cues) + 1
        text = " ".join(lines[2:])
        cues.append({"index": idx, "start": st, "end": en, "text": text})
    return cues


def align_items_with_srt(items: list[dict], srt_path: pathlib.Path, total_voice_dur: float) -> list[tuple[dict, dict]]:
    cues = parse_srt_file(srt_path)
    cue_map = {c["index"]: c for c in cues}
    beats: list[tuple[dict, dict]] = []
    cursor = 0.0

    def push_beat(it: dict, bid: str) -> None:
        nonlocal cursor
        if "srt_range" in it and len(it["srt_range"]) == 2:
            c1, c2 = cue_map.get(int(it["srt_range"][0])), cue_map.get(int(it["srt_range"][1]))
            if c1 and c2:
                st = c1["start"]
                dur = max(0.5, c2["end"] - st + float(it.get("pause_after", 0.06)))
                beats.append((it, {"id": bid, "start": round(st, 4), "duration": round(dur, 4)}))
                cursor = st + dur
                return
        if "srt_cue" in it and int(it["srt_cue"]) in cue_map:
            c = cue_map[int(it["srt_cue"])]
            st = c["start"]
            dur = max(0.5, c["end"] - st + float(it.get("pause_after", 0.06)))
            beats.append((it, {"id": bid, "start": round(st, 4), "duration": round(dur, 4)}))
            cursor = st + dur
            return
        dur = float(it.get("duration") or 2.5)
        beats.append((it, {"id": bid, "start": round(cursor, 4), "duration": round(dur, 4)}))
        cursor += dur

    for idx, it in enumerate(items):
        iid = it.get("id") or f"item_{idx+1:03d}"
        if it.get("type") == "beat_group" and it.get("panels"):
            for j, sp in enumerate(it["panels"]):
                sub = dict(sp)
                sub.setdefault("type", "panel")
                push_beat(sub, sp.get("id") or f"{iid}_{j+1}")
        else:
            push_beat(it, iid)

    for i in range(len(beats) - 1):
        nxt_start = beats[i + 1][1]["start"]
        cur_start = beats[i][1]["start"]
        if nxt_start > cur_start:
            beats[i][1]["duration"] = round(nxt_start - cur_start, 4)
    if beats and total_voice_dur > beats[-1][1]["start"]:
        beats[-1][1]["duration"] = round(max(beats[-1][1]["duration"], total_voice_dur - beats[-1][1]["start"]), 4)
    return beats


async def _synth_edge(text: str, out_mp3: pathlib.Path, voice: str, rate: str, pitch: str) -> None:
    if edge_tts is None:
        raise RuntimeError("edge_tts not installed")
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(str(out_mp3))


def _synth_gtts(text: str, out_mp3: pathlib.Path, lang: str = "vi") -> None:
    if gTTS is None:
        raise RuntimeError("gTTS not installed")
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save(str(out_mp3))


def parse_rate_to_atempo(rate: str) -> float:
    s = str(rate or "+0%").strip().replace("%", "")
    try:
        pct = float(s)
        return max(0.75, min(1.55, 1.0 + pct / 100.0))
    except ValueError:
        return 1.0


def apply_cosine_fades(x: np.ndarray, sr: int, fade_in_ms: float = 15.0, fade_out_ms: float = 22.0) -> np.ndarray:
    """Apply smooth raised-cosine fade-in & fade-out so boundaries start/end at exact 0.0 (zero clicks!)."""
    out = x.copy()
    n = len(out)
    if n < 8:
        return out
    fi = min(n // 3, max(1, int(round(sr * fade_in_ms / 1000.0))))
    fo = min(n // 3, max(1, int(round(sr * fade_out_ms / 1000.0))))
    out[:fi] *= 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fi, dtype=np.float32)))
    out[-fo:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fo, dtype=np.float32)))
    return out


def tighten_silences_clickfree(
    x: np.ndarray,
    sr: int,
    thresh_db: float = -34.0,
    max_internal_gap_sec: float = 0.18,
    edge_pad_sec: float = 0.018,
) -> np.ndarray:
    """
    Studio click-free silence processor:
      1. Trims leading/trailing silence cleanly with soft 12ms margin.
      2. Compresses any internal silence longer than `max_internal_gap_sec` down to
         `max_internal_gap_sec` using smooth 14ms raised-cosine crossfades (ZERO clicks/stutters!).
      3. Applies 15ms cosine fade-in & 22ms cosine fade-out on outer edges.
    """
    n = len(x)
    if n < int(sr * 0.05):
        return apply_cosine_fades(x, sr)

    # 10ms RMS envelope
    hop = max(1, int(round(sr * 0.01)))
    n_frames = n // hop
    frames = x[:n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    voiced = db > thresh_db

    if not np.any(voiced):
        return apply_cosine_fades(x, sr)

    # 1. Outer trim with soft edge pad
    pad_f = max(1, int(round(edge_pad_sec / 0.01)))
    first_v = max(0, int(np.argmax(voiced)) - pad_f)
    last_v = min(n_frames - 1, (n_frames - 1 - int(np.argmax(voiced[::-1]))) + pad_f)
    voiced = voiced[first_v:last_v + 1]
    x = x[first_v * hop : min(n, (last_v + 1) * hop)]

    # 2. Find internal silent spans > max_internal_gap_sec and smoothly compress them
    max_gap_f = max(2, int(round(max_internal_gap_sec / 0.01)))
    keep_half_f = max(1, max_gap_f // 2)
    xf_len = int(round(sr * 0.014))  # 14ms smooth raised-cosine crossfade

    # Collect contiguous voiced/short-gap chunks
    chunks: list[np.ndarray] = []
    seg_start = 0
    i = 0
    m = len(voiced)
    while i < m:
        if not voiced[i]:
            j = i
            while j < m and not voiced[j]:
                j += 1
            gap_len = j - i
            if gap_len > max_gap_f and i > 0 and j < m:
                # Cut out the excess middle of this long internal pause!
                cut_end = min(len(x), (i + keep_half_f) * hop)
                if cut_end > seg_start:
                    chunks.append(x[seg_start:cut_end])
                seg_start = max(0, (j - keep_half_f) * hop)
            i = j
        else:
            i += 1
    if seg_start < len(x):
        chunks.append(x[seg_start:])

    if len(chunks) == 1:
        return apply_cosine_fades(chunks[0], sr)

    # Join chunks with smooth 14ms raised-cosine crossfade -> ZERO click/stutter!
    out = chunks[0].copy()
    for nxt in chunks[1:]:
        ol = min(xf_len, len(out) // 3, len(nxt) // 3)
        if ol >= 4:
            w_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, ol, dtype=np.float32)))
            w_in = 1.0 - w_out
            blended = out[-ol:] * w_out + nxt[:ol] * w_in
            out = np.concatenate([out[:-ol], blended, nxt[ol:]])
        else:
            out = np.concatenate([out, nxt])

    return apply_cosine_fades(out, sr)


def convert_and_clean_segment(in_audio: pathlib.Path, tmp_wav: pathlib.Path, sr: int = 44100, atempo: float = 1.0) -> np.ndarray:
    """Decode & optionally apply FFmpeg atempo, then run pure-NumPy click-free silence tightening."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(in_audio)]
    if abs(atempo - 1.0) > 0.01:
        cmd += ["-af", f"atempo={atempo:.3f}"]
    cmd += ["-ac", "1", "-ar", str(sr), str(tmp_wav)]
    subprocess.run(cmd, check=True)
    x, _ = read_mono_wav_f32(tmp_wav)
    return tighten_silences_clickfree(x, sr=sr, thresh_db=-34.0, max_internal_gap_sec=0.18)


def synthesize_visual_beats(
    items: list[dict],
    work_dir: pathlib.Path,
    voice: str = "Hải Đăng",
    rate: str = "+5%",
    pitch: str = "+0Hz",
    sentence_pause_sec: float = 0.28,
    clause_pause_sec: float = 0.09,
    sr: int = 44100,
    engine: str = "auto",
    ref_audio: pathlib.Path | None = None,
    precision: str = "fp32",
    temperature: float = 0.45,
    top_k: int = 10,
    top_p: float = 0.82,
    repetition_penalty: float = 1.15,
    pronunciation_map: dict[str, str] | None = None,
) -> tuple[pathlib.Path, list[tuple[dict, dict]], str]:
    """
    Synthesize click-free, tightly paced Vietnamese narration and return
    (master_voice_wav, expanded_visual_beats, used_engine).
    """
    tts_dir = work_dir / "_tts_segments"
    tts_dir.mkdir(parents=True, exist_ok=True)

    master_chunks: list[np.ndarray] = []
    visual_beats: list[tuple[dict, dict]] = []

    req_engine = engine.lower().strip()
    if req_engine == "auto":
        active_engine = "vieneu" if Vieneu is not None else ("edge" if edge_tts is not None else "gtts")
    else:
        active_engine = req_engine

    vieneu_client = None
    vieneu_voice_arg: str | dict | None = voice
    ref_audio_str: str | None = None

    if active_engine == "vieneu":
        try:
            if Vieneu is None:
                raise RuntimeError("vieneu package not installed")
            print(f"      [TTS] Loading VieNeu-TTS v3 Turbo (backend=auto, precision={precision})...")
            vieneu_client = Vieneu(backend="auto", precision=precision, max_batch_size=8)
            used_backend = getattr(vieneu_client, "backend", "onnx")
            print(f"      [TTS] Active VieNeu backend: {used_backend.upper()}")
            if ref_audio and ref_audio.exists():
                if ref_audio.suffix.lower() == ".json":
                    prof = json.loads(ref_audio.read_text(encoding="utf-8-sig"))
                    emb_raw = prof.get("speaker_emb")
                    codes_raw = prof.get("codes")
                    if emb_raw is None:
                        raise ValueError(f"Voice profile {ref_audio} missing 'speaker_emb'")
                    vieneu_voice_arg = {
                        "speaker_emb": np.asarray(emb_raw, dtype=np.float32),
                        "codes": np.asarray(codes_raw, dtype=np.int64) if codes_raw is not None else None,
                    }
                    ref_audio_str = None
                    seg_cnt = prof.get("metrics", {}).get("centroid_segments", "?")
                    print(f"      [TTS] Multi-Sample Voice Profile loaded: {ref_audio.name} ({seg_cnt}-segment centroid)")
                else:
                    print(f"      [TTS] Instant Voice Cloning from reference: {ref_audio.name}")
                    try:
                        vieneu_client.add_voice("_manga_recap_cloned", str(ref_audio), denoise=True)
                        vieneu_voice_arg = "_manga_recap_cloned"
                        ref_audio_str = None
                    except Exception:
                        ref_audio_str = str(ref_audio)
                        vieneu_voice_arg = None
            else:
                presets = vieneu_client.list_preset_voices()
                valid_names = {lbl for lbl, _ in presets} | {vid for _, vid in presets}
                if voice not in valid_names and presets:
                    vieneu_voice_arg = presets[0][0]
                    print(f"      [TTS] Using VieNeu preset voice: {vieneu_voice_arg}")
        except Exception as exc:
            if req_engine == "auto":
                print(f"      [TTS] VieNeu-TTS init failed ({exc}), falling back to gTTS...")
                active_engine = "gtts"
                vieneu_client = None
            else:
                raise

    atempo_val = parse_rate_to_atempo(rate)
    if active_engine == "gtts" and atempo_val < 1.22:
        atempo_val = 1.38

    # Built-in loanword fixes + optional per-project foreign-name phonetic map so sea-g2p never garbles foreign names
    base_pronounce = {
        "opera": "ô pê ra",
        "pizza": "pi da",
        "aikido": "ai ki đô",
        "dusseldorf": "đút xen đóp",
        "eisler": "ai lơ",
        "heinemann": "hai nơ man",
        "liebert": "li bớt",
        "johan": "giô han",
        "tenma": "ten ma",
        "becker": "bếch cơ",
        "eva": "ê va",
        "heidelberg": "hai đen béc",
        "kinderheim": "kin đơ haim",
        "ruhenheim": "ru hen haim",
        "schuwald": "su van",
        "roberto": "rô béc tô",
        "lunge": "lun gơ",
        "dieter": "đi tơ",
        "hartman": "hát man",
        "grimmer": "grim mơ",
        "bonaparta": "bô na pác ta",
    }
    if pronunciation_map:
        for k, v in pronunciation_map.items():
            base_pronounce[k.strip().lower()] = v.strip()

    def apply_pronounce(text: str) -> str:
        out_t = text
        for src_w, rep_w in sorted(base_pronounce.items(), key=lambda kv: -len(kv[0])):
            out_t = re.sub(rf"\b{re.escape(src_w)}\b", rep_w, out_t, flags=re.IGNORECASE)
        return out_t

    # On PyTorch CUDA GPU, pre-synthesize all phrases via fused CUDA-graph `infer_batch` (~5-10x faster!)
    batched_wavs: dict[int, np.ndarray] = {}
    if active_engine == "vieneu" and vieneu_client is not None and getattr(vieneu_client, "backend", "") == "pytorch":
        ordered_texts: list[str] = []
        for it in items:
            if it.get("type") == "beat_group" and it.get("panels"):
                sub_panels = it["panels"]
                if any((sp.get("text") or "").strip() for sp in sub_panels):
                    for sp in sub_panels:
                        t = (sp.get("text") or "").strip()
                        if t:
                            ordered_texts.append(apply_pronounce(t))
                else:
                    t = (it.get("narration") or "").strip()
                    if t:
                        ordered_texts.append(apply_pronounce(t))
            else:
                t = (it.get("narration") or it.get("text") or "").strip()
                if t:
                    ordered_texts.append(apply_pronounce(t))

        if ordered_texts:
            try:
                print(f"      [TTS] GPU CUDA batch synthesis: {len(ordered_texts)} phrase(s) (batch_size=8)...")
                if ref_audio_str:
                    wav_list = vieneu_client.infer_batch(
                        ordered_texts,
                        ref_audio=ref_audio_str,
                        denoise=True,
                        temperature=temperature,
                        top_k=top_k,
                        top_p=top_p,
                        repetition_penalty=repetition_penalty,
                        batch_size=8,
                    )
                else:
                    wav_list = vieneu_client.infer_batch(
                        ordered_texts,
                        voice=vieneu_voice_arg,
                        use_ref_codes=(not isinstance(vieneu_voice_arg, dict) or vieneu_voice_arg.get("codes") is not None),
                        temperature=temperature,
                        top_k=top_k,
                        top_p=top_p,
                        repetition_penalty=repetition_penalty,
                        batch_size=8,
                    )
                for bi, bw in enumerate(wav_list, start=1):
                    batched_wavs[bi] = bw
            except Exception as exc:
                print(f"      [TTS] GPU infer_batch fallback to sequential ({exc})")
                batched_wavs.clear()

    seg_counter = 0
    cursor = 0.0

    def synth_phrase(text: str, tag: str, pause_after: float, explicit_dur: float | None = None) -> tuple[float, float]:
        nonlocal active_engine, seg_counter
        seg_counter += 1
        raw_p = tts_dir / f"{seg_counter:04d}_{tag}_raw.wav"
        tmp_wav = tts_dir / f"{seg_counter:04d}_{tag}_tmp.wav"
        used_atempo = 1.0
        spoken_text = apply_pronounce(text)

        if active_engine == "vieneu" and vieneu_client is not None:
            if seg_counter in batched_wavs:
                audio = batched_wavs[seg_counter]
            elif ref_audio_str:
                audio = vieneu_client.infer(
                    spoken_text,
                    ref_audio=ref_audio_str,
                    denoise=True,
                    temperature=temperature,
                    top_k=top_k,
                    top_p=top_p,
                    repetition_penalty=repetition_penalty,
                )
            else:
                audio = vieneu_client.infer(
                    spoken_text,
                    voice=vieneu_voice_arg,
                    use_ref_codes=(not isinstance(vieneu_voice_arg, dict) or vieneu_voice_arg.get("codes") is not None),
                    temperature=temperature,
                    top_k=top_k,
                    top_p=top_p,
                    repetition_penalty=repetition_penalty,
                )
            vieneu_client.save(audio, str(raw_p))
            used_atempo = atempo_val
        elif active_engine == "edge":
            raw_p = tts_dir / f"{seg_counter:04d}_{tag}.mp3"
            try:
                asyncio.run(_synth_edge(text, raw_p, voice=voice, rate=rate, pitch=pitch))
            except Exception as exc:
                if req_engine == "auto" and gTTS is not None:
                    print(f"      [TTS] edge-tts unavailable ({type(exc).__name__}), switching to gTTS...")
                    active_engine = "gtts"
                    _synth_gtts(text, raw_p, lang="vi")
                    used_atempo = max(1.36, atempo_val)
                else:
                    raise
        else:
            raw_p = tts_dir / f"{seg_counter:04d}_{tag}.mp3"
            _synth_gtts(text, raw_p, lang="vi")
            used_atempo = atempo_val

        clean_seg = convert_and_clean_segment(raw_p, tmp_wav, sr=sr, atempo=used_atempo)
        spoken = len(clean_seg) / float(sr)
        min_d = spoken + max(0.01, pause_after)
        final_d = max(float(explicit_dur), min_d) if explicit_dur else min_d
        pad_n = max(0, int(round((final_d - spoken) * sr)))
        master_chunks.append(clean_seg)
        if pad_n > 0:
            master_chunks.append(np.zeros(pad_n, dtype=np.float32))
        return (len(clean_seg) + pad_n) / float(sr), spoken

    for idx, it in enumerate(items):
        iid = it.get("id") or f"item_{idx+1:03d}"
        it_pause = float(it.get("pause_after", sentence_pause_sec))

        if it.get("type") == "beat_group" and it.get("panels"):
            sub_panels = it["panels"]
            has_clause_text = any((sp.get("text") or "").strip() for sp in sub_panels)

            if has_clause_text:
                for j, sp in enumerate(sub_panels):
                    sub_it = dict(sp)
                    sub_it.setdefault("type", "panel")
                    sid = sp.get("id") or f"{iid}_{j+1}"
                    is_last = (j == len(sub_panels) - 1)
                    default_p = it_pause if is_last else clause_pause_sec
                    sp_pause = float(sp.get("pause_after", default_p))
                    txt = (sp.get("text") or "").strip()
                    if txt:
                        dur, spoken = synth_phrase(txt, sid, pause_after=sp_pause, explicit_dur=sp.get("duration"))
                    else:
                        dur = float(sp.get("duration") or 1.8)
                        spoken = 0.0
                        master_chunks.append(np.zeros(int(round(dur * sr)), dtype=np.float32))
                    visual_beats.append((sub_it, {"id": sid, "start": round(cursor, 4), "duration": round(dur, 4), "spoken_duration": round(spoken, 4)}))
                    cursor += dur
            else:
                txt = (it.get("narration") or "").strip()
                if txt:
                    total_d, spoken = synth_phrase(txt, iid, pause_after=it_pause, explicit_dur=it.get("duration"))
                else:
                    total_d = float(it.get("duration") or (2.2 * len(sub_panels)))
                    master_chunks.append(np.zeros(int(round(total_d * sr)), dtype=np.float32))
                weights = [float(p.get("weight", 1.0)) for p in sub_panels]
                w_sum = sum(weights) or 1.0
                for j, sp in enumerate(sub_panels):
                    sub_it = dict(sp)
                    sub_it.setdefault("type", "panel")
                    sid = sp.get("id") or f"{iid}_{j+1}"
                    sd = total_d * (weights[j] / w_sum)
                    visual_beats.append((sub_it, {"id": sid, "start": round(cursor, 4), "duration": round(sd, 4)}))
                    cursor += sd
        else:
            txt = (it.get("narration") or it.get("text") or "").strip()
            if txt:
                dur, spoken = synth_phrase(txt, iid, pause_after=it_pause, explicit_dur=it.get("duration"))
            else:
                dur = float(it.get("duration") or 2.4)
                spoken = 0.0
                master_chunks.append(np.zeros(int(round(dur * sr)), dtype=np.float32))
            visual_beats.append((it, {"id": iid, "start": round(cursor, 4), "duration": round(dur, 4), "spoken_duration": round(spoken, 4)}))
            cursor += dur

    if vieneu_client is not None:
        try:
            vieneu_client.close()
        except Exception:
            pass
        vieneu_client = None
        gc.collect()
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass

    master_wav = work_dir / "voiceover_master.wav"
    full_audio = np.concatenate(master_chunks) if master_chunks else np.zeros(sr, dtype=np.float32)
    write_stereo_wav_f32(master_wav, full_audio, sr=sr)
    return master_wav, visual_beats, active_engine

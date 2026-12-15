"""GPU 48 kHz VieNeu-TTS v3 Turbo batch synthesis worker for caibat-docu-studio.

Runs inside the CUDA Python environment (rea-video\\.venv\\Scripts\\python.exe by default)
so VieNeu loads once onto GPU and synthesizes every narration line in a single batch.
"""
import argparse
import json
import os
import sys

import numpy as np
import soundfile as sf

SR = 48000


def _resolve_voice(manifest, tts):
    voice = str(manifest.get("voice") or "Adam").strip()
    ref_audio = manifest.get("ref_audio")
    voice_json = manifest.get("voice_json")
    fallback_ref = manifest.get("fallback_ref")

    if ref_audio and os.path.exists(ref_audio):
        return None, ref_audio

    if voice.lower() in ("default", "adam"):
        voice = "Adam"

    if voice_json and os.path.exists(voice_json) and voice.lower() in ("custom_json",):
        with open(voice_json, "r", encoding="utf-8") as f:
            d = json.load(f)
        return {
            "speaker_emb": np.asarray(d["speaker_emb"], dtype=np.float32),
            "codes": np.asarray(d["codes"], dtype=np.int64) if d.get("codes") is not None else None,
        }, None

    resolved = tts.resolve_voice_name(voice)
    if resolved is not None:
        return resolved, None
    if fallback_ref and os.path.exists(fallback_ref):
        return None, fallback_ref
    raise ValueError(f"Unknown VieNeu voice '{voice}'. Available: {[v[1] for v in tts.list_preset_voices()]}")


def _wav_invalid(wav, text):
    if wav is None or len(wav) < int(0.25 * SR):
        return True
    if np.isnan(wav).any() or np.isinf(wav).any():
        return True
    dur = len(wav) / SR
    max_dur = max(4.5, len(str(text).split()) * 0.55 + 3.0)
    return dur > max_dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()

    with open(args.manifest, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    items = manifest.get("items", [])
    if not items:
        return

    from vieneu import Vieneu

    batch_size = max(1, int(manifest.get("batch_size", 12)))
    temperature = float(manifest.get("temperature", 0.75))
    tts = Vieneu(mode="v3turbo", max_batch_size=batch_size)
    voice_arg, ref_arg = _resolve_voice(manifest, tts)

    texts = [it["text"] for it in items]
    wavs = tts.infer_batch(
        texts,
        ref_audio=ref_arg,
        voice=voice_arg,
        temperature=temperature,
        batch_size=batch_size,
        apply_watermark=False,
    )

    for idx, (it, wav) in enumerate(zip(items, wavs)):
        if _wav_invalid(wav, it["text"]):
            for retry_i in range(2):
                print(f"  [vieneu retry #{retry_i+1}] {it.get('sid', idx)}", flush=True)
                cand = tts.infer(
                    it["text"],
                    ref_audio=ref_arg,
                    voice=voice_arg,
                    temperature=0.68,
                    apply_watermark=False,
                )
                wav = cand
                if not _wav_invalid(wav, it["text"]):
                    break
        if _wav_invalid(wav, it["text"]):
            raise RuntimeError(f"VieNeu failed bounds check for {it.get('sid', idx)}")

        os.makedirs(os.path.dirname(os.path.abspath(it["out_wav"])), exist_ok=True)
        arr = np.clip(np.asarray(wav, dtype=np.float32), -0.98, 0.98)
        sf.write(it["out_wav"], arr, SR, subtype="PCM_16")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"vieneu_worker error: {exc}", file=sys.stderr)
        raise

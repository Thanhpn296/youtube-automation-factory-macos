"""GPU 48 kHz VieNeu-TTS v3 Turbo batch worker (runs in rea-video CUDA venv)."""
import argparse
import json
import os

import numpy as np
import soundfile as sf

SR = 48000


def _wav_invalid(wav, text):
    if wav is None or len(wav) < int(0.20 * SR):
        return True
    if np.isnan(wav).any() or np.isinf(wav).any():
        return True
    max_dur = max(4.5, len(str(text).split()) * 0.60 + 3.5)
    return (len(wav) / float(SR)) > max_dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()

    manifest = json.loads(open(args.manifest, encoding="utf-8").read())
    items = manifest.get("items", [])
    if not items:
        return

    from vieneu import Vieneu

    batch_size = max(1, int(manifest.get("batch_size", 8)))
    temp = float(manifest.get("temperature", 0.62))
    tts = Vieneu(mode="v3turbo", max_batch_size=batch_size)

    vname = str(manifest.get("voice") or "Adam").strip()
    ref_audio = manifest.get("ref_audio")
    if ref_audio and os.path.exists(ref_audio):
        voice_arg, ref_arg = None, ref_audio
    else:
        resolved = tts.resolve_voice_name(vname)
        if resolved is None:
            presets = tts.list_preset_voices()
            resolved = tts.resolve_voice_name(presets[0][1]) if presets else None
        voice_arg, ref_arg = resolved, None

    texts = [it["text"] for it in items]
    wavs = tts.infer_batch(texts, ref_audio=ref_arg, voice=voice_arg, temperature=temp, batch_size=batch_size, apply_watermark=False)

    for it, wav in zip(items, wavs):
        if _wav_invalid(wav, it["text"]):
            for _ in range(2):
                wav = tts.infer(it["text"], ref_audio=ref_arg, voice=voice_arg, temperature=0.52, apply_watermark=False)
                if not _wav_invalid(wav, it["text"]):
                    break
        os.makedirs(os.path.dirname(os.path.abspath(it["out_wav"])), exist_ok=True)
        sf.write(it["out_wav"], np.clip(np.asarray(wav, dtype=np.float32), -0.98, 0.98), SR, subtype="PCM_16")


if __name__ == "__main__":
    main()

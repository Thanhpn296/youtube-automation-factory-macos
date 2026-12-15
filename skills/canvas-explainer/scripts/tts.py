"""canvas-explainer TTS: script.json -> voice.wav + timing.json + timing.js (word-level timestamps).

Audio-first pipeline: the narration is the master clock. Every visual beat in scene.js is anchored to
sentence ids / words from timing.js, so picture and voice can never drift.

script.json format:
{
  "voice": "vi-VN-NamMinhNeural",     # or vi-VN-HoaiMyNeural
  "rate": "+0%",                      # after trim_silence, +0% lands right at ~225 syl/min (original ≈ 223)
  "pause_sentence": 0.28,              # total gap ≈ 0.33s (original 0.28-0.45s)
  "pause_section": 0.22,               # extra gap between sections (total ≈ 0.55s)
  "sections": [
    {"id": "hook", "title": "Làn sóng ...", "sentences": [
        "Câu một.",
        {"text": "Tiết kiệm 70% CPU.", "say": "Tiết kiệm bảy mươi phần trăm CPU."}
    ]}
  ]
}
Sentence ids become  <section>.<n>  (1-based), e.g. hook.1, hook.2 ...

Usage:  python tts.py <project_dir> [--only hook.3]   (re-generates cached sentences only when text changed)
Use --voice-file my_voice.wav to skip TTS and align a real recording instead (needs words via ASR; see SKILL.md).
"""
import argparse, asyncio, hashlib, json, os, subprocess, sys, wave
import numpy as np
import edge_tts

SR = 48000


def trim_silence(wav_in, wav_out, thresh=220, keep_lead=0.02, keep_tail=0.03):
    """Trim Edge-TTS built-in leading/trailing dead air; returns (trimmed_lead_sec, new_dur_sec)."""
    with wave.open(wav_in, 'rb') as w:
        sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    nz = np.flatnonzero(np.abs(pcm) > thresh)
    if len(nz) == 0:
        lead_s = 0; end_s = len(pcm)
    else:
        lead_s = max(0, int(nz[0]) - int(keep_lead * sr))
        end_s = min(len(pcm), int(nz[-1]) + int(keep_tail * sr))
    cut = pcm[lead_s:end_s]
    with wave.open(wav_out, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(cut.tobytes())
    return lead_s / sr, len(cut) / sr


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(' '.join(cmd) + '\n' + r.stderr[-2000:])
    return r


async def synth(text, voice, rate, pitch, out_mp3, boundary='WordBoundary'):
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary=boundary)
    words = []
    with open(out_mp3, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append({'text': ch['text'], 'start': ch['offset'] / 1e7, 'end': (ch['offset'] + ch['duration']) / 1e7})
    return words


def estimate_words(text, dur, lead=0.1, tail=0.15):
    """Fallback when the service refuses WordBoundary: spread words over the audio by character weight."""
    toks = text.split(); w = [len(t.strip('.,!?;:')) + 2 + (6 if t.endswith((',', '.', ';', ':')) else 0) for t in toks]
    span = max(0.1, dur - lead - tail); tot = sum(w); t = lead; out = []
    for tok, k in zip(toks, w):
        d = span * k / tot; out.append({'text': tok.strip('.,!?;:"'), 'start': round(t, 3), 'end': round(t + d * 0.85, 3), 'est': True}); t += d
    return out


def to_wav(mp3, wav):
    run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), '-sample_fmt', 's16', wav])


def wav_dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--only', default=None, help='force regenerate one sentence id')
    a = ap.parse_args()
    P = os.path.abspath(a.project)
    spec = json.load(open(os.path.join(P, 'script.json'), encoding='utf-8'))
    voice = spec.get('voice', 'vi-VN-NamMinhNeural'); rate = spec.get('rate', '+0%'); pitch = spec.get('pitch', '+0Hz')
    ps, psec = spec.get('pause_sentence', 0.28), spec.get('pause_section', 0.22)
    lead = spec.get('lead_in', 0.35); tail = spec.get('tail', 0.8)
    cache = os.path.join(P, 'audio_cache'); os.makedirs(cache, exist_ok=True)

    items = []
    for sec in spec['sections']:
        for i, s in enumerate(sec['sentences'], 1):
            text = s if isinstance(s, str) else s['text']
            say = text if isinstance(s, str) else s.get('say', text)
            items.append({'id': f"{sec['id']}.{i}", 'section': sec['id'], 'text': text, 'say': say, 'first': i == 1})

    async def gen_all():
        sem = asyncio.Semaphore(1)
        async def one(it):
            h = hashlib.md5(f"{voice}|{rate}|{pitch}|{it['say']}".encode()).hexdigest()[:10]
            base = os.path.join(cache, f"{it['id']}_{h}")
            it['wav'] = base + '.wav'; jf = base + '.json'
            if os.path.exists(it['wav']) and os.path.exists(jf) and a.only != it['id']:
                it['words'] = json.load(open(jf, encoding='utf-8')); return
            async with sem:
                w = None; est = False
                for attempt in range(8):
                    try:
                        bnd = 'WordBoundary' if attempt < 5 else 'SentenceBoundary'
                        w = await synth(it['say'], voice, rate, pitch, base + '.mp3', bnd)
                        if bnd == 'SentenceBoundary': est = True
                        break
                    except Exception as e:
                        print(f"  retry {it['id']} ({type(e).__name__})", flush=True)
                        if attempt == 7:
                            raise RuntimeError(f"TTS failed for {it['id']}: {it['say']!r}. Try rephrasing (avoid '/', odd symbols).") from e
                        await asyncio.sleep(1.5 + attempt)
            to_wav(base + '.mp3', it['wav']); os.remove(base + '.mp3')
            if est or not w:
                w = estimate_words(it['say'], wav_dur(it['wav'])); print(f"  (estimated word timing for {it['id']})")
            it['words'] = w; json.dump(w, open(jf, 'w', encoding='utf-8'), ensure_ascii=False)
            print('  tts', it['id'], f"{wav_dur(it['wav']):.2f}s", flush=True)
        await asyncio.gather(*[one(it) for it in items])
    asyncio.run(gen_all())

    # assemble timeline
    concat = os.path.join(cache, '_concat.txt'); sil = {}
    def silence(sec):
        k = f'{sec:.3f}'
        if k not in sil:
            p = os.path.join(cache, f'sil_{k}.wav')
            run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=mono', '-t', k, '-sample_fmt', 's16', p]); sil[k] = p
        return sil[k]
    t = 0.0; lines = []; sentences = []; words = []; sections = {}
    def add(path, d):
        nonlocal t; lines.append(f"file '{path.replace(chr(92), '/')}'"); t += d
    add(silence(lead), lead)
    for n, it in enumerate(items):
        if n > 0:
            gap = ps + (psec if it['first'] else 0); add(silence(gap), gap)
        d_raw = wav_dur(it['wav'])
        trimmed = it['wav'][:-4] + '_trim.wav'
        lead_cut, d = trim_silence(it['wav'], trimmed)
        st = t
        sentences.append({'id': it['id'], 'section': it['section'], 'text': it['text'], 'start': round(st, 3), 'end': round(st + d, 3)})
        sections.setdefault(it['section'], {'id': it['section'], 'start': round(st, 3)})['end'] = round(st + d, 3)
        for w in it['words']:
            ws = max(0.0, w['start'] - lead_cut); we = max(ws + 0.02, w['end'] - lead_cut)
            words.append({'text': w['text'], 'start': round(st + ws, 3), 'end': round(st + we, 3), 'sid': it['id']})
        add(trimmed, d)
    add(silence(tail), tail)
    open(concat, 'w', encoding='utf-8').write('\n'.join(lines))
    raw = os.path.join(cache, '_voice_raw.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', concat, '-c', 'copy', raw])
    # broadcast-style loudness (original measured ≈ -20.6 dBFS RMS, narrow dynamics): loudnorm to -16 LUFS, light compression
    out = os.path.join(P, 'voice.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', str(SR), out])
    total = round(t, 3)
    data = {'duration': total, 'voice': voice, 'rate': rate, 'sentences': sentences, 'sections': list(sections.values()), 'words': words}
    json.dump(data, open(os.path.join(P, 'timing.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(P, 'timing.js'), 'w', encoding='utf-8').write('window.TIMING = ' + json.dumps(data, ensure_ascii=False) + ';\n')
    syl = sum(len(s['text'].split()) for s in sentences)
    print(f"voice.wav {total:.1f}s · {len(sentences)} sentences · {syl} syllables · {syl / (total / 60):.0f} syl/min (original ≈ 223)")
    for s in data['sections']:
        print(f"  {s['id']:<14} {s['start']:7.2f} → {s['end']:7.2f}")


if __name__ == '__main__':
    main()

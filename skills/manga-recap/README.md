# Manga Recap Skill (v5.3)

An end-to-end **Script-First**, 100% local/offline AI Agent skill & Python production pipeline for creating animated Vietnamese Manga Recap videos directly from manga web URLs or local chapter folders.

Combines **"Genz Tóm Tắt"** animated borderless multi-panel visuals with **"AL Tổng Hợp"** conversational cause-and-effect Vietnamese narration and **VieNeu-TTS v3 Turbo (48kHz Auto CUDA GPU / ONNX `fp32`)** instant voice cloning — zero paid APIs required.

---

## Key Features (v5.3)

1. **Strict Script-First Workflow (`script.md` → `panel_plan.json` → On-Demand Cut):**
   - Downloads manga chapters & builds 3×2 reading sheets (`reading_sheet_XX.jpg`) plus official color `cover.jpg` first without blind auto-cutting.
   - Enforces cause-and-effect storytelling, zero episode/chapter dividers, `--strict --max-words 18` (~2.6–3.6s/panel), and a **3-Layer Uniform Pacing & Density Lock** (`--strict-balance` per-chapter panel distribution `8–15p/ch`, `--require-chapters` story density band `9–13p/ch` & `130–210w/ch` with `≤ ±18%` cross-chunk drift vs sibling chunks, and `--strict-uniformity` 3-thirds pacing audit in `concat_arcs.py`).
2. **Animated Multi-Panel Storytelling (`>>` + `//`):**
   - Displays 2–5 manga panels per sentence smoothly on a 34%-dimmed board stack (borderless panels, drop shadows, 15 varied `0.25s` Cubic Ease-Out entrances, zero jarring shake/flash).
   - Supports color `cover.jpg` Ken Burns hooks (`hook_kenburns`) and dramatic outro scrolls (`outro_scroll`).
3. **Zero-Lag Visual Lead Sync & Cumulative Frame Lock:**
   - Pre-rolls panel entrances by `0.16s` (`0.24s` on scene `board_reset`) before voice onset and locks frame counts to exact global cumulative timestamps to prevent A/V drift.
4. **High-Accuracy Local Vietnamese Voice (`VieNeu-TTS v3 Turbo` Auto CUDA GPU / ONNX `fp32`):**
   - Runs 100% locally with `backend="auto"`: automatically uses **PyTorch CUDA + batched inference (`batch_size=8`)** on NVIDIA GPUs (**~8.3× realtime**, **~24× faster** than CPU ONNX, ~580 MB peak VRAM, cleanly releases VRAM before `h264_nvenc`), or falls back seamlessly to ONNX `fp32` on CPU.
   - Stabilized 6-tone Vietnamese decoding (`temperature=0.45`, `top_k=10`, `top_p=0.82`, `repetition_penalty=1.15`) + built-in and custom `pronounce:` Vietnamese phonetic mapping for foreign character/place names.
   - Click-free raised-cosine silence tightening (`clause=0.07s`, `sentence=0.24s`, `scene=0.36s`, `max_internal_gap=0.18s`), natural `+5%` rate, `-15 LUFS` broadcast loudness, and uniform `-32 dB` `panel_slide.wav` SFX.
5. **Zero-Oversplit Panel Cutter & Rec-Verified RapidOCR Bubble Cleaner:**
   - Recursive XY-Cut supporting both white and black manga gutters without slicing faces or white speech bubbles.
   - Rec-verified RapidOCR PP-OCRv4 (`score >= 0.50` + pure-white paper check) removes speech-bubble dialogue cleanly while keeping artwork 100% intact.
6. **YouTube-Safe Censorship & Monotonic Multi-Arc Concatenation:**
   - `bright_blur` localized censorship for blood/gore regions (`censor_boxes`) and lossless `-c:v copy` + monotonic `-af aresample=async=1:first_pts=0` chunk concatenation (`concat_arcs.py`).

---

## Repository Structure

```text
.
├── SKILL.md                          # Complete v5.3 agent skill specification & 8 hard rules
├── requirements.txt                  # Python 3.11+ dependencies
├── references/
│   ├── al-style-scriptwriting.md     # Conversational Vietnamese recap style guide
│   ├── script-and-pacing.md          # Multi-panel >> + // syntax, Hook, pacing & fp32 rules
│   ├── storyboard-schema.md          # Compiled storyboard.json schema
│   └── visual-grammar.md             # Board layout, 15 entrances, dimming, bright_blur & SFX
├── scripts/
│   ├── fetch_manga_chapter.py        # Single-chapter downloader + cover.jpg + reading sheets
│   ├── fetch_series_chapters.py      # Multi-chapter polite downloader (HTTP 429 retry)
│   ├── extract_panels.py             # v4.1 Zero-Oversplit XY-Cut + Rec-Verified RapidOCR
│   ├── extract_selected_panels.py    # Script-First on-demand panel cutter & cleaner
│   ├── clean_bubbles_batch.py        # Standalone batch speech-bubble cleaner
│   ├── search_panels.py              # Visual contact-sheet browser helper
│   ├── script_to_storyboard.py       # Strict script.md -> storyboard.json compiler (--strict)
│   ├── tts_voiceover.py              # VieNeu-TTS fp32 / Multi-Sample JSON Profile / click-free audio
│   ├── clone_voice_multisample.py    # Multi-sample denoised centroid voice profile builder (.json + .wav)
│   ├── render_recap.py               # Zero-Lag GPU/CPU renderer (h264_nvenc / libx264) + QC sheet
│   ├── concat_arcs.py                # Seamless multi-chunk concatenator + master 4x4 QC sheet
│   └── generate_sfx.py               # Offline procedural generator for SFX, BGM & HD backdrops
└── assets/
    ├── backdrops/                    # Procedural HD noir_smoke & horror_fog backdrops
    ├── bgm/                          # Royalty-free procedural suspense & ambient WAV tracks
    ├── sfx/                          # Royalty-free procedural studio SFX (panel_slide.wav, etc.)
    └── voices/                       # Drop your own dry 6-12s voice sample here (git-ignored)
```

---

## Installation

### 1. Prerequisites
- **Python 3.11+**
- **FFmpeg** installed and available on `PATH` (optional NVIDIA GPU with `h264_nvenc` for fast encoding; falls back to `libx264` automatically)

### 2. Install Python Dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt

# Optional (Highly Recommended on NVIDIA RTX GPUs — ~24x faster TTS, ~8.3x realtime):
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install transformers safetensors
```

### 3. Install as an AI Agent Skill (Antigravity / Claude Code)
Copy or symlink/junction this repository into your global skills directory as `manga-recap`:
- **Windows PowerShell (Antigravity):**
  ```powershell
  New-Item -ItemType Junction -Path "$env:USERPROFILE\.gemini\config\skills\manga-recap" -Target "<path-to-this-repo>"
  ```
- **macOS / Linux:**
  ```bash
  ln -s "$(pwd)" "$HOME/.gemini/config/skills/manga-recap"
  ```

### 4. Optional: Multi-Sample Voice Cloning (Recommended)
For maximum voice likeness and accurate Vietnamese 6-tone pronunciation, build a **multi-sample denoised voice profile** from one or more long recordings of your voice (automatically removes BGM via `OnnxDenoiser`, averages 15–40 clean x-vectors into a speaker centroid, and selects the cleanest complete-sentence anchor):
```bash
python scripts/clone_voice_multisample.py long_voice_1.m4a long_voice_2.m4a \
  -o assets/voices/my_voice_profile.json \
  --anchor-wav assets/voices/my_voice_ref.wav \
  --benchmark voice_stress_test.wav
```
Then set `ref_audio: my_voice_profile.json` in your `script.md` (both `.json` profiles and `.wav` files in `assets/voices/` are git-ignored by default for privacy; if omitted, `VieNeu-TTS` automatically uses a built-in Vietnamese preset voice).

---

## Quick Usage

```bash
# 1. Regenerate procedural SFX / BGM / HD backdrops anytime (already bundled in assets/)
python scripts/generate_sfx.py

# 2. Fetch chapters & create reading sheets into a SEPARATE projects folder (outside the skill directory)
python scripts/fetch_manga_chapter.py "<manga-chapter-url>" -o ../manga-recap-projects/demo --sheets-dir ../manga-recap-projects/demo/reading_sheets

# 3. After writing script.md and panel_plan.json, cut & clean ONLY selected panels
python scripts/extract_selected_panels.py ../manga-recap-projects/demo/panel_plan.json -o ../manga-recap-projects/demo/selected_panels --rtl

# 4. Compile script.md with strict <= 18 words/panel validation
python scripts/script_to_storyboard.py ../manga-recap-projects/demo/script.md -o ../manga-recap-projects/demo/storyboard.json --strict --max-words 18

# 5. Render video + visual QC contact sheet
python scripts/render_recap.py ../manga-recap-projects/demo/storyboard.json -o ../manga-recap-projects/demo/output.mp4 --qc ../manga-recap-projects/demo/qc.jpg --workers 3

# 6. Concatenate multiple 5-chapter chunks seamlessly
python scripts/concat_arcs.py chunk_01.mp4 chunk_02.mp4 -o full_recap.mp4 --qc master_qc.jpg
```

---

## License & Notice
All scripts, documentation, and bundled procedural audio/backdrop assets in this repository are original. Always ensure you have rights/permission for any manga pages or voice samples you process locally.

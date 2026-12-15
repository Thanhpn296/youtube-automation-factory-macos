# Clone YouTube Skill (`clone-youtube` v3.0 — Dual-Skill Factory)

**Deep Reference-Method Reasoning & Dual-Skill Suite Compiler (`<slug>-scriptwriter` + `<slug>-studio`)** for AI Agents (Antigravity / Claude Code).

`clone-youtube` v3.0 reverse-engineers **how a reference channel actually produces every layer of its videos** (100% locally — zero paid cloud VLM API keys required) and compiles **a synchronized Dual-Skill Suite / Plugin**:
1. **`<slug>-scriptwriter` (Dedicated Research & Pure Spoken Script Skill):** Researches primary facts (live GitHub stars/READMEs, financial/press metrics, or 2×2 HD manga reading ledgers), selects from mined channel episode archetypes, enforces natural domain terminology (zero awkward machine-translated jargon), authors **100% pure spoken voiceover scripts** (zero `[Scene]`/`[SFX]` leaks), and enforces a **10-Axis `/100` Quantitative Spoken-Script Hard Gate (`>= 90/100`)**.
2. **`<slug>-studio` (Dedicated Visual Director, Adaptive Source/Drawing & Rendering Skill):** Receives the certified spoken script **100% verbatim**, equips **only the exact asset-acquisition OR bespoke code/vector-drawing tools used by the reference channel**, locks human face framing via local Vision (`vision_sources.py`), enforces **Zero-Spoiler Speak-To-Reveal** (*items 2..N remain 100% hidden until their spoken keyword cue*), synthesizes 48 kHz GPU `VieNeu-TTS` with case-sensitive acronym G2P (`"AI"` vs `"ai"`), validates through an **8-Layer Playwright DOM Hard Gate**, and renders broadcast TV-range `yuv420p` MP4s.

---

## What's New in v3.0 (Battle-Tested Across 3 Production Dual-Skill Suites)

### 1. Multi-Layer Reference Production-Method Reasoning (`9` Modes + Cold-Open vs Body Separation)
`forensic_probe.py` v3.0 inspects flat-fill gradient bimodality, Neo-Brutalist hard-offset card shadows, Cold-Open (`0:00–60s`) material switching, intra-shot `MG_BEAT` progressive reveals, `WIPE` curtain transitions, OCR UI/press tokens, and 3-stem UVR audio to deduce how the reference creator builds visuals:

| Deduced `workflow_mode` | Deduced Reference Method (Draw vs Source) | Tools Compiled Into `<slug>-studio` |
|---|---|---|
| `code_drawn_cards_plus_live_web_capture` *(e.g. Misha AI / VUTU Digital 9:16 Reels)* | **80% Bespoke Code-Drawn Neo-Brutalist Cards + 20% Live GitHub/Web Retina Capture & README UI Illustrations** (`0% BGM`, `hardsub: false`, `-14 LUFS`). | `capture_live_web_proof.py` (instant CDP Retina capture + live Star count + sharpest-frame README illustration extractor) + `prepare_canvas_assets.py` (SVG logos & custom vector drawer). |
| `pure_code_canvas` *(e.g. Kênh Đất, Fireship, 3Blue1Brown)* | **100% Code Canvas, Bezier Node Diagrams, SVG Logos & Vector Cast** (strictly blocks external scraped photo/B-roll clutter). | `prepare_canvas_assets.py` + `codeCanvasDiagram` + Purity Gate. |
| `press_broll_documentary` *(e.g. Cái Bát 5.0 v6.7, Vox, MagnatesMedia)* | **6-Surface Multi-Material Cold-Open (`2.5–4.2s/beat`) + 2-Phase Scouted Tier-1 TV/Press Video B-Roll + Vision Face-Locked HD Photos + Code-Drawn Financial Boards.** | `research_videos.py` (Phase 2A Tier-1 scout) + `harvest_sources.py` (`--video-plan`, `--append`, `vi-VN` CDN unwrap) + `vision_sources.py` (face-focal & `wide_split_two_shot` guard) + `prepare_canvas_assets.py`. |
| `comic_panel_recap` *(e.g. AL Anime + Manga Recap)* | **2×2 HD Reading Sheets → Story Ledger & Accordion S/A/B Pacing (Script-First) → Recursive XY-Cut & OCR Speech-Bubble Erasure.** | `research_topic_dossier.py --comic-dir` (in scriptwriter) + `ingest_comic_panels.py --strict-balance` (in studio). |
| `film_footage_recap` | Scene-indexed Movie/Anime source + `<= 5.0s` ContentID-safe EDL cuts. | `slice_source_footage.py` + `vision_sources.py`. |
| `aroll_talking_head_hybrid` & `screen_tutorial_workflow` | Creator A-Roll / Screen Capture + Whisper VAD Auto Jump-Cut + live proof overlays. | `process_aroll_footage.py` + `capture_live_web_proof.py` + `prepare_canvas_assets.py`. |
| `ai_generative_story` | Character & Style Bible locked AI image / 3D motion generation. | `build_ai_shot_prompts.py` + `vision_sources.py`. |
| `social_thread_commentary` | PII-redacted social post & staggered comment thread UI cards. | `ingest_thread_data.py` + `socialThreadCard`. |

### 2. Zero-Spoiler Speak-To-Reveal Law (`[PRE_REVEALED_SPOILER]` Hard DOM Gate)
Future bullets, chart bars, steps, cards, or nodes (`2..N`) are **never** pre-listed or pre-shown dimmed; they stay `visibility: hidden; opacity: 0` until the voiceover hits `@nX:keyword`, verified directly inside headless Chromium by `audit_and_validate.py`.

### 3. Clean Dual-Skill Suite Packaging (`plugin.json` + Two Independent Skills)
Every `scaffold_channel_skill.py build` produces:
```text
<slug>-studio/
├── plugin.json
├── README.md
└── skills/
    ├── <slug>-scriptwriter/          # Stage 1: Primary Dossier + Pure Spoken Script + 10-Axis Auditor
    └── <slug>-studio/                # Stage 2: Verbatim Handoff + Sourcing/Drawing + Vision + 8-Layer Renderer
```

---

## Installation & Quickstart

```powershell
pip install -r requirements.txt
playwright install chromium
powershell -ExecutionPolicy Bypass -File .\scripts\install_skill.ps1
```

### Run the Full 7-Phase Dual-Skill Pipeline
```powershell
$CLONE = "$HOME\.gemini\config\skills\clone-youtube"

python "$CLONE\scripts\channel_scout.py" "https://www.youtube.com/@TargetChannel/videos" --slug target-chan --max-catalog 50 --download-samples 4
python "$CLONE\scripts\forensic_probe.py" "$HOME\Downloads\clone-youtube-forensics\target-chan" --max-sheets 14
python "$CLONE\scripts\script_dna_miner.py" "$HOME\Downloads\clone-youtube-forensics\target-chan" --model medium --lang vi
python "$CLONE\scripts\scaffold_channel_skill.py" merge "$HOME\Downloads\clone-youtube-forensics\target-chan"
python "$CLONE\scripts\scaffold_channel_skill.py" build "$HOME\Downloads\clone-youtube-forensics\target-chan\channel_dna.json" --link-global
```

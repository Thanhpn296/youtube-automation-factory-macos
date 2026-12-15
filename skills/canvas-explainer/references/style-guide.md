# Style guide — "Đất" dark infinite-canvas explainer (measured)

Source: `P3MHiFP52rY` *Vì Sao Phần Mềm Nào Bây Giờ Cũng Được Viết Lại Bằng Rust?* (15:44, 129k views),
analysed with `rea-video` + manual frame study (frames every 3 s for the first 3 min, every 10 s after,
4 fps micro-strips of the key actions). Reference frames: `references/frames/`.

## 1. Canvas
| Item | Value |
|---|---|
| Resolution / fps | 1920×1080, 30 fps, no hard cuts at all (rea-video found only 8 "shots" in 15 min = camera moves, not cuts) |
| Background | `#101116` flat (65–97 % of every frame is empty background) |
| Grid | very faint square grid, ~108 px, lines ≈ `rgba(255,255,255,.028)`; the grid **moves with the camera** (it is the canvas) |
| Camera | one huge world canvas. Ideas are placed next to each other; transitions = pan + zoom (≈1–1.5 s, ease-in-out) to the next area while the old area slides off. Periodic **zoom-out** to show previous areas small & dimmed (recap), then dive back in |
| Drift | even on "holds" the canvas is rarely 100 % still: slow pan/zoom (≈2–4 % over a sentence) |

## 2. Palette (sampled pixels)
| Role | Hex |
|---|---|
| Background | `#101116` |
| Panel / tile / card fill | `#1b1f25` |
| Panel border | `#2c3139` (hi `#393d45`) |
| Primary text | `#f4f4f5` (bold white) |
| Muted label | `#8d939c` |
| Blue label (actors: "AI agent", "borrow checker") | `#7cc4ee` |
| Gold (numbers, highlighted memory, years, pivot) | `#f0b54a`; gold cell fill `#3b3223`, border `#c9a14a` |
| Red (errors, X, bad charts, "lỗi bộ nhớ") | `#e5575f`; fill `#4a1c20` |
| Orange connector wires | `#d9774a` (≈2.5 px, smooth cubic curves) |
| Green (OK, flat latency, open gate lights) | `#86d07a` |
| Brick / illustration rust | `#b65a3a` / `#c96a4a`; outline of illustrations `#2a1d1d` |

## 3. Typography
* **Be Vietnam Pro** Bold/ExtraBold for all labels (full Vietnamese diacritics). Sizes on screen: 30–40 px for labels, 64–120 px for hero numbers (`70%`, `2006`).
* **JetBrains Mono** for code, cells, error pills, tokens.
* From the 04/12 videos: emphasis titles mix bold sans with *italic serif* in gold (`Nhanh gấp *62.806 lần*`) → `C.title()` (Lora Italic).
* Text is **bare** (no boxes), 1–4 words, appears exactly when the narrator says it. Never sentences on screen. No burned-in subtitles.

## 4. Visual vocabulary (what objects look like)
1. **Real brand logos** in dark rounded tiles (Rust, C, C++, Python, JS, TS, Go, Java, C#, Linux, Windows, Discord, Cloudflare, Microsoft, Google…). Logos are the "nouns".
2. **Flat outlined illustrations** (thick dark-brown outline, warm muted fills): developer bust with glasses (orange jacket), engineer with hard hat, janitor with broom, hooded hacker, F1 car, brick wall, cardboard box, magnifier, pencil, coins, calendar, documents with pie chart. Same character reused all video (= cast). Library: `engine/assets/characters/`.
3. **Line icons** in tiles: gauge (speed), shield-check (safety), RAM stick, server rack, terminal, globe.
4. **System diagrams built from primitives**: CPU chip with gold pins (holds a logo), memory cell rows (numbers in JetBrains Mono, gold = live, dashed = freed, red = corrupt), list cards with skeleton lines + gold pills, code windows (traffic-light bar, real code), rustc error panels (red border, yellow/green highlight boxes), latency chart panels ("độ trễ", red spikes vs flat green), waffle grids for %, resource block bars (CPU ▮▮▮), zones with titles ("Hệ thống", "Web", "Dữ liệu").
5. **Physical metaphor props**: balance scale (Tốc độ vs An toàn — the spine prop, returns at the end), barrier gate with Rust logo (compiler), brick wall (crash), broom (GC), packages flowing through gate (binaries), `VS` circle.
6. **Mouse cursor** (white arrow) that flies in and clicks a cell/chip to trigger an event (e.g. click cell 42 → red → `Segmentation fault`).

## 5. Motion rules
| Pattern | Measured behaviour |
|---|---|
| Appear | fade + scale from ~0.6 with small overshoot (`pop`, ~0.5 s); lists grow **one row per narrated item** (card height grows) |
| Beat density | **a new visual event every 2–4 s** (14–16 distinct ideas in the first 3 min); never a static frame > 6 s |
| Wires | draw-on along the curve (~0.8 s) from source to target; colour changes grey → orange when "connected" |
| Metaphor actions | literal: car drives (slow) then accelerates into wall, tilts, X badge pops; janitor appears above cells and cells become dashed one by one; gate arm rises (lights red→green) and a package slides through |
| Emphasis | colour change of an existing object (cell → gold/red), pulse, spotlight (others dim to 0.25) — not new boxes |
| Exit | elements are rarely deleted; the camera leaves them. Fade only when space is reused |
| Recap | zoom-out showing the trail of previous scenes small and dim, then push into the new area |

## 6. Audio
* Single male Vietnamese narrator, calm, ~223 syllables/min, clean (≈ −20.6 dBFS RMS, narrow dynamics), **0 % background music**, almost no SFX.
* **Breathing cadence (measured via `silencedetect`):** sentence pauses `0.24–0.45 s`, section pauses `0.50–0.55 s` (**never > 0.7 s dead air**).
* With edge-tts: `vi-VN-NamMinhNeural`, `rate: "+0%"`, `scripts/tts.py` automatically trims Edge-TTS's built-in ~1 s dead air (`trim_silence`) and shifts word timestamps to match, then applies loudnorm −16 LUFS.

## 7. Script / structure (Rust video, 3 511 syllables)
| Part | Share | Job |
|---|---|---|
| Hook + paradox | ~7 % | phenomenon everyone sees → "điều trớ trêu là…" |
| Problem frame + mechanism + evidence | ~43 % | classic trade-off, how the thing works, named real-world evidence (Microsoft/Google 70 %, Cloudflare Pingora −70 % CPU, Discord latency) |
| Counter / pain | ~7 % | "nhưng vì sao trước đây chưa bùng nổ?" |
| Twist, numbered | ~21 % | "Có ba lý do… Thứ nhất / Thứ hai / Thứ ba" |
| Sober limits + philosophy close | ~21 % | "Dĩ nhiên… sự tỉnh táo trong kỹ thuật…", then lift to human value; callback to the opening prop |

---

## 8. Channel Evolution — Gen 1 (Rust) vs Gen 2 (Python · Linus · Load Balancer · Docker 12/2026)

Studied 5 full videos + 10 thumbnails across `@datphuongnam0205`:
* **Gen 1 (`theme: 'grid'`, Rust `P3MHiFP52rY` — 131k views):** Flat `#101116` + 108 px square line grid, warm flat outlined characters, no drop shadows.
* **Gen 2 (`theme: 'spotlight'`, Python `houTGRc7c4s` 52k, Linus `76WvaF5_Lb8` 5.8k, Load Balancer `c4i_mrJ4NsE` 2.1k, Docker `_2nsmCCPqmM` Dec 2026):**
  1. **Ambient radial spotlight + dot grid:** Deep navy glow behind center (`#161d2b` → `#090b10`) + faint dot grid + soft elevation shadows (`0 14px 36px rgba(0,0,0,.48)`).
  2. **Rack-focus blur transitions:** Outgoing or background layers blur softly (`blur: 8, opacity: 0.35`) while the new subject enters sharp (seen in Docker `04:46`, `07:42` and Load Balancer `04:46`).
  3. **Concept Badge Cards (`C.concept`):** Bold white technical term + italic coral/orange Lora serif Vietnamese translation (`Namespace` / *không gian tên*, `Round Robin` / *xoay vòng*, `Layer 4` / *tầng giao vận*).
  4. **Code focus bands (`C.code` `highlight` & `bracket`):** Translucent blue line tint + glowing left vertical bar to guide the eye inside long `Dockerfile` / `compose.yaml` files.
  5. **Stacked architecture layers (`C.layerStack`):** Horizontal dark bars with colored left border + right-aligned metric (`16.4kB`, `157MB`, `Shared`).
  6. **Data & bio primitives:** Horizontal benchmark bar charts (`C.barChart`), terminal typing boxes (`C.terminal`), server CPU/RAM/Disk meters (`C.meters`), 4-item summary checklists (`C.checklist`), gold date pills (`C.datePill`), and real-person circular portraits with gold ring + CC-BY-SA credit (`C.portrait`).

## 9. Thumbnail Formula (measured across 10 channel thumbnails — see `frames/thumbs_sheet.jpg`)
* **Layout (9/10 dark videos):** 50/50 split — **Left:** 2–4 lines bold sans-serif (white + 1–2 subject accent colors, optional colored bar or italic serif hook line, max 6–9 words). **Right:** 1 clean vector diagram inside a subtle dark rounded frame with soft radial glow behind it, reusing the **exact same assets** from the video.
* **Resolution:** `1280×720` (`thumb.html` → `python scripts/render.py thumb <project>`).


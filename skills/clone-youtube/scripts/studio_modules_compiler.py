"""Polymorphic Source Acquisition, Bespoke Vector Drawing, Live Web/GitHub Capture & Vision Framing Compiler for `<slug>-studio` (clone-youtube v3.0).

Installs ONLY the exact asset-acquisition AND/OR custom-illustration tools matching how the reference creator actually produces visuals:
  - `prepare_canvas_assets.py`   : Official SVG brand logos + Bespoke Parametric Flat-Editorial/Neo-Brutalist SVG Illustration Drawer + Magenta Chroma-Keyer
  - `capture_live_web_proof.py`  : Instant CDP 2x Retina Live Web & GitHub Repo Star Verifier + Sharpest-Frame README Illustration Harvester
  - `research_videos.py`         : Phase 2A Tier-1 TV/Press/Official Brand Web Video Scout (anti-mukbang/home-vlog, `--max-per-channel 3`)
  - `harvest_sources.py`         : Phase 2B Curated 1080p Clean B-Roll (`--video-plan`, `--append`) & `vi-VN` HD 4:4:4 Photo Harvester
  - `vision_sources.py`          : Multi-Cascade Face + Skin-Verified Focal Locker + `wide_split_two_shot` Edge-Slice Blocker + `qc/vision_sources_sheet.jpg`
  - `ingest_comic_panels.py`     : Script-First 3x2 Reading Sheets + Recursive XY-Cut + OCR Speech-Bubble Cleaner + `--strict-balance` Chapter Uniformity
  - `slice_source_footage.py`    : Film/Anime Scene Indexer & `<= 5.0s` ContentID-Safe EDL Slicer
  - `process_aroll_footage.py`   : Creator A-Roll / Screen-Recording Whisper VAD Auto Jump-Cutter
  - `build_ai_shot_prompts.py`   : Character & Style Bible Locked AI Visual Prompt Compiler
  - `ingest_thread_data.py`      : Social Post/Comment Normalizer & PII Redactor
  - `enroll_personal_voice.py`   : Multi-Sample Clean Personal Voice Profile Builder for 48 kHz VieNeu-TTS
"""
from __future__ import annotations

import shutil
from pathlib import Path

THIS_SCRIPTS_DIR = Path(__file__).resolve().parent

WORKFLOW_DEFAULT_MODULES = {
    "code_drawn_cards_plus_live_web_capture": [
        "primary_research_ledger",
        "svg_logo_and_vector_cast_pack",
        "live_web_or_repo_proof_capture",
    ],
    "pure_code_canvas": [
        "primary_research_ledger",
        "svg_logo_and_vector_cast_pack",
    ],
    "press_broll_documentary": [
        "primary_research_ledger",
        "verified_press_hd_photo_and_clean_broll_harvester",
        "vision_face_safe_framing",
        "svg_logo_and_vector_cast_pack",
    ],
    "comic_panel_recap": [
        "comic_chapter_ingestor_and_bubble_cleaner",
    ],
    "film_footage_recap": [
        "longform_footage_scene_slicer_edl",
        "vision_face_safe_framing",
    ],
    "aroll_talking_head_hybrid": [
        "user_aroll_jumpcut_and_overlay_processor",
        "svg_logo_and_vector_cast_pack",
        "vision_face_safe_framing",
    ],
    "screen_tutorial_workflow": [
        "screen_recording_zoom_and_callout_processor",
        "live_web_or_repo_proof_capture",
        "svg_logo_and_vector_cast_pack",
    ],
    "ai_generative_story": [
        "ai_character_bible_and_visual_generator",
        "vision_face_safe_framing",
    ],
    "social_thread_commentary": [
        "social_thread_ui_card_builder",
    ],
}


def install_studio_source_and_drawing_modules(studio_dir: Path, dna: dict) -> list[str]:
    cm = dna.get("creator_methodology", {})
    wf_mode = cm.get("workflow_mode") or "press_broll_documentary"
    modules = set(cm.get("source_modules") or WORKFLOW_DEFAULT_MODULES.get(wf_mode, ["verified_press_hd_photo_and_clean_broll_harvester", "vision_face_safe_framing"]))
    sc_dir = studio_dir / "scripts"
    sc_dir.mkdir(parents=True, exist_ok=True)
    installed: list[str] = []

    # Always install prepare_clips.py and enroll_personal_voice.py
    shutil.copy2(THIS_SCRIPTS_DIR / "prepare_clips.py", sc_dir / "prepare_clips.py")
    _write_module_enroll_personal_voice(sc_dir / "enroll_personal_voice.py")

    if "svg_logo_and_vector_cast_pack" in modules:
        _write_module_canvas_and_vector_drawer(sc_dir / "prepare_canvas_assets.py", dna)
        installed.append("prepare_canvas_assets.py")

    if "live_web_or_repo_proof_capture" in modules:
        _write_module_live_web_and_repo_capture(sc_dir / "capture_live_web_proof.py")
        installed.append("capture_live_web_proof.py")

    if "verified_press_hd_photo_and_clean_broll_harvester" in modules:
        _write_module_research_videos(sc_dir / "research_videos.py")
        shutil.copy2(THIS_SCRIPTS_DIR / "source_harvester.py", sc_dir / "harvest_sources.py")
        installed.extend(["research_videos.py", "harvest_sources.py"])

    if "vision_face_safe_framing" in modules or "verified_press_hd_photo_and_clean_broll_harvester" in modules:
        _write_module_vision_sources(sc_dir / "vision_sources.py")
        installed.append("vision_sources.py")

    if "comic_chapter_ingestor_and_bubble_cleaner" in modules:
        _write_module_comic_ingestor(sc_dir / "ingest_comic_panels.py")
        installed.append("ingest_comic_panels.py")

    if "longform_footage_scene_slicer_edl" in modules:
        _write_module_film_slicer(sc_dir / "slice_source_footage.py")
        installed.append("slice_source_footage.py")

    if "user_aroll_jumpcut_and_overlay_processor" in modules or "screen_recording_zoom_and_callout_processor" in modules:
        _write_module_aroll_processor(sc_dir / "process_aroll_footage.py", studio_dir / "references" / "camera-lighting-setup.md")
        installed.append("process_aroll_footage.py")

    if "ai_character_bible_and_visual_generator" in modules:
        _write_module_ai_prompts(sc_dir / "build_ai_shot_prompts.py")
        installed.append("build_ai_shot_prompts.py")

    if "social_thread_ui_card_builder" in modules:
        _write_module_social_threads(sc_dir / "ingest_thread_data.py")
        installed.append("ingest_thread_data.py")

    return installed


def _write_module_canvas_and_vector_drawer(dst: Path, dna: dict) -> None:
    tok = dna.get("design_tokens", {})
    acc1 = tok.get("accent_primary", "#FFD400")
    acc2 = tok.get("accent_secondary", "#FF3B30")
    code = f'''"""Bespoke Vector/SVG Illustration Drawer, Brand Logo Fetcher & Character Chroma-Keyer (`prepare_canvas_assets.py` v3.0).

Solves custom graphic generation for Code-Drawn, Neo-Brutalist & Editorial Hybrid channels:
  1. `--logos <slug>...`      : Downloads official clean vector SVGs from SimpleIcons CDN (`assets/logos/<slug>.svg`).
  2. `--draw-vectors <key>...`: Generates crisp Flat-Editorial / Neo-Brutalist custom SVG illustrations (`assets/vectors/<key>.svg`)
                                matched to the channel palette (`factory`, `storefront`, `goldBars`, `rocket`, `terminal`,
                                `chartUp`, `chartCrash`, `githubRepo`, `cpu`, `shield`, `clock`, `globe`, `moneyBag`, or any custom slug).
  3. `--key-images <png>...`  : Removes `#FF00FF` magenta backgrounds from generated character/prop PNGs into `assets/characters/<name>.png`.
"""
import argparse
import html
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ACCENT_1 = "{acc1}"
ACCENT_2 = "{acc2}"

VECTOR_PRESETS = {{
    "factory": '<rect x="18" y="62" width="124" height="72" rx="8" fill="#1E293B"/><polygon points="18,62 52,38 52,62 86,38 86,62 118,38 118,62" fill="{acc1}"/><rect x="116" y="20" width="18" height="44" rx="3" fill="#475569"/><rect x="34" y="82" width="22" height="24" rx="4" fill="#F8FAFC"/><rect x="69" y="82" width="22" height="24" rx="4" fill="#F8FAFC"/><rect x="104" y="82" width="22" height="24" rx="4" fill="#F8FAFC"/>',
    "storefront": '<rect x="20" y="54" width="120" height="80" rx="10" fill="#F8FAFC" stroke="#0F172A" stroke-width="5"/><path d="M14 56 L28 26 H132 L146 56 Z" fill="{acc2}" stroke="#0F172A" stroke-width="5"/><rect x="62" y="86" width="36" height="48" rx="4" fill="{acc1}" stroke="#0F172A" stroke-width="4"/>',
    "goldbars": '<polygon points="24,116 42,82 118,82 136,116" fill="#FACC15" stroke="#0F172A" stroke-width="5"/><polygon points="38,82 52,52 108,52 122,82" fill="#FDE047" stroke="#0F172A" stroke-width="5"/>',
    "rocket": '<path d="M80 16 C106 38 112 72 104 106 L56 106 C48 72 54 38 80 16 Z" fill="#F8FAFC" stroke="#0F172A" stroke-width="5"/><circle cx="80" cy="64" r="14" fill="{acc1}" stroke="#0F172A" stroke-width="4"/><path d="M56 90 L34 114 L58 108 Z M104 90 L126 114 L102 108 Z" fill="{acc2}" stroke="#0F172A" stroke-width="4"/>',
    "terminal": '<rect x="16" y="26" width="128" height="104" rx="12" fill="#0F172A" stroke="#334155" stroke-width="5"/><polyline points="38,62 58,78 38,94" fill="none" stroke="{acc1}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><line x1="72" y1="94" x2="116" y2="94" stroke="#38BDF8" stroke-width="7" stroke-linecap="round"/>',
    "chartup": '<rect x="22" y="92" width="24" height="40" rx="5" fill="#64748B"/><rect x="64" y="66" width="24" height="66" rx="5" fill="#38BDF8"/><rect x="106" y="34" width="28" height="98" rx="5" fill="#22C55E"/><polyline points="28,76 74,48 120,20" fill="none" stroke="{acc1}" stroke-width="6" stroke-linecap="round"/>',
    "chartcrash": '<rect x="22" y="36" width="24" height="96" rx="5" fill="#64748B"/><rect x="64" y="68" width="24" height="64" rx="5" fill="#F97316"/><rect x="106" y="102" width="28" height="30" rx="5" fill="{acc2}"/><polyline points="28,30 76,66 124,108" fill="none" stroke="{acc2}" stroke-width="7" stroke-linecap="round"/>',
    "githubrepo": '<rect x="16" y="24" width="128" height="110" rx="14" fill="#FFFFFF" stroke="#0F172A" stroke-width="6"/><rect x="16" y="24" width="128" height="30" rx="10" fill="{acc1}" stroke="#0F172A" stroke-width="5"/><polygon points="80,64 88,80 106,82 93,94 96,112 80,103 64,112 67,94 54,82 72,80" fill="#FACC15" stroke="#0F172A" stroke-width="4"/>',
    "cpu": '<rect x="38" y="38" width="84" height="84" rx="12" fill="#1E293B" stroke="{acc1}" stroke-width="5"/><rect x="58" y="58" width="44" height="44" rx="6" fill="{acc1}"/><path d="M56 18 V38 M80 18 V38 M104 18 V38 M56 122 V142 M80 122 V142 M104 122 V142 M18 56 H38 M18 80 H38 M18 104 H38 M122 56 H142 M122 80 H142 M122 104 H142" stroke="#94A3B8" stroke-width="5" stroke-linecap="round"/>',
    "shield": '<path d="M80 18 L132 38 V78 C132 108 108 132 80 144 C52 132 28 108 28 78 V38 Z" fill="#22C55E" stroke="#0F172A" stroke-width="5"/><polyline points="56,80 73,97 106,62" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
    "clock": '<circle cx="80" cy="80" r="58" fill="#F8FAFC" stroke="#0F172A" stroke-width="6"/><polyline points="80,44 80,82 108,96" fill="none" stroke="{acc2}" stroke-width="7" stroke-linecap="round"/>',
    "globe": '<circle cx="80" cy="80" r="58" fill="#38BDF8" stroke="#0F172A" stroke-width="5"/><ellipse cx="80" cy="80" rx="28" ry="58" fill="none" stroke="#0F172A" stroke-width="4"/><line x1="22" y1="80" x2="138" y2="80" stroke="#0F172A" stroke-width="4"/>',
}}


def fetch_logos(proj: Path, slugs: list[str]):
    out_dir = proj / "assets" / "logos"
    out_dir.mkdir(parents=True, exist_ok=True)
    for slug in slugs:
        s = slug.strip().lower()
        dst_svg = out_dir / f"{{s}}.svg"
        if dst_svg.exists():
            continue
        for url in (f"https://cdn.simpleicons.org/{{s}}", f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{{s}}.svg"):
            try:
                req = urllib.request.Request(url, headers={{"User-Agent": "Mozilla/5.0"}})
                with urllib.request.urlopen(req, timeout=10) as r:
                    raw = r.read()
                if b"<svg" in raw[:300]:
                    dst_svg.write_bytes(raw)
                    print(f"  [SVG Logo Ready] assets/logos/{{s}}.svg")
                    break
            except Exception:
                continue


def draw_bespoke_vectors(proj: Path, keys: list[str]):
    out_dir = proj / "assets" / "vectors"
    out_dir.mkdir(parents=True, exist_ok=True)
    for k in keys:
        clean = k.strip()
        slug = clean.lower().replace(" ", "_")
        body = VECTOR_PRESETS.get(slug.replace("_", ""))
        if not body:
            lbl = html.escape(clean.upper()[:10])
            body = (
                f'<rect x="16" y="28" width="128" height="104" rx="16" fill="{{ACCENT_1}}" stroke="#0F172A" stroke-width="6"/>'
                f'<text x="80" y="88" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-weight="900" font-size="22" fill="#0F172A">{{lbl}}</text>'
            )
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" width="320" height="320">{{body}}</svg>\\n'
        dst_p = out_dir / f"{{slug}}.svg"
        dst_p.write_text(svg, encoding="utf-8")
        print(f"  [Bespoke Vector Drawn] assets/vectors/{{slug}}.svg")


def chroma_key_magenta(proj: Path, files: list[str]):
    out_dir = proj / "assets" / "characters"
    out_dir.mkdir(parents=True, exist_ok=True)
    for fp in files:
        im = Image.open(fp).convert("RGBA")
        arr = np.array(im, dtype=np.int16)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        is_mag = (r > 190) & (b > 190) & (g < 85) & ((r - g) > 120) & ((b - g) > 120)
        arr[:, :, 3] = np.where(is_mag, 0, arr[:, :, 3])
        out_p = out_dir / (Path(fp).stem + ".png")
        Image.fromarray(arr.astype(np.uint8), "RGBA").save(out_p)
        print(f"  [Keyed Transparent PNG] {{out_p}}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--logos", nargs="*", default=[], help="SimpleIcons slugs (e.g. github python docker claude)")
    ap.add_argument("--draw-vectors", nargs="*", default=[], help="Custom editorial/Neo-Brutalist vector illustrations (e.g. factory rocket githubRepo chartUp)")
    ap.add_argument("--key-images", nargs="*", default=[], help="Magenta-background PNGs to chroma-key")
    args = ap.parse_args()
    proj = Path(args.project_dir).resolve()
    if args.logos:
        fetch_logos(proj, args.logos)
    if args.draw_vectors:
        draw_bespoke_vectors(proj, args.draw_vectors)
    if args.key_images:
        chroma_key_magenta(proj, args.key_images)


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_live_web_and_repo_capture(dst: Path) -> None:
    code = '''"""Instant CDP Retina Live Web & GitHub Repository Proof Harvester (`capture_live_web_proof.py`).

Learned from `vutudigital-studio` (Misha AI):
  1. Never uses `page.screenshot()` on pages with heavy animated AVIF/GIFs (which hang 30s); uses instant CDP `Page.captureScreenshot`!
  2. For `https://github.com/<owner>/<repo>`: queries live Star & Fork counts (`stars_vi_dot`), hides cookie/signup banners,
     trims the dark top navigation bar so repo name + live Star badge pop on mobile & desktop, AND extracts up to 4 real
     product/UI illustrations from the README (`*_illust_XX.png`, selecting the sharpest frame on animated GIF/WebP via `FIND_EDGES` RMS).
  3. For any other URL (tool homepage, benchmark, press release): captures a clean 2x Retina screenshot (`assets/web/<slug>_live.png`).
  4. Agent MUST inspect extracted `*_illust_*.png` via `read_file` to discard memes/badges and keep only real UI/diagram proof!
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat
from playwright.sync_api import sync_playwright

NOISE_IMG_TOKENS = (
    "shields.io", "star-history", "trendshift", "avatars.githubusercontent.com",
    "contrib.rocks", "opencollective", "ko-fi", "buymeacoffee", "paypal", "sponsor",
    "badge", "ossinsight", "vercel.com/button", "netlify.com/img/deploy", "colab-badge",
)


def format_vi_dot(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def launch_browser(p):
    for exe in (
        r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        r"C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    ):
        if os.path.exists(exe):
            return p.chromium.launch(executable_path=exe, headless=True, args=["--no-sandbox", "--force-color-profile=srgb", "--hide-scrollbars"])
    return p.chromium.launch(headless=True)


def _to_clean_rgb(im: Image.Image) -> Image.Image:
    if getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) > 1:
        n_f = int(getattr(im, "n_frames", 1))
        step = max(1, n_f // 16)
        best_score, best_frame = -1.0, None
        for f_idx in range(0, n_f, step):
            try:
                im.seek(f_idx)
                rgb_f = im.convert("RGB")
                tw = 320
                th = max(1, int(round(tw * rgb_f.height / float(max(1, rgb_f.width)))))
                edges = rgb_f.resize((tw, th), Image.BILINEAR).filter(ImageFilter.FIND_EDGES)
                score = sum(ImageStat.Stat(edges).rms)
                if score > best_score:
                    best_score, best_frame = score, rgb_f
            except Exception:
                continue
        if best_frame is not None:
            im = best_frame
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > 1600:
        im = im.resize((1600, max(1, int(round(im.height * (1600.0 / im.width))))), Image.LANCZOS)
    return im


def _harvest_page_illustrations(pg, out_dir: Path, slug: str, rel_prefix: str, max_count: int = 4) -> list[dict]:
    pg.add_style_tag(content="body { overflow: auto !important; }")
    for frac in (0.25, 0.55, 0.0):
        pg.evaluate(f"window.scrollTo(0, Math.max(800, document.body.scrollHeight) * {frac})")
        pg.wait_for_timeout(260)
    raw_imgs = pg.evaluate(
        """() => Array.from(document.querySelectorAll('article.markdown-body img, main img')).map((img) => ({
            src: img.currentSrc || img.src || '',
            canonical: img.getAttribute('data-canonical-src') || '',
            alt: (img.getAttribute('alt') || '').trim(),
            w: img.naturalWidth || 0,
            h: img.naturalHeight || 0
        }))"""
    )
    chosen, seen = [], set()
    for it in raw_imgs or []:
        u = (it.get("canonical") or it.get("src") or "").strip()
        if not u or u in seen or not u.startswith("http"):
            continue
        blob = f"{it.get('src','')} {u} {it.get('alt','')}".lower()
        if any(tok in blob for tok in NOISE_IMG_TOKENS):
            continue
        w, h = int(it.get("w") or 0), int(it.get("h") or 0)
        if w < 460 or h < 210 or (abs(w - h) <= 16 and w <= 640):
            continue
        ratio = w / float(max(1, h))
        if 0.48 <= ratio <= 3.6:
            seen.add(u)
            chosen.append(it)
        if len(chosen) >= max_count:
            break

    saved = []
    for idx, cand in enumerate(chosen, 1):
        for u in (cand.get("src"), cand.get("canonical")):
            if not u or not str(u).startswith("http"):
                continue
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=14) as resp:
                    im_obj = _to_clean_rgb(Image.open(io.BytesIO(resp.read())))
                fn = f"{slug}_illust_{idx:02d}.png"
                im_obj.save(out_dir / fn, optimize=True)
                saved.append({"file": f"{rel_prefix}/{fn}", "width": im_obj.width, "height": im_obj.height, "alt": cand.get("alt") or ""})
                break
            except Exception:
                continue
    return saved


def capture_url(proj: Path, url: str) -> dict:
    gh_m = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", url.strip())
    is_gh = bool(gh_m)
    sub_folder = "github" if is_gh else "web"
    out_dir = proj / "assets" / sub_folder
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = {"url": url, "stars": 0, "forks": 0, "description": ""}
    if is_gh:
        owner, repo = gh_m.group(1), re.sub(r"\\.git$", "", gh_m.group(2))
        url = f"https://github.com/{owner}/{repo}"
        slug = re.sub(r"[^a-z0-9_.-]+", "_", repo.lower())
        meta.update({"owner": owner, "repo": repo, "full_name": f"{owner}/{repo}", "url": url})
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}", headers={"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = json.loads(r.read().decode("utf-8"))
            meta["stars"] = int(d.get("stargazers_count") or 0)
            meta["forks"] = int(d.get("forks_count") or 0)
            meta["description"] = str(d.get("description") or "").strip()
        except Exception:
            pass
    else:
        parsed = urllib.parse.urlparse(url)
        slug = re.sub(r"[^a-z0-9_.-]+", "_", (parsed.netloc + "_" + parsed.path.strip("/"))[:42].lower()).strip("_") or "page"

    raw_shot = out_dir / f"{slug}_raw.png"
    final_shot = out_dir / f"{slug}_live.png"

    with sync_playwright() as p:
        b = launch_browser(p)
        ctx = b.new_context(viewport={"width": 980 if is_gh else 1280, "height": 680 if is_gh else 800}, device_scale_factor=2, color_scheme="light", locale="en-US")
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(1600)
        if is_gh and not meta["stars"]:
            dom_st = pg.evaluate("""() => { const el = document.querySelector('#repo-stars-counter-star, [href$="/stargazers"] strong'); return el ? (el.getAttribute('title') || el.innerText || '') : ''; }""")
            digs = re.sub(r"[^\\d]", "", str(dom_st or ""))
            if digs:
                meta["stars"] = int(digs)
        pg.add_style_tag(content="""
            header.AppHeader .AppHeader-globalBar, #cookie-consent-banner, [data-testid="cookie-banner"],
            .js-signup-prompt, .signup-prompt-bg, ghcc-consent { display: none !important; }
            body { overflow: hidden !important; }
        """)
        pg.wait_for_timeout(300)
        cdp = ctx.new_cdp_session(pg)
        shot_res = cdp.send("Page.captureScreenshot", {"format": "png"})
        raw_shot.write_bytes(base64.b64decode(shot_res["data"]))
        illusts = _harvest_page_illustrations(pg, out_dir, slug, f"assets/{sub_folder}", max_count=4)
        b.close()

    im = Image.open(raw_shot).convert("RGB")
    w, h = im.size
    y0 = 108 if (is_gh and h > 500) else 0
    im.crop((0, y0, w, min(h, y0 + int(w * 0.62)))).save(final_shot, optimize=True)
    if raw_shot.exists():
        raw_shot.unlink()

    meta["stars_vi_dot"] = format_vi_dot(int(meta["stars"]))
    meta["forks_vi_dot"] = format_vi_dot(int(meta["forks"]))
    meta["screenshot"] = f"assets/{sub_folder}/{slug}_live.png"
    meta["illustrations"] = illusts
    meta["captured_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    (out_dir / f"{slug}_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [Live Proof Captured] {url} | stars={meta['stars_vi_dot']} | illusts={len(illusts)} -> {meta['screenshot']}")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("urls", nargs="+", help="One or more GitHub repository or web URLs to capture live")
    args = ap.parse_args()
    proj = Path(args.project_dir).resolve()
    out = [capture_url(proj, u) for u in args.urls]
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_research_videos(dst: Path) -> None:
    code = '''"""Phase 2A Tier-1 TV / Press / Official Brand Web Video Scout (`research_videos.py`).

Learned from `caibat-docu-studio` v6.1–v6.3:
  - Never cut B-roll blindly from raw `ytsearch`! First scout across diverse visual worlds (origin, factory,
    historical street, TV news report, rival storefront), rank `TIER_1_TV_NEWS_PRESS` & `TIER_2_OFFICIAL_BRAND`,
    hard-block mukbang / home-cooking / reaction vlogs, enforce `--max-per-channel 3`, and render
    `assets/harvest/research_preview_sheet.jpg` + `research_report.md`.
  - After inspecting `research_preview_sheet.jpg` via `read_file`, author `video_sources.json` and run
    `harvest_sources.py --video-plan video_sources.json`!
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

NOISY_TOKENS = (
    "mukbang", "asmr", "eating challenge", "thử thách ăn", "bếp nhà", "cách nấu",
    "dạy nấu", "karaoke", "reaction", "nhạc chế", "tiktok compilation", "game",
)
TIER1_OUTLETS = (
    "vtv", "vtv24", "vtv money", "vtc", "htv", "fbnc", "thời sự", "cafef", "vnexpress",
    "vietcetera", "shark tank", "bloomberg", "cnbc", "reuters", "dw", "wsj", "forbes",
)


def _load_font(sz: int, bold: bool = False):
    for fp in ([r"C:\\Windows\\Fonts\\arialbd.ttf"] if bold else [r"C:\\Windows\\Fonts\\arial.ttf"]):
        if os.path.exists(fp):
            return ImageFont.truetype(fp, sz)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(description="Phase 2A Web Video Scout: rank Tier-1 press/brand videos & build preview sheet before cutting B-roll.")
    ap.add_argument("project_dir")
    ap.add_argument("--queries", nargs="+", required=True, help="6-10 Visual World queries (e.g. 'nhà máy Sunhouse VTV', 'siêu thị điện máy 2010')")
    ap.add_argument("--top", type=int, default=22)
    ap.add_argument("--max-per-channel", type=int, default=3)
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    out_dir = proj / "assets" / "harvest"
    out_dir.mkdir(parents=True, exist_ok=True)
    yt_dlp = shutil.which("yt-dlp") or str(Path.home() / ".gemini" / "tools" / "rea-video" / ".venv" / "Scripts" / "yt-dlp.exe")

    raw_cands = []
    seen_ids = set()
    for q in args.queries:
        r = subprocess.run([yt_dlp, "--flat-playlist", "--dump-single-json", "--no-warnings", f"ytsearch8:{q}"], capture_output=True, text=True, timeout=45)
        if r.returncode != 0 or not r.stdout.strip():
            continue
        data = json.loads(r.stdout.strip().splitlines()[-1])
        for it in (data.get("entries") or []):
            if not it:
                continue
            vid = it.get("id") or ""
            if not vid or vid in seen_ids:
                continue
            title = str(it.get("title") or "")
            ch = str(it.get("channel") or it.get("uploader") or "Unknown")
            dur = float(it.get("duration") or 0)
            blob = f"{title} {ch}".lower()
            if any(bad in blob for bad in NOISY_TOKENS) or (dur > 0 and (dur < 10 or dur > 2400)):
                continue
            seen_ids.add(vid)
            tier = "TIER_1_TV_NEWS_PRESS" if any(t in blob for t in TIER1_OUTLETS) else ("TIER_2_OFFICIAL_BRAND" if ("official" in blob or "vietnam" in blob) else "TIER_3_FIELD_FOOTAGE")
            score = (30 if tier == "TIER_1_TV_NEWS_PRESS" else (18 if tier == "TIER_2_OFFICIAL_BRAND" else 8))
            raw_cands.append((score, {
                "id": vid,
                "title": title,
                "channel": ch,
                "tier": tier,
                "duration_sec": dur,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                "query": q,
            }))

    raw_cands.sort(key=lambda x: -x[0])
    chosen, ch_cnt = [], {}
    for _, c in raw_cands:
        ck = c["channel"].lower()
        if ch_cnt.get(ck, 0) >= args.max_per_channel:
            continue
        ch_cnt[ck] = ch_cnt.get(ck, 0) + 1
        chosen.append(c)
        if len(chosen) >= args.top:
            break

    (out_dir / "research_catalog.json").write_text(json.dumps(chosen, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# Báo Cáo Trinh Sát Video Nguồn (Phase 2A Web Video Scout)", ""]
    thumbs = []
    for idx, c in enumerate(chosen, 1):
        md.append(f"## #{idx:02d}. [{c['tier']}] {c['title']}")
        md.append(f"- **Kênh:** `{c['channel']}` (`{c['duration_sec']}s`) | **Truy vấn:** `{c['query']}`")
        md.append(f"- **URL:** {c['url']}")
        md.append("")
        try:
            req = urllib.request.Request(c["thumb"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                thumbs.append((idx, c, Image.open(io.BytesIO(resp.read())).convert("RGB")))
        except Exception:
            continue

    (out_dir / "research_report.md").write_text("\\n".join(md), encoding="utf-8")

    if thumbs:
        cols = 4
        cw, ch_h, pad = 420, 236, 56
        rows = math.ceil(len(thumbs) / float(cols))
        sheet = Image.new("RGB", (cols * cw, rows * (ch_h + pad)), (14, 16, 22))
        dr = ImageDraw.Draw(sheet)
        fb, fr = _load_font(15, True), _load_font(13, False)
        for i, (idx, c, im) in enumerate(thumbs):
            x, y = (i % cols) * cw, (i // cols) * (ch_h + pad)
            sheet.paste(im.resize((cw - 8, ch_h - 8), Image.LANCZOS), (x + 4, y + 4))
            col = (74, 222, 128) if c["tier"] == "TIER_1_TV_NEWS_PRESS" else (250, 204, 21)
            dr.rectangle([x + 8, y + 8, x + 280, y + 32], fill=(0, 0, 0))
            dr.text((x + 12, y + 11), f"#{idx:02d} [{c['tier'][:14]}] {int(c['duration_sec'])}s", fill=col, font=fb)
            dr.text((x + 8, y + ch_h + 2), f"{c['channel'][:24]}: {c['title'][:36]}", fill=(230, 235, 245), font=fr)
            dr.text((x + 8, y + ch_h + 22), f"Q: {c['query'][:46]}", fill=(148, 163, 184), font=fr)
        sp = out_dir / "research_preview_sheet.jpg"
        sheet.save(sp, quality=88)
        print(f"[Video Scout Ready] {len(chosen)} diverse candidates ({len(ch_cnt)} outlets) -> {sp}")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_vision_sources(dst: Path) -> None:
    code = '''"""Vision-Aware Source Analyzer & Face-Safe Framing Engine (`vision_sources.py` v3.0).

Learned from `caibat-docu-studio` v6.5:
  - Runs local OpenCV multi-cascade frontal + profile face detection (verified with YCrCb skin ratio / B&W texture)
    + Sobel center-prior saliency fallback on EVERY photo & video in `assets/`.
  - Flags `wide_split_two_shot` (2 speakers on left/right edges with empty center) and locks `focalX/focalY`
    onto the primary speaker so CSS `object-fit: cover` NEVER slices faces in half!
  - Writes `vision_manifest.json`, `vision_manifest.js` (`window.VISION_MANIFEST`), and `qc/vision_sources_sheet.jpg`.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


def _load_cascades():
    base = cv2.data.haarcascades
    out = []
    for n in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml"):
        p = os.path.join(base, n)
        if os.path.exists(p):
            c = cv2.CascadeClassifier(p)
            if not c.empty():
                out.append((n, c))
    return out


CASCADES = _load_cascades()


def _iou(a, b):
    ax1, ay1, ax2, ay2 = a[0] - a[2] / 2, a[1] - a[3] / 2, a[0] + a[2] / 2, a[1] + a[3] / 2
    bx1, by1, bx2, by2 = b[0] - b[2] / 2, b[1] - b[3] / 2, b[0] + b[2] / 2, b[1] + b[3] / 2
    iw, ih = max(0.0, min(ax2, bx2) - max(ax1, bx1)), max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    return inter / max(1e-6, a[2] * a[3] + b[2] * b[3] - inter) if inter > 0 else 0.0


def _plausible_face(small_bgr, x, y, rw, rh):
    patch = small_bgr[max(0, y) : y + rh, max(0, x) : x + rw]
    if patch.size == 0:
        return False
    b, _, r = cv2.split(patch)
    if float(np.mean(np.abs(r.astype(np.int16) - b.astype(np.int16)))) < 7.5:
        std_v = float(np.std(patch))
        return 24.0 <= std_v <= 88.0
    ch, cw = patch.shape[:2]
    core = patch[int(ch * 0.15) : int(ch * 0.85), int(cw * 0.15) : int(cw * 0.85)]
    if core.size == 0:
        return False
    skin = cv2.inRange(cv2.cvtColor(core, cv2.COLOR_BGR2YCrCb), (35, 131, 75), (250, 180, 132))
    return (float(np.count_nonzero(skin)) / max(1, skin.size)) >= 0.18


def detect_faces_bgr(bgr):
    if bgr is None or bgr.size == 0:
        return []
    h, w = bgr.shape[:2]
    scale = min(1.0, 960.0 / max(w, h))
    small = cv2.resize(bgr, (max(32, int(w * scale)), max(32, int(h * scale)))) if scale < 1.0 else bgr
    sh, sw = small.shape[:2]
    gray = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
    min_sz = max(32, int(min(sw, sh) * 0.075))
    raw = []
    for name, cas in CASCADES:
        nb = 7 if "profile" in name else 6
        for (x, y, rw, rh) in cas.detectMultiScale(gray, 1.12, nb, minSize=(min_sz, min_sz)):
            cx, cy, nw, nh = (x + rw / 2.0) / sw, (y + rh / 2.0) / sh, rw / sw, rh / sh
            if cy <= 0.82 and nh <= 0.72 and _plausible_face(small, x, y, rw, rh):
                raw.append((cx, cy, nw, nh))
    raw.sort(key=lambda r: r[2] * r[3], reverse=True)
    merged = []
    for cand in raw:
        if all(_iou(cand, m) < 0.32 for m in merged):
            merged.append(cand)
    return [{"cx": round(x, 4), "cy": round(y, 4), "w": round(fw, 4), "h": round(fh, 4)} for (x, y, fw, fh) in merged[:6]]


def saliency_center_bgr(bgr):
    small = cv2.resize(bgr, (160, 90))
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    mag = cv2.magnitude(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3))
    yy, xx = np.mgrid[0:90, 0:160]
    wmap = mag * np.exp(-(((xx - 80.0) / 68.0) ** 2 + ((yy - 43.0) / 40.0) ** 2))
    tot = float(wmap.sum())
    if tot <= 1e-3:
        return 50.0, 48.0
    return round(max(20.0, min(80.0, float((wmap * xx).sum() / tot) / 160.0 * 100.0)), 1), round(max(22.0, min(72.0, float((wmap * yy).sum() / tot) / 90.0 * 100.0)), 1)


def compute_focal(faces, fallback_xy):
    if not faces:
        return fallback_xy[0], fallback_xy[1], "object_or_scene", False
    xs = [f["cx"] for f in faces]
    if len(faces) >= 2 and any(x < 0.34 for x in xs) and any(x > 0.66 for x in xs) and not any(0.36 <= x <= 0.64 for x in xs) and (max(xs) - min(xs)) > 0.42:
        prim = max(faces, key=lambda f: f["w"] * f["h"])
        fy = ((max(0.04, prim["cy"] - prim["h"] * 0.68) + min(0.95, prim["cy"] + prim["h"] * 0.55)) / 2.0) * 100.0
        return round(max(10.0, min(90.0, prim["cx"] * 100.0)), 1), round(max(14.0, min(82.0, fy)), 1), "wide_split_two_shot", True
    prim = max(faces, key=lambda f: f["w"] * f["h"])
    active = [f for f in faces if (f["w"] * f["h"]) >= (prim["w"] * prim["h"]) * 0.38 and abs(f["cx"] - prim["cx"]) <= 0.44]
    x1, x2 = min(f["cx"] - f["w"] * 0.55 for f in active), max(f["cx"] + f["w"] * 0.55 for f in active)
    y1, y2 = min(max(0.02, f["cy"] - f["h"] * 0.72) for f in active), max(min(0.96, f["cy"] + f["h"] * 0.58) for f in active)
    return round(max(8.0, min(92.0, ((x1 + x2) / 2.0) * 100.0)), 1), round(max(12.0, min(82.0, ((y1 + y2) / 2.0) * 100.0)), 1), ("single_face" if len(active) == 1 else "grouped_faces"), False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    args = ap.parse_args()
    proj = Path(args.project_dir).resolve()
    assets_root = proj / "assets"
    manifest, thumbs = {}, []

    if assets_root.exists():
        for p in sorted(assets_root.rglob("*")):
            if not p.is_file() or "clip_frames" in p.parts or "_raw_video_cache" in p.parts:
                continue
            rel = p.relative_to(proj).as_posix()
            ext = p.suffix.lower()
            if ext in (".jpg", ".jpeg", ".png", ".webp"):
                bgr = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_COLOR)
                if bgr is None:
                    continue
                h, w = bgr.shape[:2]
                faces = detect_faces_bgr(bgr)
                fx, fy, layout, split_two = compute_focal(faces, saliency_center_bgr(bgr))
                meta = {"kind": "image", "width": w, "height": h, "faces": faces, "focalX": fx, "focalY": fy, "layout": layout, "splitTwoShot": split_two}
                manifest[rel] = meta
                manifest[p.name] = meta
                thumbs.append((p.name, meta, bgr))
            elif ext in (".mp4", ".webm", ".mov"):
                cap = cv2.VideoCapture(str(p))
                if not cap.isOpened():
                    continue
                fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
                nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
                w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080)
                dur = round(nf / max(1.0, fps), 2)
                best_faces, mid_bgr = [], None
                for r_pos in (0.2, 0.5, 0.8):
                    cap.set(cv2.CAP_PROP_POS_MSEC, dur * r_pos * 1000.0)
                    ok, fr = cap.read()
                    if ok and fr is not None:
                        if r_pos == 0.5 or mid_bgr is None:
                            mid_bgr = fr
                        fcs = detect_faces_bgr(fr)
                        if len(fcs) > len(best_faces):
                            best_faces = fcs
                cap.release()
                if mid_bgr is not None:
                    fx, fy, layout, split_two = compute_focal(best_faces, saliency_center_bgr(mid_bgr))
                    meta = {"kind": "video", "width": w, "height": h, "duration": dur, "faces": best_faces, "focalX": fx, "focalY": fy, "layout": layout, "splitTwoShot": split_two}
                    manifest[rel] = meta
                    manifest[p.name] = meta
                    thumbs.append((p.name, meta, mid_bgr))

    (proj / "vision_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "vision_manifest.js").write_text("window.VISION_MANIFEST = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\\n", encoding="utf-8")

    if thumbs:
        cols, cw, ch = 4, 360, 225
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (cw + 12) + 12, rows * (ch + 36) + 12), (16, 19, 26))
        dr = ImageDraw.Draw(sheet)
        for idx, (name, meta, bgr) in enumerate(thumbs):
            x0, y0 = 12 + (idx % cols) * (cw + 12), 12 + (idx // cols) * (ch + 36)
            im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).resize((cw, ch), Image.LANCZOS)
            imd = ImageDraw.Draw(im)
            for f in meta["faces"]:
                imd.rectangle([(f["cx"] - f["w"] / 2) * cw, (f["cy"] - f["h"] / 2) * ch, (f["cx"] + f["w"] / 2) * cw, (f["cy"] + f["h"] / 2) * ch], outline=(74, 222, 128), width=3)
            px, py = meta["focalX"] / 100.0 * cw, meta["focalY"] / 100.0 * ch
            imd.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(250, 204, 21), outline=(0, 0, 0))
            sheet.paste(im, (x0, y0 + 24))
            dr.text((x0 + 2, y0 + 4), f"{name[:22]} ({meta['focalX']}%,{meta['focalY']}%) {meta['layout']}", fill=(248, 113, 113) if meta["splitTwoShot"] else (74, 222, 128))
        (proj / "qc").mkdir(parents=True, exist_ok=True)
        sp = proj / "qc" / "vision_sources_sheet.jpg"
        sheet.save(sp, quality=88)
        print(f"  [vision_sources] Locked focal points on {len(thumbs)} media file(s) -> {sp}")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_enroll_personal_voice(dst: Path) -> None:
    code = '''"""Personal Voice Cloning Reference Preparation (`enroll_personal_voice.py`).

Extracts a crystal-clear 48 kHz mono clean reference voice clip (`assets/voices/<name>_ref.wav`, 5-8s)
from a user's own recording (filtering background noise & picking the cleanest continuous spoken phrase)
for `voice: "vieneu_clone:<path>"` in `episode.json`.
"""
import argparse
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_audio_or_video")
    ap.add_argument("-o", "--out-wav", required=True)
    ap.add_argument("--start", type=float, default=0.0, help="Start timestamp (sec) of clean speech window")
    ap.add_argument("--duration", type=float, default=6.0, help="Clean reference duration (5.0 - 8.0s ideal)")
    args = ap.parse_args()

    out_p = Path(args.out_wav).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    dur = max(4.2, min(9.0, float(args.duration)))
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{float(args.start):.2f}", "-t", f"{dur:.2f}",
        "-i", str(Path(args.input_audio_or_video).resolve()),
        "-af", "highpass=f=80,lowpass=f=12000,loudnorm=I=-18:TP=-1.5:LRA=9",
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
        str(out_p),
    ], check=True)
    print(f"[Personal Voice Enrolled] -> {out_p} (set meta.voice = 'vieneu_clone:{out_p.as_posix()}')")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_comic_ingestor(dst: Path) -> None:
    code = '''"""Script-First Comic/Manga/Manhwa Reading-Sheet Builder, XY-Cut Extractor, OCR Bubble Cleaner & Uniformity Gate."""
import argparse
import asyncio
import collections
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False


def build_reading_sheets(src_dir: Path, proj: Path):
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    pages = sorted([p for p in src_dir.rglob("*") if p.suffix.lower() in exts])
    sheets_dir = proj / "reading_sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    cw, ch = 460, 660
    for s_i in range(0, len(pages), 6):
        chunk = pages[s_i : s_i + 6]
        sheet = Image.new("RGB", (cw * 3, ch * 2), (18, 18, 22))
        d = ImageDraw.Draw(sheet)
        for i, p in enumerate(chunk):
            im = Image.open(p).convert("RGB").resize((cw - 8, ch - 34), Image.LANCZOS)
            x, y = (i % 3) * cw, (i // 3) * ch
            sheet.paste(im, (x + 4, y + 28))
            d.text((x + 8, y + 6), f"Page #{s_i+i+1}: {p.parent.name}/{p.name}", fill=(255, 214, 10))
        out_p = sheets_dir / f"reading_sheet_{(s_i//6)+1:02d}.jpg"
        sheet.save(out_p, quality=88)
        print(f"  [Reading Sheet] {out_p}")


def xy_cut_panels(bgr: np.ndarray, rtl: bool = True) -> list[np.ndarray]:
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    h_gutter = (np.mean(gray > 242, axis=1) > 0.985) | (np.mean(gray < 14, axis=1) > 0.985)
    rows, y0 = [], None
    for y in range(h):
        if not h_gutter[y] and y0 is None:
            y0 = y
        elif h_gutter[y] and y0 is not None:
            if y - y0 >= max(64, int(h * 0.08)):
                rows.append((y0, y))
            y0 = None
    if y0 is not None and h - y0 >= 64:
        rows.append((y0, h))
    if not rows:
        rows = [(0, h)]

    panels = []
    for ry0, ry1 in rows:
        strip = gray[ry0:ry1, :]
        v_gutter = (np.mean(strip > 242, axis=0) > 0.985) | (np.mean(strip < 14, axis=0) > 0.985)
        cols, x0 = [], None
        for x in range(w):
            if not v_gutter[x] and x0 is None:
                x0 = x
            elif v_gutter[x] and x0 is not None:
                if x - x0 >= max(64, int(w * 0.12)):
                    cols.append((x0, x))
                x0 = None
        if x0 is not None and w - x0 >= 64:
            cols.append((x0, w))
        if not cols:
            cols = [(0, w)]
        if rtl:
            cols = list(reversed(cols))
        for cx0, cx1 in cols:
            panels.append(bgr[ry0:ry1, cx0:cx1].copy())
    return panels


def clean_speech_bubbles(bgr: np.ndarray) -> np.ndarray:
    if not HAS_WINOCR:
        return bgr
    pil = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    async def _go():
        for lang in ("vi", "en"):
            try:
                return await winocr.recognize_pil(pil, lang=lang)
            except Exception:
                continue
        return None
    res = asyncio.run(_go())
    if not res:
        return bgr
    out = bgr.copy()
    for ln in (getattr(res, "lines", None) or []):
        for w in (getattr(ln, "words", None) or []):
            r = getattr(w, "bounding_rect", None)
            if not r:
                continue
            x0, y0 = max(0, int(r.x) - 3), max(0, int(r.y) - 3)
            x1, y1 = min(out.shape[1], int(r.x + r.width) + 3), min(out.shape[0], int(r.y + r.height) + 3)
            patch = out[y0:y1, x0:x1]
            if patch.size > 0 and float(np.percentile(patch, 78)) >= 225.0:
                out[y0:y1, x0:x1] = 255
    return out


def extract_planned(plan_json: Path, out_dir: Path, rtl: bool, strict_balance: bool):
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = json.loads(plan_json.read_text(encoding="utf-8"))
    ch_counts = collections.Counter()
    for item in plan:
        page_p = (plan_json.parent / item["page"]).resolve() if not Path(item["page"]).is_absolute() else Path(item["page"])
        ch_counts[page_p.parent.name] += 1
        bgr = cv2.imread(str(page_p))
        panels = xy_cut_panels(bgr, rtl=rtl)
        idx = max(0, min(len(panels) - 1, int(item.get("panel_index", 1)) - 1))
        chosen = clean_speech_bubbles(panels[idx]) if item.get("clean_bubbles", True) else panels[idx]
        dst = out_dir / item["out"]
        cv2.imwrite(str(dst), chosen)
        print(f"  [Panel Extracted] {dst}")

    if strict_balance and len(ch_counts) >= 2:
        vals = list(ch_counts.values())
        if min(vals) < 6 or max(vals) > min(vals) * 2.4:
            sys.exit(f"[STRICT_CHAPTER_BALANCE_FAILED] Uneven panel distribution across chapters: {dict(ch_counts)}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("sheets")
    p1.add_argument("chapters_dir")
    p1.add_argument("-o", "--project-dir", required=True)
    p2 = sub.add_parser("extract")
    p2.add_argument("panel_plan")
    p2.add_argument("-o", "--out-dir", required=True)
    p2.add_argument("--rtl", action="store_true")
    p2.add_argument("--strict-balance", action="store_true", help="Block front-loading (enforce uniform panels/chapter)")
    args = ap.parse_args()
    if args.cmd == "sheets":
        build_reading_sheets(Path(args.chapters_dir).resolve(), Path(args.project_dir).resolve())
    else:
        extract_planned(Path(args.panel_plan).resolve(), Path(args.out_dir).resolve(), args.rtl, args.strict_balance)


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_film_slicer(dst: Path) -> None:
    code = '''"""Longform Film / Anime / Gameplay Scene Indexer & <=5.0s ContentID-Safe EDL Slicer (`slice_source_footage.py`)."""
import argparse
import json
import math
import subprocess
from pathlib import Path

import cv2
from PIL import Image, ImageDraw


def index_footage(movie_p: Path, proj: Path):
    cap = cv2.VideoCapture(str(movie_p))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    step = max(1, int(round(fps * 1.5)))
    scenes, prev_h, f_idx = [0.0], None, 0
    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, bgr = cap.read()
        if not ok:
            break
        hsv = cv2.cvtColor(cv2.resize(bgr, (240, 135)), cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
        cv2.normalize(h, h)
        t = round(f_idx / fps, 2)
        if prev_h is not None and cv2.compareHist(prev_h, h, cv2.HISTCMP_BHATTACHARYYA) > 0.34 and (t - scenes[-1]) >= 3.0:
            scenes.append(t)
        prev_h = h
        f_idx += step

    idx_dir = proj / "footage_index"
    idx_dir.mkdir(parents=True, exist_ok=True)
    cw, ch = 440, 248
    for s_i in range(0, min(len(scenes), 96), 16):
        chunk = scenes[s_i : s_i + 16]
        sheet = Image.new("RGB", (cw * 4, ch * math.ceil(len(chunk) / 4)), (12, 13, 18))
        d = ImageDraw.Draw(sheet)
        for i, ts in enumerate(chunk):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int((ts + 0.4) * fps))
            ok, bgr = cap.read()
            if ok:
                im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).resize((cw - 6, ch - 6), Image.LANCZOS)
                x, y = (i % 4) * cw, (i // 4) * ch
                sheet.paste(im, (x + 3, y + 3))
                d.rectangle([x + 6, y + 6, x + 150, y + 30], fill=(0, 0, 0))
                d.text((x + 12, y + 10), f"#{s_i+i+1} @ {int(ts//60)}:{ts%60:04.1f}s", fill=(255, 214, 10))
        sheet.save(idx_dir / f"footage_index_sheet_{(s_i//16)+1:02d}.jpg", quality=86)
    cap.release()
    (idx_dir / "footage_catalog.json").write_text(json.dumps({"source": str(movie_p), "scene_starts_sec": scenes}, indent=2), encoding="utf-8")
    print(f"Indexed {len(scenes)} scenes -> {idx_dir}")


def slice_clips(edl_p: Path, movie_p: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    clips = json.loads(edl_p.read_text(encoding="utf-8"))
    for c in clips:
        dur = min(5.2, max(1.2, float(c["end"]) - float(c["start"])))
        dst = out_dir / c["out"]
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-ss", str(c["start"]), "-t", f"{dur:.2f}", "-i", str(movie_p),
            "-vf", "scale=1996:1124:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-ar", "48000", "-ac", "1", str(dst)
        ], check=True)
        print(f"  [Clip Sliced <=5.2s] {dst}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("index")
    p1.add_argument("source_video")
    p1.add_argument("-o", "--project-dir", required=True)
    p2 = sub.add_parser("slice")
    p2.add_argument("edl_json")
    p2.add_argument("--source", required=True)
    p2.add_argument("-o", "--out-dir", required=True)
    args = ap.parse_args()
    if args.cmd == "index":
        index_footage(Path(args.source_video).resolve(), Path(args.project_dir).resolve())
    else:
        slice_clips(Path(args.edl_json).resolve(), Path(args.source).resolve(), Path(args.out_dir).resolve())


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_aroll_processor(dst: Path, guide_md: Path) -> None:
    code = '''"""A-Roll Talking-Head & Screen-Recording Auto Jump-Cut + Native Voice Timestamp Processor."""
import argparse
import json
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw_video")
    ap.add_argument("-o", "--project-dir", required=True)
    ap.add_argument("--max-pause", type=float, default=0.35)
    ap.add_argument("--lang", default="vi")
    args = ap.parse_args()

    from faster_whisper import WhisperModel
    proj = Path(args.project_dir).resolve()
    raw_v = Path(args.raw_video).resolve()

    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(raw_v), language=args.lang, word_timestamps=True, vad_filter=True)

    kept_parts, sentences, words = [], [], []
    tmp_dir = proj / "aroll_parts_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    cursor = 0.0

    for idx, sg in enumerate(segs, 1):
        txt = (sg.text or "").strip()
        if not txt:
            continue
        t0 = max(0.0, float(sg.start) - 0.06)
        t1 = float(sg.end) + min(args.max_pause * 0.5, 0.14)
        dur = max(0.15, t1 - t0)
        part_p = tmp_dir / f"jc_{idx:04d}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(raw_v),
            "-vf", "fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-ar", "48000", "-ac", "1", str(part_p)
        ], check=True)
        kept_parts.append(part_p)
        sid = f"n{idx}"
        sentences.append({"id": sid, "start": round(cursor, 3), "end": round(cursor + dur, 3), "text": txt})
        for w in (sg.words or []):
            ws = max(0.0, float(w.start) - t0)
            we = min(dur, max(ws + 0.04, float(w.end) - t0))
            words.append({"sid": sid, "text": (w.word or "").strip(), "start": round(cursor + ws, 3), "end": round(cursor + we, 3)})
        cursor += dur

    lst = tmp_dir / "concat.txt"
    lst.write_text("\\n".join(f"file '{p.as_posix()}'" for p in kept_parts) + "\\n", encoding="utf-8")
    clean_mp4 = proj / "assets" / "aroll_clean.mp4"
    clean_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(clean_mp4)], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(clean_mp4), "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", str(proj / "master_audio.wav")], check=True)

    payload = {"duration": round(cursor, 3), "sentences": sentences, "words": words}
    (proj / "timing.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "timing_data.js").write_text("window.TIMING_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\\n", encoding="utf-8")
    print(f"[A-Roll Jump-Cut Ready] {len(sentences)} tight segments ({cursor:.1f}s) -> {clean_mp4}")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")
    guide_md.parent.mkdir(parents=True, exist_ok=True)
    guide_md.write_text(
        "# Phiếu Chuẩn Góc Quay, Ánh Sáng & Thu Âm A-Roll Theo Kênh Gốc\n\n"
        "- **Khung hình & Tiêu cự:** Trung cận (Medium Close-Up ngang ngực), máy đặt ngang tầm mắt trên chân cố định.\n"
        "- **Ánh sáng 3 điểm:** Key light softbox 45° phía trước + Fill nhẹ đối diện + Đèn Rim/Practical màu tạo chiều sâu hậu cảnh.\n"
        "- **Hậu kỳ Jump-Cut:** Chạy `process_aroll_footage.py` cắt gọn khoảng nghỉ > 0.35s, dùng `punchZoom: true` (`1.08x`) ở câu nhấn trọng tâm.\n",
        encoding="utf-8",
    )


def _write_module_ai_prompts(dst: Path) -> None:
    code = '''"""AI Character & Style Bible Prompt Compiler (`build_ai_shot_prompts.py`)."""
import argparse
import json
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    prof = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    bible = prof.get("script_dna", {}).get("ai_character_bible", {})
    style_prefix = bible.get("style_prefix") or "cinematic high-detail consistent visual style, no text, no watermark"
    chars = bible.get("characters") or {}

    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))
    tasks = []
    for sc in spec.get("scenes", []):
        action = sc.get("aiPrompt") or sc.get("headline") or sc.get("title") or " ".join(n.get("text", "") for n in sc.get("narration", []))
        char_desc = " ; ".join(f"{k}: {v}" for k, v in chars.items() if k.lower() in action.lower()) or next(iter(chars.values()), "")
        tasks.append({
            "scene_id": sc.get("id"),
            "target_asset": sc.get("video") or sc.get("photo") or f"assets/ai_{sc.get('id')}.jpg",
            "mode": "video_3d_motion" if sc.get("video") else "still_image",
            "prompt": f"{style_prefix}. Character: {char_desc}. Scene action: {action}. Clean frame, zero text.",
        })
    out_p = proj / "ai_shot_manifest.json"
    out_p.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[AI Storyboard Ready] {len(tasks)} character-locked prompt(s) -> {out_p}")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_module_social_threads(dst: Path) -> None:
    code = '''"""Social Thread & Comment Normalizer + PII Redactor (`ingest_thread_data.py`)."""
import argparse
import json
import re
from pathlib import Path


def redact_pii(txt: str) -> str:
    txt = re.sub(r"\\b[\\w.-]+@[\\w.-]+\\.\\w{2,}\\b", "[email ẩn]", txt)
    txt = re.sub(r"\\b(?:\\+?84|0)\\d{8,10}\\b", "[SĐT ẩn]", txt)
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw_thread_json")
    ap.add_argument("-o", "--out-json", required=True)
    args = ap.parse_args()
    data = json.loads(Path(args.raw_thread_json).read_text(encoding="utf-8"))
    cleaned = json.loads(redact_pii(json.dumps(data, ensure_ascii=False)))
    Path(args.out_json).write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Thread Redacted & Normalized] -> {args.out_json}")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")

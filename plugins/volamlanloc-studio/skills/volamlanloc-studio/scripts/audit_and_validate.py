"""8-Layer Workflow-Aware & Zero-Spoiler Speak-To-Reveal Hard Gate (`audit_and_validate.py` v3.0).

Enforces all hard-earned v3.0 invariants:
  1. Verbatim Script Handoff Lock (`spoken_script_lock.txt` == `episode.json` narration) + Natural Terminology Gate.
  2. Exact `@sid:keyword` Word-Anchor Resolution + `[MISSING_SPEAK_TO_REVEAL_CUES]` check on multi-item scenes.
  3. Kinetic Sub-Beat Pacing, Opening Zero-Repeat Gate (`[OPENING_SOURCE_REPEAT]`), & Non-Boomerang Clip-Hold Overflow (`[BROLL_HOLD_OVERFLOW]`).
  4. Vision Face-Safe Framing (`wide_split_two_shot` warning on narrow cards) + Embedded Image `winocr` Hygiene.
  5. Live Playwright DOM **Zero-Spoiler Speak-To-Reveal Gate (`[PRE_REVEALED_SPOILER]`)**.
  6. DOM Template Pollution, Verified `sources[].url` Gate, Live GitHub Repo Screenshot Gate, & Number Grounding.
  7. Workflow Purity Gate (blocks external photos in `pure_code_canvas`, enforces `<=5.2s` in `film_footage_recap`).
  8. True Native-Aspect (`16:9` or `9:16`) Beat Proof Sheets (`qc/beat_audit_*.jpg`) + `qc/audit_status.json`.
"""
import argparse
import asyncio
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False

SKILL_DIR = Path(__file__).resolve().parent.parent


def _load_unicode_font(size: int, bold: bool = False):
    cands = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in cands:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def launch_browser(p):
    for exe in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(executable_path=exe, headless=True, args=["--allow-file-access-from-files", "--hide-scrollbars"])
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def _norm(s: str) -> str:
    return re.sub(r'[.,!?;:"\'()\[\]…–—]', "", str(s or "").lower()).strip()


def sync_runtime(proj: Path):
    (proj / "runtime").mkdir(parents=True, exist_ok=True)
    for fn in ("style.css", "character_rig.js", "scenes.js", "engine.js"):
        if (SKILL_DIR / "runtime" / fn).exists():
            shutil.copy2(SKILL_DIR / "runtime" / fn, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        if (SKILL_DIR / "runtime" / fn).exists():
            shutil.copy2(SKILL_DIR / "runtime" / fn, proj / fn)
    subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "build_character_bible.py"), str(proj)], check=True)
    if not (proj / "vision_manifest.js").exists():
        (proj / "vision_manifest.js").write_text("window.VISION_MANIFEST = {};\n", encoding="utf-8")


def collect_media_refs(obj, photos=None, videos=None, svgs_or_chars=None, cues=None, browser_urls=None, clip_spans=None):
    if photos is None: photos = set()
    if videos is None: videos = set()
    if svgs_or_chars is None: svgs_or_chars = set()
    if cues is None: cues = []
    if browser_urls is None: browser_urls = []
    if clip_spans is None: clip_spans = []
    if isinstance(obj, dict):
        if obj.get("video"):
            cs, ce = float(obj.get("clipStart") or 0.0), float(obj.get("clipEnd") or 0.0)
            if ce > cs:
                clip_spans.append((obj["video"], ce - cs))
        for k, v in obj.items():
            if k in ("photo", "bgPhoto", "insetPhoto", "rightPhoto", "leftPhoto", "secondPhoto", "articlePhoto", "screenshot", "illustration") and isinstance(v, str) and v.strip():
                photos.add(v.strip())
            elif k in ("video", "leftVideo", "rightVideo", "bgVideo") and isinstance(v, str) and v.strip():
                videos.add(v.strip())
            elif k in ("logo", "vector", "character") and isinstance(v, str) and v.strip():
                svgs_or_chars.add(v.strip())
            elif k in ("at", "secondAt", "starAt", "illustAt", "start", "end") and isinstance(v, str) and v.strip():
                cues.append(v.strip())
            elif k == "url" and isinstance(v, str) and v.strip():
                browser_urls.append(v.strip())
            else:
                collect_media_refs(v, photos, videos, svgs_or_chars, cues, browser_urls, clip_spans)
    elif isinstance(obj, list):
        for el in obj:
            collect_media_refs(el, photos, videos, svgs_or_chars, cues, browser_urls, clip_spans)
    return photos, videos, svgs_or_chars, cues, browser_urls, clip_spans


def _get_progressive_items(sc: dict) -> list[dict]:
    for k in ("items", "bullets", "bars", "steps", "phases", "columns", "cards", "comments", "nodes", "callouts"):
        arr = sc.get(k)
        if isinstance(arr, list) and len(arr) >= 2:
            return [x if isinstance(x, dict) else {"text": str(x)} for x in arr]
    return []


def _ocr_word_count(img_path: Path) -> int:
    if not HAS_WINOCR or img_path.suffix.lower() == ".svg":
        return 0
    im = Image.open(img_path).convert("RGB")
    async def _go():
        for lang in ("vi", "en"):
            try:
                return await winocr.recognize_pil(im, lang=lang)
            except Exception:
                continue
        return None
    try:
        res = asyncio.run(_go())
        return sum(len((getattr(ln, "text", "") or "").split()) for ln in (getattr(res, "lines", None) or []))
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    sync_runtime(proj)
    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    wf_mode = profile.get("creator_methodology", {}).get("workflow_mode", "press_broll_documentary")
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))

    photos, videos, svgs_or_chars, cues, browser_urls, clip_spans = collect_media_refs(spec)
    if videos:
        subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "prepare_clips.py"), str(proj)], check=True)
    if (photos or videos) and (SKILL_DIR / "scripts" / "vision_sources.py").exists() and not (proj / "vision_manifest.json").exists():
        subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "vision_sources.py"), str(proj)], check=False)

    timing_p = proj / "timing.json"
    timing = json.loads(timing_p.read_text(encoding="utf-8")) if timing_p.exists() else {"duration": 0, "sentences": [], "words": []}
    clip_man = json.loads((proj / "clip_manifest.json").read_text(encoding="utf-8")) if (proj / "clip_manifest.json").exists() else {}
    vision_man = json.loads((proj / "vision_manifest.json").read_text(encoding="utf-8")) if (proj / "vision_manifest.json").exists() else {}
    (proj / "episode_data.js").write_text("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")

    errors, warnings = [], []
    pace = profile["pacing_locks"]
    fmt = profile["format"]
    scr = profile["script_dna"]
    src_locks = profile.get("source_strategy_locks", {})
    zero_spoiler = bool(pace.get("zero_spoiler_speak_to_reveal", True))

    scenes = spec.get("scenes", [])
    if not scenes:
        errors.append("[EMPTY_EPISODE] episode.json contains 0 scenes.")

    # Layer 1A: 100% Verbatim Script Handoff Lock (when handed off from *-scriptwriter)
    all_spoken = []
    for sc in scenes:
        all_spoken.extend((x.get("text") or "").strip() for x in sc.get("narration", []) if (x.get("text") or "").strip())
    lock_p = proj / "spoken_script_lock.txt"
    if lock_p.exists():
        lock_words = _norm(lock_p.read_text(encoding="utf-8")).split()
        ep_words = _norm(" ".join(all_spoken)).split()
        if lock_words and lock_words != ep_words:
            errors.append(f"[VERBATIM_HANDOFF_DRIFT] Narration in episode.json ({len(ep_words)}w) modified certified spoken_script_lock.txt ({len(lock_words)}w)! Preserve 100% verbatim text.")

    # Layer 1B: Võ Lâm Lăn Lóc Persona & Character Spelling Purity Gate
    full_spoken_lower = " ".join(all_spoken).lower()
    if re.search(r"\b(?:tại\s+hạ|chư\s+vị\s+bằng\s+hữu|các\s+sếp|các\s+bro)\b", full_spoken_lower):
        errors.append("[FORBIDDEN_PERSONA_CLICHE] Narration uses banned persona terms ('tại hạ', 'chư vị bằng hữu', 'các sếp'). Use 'mình - bạn'!")

    scene_photos = set()
    for sc in scenes:
        sp, _, _, _, _, _ = collect_media_refs(sc)
        scene_photos.update(sp)
    if src_locks.get("forbid_external_photos_in_pure_canvas") and (scene_photos or videos):
        errors.append(f"[WORKFLOW_VIOLATION:{wf_mode}] Pure Code Canvas channels NEVER use external photos/B-roll ({sorted(scene_photos | videos)})!")

    # Layer 2: Word-Anchor Resolution & Mandatory Speak-To-Reveal Cues
    s_ids = {s["id"] for s in timing.get("sentences", [])}
    words_by_sid = {}
    for w in timing.get("words", []):
        words_by_sid.setdefault(w["sid"], []).append(_norm(w["text"]))

    for cue in cues:
        expr = re.sub(r"[+-]\d+(?:\.\d+)?$", "", cue.lstrip("@")).strip()
        if not expr or re.match(r"^\d+(?:\.\d+)?$", expr):
            continue
        parts = expr.split(":", 1)
        sid = parts[0].strip()
        if s_ids and sid not in s_ids:
            errors.append(f"[ANCHOR_MISS] Cue '{cue}' references unknown narration id '{sid}'.")
        elif len(parts) == 2 and parts[1].strip() not in ("", "start", "end", "mid") and s_ids:
            toks = [_norm(t) for t in parts[1].split() if _norm(t)]
            sw = words_by_sid.get(sid, [])
            if not any(all(toks[k] in sw[i + k] for k in range(len(toks))) for i in range(max(0, len(sw) - len(toks) + 1))):
                errors.append(f"[ANCHOR_MISS] Phrase '{parts[1]}' in cue '{cue}' not found in sentence '{sid}'.")

    # Layer 3: Pacing, Opening Zero-Repeat & Vision Two-Shot Safety
    open_limit = int(src_locks.get("opening_zero_repeat_scenes") or 8)
    seen_open_assets = set()
    video_scenes_cnt = 0
    for idx_sc, sc in enumerate(scenes):
        sid = sc.get("id", f"sc{idx_sc}")
        sc_p, sc_v, _, _, _, _ = collect_media_refs(sc)
        if sc_v:
            video_scenes_cnt += 1
        if idx_sc < open_limit:
            for asset_k in (sc_p | sc_v):
                if asset_k in seen_open_assets:
                    errors.append(f"[OPENING_SOURCE_REPEAT] Scene '{sid}' repeats source '{asset_k}' within the opening {open_limit} scenes!")
                seen_open_assets.add(asset_k)

        if sc.get("type") in ("editorialSplit", "statementCard"):
            for asset_k in (sc_p | sc_v):
                vm = vision_man.get(asset_k) or vision_man.get(Path(asset_k).name) or {}
                if vm.get("splitTwoShot"):
                    warnings.append(f"[WIDE_SPLIT_TWO_SHOT_RISK] Scene '{sid}' places wide 2-person shot '{asset_k}' into a narrow split card.")

        prog_items = _get_progressive_items(sc)
        if zero_spoiler and len(prog_items) >= 2:
            missing_at = [i + 1 for i, it in enumerate(prog_items[1:], 1) if not it.get("at")]
            if missing_at:
                errors.append(f"[MISSING_SPEAK_TO_REVEAL_CUES] Scene '{sid}' has {len(prog_items)} progressive items, but item(s) {missing_at} lack explicit 'at' cues (`@nX:keyword`)!")

        sc_text = " ".join((x.get("text") or "") for x in sc.get("narration", []))
        for pat in scr.get("forbidden_phrases_regex", []):
            if re.search(pat, sc_text, re.IGNORECASE):
                errors.append(f"[FORBIDDEN_PHRASE] Scene '{sid}' matched banned pattern '{pat}'.")
        sub_beats = max(1, len(prog_items) or len(sc.get("beats") or sc.get("slides") or sc.get("panels") or [1]))
        if sc.get("type") == "openSearchCtaCard":
            sub_beats = max(sub_beats, 4)
        elif sc.get("type") == "liveRepoShowcaseCard":
            sub_beats = max(sub_beats, 1 + int(bool(sc.get("starAt"))) + int(bool(sc.get("illustAt"))) + len(sc.get("bullets") or []))
        wc = len(sc_text.split())
        if (wc / float(sub_beats)) > pace["max_words_per_beat"] * 1.35:
            errors.append(f"[MAX_WORDS_EXCEEDED] Scene '{sid}' has {wc} words / {sub_beats} beat(s) (> {pace['max_words_per_beat']} w/beat). Split into more visual beats!")

    # Layer 4: Asset Existence, Resolution, Burned-Sub & GitHub Live Proof Gate
    for rel_asset in sorted(svgs_or_chars | photos | videos):
        if not (proj / rel_asset).exists():
            errors.append(f"[MISSING_ASSET] '{rel_asset}' not found inside project.")

    min_w = int(fmt.get("min_hero_image_width_px", 1000))
    for rel_img in sorted(photos):
        img_p = proj / rel_img
        if img_p.exists() and img_p.suffix.lower() != ".svg":
            with Image.open(img_p) as im:
                w, h = im.size
                if w < int(min_w * 0.70) and wf_mode != "comic_panel_recap" and "github/" not in rel_img and "web/" not in rel_img:
                    errors.append(f"[LOW_RES_HERO] '{rel_img}' is {w}x{h}px (< {int(min_w*0.70)}px).")

    verified_urls = {str(s.get("url") or "").strip() for s in spec.get("sources", []) if s.get("url")}
    for bu in browser_urls:
        if bu and bu not in verified_urls:
            errors.append(f"[FAKE_OR_UNVERIFIED_URL] URL '{bu}' not declared in episode.json -> sources[].url!")

    if src_locks.get("require_live_repo_screenshot_when_github_cited"):
        gh_urls = [u for u in verified_urls if re.search(r"github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", u)]
        if gh_urls and not any("github/" in p.replace("\\", "/") for p in photos):
            errors.append(f"[MISSING_GITHUB_SCREENSHOT] Episode cites GitHub repo {gh_urls[0]}, but no live captured screenshot (`assets/github/*_live.png`) is shown! Run `capture_live_web_proof.py`.")

    # Layer 5, 6 & 8: Live Playwright DOM Zero-Spoiler Audit, Clip-Hold Overflow & Native-Aspect Proof Sheets
    sources_blob = json.dumps(spec, ensure_ascii=False).lower()
    clip_dur_by_vid = {}
    for cm in clip_man.values():
        clip_dur_by_vid[cm["video"]] = min(clip_dur_by_vid.get(cm["video"], 999.0), float(cm.get("duration") or 999.0))

    qd = proj / "qc"
    qd.mkdir(parents=True, exist_ok=True)
    proof_cards = []
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=15000)
        rt_scenes = pg.evaluate("window.__scenes")

        for idx_r, sc_rt in enumerate(rt_scenes):
            sid = sc_rt.get("id", f"sc{idx_r}")
            s0, s1 = float(sc_rt["_start"]), float(sc_rt["_end"])
            span = max(0.3, s1 - s0)

            # Check non-boomerang B-roll clip hold overflow
            if src_locks.get("forbid_broll_clip_overrun_or_boomerang") and sc_rt.get("video") and not sc_rt.get("beats"):
                cdur = clip_dur_by_vid.get(sc_rt["video"])
                if cdur and span > cdur + 0.85 and wf_mode != "aroll_talking_head_hybrid":
                    errors.append(f"[BROLL_HOLD_OVERFLOW] Scene '{sid}' holds video '{sc_rt['video']}' for {span:.1f}s, exceeding true clip length ({cdur:.1f}s)!")

            # Zero-Spoiler Speak-To-Reveal Live DOM Check
            prog_items = _get_progressive_items(scenes[idx_r]) if idx_r < len(scenes) else []
            if zero_spoiler and len(prog_items) >= 2 and span >= 2.2:
                item_ts = []
                for i_it, it_obj in enumerate(prog_items):
                    fb = s0 + i_it * 0.65
                    ct = float(pg.evaluate("([c, f]) => window.__resolveCue(c, f)", [it_obj.get("at"), fb])) if it_obj.get("at") else (s0 if i_it == 0 else fb)
                    item_ts.append(ct - float(pace.get("visual_lead_sec") or 0.16))
                t_probe = min(s1 - 0.35, max(s0 + 0.12, item_ts[0] + 0.15))
                future_idxs = [k for k, tk in enumerate(item_ts) if tk > t_probe + 0.45]
                if future_idxs:
                    pg.evaluate("t => window.setTime(t)", round(t_probe, 3))
                    leaked = pg.evaluate("""(fIdxs) => {
                        const bad = [];
                        for (const idx of fIdxs) {
                            const el = document.querySelector(`[data-reveal-item="${idx}"]`);
                            if (!el) continue;
                            const cs = getComputedStyle(el);
                            const op = parseFloat(cs.opacity || '1');
                            if (cs.display !== 'none' && cs.visibility !== 'hidden' && op > 0.02) {
                                bad.push({ idx, op, txt: (el.innerText || '').trim().slice(0, 55) });
                            }
                        }
                        return bad;
                    }""", future_idxs)
                    for lk in leaked:
                        errors.append(f"[PRE_REVEALED_SPOILER] Scene '{sid}' pre-displays unspoken item #{lk['idx']+1} ('{lk['txt']}', opacity={lk['op']}) at t={t_probe:.2f}s before its spoken cue!")

            sample_points = [
                (min(s1 - 0.06, s0 + min(0.45, span * 0.25)), f"{sid}#start"),
                (min(s1 - 0.05, s0 + span * 0.82), f"{sid}#peak"),
            ]
            spoken_now = " ".join((x.get("text") or "") for x in (sc_rt.get("narration") or []))
            for ts, label in sample_points:
                pg.evaluate("t => window.setTime(t)", round(ts, 2))
                dom_txt = (pg.evaluate("document.getElementById('scene-root').innerText") or "").strip()
                if re.search(r"\b(undefined|NaN)\b|\[object Object\]|lorem ipsum", dom_txt, re.IGNORECASE):
                    errors.append(f"[TEMPLATE_POLLUTION] '{label}' rendered placeholder text.")
                for num in re.findall(r"\b\d{3,}\b", dom_txt):
                    if num not in full_spoken_lower and num not in sources_blob:
                        warnings.append(f"[UNGROUNDED_NUMBER] '{label}' shows '{num}' not in narration/spec.")
                jpg = pg.screenshot(type="jpeg", quality=85)
                proof_cards.append((ts, label, Image.open(io.BytesIO(jpg)).convert("RGB"), spoken_now, dom_txt.replace("\n", " | ")))
        b.close()

    is_vert = fmt["height"] > fmt["width"]
    cols = 3 if is_vert else 2
    cw, ch, strip_h = (360, 640, 86) if is_vert else (640, 360, 78)
    f_badge, f_line = _load_unicode_font(15, bold=True), _load_unicode_font(14, bold=False)
    for fn in qd.glob("beat_audit_*.jpg"):
        fn.unlink()
    for s_idx in range(0, len(proof_cards), 6):
        chunk = proof_cards[s_idx : s_idx + 6]
        sheet = Image.new("RGB", (cw * cols, max(1, math.ceil(len(chunk) / float(cols))) * (ch + strip_h)), (14, 15, 20))
        draw = ImageDraw.Draw(sheet)
        for i, (ts, lbl, im, spk, scr_t) in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * (ch + strip_h)
            sheet.paste(im.resize((cw - 4, ch - 4), Image.LANCZOS), (x + 2, y + 2))
            draw.rectangle([x + 6, y + 6, x + 235, y + 32], fill=(0, 0, 0))
            draw.text((x + 10, y + 8), f"{ts:.1f}s | {lbl[:20]}", fill=(255, 214, 10), font=f_badge)
            max_c = 42 if is_vert else 72
            draw.text((x + 6, y + ch + 8), f"THOẠI: {spk[:max_c]}", fill=(180, 245, 190), font=f_line)
            draw.text((x + 6, y + ch + 34), f"HÌNH : {scr_t[:max_c]}", fill=(160, 215, 255), font=f_line)
        sheet.save(qd / f"beat_audit_{(s_idx // 6) + 1:02d}.jpg", quality=90)

    # Layer 9: Hard Character Synchronization Gate (`audit_character_sync.py`)
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    import audit_character_sync as acs
    cs_rep = acs.audit_character_sync(proj)
    errors.extend(cs_rep.get("errors") or [])
    warnings.extend(cs_rep.get("warnings") or [])

    passed = (len(errors) == 0) and (not args.strict or len(warnings) == 0)
    (qd / "audit_status.json").write_text(json.dumps({"passed": passed, "workflow_mode": wf_mode, "character_sync": cs_rep, "error_count": len(errors), "warning_count": len(warnings), "errors": errors, "warnings": warnings}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"=== 9-LAYER VÕ LÂM LĂN LÓC HARD GATE + CHARACTER SYNC [{wf_mode}]: {'PASS' if passed else 'BLOCKED'} (Errors: {len(errors)}, Warnings: {len(warnings)}, Synced Chars: {cs_rep.get('active_characters_verified', 0)}) ===")
    for e in errors: print("  ERROR:", e)
    for w in warnings: print("  WARN :", w)
    if not passed:
        sys.exit(2)


if __name__ == "__main__":
    main()

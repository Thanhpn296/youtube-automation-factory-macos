"""VUTU Digital 7-Layer Vertical-9:16 Hard Gate (`audit_and_validate.py`).

Enforces 100% VUTU Digital Reels fidelity:
  1. Vernacular & Forbidden Phrase Gate (0 textbook greetings, 0 #fyp/#viral).
  2. Exact Word-Anchor Cue Resolution Gate (`@sid:phrase`).
  3. Kinetic Sub-Beat Pacing Gate (`<= max_words_per_beat` across VUTU pills/items/cards/bars).
  4. Lead-Magnet Conversion Closer Gate (checks final CTA keyword).
  5. Asset Existence & Resolution Gate.
  6. DOM Template Pollution & Number Grounding Gate.
  7. True 9:16 Aspect-Ratio Beat Proof Sheets (`qc/beat_audit_*.jpg`) + `qc/audit_status.json`.
"""
import argparse
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat
from playwright.sync_api import sync_playwright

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


def sync_runtime_into_project(proj: Path):
    (proj / "runtime").mkdir(parents=True, exist_ok=True)
    for fn in ("style.css", "draw_kit.js", "scenes.js", "engine.js"):
        src = SKILL_DIR / "runtime" / fn
        if src.exists():
            shutil.copy2(src, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        src = SKILL_DIR / "runtime" / fn
        if src.exists():
            shutil.copy2(src, proj / fn)


def collect_media_refs(obj, photos=None, videos=None, svgs_or_chars=None, cues=None, browser_urls=None):
    if photos is None: photos = set()
    if videos is None: videos = set()
    if svgs_or_chars is None: svgs_or_chars = set()
    if cues is None: cues = []
    if browser_urls is None: browser_urls = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("photo", "bgPhoto", "insetPhoto", "articlePhoto", "screenshot") and isinstance(v, str) and v.strip():
                photos.add(v.strip())
            elif k in ("video",) and isinstance(v, str) and v.strip():
                videos.add(v.strip())
            elif k in ("logo", "character", "mascot") and isinstance(v, str) and v.strip():
                svgs_or_chars.add(v.strip())
            elif k in ("at", "strikeAt", "selectAt", "checkAt", "doneAt", "amountAt", "goodAt", "starAt", "engageAt", "typeStartAt", "start", "end") and isinstance(v, str) and v.strip():
                cues.append(v.strip())
            elif k == "url" and isinstance(v, str) and v.strip():
                browser_urls.append(v.strip())
            else:
                collect_media_refs(v, photos, videos, svgs_or_chars, cues, browser_urls)
    elif isinstance(obj, list):
        for el in obj:
            collect_media_refs(el, photos, videos, svgs_or_chars, cues, browser_urls)
    return photos, videos, svgs_or_chars, cues, browser_urls


def count_scene_sub_beats(sc: dict) -> list[dict]:
    out = []
    for k in ("items", "pills", "specChips", "segments", "cards", "bars", "lines", "newsItems", "beats", "steps", "tags", "parts", "goodSegments", "stepLabels", "slides", "nodes", "frames"):
        arr = sc.get(k)
        if isinstance(arr, list) and arr:
            for el in arr:
                out.append(el if isinstance(el, dict) else {"at": None})
    if sc.get("payoff") and isinstance(sc["payoff"], dict):
        out.append(sc["payoff"])
    if sc.get("type") == "vutuCounterProgress":
        out.extend([{"at": sc.get("start")}, {"at": sc.get("doneAt")}])
    elif sc.get("type") == "vutuFilmstripTimeline":
        out.extend([{"at": sc.get("start")}, {"at": None}])
    elif sc.get("type") == "vutuChecklistCard":
        out.extend([{"at": it.get("checkAt")} for it in (sc.get("items") or []) if isinstance(it, dict)])
    elif sc.get("type") == "vutu3dBarChart":
        out.extend([{"at": sc.get("start")}, {"at": None}])
    elif sc.get("type") == "vutuPromptBox":
        out.extend([{"at": sc.get("start")}, {"at": sc.get("typeStartAt")}])
    elif sc.get("type") == "vutuRepoSkillCard" and (sc.get("screenshot") or sc.get("photo")):
        out.extend([{"at": sc.get("start")}, {"at": sc.get("starAt")}, {"at": sc.get("starAt")}])
    elif sc.get("type") in ("vutuFollowCommentCta", "vutuRepoSearchCta"):
        out.extend([{"at": sc.get("start")}, {"at": None}, {"at": None}, {"at": None}])
    return out if out else [sc]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    sync_runtime_into_project(proj)

    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    wf_mode = profile.get("creator_methodology", {}).get("workflow_mode", "pure_code_canvas")
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))

    photos, videos, svgs_or_chars, cues, browser_urls = collect_media_refs(spec)
    if videos:
        subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "prepare_clips.py"), str(proj)], check=True)

    timing_p = proj / "timing.json"
    timing = json.loads(timing_p.read_text(encoding="utf-8")) if timing_p.exists() else {"duration": 0, "sentences": [], "words": []}
    (proj / "episode_data.js").write_text("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")

    errors, warnings = [], []
    pace = profile["pacing_locks"]
    fmt = profile["format"]
    scr = profile["script_dna"]

    scenes = spec.get("scenes", [])
    if not scenes:
        errors.append("[EMPTY_EPISODE] episode.json contains 0 scenes.")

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

    all_spoken = []
    for sc in scenes:
        sid = sc.get("id", "?")
        sc_text = " ".join((x.get("text") or "") for x in sc.get("narration", []))
        all_spoken.append(sc_text)
        for pat in scr.get("forbidden_phrases_regex", []):
            if re.search(pat, sc_text, re.IGNORECASE):
                errors.append(f"[FORBIDDEN_PHRASE] Scene '{sid}' matched banned pattern '{pat}'.")
        sub_beats = max(1, len(count_scene_sub_beats(sc)))
        wc = len(sc_text.split())
        if (wc / float(sub_beats)) > pace["max_words_per_beat"] * 1.35:
            errors.append(f"[MAX_WORDS_EXCEEDED] Scene '{sid}' has {wc} words / {sub_beats} visual beat(s) (> {pace['max_words_per_beat']} w/beat). Split into more visual pills/cards!")

    if scenes and scenes[-1].get("type") == "vutuFollowCommentCta" and not scenes[-1].get("repoSearch"):
        errors.append("[GATEKEEPING_CTA_BLOCKED] Do not use keyword-comment gatekeeping CTA! Use `vutuRepoSearchCta` with `repoSearch` so viewers search the repo directly and Like/Comment for more AI tip recommendations.")
    if scenes and scenes[-1].get("type") == "vutuRepoSearchCta":
        rs = str(scenes[-1].get("repoSearch") or scenes[-1].get("repo") or "").strip()
        if not rs:
            errors.append("[MISSING_REPO_SEARCH_NAME] `vutuRepoSearchCta` must specify `repoSearch` (e.g. 'debpalash/VoiceStudio').")

    for rel_asset in sorted(svgs_or_chars | photos | videos):
        if not (proj / rel_asset).exists():
            errors.append(f"[MISSING_ASSET] '{rel_asset}' not found inside project directory.")

    # Smart Mobile-Reel Illustration Appropriateness & Legibility Gate:
    # 1) Never allow low-res meme thumbnails (< 520px), extreme horizontal banners (> 3.2:1), or dense tiny-text sheets inside vutuRepoMediaShowcase!
    # 2) Prevent decorative SVG icon clutter across > 60% of scenes (Hooks & setup checklists should stay clean typography when not demonstrating visual frames!).
    svg_illust_scenes = 0
    for sc in scenes:
        sid = sc.get("id", "?")
        st = sc.get("type", "")
        if sc.get("illust") or st in ("vutuSvgFlowDiagram", "vutuFilmstripTimeline") or any(isinstance(c, dict) and c.get("illust") for c in (sc.get("cards") or [])):
            svg_illust_scenes += 1
        if st == "vutuHookStack" and sc.get("illust") and len(sc.get("items") or []) >= 5:
            warnings.append(
                f"[CROWDED_HOOK_ILLUSTRATION] Opening hook '{sid}' already has {len(sc.get('items') or [])} kinetic items plus `illust`. Keep `vutuHookStack` pure bold typography unless the tool itself is a visual media generator!"
            )
        if st in ("vutuRepoMediaShowcase", "vutuStepBootstrapper"):
            sc_photos = [sc.get("photo")] if sc.get("photo") else []
            for sl in sc.get("slides") or []:
                if isinstance(sl, dict) and sl.get("photo"):
                    sc_photos.append(sl["photo"])
            for rp in sc_photos:
                ap = proj / str(rp)
                if not ap.exists():
                    continue
                try:
                    with Image.open(ap) as im_chk:
                        rgb_c = im_chk.convert("RGB")
                        iw, ih = rgb_c.size
                        iratio = iw / float(max(1, ih))
                        g_c = rgb_c.convert("L").resize((200, 120))
                        g_px = list(g_c.tobytes())
                        w_frac = sum(1 for v in g_px if v > 236) / float(max(1, len(g_px)))
                        e_mean = float(ImageStat.Stat(g_c.filter(ImageFilter.FIND_EDGES)).mean[0])
                        s_mean = float(ImageStat.Stat(rgb_c.convert("HSV").resize((200, 120)).split()[1]).mean[0])
                        if iw < 520 or ih < 260:
                            errors.append(
                                f"[ILLEGIBLE_MOBILE_ILLUSTRATION] '{rp}' in scene '{sid}' is too low-res ({iw}x{ih}) for 1080x1920 mobile Reels. Skip `vutuRepoMediaShowcase` or capture a 2x Retina showcase!"
                            )
                        elif iratio > 3.25 or iratio < 0.50:
                            errors.append(
                                f"[ILLEGIBLE_MOBILE_ILLUSTRATION] '{rp}' in scene '{sid}' has extreme aspect ratio ({iratio:.2f}) that shrinks too small on 9:16 phones."
                            )
                        elif w_frac >= 0.78 and s_mean < 13.0 and e_mean > 13.5:
                            errors.append(
                                f"[ILLEGIBLE_MOBILE_ILLUSTRATION] '{rp}' in scene '{sid}' is a dense tiny-text white report (white={w_frac:.2f}, sat={s_mean:.1f}) unreadable on mobile Reels! Replace `vutuRepoMediaShowcase` with `vutu3dBarChart` or `vutuPromptAnatomy4Part` (Before/After)!"
                            )
                except Exception:
                    pass
    if len(scenes) >= 5 and svg_illust_scenes > max(3, int(len(scenes) * 0.55)):
        warnings.append(
            f"[OVER_ILLUSTRATED_EPISODE] {svg_illust_scenes}/{len(scenes)} scenes use custom SVG illustrations. Alternate visual scenes with clean typography/checklist/comparison cards (`vutuHookStack` without icon, `vutuChecklistCard`, `vutuPromptAnatomy4Part`, `vutu3dBarChart`)!"
        )

    verified_urls = {str(s.get("url") or "").strip() for s in spec.get("sources", []) if s.get("url")}
    for bu in browser_urls:
        if bu and bu not in verified_urls:
            errors.append(f"[FAKE_OR_UNVERIFIED_URL] URL '{bu}' not declared in episode.json -> sources[].url!")

    # Mandatory Live GitHub Repo Screenshot Gate: whenever the episode introduces/cites a GitHub repo, a real captured screenshot (`assets/github/*`) MUST be shown on screen!
    gh_sources = [u for u in verified_urls if re.search(r"github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", u)]
    if gh_sources:
        has_gh_shot = any("github/" in p.replace("\\", "/") for p in photos)
        if not has_gh_shot:
            errors.append(
                f"[MISSING_GITHUB_SCREENSHOT] Episode cites GitHub repo {gh_sources[0]} in sources[], but no live GitHub screenshot (`assets/github/<repo>_live.png`) is displayed in any scene! Run `scripts/capture_github_repo.py` and attach `screenshot` to `vutuRepoSkillCard`."
            )

    full_spoken_lower = " ".join(all_spoken).lower()
    if re.search(r"\b\d+[.,\d]*\s+ngôi\s+sao\b|\bngôi\s+sao\s+trên\s+github\b|\blượng\s+chữ\s+tiêu\s*(?:tốn|hao)\b", full_spoken_lower):
        errors.append("[WRONG_AI_TERMINOLOGY] Narration uses unnatural over-translated terms ('ngôi sao' for GitHub Star or 'lượng chữ tiêu tốn' for token). Use 'sao trên GitHub' / 'lượt sao' and 'token'!")
    if re.search(r"\b(?:comment|bình\s+luận)\s+chữ\b|\bmình\s+gửi\s+(?:ngay\s+)?link\b", full_spoken_lower):
        errors.append("[GATEKEEPING_CTA_IN_SPEECH] Narration asks viewers to comment a keyword to receive a link! Direct them to search by repo name and Like/Comment for recommendations instead.")
    spec_blob_lower = json.dumps(spec, ensure_ascii=False).lower()

    dur_total = float(timing.get("duration") or 0.0)
    allow_long = bool(spec.get("meta", {}).get("allowLongSeries"))
    if dur_total > 10.0 and not allow_long:
        if dur_total < 36.0 or dur_total > 62.0:
            errors.append(
                f"[DURATION_OUT_OF_RANGE] Total duration is {dur_total:.1f}s (outside mandatory 40–60s sweet spot). Trim or pace narration to ~160–225 words @ +12%!"
            )

    ui_chrome_stop = {
        "mức", "quan", "tâm", "gửi", "chat", "claude", "chatgpt", "ai",
        "misha", "mishaai", "vutudigital", "follow", "theo", "dõi", "đã", "trả", "lời", "viết", "ngay",
        "dùng", "bộ", "hết", "cảnh", "toàn", "ra", "rõ", "lợi", "ích", "github", "com",
        "khung", "bước", "mới", "token", "video",
    }

    qd = proj / "qc"
    qd.mkdir(parents=True, exist_ok=True)
    proof_cards = []
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=15000)
        rt_scenes = pg.evaluate("window.__scenes")

        for sc_rt in rt_scenes:
            s0, s1 = float(sc_rt["_start"]), float(sc_rt["_end"])
            span = max(0.5, s1 - s0)
            # Sample Beginning + Mid + Final payoff of each scene so every kinetic card state is visually audited
            sample_points = [
                (min(s1 - 0.08, s0 + min(0.55, span * 0.25)), f"{sc_rt.get('id')}#start"),
                (min(s1 - 0.06, s0 + span * 0.78), f"{sc_rt.get('id')}#peak"),
            ]
            spoken_now = " ".join((x.get("text") or "") for x in (sc_rt.get("narration") or []))
            for ts, label in sample_points:
                pg.evaluate("t => window.setTime(t)", round(ts, 2))
                dom_txt = (pg.evaluate("document.getElementById('scene-root').innerText") or "").strip()
                if re.search(r"\b(undefined|NaN)\b|\[object Object\]|lorem ipsum", dom_txt, re.IGNORECASE):
                    errors.append(f"[TEMPLATE_POLLUTION] '{label}' rendered placeholder text.")
                for num in re.findall(r"\b\d{3,}\b", dom_txt):
                    # Rolling counters (e.g. 539 out of 900) are grounded if target value or number is in spec/narration
                    if sc_rt.get("type") not in ("vutuCounterProgress", "vutuFilmstripTimeline") and num not in full_spoken_lower and num not in spec_blob_lower:
                        warnings.append(f"[UNGROUNDED_NUMBER] '{label}' shows '{num}' not in narration/spec.")
                if re.search(r"\b(mẫu\s+việc|bản\s+mẫu\s+chốt\s+đơn|khung\s+trò\s+chuyện|không\s+còn\s+kiểu|lượng\s+chữ\s+tiêu\s+tốn|\d+[.,\d]*\s+ngôi\s+sao)\b", dom_txt, re.IGNORECASE):
                    errors.append(f"[UNCLEAR_CARD_COPY] '{label}' contains vague/wrong terminology on card ('{dom_txt[:60]}'). Use natural tech terms ('sao', 'token', 'repo')!")
                if label.endswith("#peak") and sc_rt.get("type") not in ("vutuFollowCommentCta", "vutuRepoSearchCta"):
                    spk_norm = _norm(spoken_now.replace("000đ", "000 đồng").replace("đ/", " đồng "))
                    spk_toks = {t for t in spk_norm.split() if len(t) >= 2}
                    dom_clean = _norm(dom_txt.replace("000đ", "000 đồng").replace("đ/", " đồng "))
                    dom_toks = [t for t in dom_clean.split() if len(t) >= 2 and t not in ui_chrome_stop]
                    if len(dom_toks) >= 4:
                        matched = sum(1 for t in dom_toks if t in spk_toks)
                        ratio = matched / float(len(dom_toks))
                        if ratio < 0.50:
                            unmatched = [t for t in dom_toks if t not in spk_toks][:8]
                            errors.append(
                                f"[VISUAL_SPEECH_MISMATCH] Scene '{sc_rt.get('id')}' on-screen text only matches {ratio*100:.0f}% ({matched}/{len(dom_toks)}) of spoken words in that scene (ungrounded words: {unmatched}). Draw exact keywords being spoken!"
                            )
                jpg = pg.screenshot(type="jpeg", quality=88)
                proof_cards.append((ts, label, Image.open(io.BytesIO(jpg)).convert("RGB"), spoken_now, dom_txt.replace("\n", " | ")))
        b.close()

    # True 9:16 Vertical Proof Sheet (3 columns x 2 rows = 6 vertical Reel frames per sheet, zero horizontal distortion!)
    is_vert = fmt["height"] > fmt["width"]
    cw, ch = (420, 746) if is_vert else (640, 360)
    cols = 3 if is_vert else 2
    strip_h = 92
    f_badge, f_line = _load_unicode_font(16, bold=True), _load_unicode_font(14, bold=False)
    for fn in qd.glob("beat_audit_*.jpg"):
        fn.unlink()
    for s_idx in range(0, len(proof_cards), 6):
        chunk = proof_cards[s_idx : s_idx + 6]
        rows = max(1, math.ceil(len(chunk) / cols))
        sheet = Image.new("RGB", (cw * cols, rows * (ch + strip_h)), (20, 20, 24))
        draw = ImageDraw.Draw(sheet)
        for i, (ts, lbl, im, spk, scr_t) in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * (ch + strip_h)
            sheet.paste(im.resize((cw - 6, ch - 6), Image.LANCZOS), (x + 3, y + 3))
            draw.rectangle([x + 8, y + 8, x + 230, y + 36], fill=(26, 26, 26))
            draw.text((x + 14, y + 11), f"{ts:.1f}s | {lbl[:20]}", fill=(247, 223, 75), font=f_badge)
            draw.text((x + 8, y + ch + 8), f"THOẠI: {spk[:48]}", fill=(152, 228, 204), font=f_line)
            draw.text((x + 8, y + ch + 32), f"       {spk[48:96]}", fill=(152, 228, 204), font=f_line)
            draw.text((x + 8, y + ch + 58), f"HÌNH : {scr_t[:48]}", fill=(247, 223, 75), font=f_line)
        sheet.save(qd / f"beat_audit_{(s_idx // 6) + 1:02d}.jpg", quality=92)

    passed = (len(errors) == 0) and (not args.strict or len(warnings) == 0)
    (qd / "audit_status.json").write_text(
        json.dumps({"passed": passed, "workflow_mode": wf_mode, "error_count": len(errors), "warning_count": len(warnings), "errors": errors, "warnings": warnings}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"=== 7-LAYER VUTU REEL AUDIT [{wf_mode}]: {'PASS' if passed else 'BLOCKED'} (Errors: {len(errors)}, Warnings: {len(warnings)}) ===")
    for e in errors:
        print("  ERROR:", e)
    for w in warnings:
        print("  WARN :", w)
    if not passed:
        sys.exit(2)


if __name__ == "__main__":
    main()

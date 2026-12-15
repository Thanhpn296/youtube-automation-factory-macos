"""Automated Playwright DOM, Anchor, Media, Layout & Pace Validator for caibat-docu-studio.

Usage:
  python validate.py <project_dir> [--step 1.0] [--max-static 5.5]
"""
import argparse
import io
import json
import os
import re
import sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

W, H = 1920, 1080


def launch_browser(p):
    for exe in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(
                executable_path=exe,
                headless=True,
                args=["--no-sandbox", "--allow-file-access-from-files", "--force-color-profile=srgb", "--hide-scrollbars"],
            )
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def _norm(s):
    return re.sub(r'[.,!?;:"\'()\[\]…–—]', "", str(s).lower()).strip()


def audit_anchors(spec, timing):
    issues = []
    if not timing:
        return issues
    s_ids = {s.get("id") for s in timing.get("sentences", [])}
    words_by_sid = {}
    for w in timing.get("words", []):
        words_by_sid.setdefault(w.get("sid"), []).append(_norm(w.get("text", "")))

    def check(where, cue):
        if not isinstance(cue, str):
            return
        expr = cue.strip().lstrip("@")
        expr = re.sub(r"[+-]\d+(?:\.\d+)?$", "", expr).strip()
        if not expr or re.match(r"^\d+(?:\.\d+)?$", expr) or expr.startswith("scene:"):
            return
        if ":" not in expr:
            if expr not in s_ids:
                issues.append(f"{where} cue '{cue}' unknown sentence '{expr}'")
            return
        sid, tail = [p.strip() for p in expr.split(":", 1)]
        if sid not in s_ids:
            issues.append(f"{where} cue '{cue}' unknown sentence '{sid}'")
            return
        if tail in ("", "start", "end", "mid"):
            return
        toks = [_norm(x) for x in tail.split() if _norm(x)]
        sw = words_by_sid.get(sid, [])
        ok = any(
            all(sw[i + k] == toks[k] or toks[k] in sw[i + k] for k in range(len(toks)))
            for i in range(max(0, len(sw) - len(toks) + 1))
        )
        if not ok:
            issues.append(f"{where} cue '{cue}' not found in timing words (check 'say' spelling)")

    for sc in spec.get("scenes", []):
        sid = sc.get("id", "?")
        for key in ("start", "end", "pillAt", "rightAt", "opAt", "cutAt", "stampAt", "secondAt", "photoAt", "footerAt", "subAt", "takeawayAt", "insetAt"):
            check(f"scene:{sid}/{key}", sc.get(key))
        for lst_key in ("highlights", "ovals", "zooms", "shots", "beats", "stages", "phases", "callouts", "rows", "bars", "slices", "pins", "items", "arrows", "steps", "tiers", "lines", "sfx", "cards", "bullets", "slides", "columns"):
            for i, el in enumerate(sc.get(lst_key, [])):
                if isinstance(el, dict):
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("at"))
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("rightAt"))
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("hideAt"))
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("pillAt"))
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("wipeAt"))
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("stampAt"))
                    check(f"scene:{sid}/{lst_key}[{i}]", el.get("metricAt"))
                    for si, st in enumerate(el.get("stats", [])):
                        if isinstance(st, dict):
                            check(f"scene:{sid}/{lst_key}[{i}].stats[{si}]", st.get("at"))
    return issues


def count_visual_beats(spec):
    """Count narrative visual beats fairly without incentivizing multi-box photoCollage spam."""
    beats = 0
    for sc in spec.get("scenes", []):
        st = sc.get("type", "")
        if st in ("rapidMontage", "montageOutro"):
            beats += max(1, len(sc.get("shots", [])))
        elif st in ("kineticHook", "caibatColdOpen"):
            beats += max(1, len(sc.get("beats", [])))
        elif st == "storyCanvas":
            beats += max(2, len(sc.get("stages", []) or sc.get("phases", []) or sc.get("cards", [])))
        elif st == "recFootage":
            beats += (2 if sc.get("video") else 1) + (1 if sc.get("pill") else 0)
        elif st == "statementCard":
            beats += 2 + (1 if sc.get("sub") or sc.get("mode") == "portrait" else 0)
        elif st == "typewriterBeat":
            beats += 2
        elif st == "photoCollage":
            # Cap at 2 so 4-card collages get no artificial density bonus over clean single-focus scenes
            beats += min(2, max(1, len(sc.get("cards", []))))
        elif st == "vsPhotoDuel":
            beats += max(2, len(sc.get("columns", [])))
        elif st == "browserShowcase":
            beats += max(1, len(sc.get("slides", [])))
        elif st == "editorialSplit":
            beats += 2 + (1 if sc.get("subPhoto") or sc.get("secondPhoto") or sc.get("subVideo") or sc.get("secondVideo") or len(sc.get("photos", [])) > 1 else 0) + min(2, len(sc.get("bullets", [])) // 2)
        elif st == "newsCard":
            beats += 2 + (1 if sc.get("articlePhoto") else 0)
        elif st == "pinMap":
            beats += 2 + (1 if sc.get("insetPhoto") or sc.get("insetVideo") else 0)
        elif st == "priceTable":
            beats += 1 + min(3, max(1, len(sc.get("rows", [])) // 2))
        elif st == "darkChart":
            beats += 1 + min(2, max(1, len(sc.get("bars", [])) // 2))
        elif st in ("pieSplit", "photoCompare", "chapterBumper"):
            beats += 2
        elif st == "verticalChain":
            beats += min(3, max(1, len(sc.get("steps", []))))
        elif st == "phoneShowcase":
            beats += max(1, len(sc.get("photos", [])))
        else:
            beats += 1
    return beats


def audit_caibat_script(spec, dur, timing, allow_short=False):
    warns = []
    all_narr = [n for sc in spec.get("scenes", []) for n in sc.get("narration", [])]
    if not all_narr:
        return warns
    full_txt = " ".join((n.get("text") or n.get("say") or "") for n in all_narr)
    low_txt = full_txt.lower()
    syl_count = sum(len((n.get("say") or n.get("text") or "").split()) for n in all_narr)

    if not allow_short and (dur < 330 or len(all_narr) < 38 or syl_count < 1300):
        warns.append(f"[SHORT_EPISODE] Full @caibat5.0 target is >=330s / >=38 sentences / >=1300 spoken syllables (got {dur:.1f}s, {len(all_narr)} sentences, {syl_count} syl; pass --allow-short for teasers).")

    for bad in ("quý vị và các bạn", "chúng ta có thể thấy", "như đã trình bày", "kính thưa", "xin trân trọng"):
        if bad in low_txt:
            warns.append(f"[STIFF_TONE] Formal textbook phrase '{bad}' found; rewrite into '@caibat5.0' spoken tone (tôi / các sếp / anh em).")

    t_sents = timing.get("sentences", []) if timing else []
    open_60 = " ".join(s.get("text", "") for s in t_sents if float(s.get("start", 999)) <= 65.0).lower()
    if "bắt đầu cùng tôi" not in open_60 and "câu chuyện" not in open_60:
        warns.append("[CAIBAT_OPENING] Opening 60s lacks signature '@caibat5.0' start cue ('Rồi, bắt đầu cùng tôi luôn các sếp ơi!' or investigation cue).")

    calls_cnt = low_txt.count("các sếp") + low_txt.count("anh em")
    colloq_cnt = sum(low_txt.count(k) for k in ("nè", "cái đã", "mỗi ngày", "mặt bằng", "nghịch lý", "trớ trêu", "nghe thì"))
    if (not allow_short and calls_cnt < 8) or colloq_cnt < 4:
        warns.append(f"[LOW_VOICE_DNA] @caibat5.0 voice markers thin (các sếp/anh em={calls_cnt}, colloquial/unit cues={colloq_cnt}); weave natural conversational hooks & unit math.")

    tail_txt = " ".join((n.get("text") or "") for n in all_narr[-2:]).lower()
    if not any(k in tail_txt for k in ("còn các sếp", "bình luận", "hẹn gặp lại")):
        warns.append("[CAIBAT_OUTRO] Final 2 sentences lack '@caibat5.0' signature outro ('Còn các sếp nghĩ sao... hẹn gặp lại các sếp').")
    return warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--step", type=float, default=1.0)
    ap.add_argument("--max-static", type=float, default=6.8)
    ap.add_argument("--allow-short", action="store_true")
    ap.add_argument("--allow-no-video", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    import build as _build
    import prepare_clips
    import vision_sources
    _build.sync_runtime(proj)
    vman_p = os.path.join(proj, "vision_manifest.json")
    vman = json.load(open(vman_p, encoding="utf-8")) if os.path.exists(vman_p) else vision_sources.analyze_project(proj)
    prepare_clips.prepare_project_clips(proj, fps=30)
    spec = json.load(open(os.path.join(proj, "episode.json"), encoding="utf-8"))
    with open(os.path.join(proj, "episode_data.js"), "w", encoding="utf-8") as f:
        f.write("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n")

    errors = []
    warnings = []

    timing = None
    timing_p = os.path.join(proj, "timing.json")
    if os.path.exists(timing_p):
        timing = json.load(open(timing_p, encoding="utf-8"))
        for aw in audit_anchors(spec, timing):
            warnings.append(f"[ANCHOR_MISS] {aw}")

    if not spec.get("sources"):
        warnings.append("[CITATION] episode.json has no primary press/official sources listed.")

    allow_mascot = bool(spec.get("meta", {}).get("allowMascot", False))
    for sc in spec.get("scenes", []):
        if sc.get("type") == "mascotIntercut" and not allow_mascot:
            warnings.append(f"[CRUDE_MASCOT] scene:{sc.get('id')} uses flat SVG mascotIntercut; replace with editorialSplit/photoCollage in v4.0.")

    def check_hero_res(ref, where):
        if not ref or str(ref).startswith(("http://", "https://")):
            return
        fp = ref if os.path.isabs(ref) else os.path.join(proj, "assets", "media", ref) if not str(ref).startswith(("assets/", "runtime/")) else os.path.join(proj, ref)
        if os.path.exists(fp):
            try:
                im_chk = Image.open(fp)
                if im_chk.width < 1150:
                    warnings.append(f"[LOW_RES_HERO] {where} uses '{ref}' ({im_chk.width}x{im_chk.height} < 1150px); swap for [HD >=1200px] photo or use a framed card scene.")
            except Exception:
                pass

    th = spec.get("thumbnail", {})
    if th.get("bgPhoto"):
        check_hero_res(th.get("bgPhoto"), "thumbnail/bgPhoto")
    for sc in spec.get("scenes", []):
        st = sc.get("type")
        sid = sc.get("id", "?")
        if st == "recFootage" and not sc.get("video"):
            check_hero_res(sc.get("photo"), f"scene:{sid}")
        elif st in ("rapidMontage", "montageOutro"):
            for si, sh in enumerate(sc.get("shots", [])):
                if not sh.get("mug") and not sh.get("video"):
                    check_hero_res(sh.get("photo"), f"scene:{sid}.shots[{si}]")
        elif st == "kineticHook":
            for bi, bt in enumerate(sc.get("beats", [])):
                if bt.get("mode") in ("recHero", "crisisStamp") and not bt.get("video"):
                    check_hero_res(bt.get("photo"), f"scene:{sid}.beats[{bi}]")

    clips = []
    max_static = 0.0
    max_span = (0.0, 0.0)
    cur_static = 0.0
    cur_start = 0.0
    prev_arr = None

    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.on("pageerror", lambda e: errors.append(f"[JS_ERROR] {e}"))
        pg.on("console", lambda m: errors.append(f"[CONSOLE] {m.text}") if m.type == "error" else None)

        pg.goto("file:///" + os.path.join(proj, "index.html").replace("\\", "/"))
        pg.wait_for_function("window.__ready === true", timeout=25000)
        pg.wait_for_timeout(300)

        broken = pg.evaluate("""() => Array.from(document.querySelectorAll('img')).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'))""")
        for src in broken:
            errors.append(f"[BROKEN_IMG] {src}")

        dur = float(pg.evaluate("window.__duration"))
        ts = [round(i * a.step, 2) for i in range(int(dur / a.step) + 1)]
        checked_vision_slots = set()
        for t in ts:
            info = pg.evaluate("t => window.__director.inspect(t)", t)
            for u in info["visible"]:
                if u["x1"] < -20 or u["y1"] < -20 or u["x2"] > W + 20 or u["y2"] > H + 20:
                    clips.append(f"t={t:.1f}s ({info['scene']}): {u['id']} clips [{u['x1']},{u['y1']},{u['x2']},{u['y2']}]")

            # Check actual rendered media boxes against Vision face detections (v6.5)
            sc_key = info.get("scene") or ""
            if sc_key and sc_key not in checked_vision_slots and vman:
                checked_vision_slots.add(sc_key)
                mboxes = pg.evaluate("""() => {
                  const out = [];
                  const active = Array.from(document.querySelectorAll('.cb-scene')).find(el => getComputedStyle(el).display !== 'none');
                  if (!active) return out;
                  active.querySelectorAll('img').forEach(im => {
                    if (im.classList.contains('cb-blur-bg') || im.classList.contains('cb-stmt-bg-img')) return;
                    const cs = getComputedStyle(im);
                    if (cs.display === 'none' || parseFloat(cs.opacity || '1') < 0.3 || cs.filter.includes('blur(')) return;
                    const r = im.getBoundingClientRect();
                    if (r.width < 90 || r.height < 90) return;
                    out.push({
                      src: im.getAttribute('src') || '',
                      vref: im.getAttribute('data-vref') || '',
                      w: Math.round(r.width),
                      h: Math.round(r.height),
                      objPos: cs.objectPosition || '50% 50%'
                    });
                  });
                  return out;
                }""")
                for mb in mboxes:
                    key_cand = os.path.basename(mb["vref"] or mb["src"])
                    vm = vman.get(key_cand)
                    if not vm or not vm.get("faces"):
                        continue
                    dst_asp = mb["w"] / max(1.0, float(mb["h"]))
                    parts = re.findall(r"-?\d+(?:\.\d+)?", mb["objPos"])
                    fx_p = float(parts[0]) if len(parts) >= 1 else float(vm.get("focalX", 50.0))
                    fy_p = float(parts[1]) if len(parts) >= 2 else float(vm.get("focalY", 48.0))
                    if vm.get("splitTwoShot") and dst_asp < 1.48:
                        errors.append(
                            f"[VISION_SPLIT_TWO_SHOT] scene:{sc_key} places wide 2-person split shot '{key_cand}' into narrow {mb['w']}x{mb['h']} box (aspect {dst_asp:.2f}), slicing faces at edges! Replace with a solo close-up shot or full 16:9 frame."
                        )
                        continue
                    cbox = vision_sources.simulate_cover_crop_box(vm["width"], vm["height"], dst_asp, fx_p, fy_p)
                    cerr = vision_sources.check_face_clipped_in_crop(vm["faces"], cbox, vm.get("layout", ""))
                    if cerr:
                        errors.append(
                            f"[VISION_FACE_CLIPPED] scene:{sc_key} cuts face in '{key_cand}' ({mb['w']}x{mb['h']}, objPos={mb['objPos']}): {cerr}"
                        )

            jpg = pg.screenshot(type="jpeg", quality=60)
            im = Image.open(io.BytesIO(jpg)).convert("RGB").resize((320, 180))
            arr = np.asarray(im, dtype=np.int16)
            if prev_arr is not None:
                diff = float(np.abs(arr - prev_arr).mean())
                if diff < 0.35:
                    if cur_static == 0.0:
                        cur_start = max(0.0, t - a.step)
                    cur_static += a.step
                    if cur_static > max_static:
                        max_static = cur_static
                        max_span = (cur_start, t)
                else:
                    cur_static = 0.0
            prev_arr = arr
        b.close()

    for c in clips[:8]:
        warnings.append(f"[CLIP] {c}")
    if max_static > a.max_static:
        warnings.append(f"[STATIC_HOLD] Longest near-static run is {max_static:.1f}s (t={max_span[0]:.1f}s..{max_span[1]:.1f}s, limit {a.max_static:.1f}s)")

    visual_beats = count_visual_beats(spec)
    sec_per_beat = round(dur / max(1, visual_beats), 2)
    if sec_per_beat > 5.5:
        warnings.append(f"[LOW_VISUAL_DENSITY] {visual_beats} visual beats across {dur:.1f}s ({sec_per_beat:.2f}s/beat > 5.5s target; weave B-roll recFootage, statementCard, editorialSplit, or rapidMontage)")
    import audit_script
    sc_warns, sc_metrics = audit_script.evaluate_script(
        spec, dur=dur, timing=timing, allow_short=a.allow_short, allow_no_video=a.allow_no_video, proj=proj
    )
    warnings.extend(sc_warns)

    # Run mandatory 6-layer Display Content <-> Spoken Script & Image OCR Audit (v5.3/v6.0)
    import audit_content
    c_rep = audit_content.run_audit(proj, strict_warnings=False)
    for ce in c_rep.get("errors", []):
        if ce not in errors:
            errors.append(ce)
    for cw in c_rep.get("warnings", []):
        if cw not in warnings:
            warnings.append(cw)

    report = {
        "passed": len(errors) == 0,
        "duration": dur,
        "visual_beats": visual_beats,
        "sec_per_beat": sec_per_beat,
        "max_static_hold_sec": round(max_static, 2),
        "script_metrics": sc_metrics,
        "errors": errors,
        "warnings": warnings,
    }
    os.makedirs(os.path.join(proj, "qc"), exist_ok=True)
    rp = os.path.join(proj, "qc", "validation_report.json")
    json.dump(report, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print(f"=== VALIDATION {'PASS' if report['passed'] else 'FAIL'} ===")
    print(f"  Duration: {dur:.1f}s | Visual beats: {visual_beats} ({sec_per_beat:.2f}s/beat) | Max static hold: {max_static:.1f}s | Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print("  ERROR:", e)
    for w in warnings:
        print("  WARN: ", w)
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()

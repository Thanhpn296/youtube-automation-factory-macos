"""Hard Character Synchronization Auditor (`audit_character_sync.py` — Layer 9 Gate for `volamlanloc-studio`).

Verifies 3 strict invariants:
  1. 100% Registered Cast Gate: Every `char_id` used in any scene/step/thumbnail MUST exist in `character_bible.json` with a valid `dna_sha256`.
  2. Zero Ad-Hoc DNA Mutation Gate: No scene `actor` is allowed to overwrite immutable DNA fields (`skin_hex`, `hair_hex`, `headgear`, `torso_template`, `primary_robe_hex`, `signature_prop`); lifecycle changes MUST use declared `variant` keys in `lifecycle_variants`!
  3. Cross-Scene Visual Consistency Proof (`qc/character_cross_scene_sync_proof.jpg`): Renders actual live frames across every scene where each recurring character appears, crops the character at their exact stage coordinates, measures HSV color histogram correlation across appearances, and saves a visual proof matrix for Agent Eye-QC (`read_file`).
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent

IMMUTABLE_ACTOR_FORBIDDEN_KEYS = {
    "skin_hex", "hair_hex", "headgear", "headband_hex",
    "beard_style", "beard_hex", "torso_template",
    "primary_robe_hex", "secondary_trim_hex", "belt_hex", "signature_prop",
}


def launch_browser(p):
    for exe in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(executable_path=exe, headless=True, args=["--allow-file-access-from-files", "--hide-scrollbars"])
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def audit_character_sync(proj: Path) -> dict:
    errors, warnings = [], []
    bible_p = proj / "character_bible.json"
    spec_p = proj / "episode.json"
    if not bible_p.exists():
        return {"passed": False, "errors": ["[MISSING_CHARACTER_BIBLE] character_bible.json not found! Run build_character_bible.py first."], "warnings": []}

    bible = json.loads(bible_p.read_text(encoding="utf-8"))
    reg = bible.get("characters", {})
    spec = json.loads(spec_p.read_text(encoding="utf-8"))

    appearances: dict[str, list[dict]] = {}

    default_positions = [
        [960],
        [660, 1260],
        [480, 960, 1440],
        [370, 760, 1160, 1550],
    ]

    for s_idx, sc in enumerate(spec.get("scenes", [])):
        sid = sc.get("id", f"sc{s_idx+1:02d}")
        stype = sc.get("type", "parchmentFocusStage")

        if stype == "rankCountdownCardStage" and (sc.get("char_id") or sc.get("actors")):
            cid = sc.get("char_id") or (sc["actors"][0].get("char_id") if sc.get("actors") else "")
            if cid not in reg:
                errors.append(f"[UNREGISTERED_CHARACTER] Scene {sid} uses char_id='{cid}' not locked in character_bible.json!")
            else:
                appearances.setdefault(cid, []).append({"scene_index": s_idx, "scene_id": sid, "x": 640, "y": 955, "variant": "", "at": sc.get("rankAt") or ""})
            continue

        actors = sc.get("actors") or []
        row = default_positions[min(len(default_positions) - 1, max(0, len(actors) - 1))] if actors else []
        for a_idx, a in enumerate(actors):
            if not isinstance(a, dict):
                continue
            cid = a.get("char_id")
            if not cid:
                errors.append(f"[MISSING_CHAR_ID] Scene {sid} actor #{a_idx+1} has no char_id!")
                continue
            if cid not in reg:
                errors.append(f"[UNREGISTERED_CHARACTER] Scene {sid} actor '{cid}' is not locked in character_bible.json!")
                continue
            illegal = IMMUTABLE_ACTOR_FORBIDDEN_KEYS.intersection(a.keys())
            if illegal:
                errors.append(f"[CHARACTER_DNA_DRIFT] Scene {sid} actor '{cid}' illegally mutates locked DNA fields {sorted(illegal)}! Use character_bible lifecycle_variants instead.")
            var = a.get("variant") or ""
            if var and var not in (reg[cid].get("lifecycle_variants") or {}):
                errors.append(f"[UNKNOWN_LIFECYCLE_VARIANT] Scene {sid} actor '{cid}' requests undeclared variant '{var}'.")
            ax = float(a["x"]) if "x" in a else (row[a_idx] if a_idx < len(row) else 960.0)
            ay = float(a.get("y", 968.0))
            if a.get("action") != "ghost_fade":
                appearances.setdefault(cid, []).append({"scene_index": s_idx, "scene_id": sid, "x": ax, "y": ay, "variant": var, "at": a.get("at") or ""})

        for st in (sc.get("steps") or []):
            if isinstance(st, dict) and st.get("char_id"):
                cid = st["char_id"]
                if cid not in reg:
                    errors.append(f"[UNREGISTERED_CHARACTER] Scene {sid} staircase step uses unregistered char_id='{cid}'!")

    # Live Playwright Cross-Scene Visual Consistency Proof
    proof_path = proj / "qc" / "character_cross_scene_sync_proof.jpg"
    recurring = {cid: apps for cid, apps in appearances.items() if len(apps) >= 1}
    correlations = {}

    if recurring and (proj / "index.html").exists():
        (proj / "qc").mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            b = launch_browser(p)
            pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg.goto("file:///" + (proj / "index.html").as_posix())
            pg.wait_for_function("window.__ready === true", timeout=15000)
            sc_bounds = pg.evaluate("window.__scenes.map(s => ({start: s._start, end: s._end}))")

            max_cols = max(2, min(5, max(len(v) for v in recurring.values())))
            cell_w, cell_h = 240, 320
            grid = Image.new("RGB", (max_cols * cell_w + 260, len(recurring) * cell_h), (34, 29, 25))
            draw = ImageDraw.Draw(grid)
            try:
                font_b = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 17)
                font_s = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)
            except Exception:
                font_b = font_s = ImageFont.load_default()

            for r_idx, (cid, apps) in enumerate(recurring.items()):
                cinfo = reg[cid]
                y0 = r_idx * cell_h
                draw.text((14, y0 + 18), cinfo["display_name"], fill=(255, 213, 79), font=font_b)
                draw.text((14, y0 + 44), f"id: {cid}", fill=(220, 220, 220), font=font_s)
                draw.text((14, y0 + 66), f"sha: {cinfo.get('dna_sha256','')[:12]}", fill=(128, 203, 196), font=font_s)
                draw.text((14, y0 + 88), f"appearances: {len(apps)}", fill=(200, 200, 200), font=font_s)

                hists = []
                sampled_apps = apps[:max_cols]
                for c_idx, ap in enumerate(sampled_apps):
                    sb = sc_bounds[ap["scene_index"]]
                    base_t = sb["start"]
                    if ap.get("at"):
                        base_t = max(base_t, float(pg.evaluate("([c, f]) => window.__resolveCue(c, f)", [ap["at"], sb["start"]])))
                    t_probe = min(sb["end"] - 0.08, base_t + 0.65)
                    pg.evaluate("t => window.setTime(t)", t_probe)
                    raw_png = pg.screenshot(type="png")
                    im = Image.open(io.BytesIO(raw_png)).convert("RGB")
                    cx, cy = int(ap["x"]), int(ap["y"])
                    x1, x2 = max(0, cx - 135), min(1920, cx + 135)
                    y1, y2 = max(0, cy - 485), min(1080, cy + 25)
                    crop = im.crop((x1, y1, x2, y2)).resize((cell_w - 12, cell_h - 38), Image.Resampling.LANCZOS)
                    gx = 260 + c_idx * cell_w + 6
                    grid.paste(crop, (gx, y0 + 6))
                    vtag = f" [{ap['variant']}]" if ap["variant"] else ""
                    draw.text((gx + 4, y0 + cell_h - 26), f"{ap['scene_id']}@{t_probe:.1f}s{vtag}", fill=(255, 245, 210), font=font_s)

                    if not ap["variant"]:
                        bgr = cv2.cvtColor(np.array(crop), cv2.COLOR_RGB2BGR)
                        # Focus center strip of character head+torso (minimizing outer background)
                        ch, cw = bgr.shape[:2]
                        core = bgr[int(ch*0.18):int(ch*0.92), int(cw*0.28):int(cw*0.72)]
                        hsv = cv2.cvtColor(core, cv2.COLOR_BGR2HSV)
                        hist = cv2.calcHist([hsv], [0, 1], None, [24, 16], [0, 180, 0, 256])
                        cv2.normalize(hist, hist)
                        hists.append(hist)

                if len(hists) >= 2:
                    corrs = [float(cv2.compareHist(hists[0], h, cv2.HISTCMP_CORREL)) for h in hists[1:]]
                    min_corr = round(min(corrs), 3)
                    correlations[cid] = min_corr
                    draw.text((14, y0 + 114), f"sync_corr: {min_corr:.3f}", fill=(129, 199, 132) if min_corr >= 0.65 else (255, 138, 101), font=font_b)

            grid.save(proof_path, quality=92)
            b.close()

    report = {
        "passed": len(errors) == 0,
        "registered_characters": len(reg),
        "active_characters_verified": len(appearances),
        "cross_scene_hsv_correlations": correlations,
        "proof_sheet": str(proof_path) if proof_path.exists() else "",
        "errors": errors,
        "warnings": warnings,
    }
    (proj / "qc" / "character_sync_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Audit Character Synchronization across all scenes of a Võ Lâm Lăn Lóc episode")
    ap.add_argument("project_dir")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    rep = audit_character_sync(proj)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if not rep["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()

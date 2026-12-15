"""Build & Lock `character_bible.json` + `character_bible.js` + Render `qc/character_turnaround_sheet.jpg` (`volamlanloc-studio`).

Guarantees 100% deterministic Character Synchronization across every scene of an episode and across the entire Kim Dung / Historical universe.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
CANONICAL_PATH = SKILL_DIR / "references" / "canonical_wuxia_characters.json"

ROBE_PALETTE = [
    ("#3B5E9C", "#FFFFFF", "#233A63"),
    ("#5E8C6A", "#F2F7F4", "#36543E"),
    ("#7D4E6D", "#F7EEF4", "#4A2C40"),
    ("#8C5A3C", "#F5EBE2", "#523320"),
    ("#4A6B82", "#EBF2F7", "#2B404F"),
    ("#6B5B8E", "#F0ECF7", "#3E3454"),
    ("#9E473B", "#F7ECEA", "#5E2820"),
]


def compute_dna_hash(dna: dict) -> str:
    keys = [
        "char_id", "skin_hex", "hair_hex", "headgear", "headband_hex",
        "beard_style", "beard_hex", "torso_template", "primary_robe_hex",
        "secondary_trim_hex", "belt_hex", "signature_prop",
    ]
    payload = json.dumps({k: dna.get(k) for k in keys}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def synthesize_fallback_dna(cid: str) -> dict:
    h = int(hashlib.sha256(cid.encode("utf-8")).hexdigest(), 16)
    p, s, b = ROBE_PALETTE[h % len(ROBE_PALETTE)]
    disp = " ".join(w.capitalize() for w in cid.split("_"))
    dna = {
        "char_id": cid,
        "display_name": disp,
        "aliases": [],
        "work": "Giang Hồ",
        "faction": "Võ Lâm",
        "skin_hex": "#FCE6D4",
        "hair_hex": "#221E1D",
        "headgear": "topknot_headband",
        "headband_hex": p,
        "beard_style": "none",
        "beard_hex": "#221E1D",
        "torso_template": "hanfu_robe",
        "primary_robe_hex": p,
        "secondary_trim_hex": s,
        "belt_hex": b,
        "signature_prop": "jian_sword" if (h % 2 == 0) else "none",
        "source": "deterministic_sha256_fallback",
    }
    dna["dna_sha256"] = compute_dna_hash(dna)
    return dna


def launch_browser(p):
    for exe in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(executable_path=exe, headless=True, args=["--allow-file-access-from-files", "--hide-scrollbars"])
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def collect_episode_char_ids(spec: dict) -> list[str]:
    ordered = []
    seen = set()

    def _add(cid):
        if cid and isinstance(cid, str) and cid not in seen:
            seen.add(cid)
            ordered.append(cid)

    for cid in (spec.get("thumbnail", {}).get("characters") or []):
        _add(cid)
    for sc in (spec.get("scenes") or []):
        _add(sc.get("char_id"))
        for a in (sc.get("actors") or []):
            if isinstance(a, dict):
                _add(a.get("char_id"))
        for st in (sc.get("steps") or []):
            if isinstance(st, dict):
                _add(st.get("char_id"))
    return ordered


def build_bible(proj: Path, ledger_path: Path | None = None) -> dict:
    canon_db = json.loads(CANONICAL_PATH.read_text(encoding="utf-8"))
    canon_chars = canon_db.get("characters", {})

    ledger_chars = {}
    if ledger_path and ledger_path.exists():
        ldata = json.loads(ledger_path.read_text(encoding="utf-8"))
        ledger_chars = ldata.get("characters", {})
    elif (proj / "character_cast_ledger.json").exists():
        ldata = json.loads((proj / "character_cast_ledger.json").read_text(encoding="utf-8"))
        ledger_chars = ldata.get("characters", {})

    spec_p = proj / "episode.json"
    spec = json.loads(spec_p.read_text(encoding="utf-8")) if spec_p.exists() else {}
    custom_overrides = spec.get("characters") or {}

    all_ids = []
    for cid in list(ledger_chars.keys()) + collect_episode_char_ids(spec) + list(custom_overrides.keys()):
        if cid and cid not in all_ids:
            all_ids.append(cid)

    characters = {}
    for cid in all_ids:
        if cid in custom_overrides:
            base = dict(canon_chars.get(cid) or ledger_chars.get(cid) or synthesize_fallback_dna(cid))
            base.update(custom_overrides[cid])
            base["char_id"] = cid
            base["source"] = "episode_explicit_lock"
        elif cid in canon_chars:
            base = dict(canon_chars[cid])
            base["source"] = "canonical_universe_registry"
        elif cid in ledger_chars:
            base = dict(ledger_chars[cid])
        else:
            base = synthesize_fallback_dna(cid)
        base["dna_sha256"] = compute_dna_hash(base)
        characters[cid] = base

    bible = {
        "schema": "volamlanloc_character_bible_v1",
        "character_count": len(characters),
        "characters": characters,
    }
    (proj / "character_bible.json").write_text(json.dumps(bible, ensure_ascii=False, indent=2), encoding="utf-8")
    (proj / "character_bible.js").write_text("window.CHARACTER_BIBLE = " + json.dumps(bible, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    render_turnaround_sheet(proj, bible)
    return bible


def render_turnaround_sheet(proj: Path, bible: dict) -> Path:
    (proj / "qc").mkdir(parents=True, exist_ok=True)
    rig_js = (SKILL_DIR / "runtime" / "character_rig.js").read_text(encoding="utf-8")
    chars = list(bible["characters"].values())
    cols = min(4, max(1, len(chars)))
    rows = max(1, (len(chars) + cols - 1) // cols)
    w = cols * 380
    h = rows * 520 + 70

    html = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }}
  body {{ width: {w}px; height: {h}px; background: #26221E; color: #FAF3E6; padding: 14px; }}
  .hdr {{ font-size: 22px; font-weight: 900; margin-bottom: 12px; color: #FFD54F; }}
  .grid {{ display: grid; grid-template-columns: repeat({cols}, 1fr); gap: 12px; }}
  .card {{ background: #D4A875; border: 3px solid #2D2520; border-radius: 12px; height: 492px; position: relative; overflow: hidden; }}
  .meta {{ position: absolute; bottom: 0; left: 0; right: 0; background: rgba(32,26,22,0.9); padding: 8px 10px; font-size: 12px; line-height: 1.35; }}
  .sha {{ color: #80CBC4; font-family: Consolas, monospace; }}
</style></head><body>
  <div class="hdr">VÕ LÂM LĂN LÓC — BẢNG KHÓA ĐỒNG BỘ NHÂN VẬT ({len(chars)} RIGS LOCKED)</div>
  <div class="grid" id="g"></div>
  <script>window.CHARACTER_BIBLE = {json.dumps(bible, ensure_ascii=False)};</script>
  <script>{rig_js}</script>
  <script>
    const chars = Object.values(window.CHARACTER_BIBLE.characters);
    const ctx = {{ resolveCue: () => 0, isAudioActiveAt: () => false, visualLead: 0 }};
    document.getElementById("g").innerHTML = chars.map(c => `
      <div class="card">
        <svg width="360" height="430" viewBox="0 0 360 430">
          ${{window.VLL_RIG.renderLatDatActorSVG({{char_id: c.char_id, x: 180, y: 412, scale: 0.78, expression: "neutral", showNameplate: true}}, 0.5, 0, ctx)}}
        </svg>
        <div class="meta">
          <div><b>${{c.display_name}}</b> (<code>${{c.char_id}}</code>)</div>
          <div>${{c.faction || ""}} · prop: <code>${{c.signature_prop}}</code></div>
          <div class="sha">dna_sha256: ${{c.dna_sha256}}</div>
        </div>
      </div>
    `).join("");
    window.__sheetReady = true;
  </script>
</body></html>"""

    tmp_html = proj / "qc" / "_turnaround.html"
    out_jpg = proj / "qc" / "character_turnaround_sheet.jpg"
    tmp_html.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto("file:///" + tmp_html.as_posix())
        pg.wait_for_function("window.__sheetReady === true", timeout=10000)
        pg.screenshot(path=str(out_jpg), type="jpeg", quality=92)
        b.close()
    try:
        tmp_html.unlink()
    except Exception:
        pass
    return out_jpg


def main() -> None:
    ap = argparse.ArgumentParser(description="Build & lock Võ Lâm Lăn Lóc character_bible.json + turnaround sheet")
    ap.add_argument("project_dir")
    ap.add_argument("--ledger", default="", help="Optional path to character_cast_ledger.json from volamlanloc-scriptwriter")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    lp = Path(args.ledger).resolve() if args.ledger else None
    bible = build_bible(proj, lp)
    print(f"[CHARACTER BIBLE LOCKED] {bible['character_count']} characters -> {proj / 'character_bible.json'}")
    print(f"[TURNAROUND SHEET] -> {proj / 'qc' / 'character_turnaround_sheet.jpg'}")


if __name__ == "__main__":
    main()

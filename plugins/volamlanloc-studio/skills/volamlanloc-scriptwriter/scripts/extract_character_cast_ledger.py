"""Extract & Lock Character Synchronization Cast Ledger (`character_cast_ledger.json`) from a Võ Lâm Lăn Lóc spoken script."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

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


def slugify_vi(text: str) -> str:
    s = text.replace("Đ", "D").replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s.lower()).strip("_")
    return s or "char_unknown"


def compute_dna_hash(dna: dict) -> str:
    keys = [
        "char_id", "skin_hex", "hair_hex", "headgear", "headband_hex",
        "beard_style", "beard_hex", "torso_template", "primary_robe_hex",
        "secondary_trim_hex", "belt_hex", "signature_prop",
    ]
    payload = json.dumps({k: dna.get(k) for k in keys}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def synthesize_deterministic_dna(name: str, role_hint: str = "", prop_hint: str = "") -> dict:
    cid = slugify_vi(name)
    h = int(hashlib.sha256(cid.encode("utf-8")).hexdigest(), 16)
    hint = f"{name} {role_hint} {prop_hint}".lower()

    primary, trim, belt = ROBE_PALETTE[h % len(ROBE_PALETTE)]
    skin = "#FCE6D4" if (h % 3 != 0) else "#F4D6C0"
    hair = "#221E1D"
    headgear = "topknot_headband"
    headband = primary
    beard = "none"
    beard_hex = "#221E1D"
    torso = "hanfu_robe"
    prop = "none"

    if any(k in hint for k in ("vua", "hoàng đế", "thái tông", "cao tông", "khang hy", "càn long")):
        headgear, headband, torso, primary, trim, belt = "imperial_mien_luu_crown", "#E5AF44", "imperial_dragon_robe", "#E3AE42", "#9E2A22", "#8C5A1B"
        beard = "handlebar_mustache"
    elif any(k in hint for k in ("hòa thượng", "thiền sư", "đại sư", "phương trượng", "tăng", "chùa", "thiếu lâm")):
        headgear, torso, primary, trim, belt = "bald_monk_dots", "monk_kasaya", "#C88A4B", "#9E3628", "#6E4726"
    elif any(k in hint for k in ("nữ", "cô nương", "tiên tử", "công chúa", "phu nhân", "tiểu muội", "thánh cô", "ni cô", "mỹ nhân")):
        headgear, headband, skin = "female_flower_bun", "#E88CA5", "#FCE8DA"
    elif any(k in hint for k in ("tướng", "nguyên soái", "thống chế", "giáp", "tiên phong")):
        headgear, headband, torso, beard, prop = "song_general_helmet", "#E3A83B", "lamellar_armor", "handlebar_mustache", "red_tassel_spear"
    elif any(k in hint for k in ("tể tướng", "thượng thư", "tri huyện", "quan", "đại thần")):
        headgear, headband, beard = "song_official_osa_hat", "#232226", "handlebar_mustache"
    elif any(k in hint for k in ("ăn mày", "cái bang", "trưởng lão túi")):
        headgear, torso, primary, trim, prop = "beggar_ragged_hair", "beggar_patched_robe", "#8B7762", "#5E4F40", "green_bamboo_staff"
    elif any(k in hint for k in ("lão", "sư phụ", "chưởng môn", "đạo trưởng")):
        headgear, beard, hair, beard_hex = "scholar_square_hat", "long_scholar_goatee", "#8E8A84", "#EFECE6"

    if "kiếm" in hint:
        prop = "jian_sword"
    elif "đao" in hint:
        prop = "broad_saber_dao"
    elif "thương" in hint or "giáo" in hint:
        prop = "red_tassel_spear"
    elif "bổng" in hint or "gậy" in hint:
        prop = "green_bamboo_staff"
    elif "phất trần" in hint:
        prop = "white_fly_whisk"
    elif "quạt" in hint:
        prop = "folding_fan"
    elif "xà trượng" in hint or "rắn" in hint:
        prop = "twin_snake_staff"
    elif "búa" in hint or "rìu" in hint:
        prop = "crescent_battle_axe"
    elif "đàn" in hint or "cầm" in hint:
        prop = "guqin_zither"

    dna = {
        "char_id": cid,
        "display_name": name,
        "aliases": [],
        "work": "Custom Wuxia Dossier",
        "faction": role_hint or "Giang Hồ",
        "skin_hex": skin,
        "hair_hex": hair,
        "headgear": headgear,
        "headband_hex": headband,
        "beard_style": beard,
        "beard_hex": beard_hex,
        "torso_template": torso,
        "primary_robe_hex": primary,
        "secondary_trim_hex": trim,
        "belt_hex": belt,
        "signature_prop": prop,
        "source": "deterministic_sha256_synthesizer",
    }
    dna["dna_sha256"] = compute_dna_hash(dna)
    return dna


def extract_cast_from_script(script_md_path: Path, out_json_path: Path | None = None) -> dict:
    raw = script_md_path.read_text(encoding="utf-8")
    canon_db = json.loads(CANONICAL_PATH.read_text(encoding="utf-8"))
    canon_chars = canon_db.get("characters", {})
    corrections = canon_db.get("canonical_spelling_corrections", {})

    spoken_text = raw
    m_sp = re.search(r"##\s*Kịch bản nói\s*\n(.*?)(?=\n##\s+|\Z)", raw, flags=re.DOTALL | re.IGNORECASE)
    if m_sp:
        spoken_text = m_sp.group(1).strip()

    spelling_warnings = []
    for wrong, right in corrections.items():
        if re.search(rf"\b{re.escape(wrong)}\b", spoken_text):
            spelling_warnings.append({"found": wrong, "canonical": right})

    cast: dict[str, dict] = {}
    for cid, cdata in canon_chars.items():
        names_to_check = [cdata["display_name"]] + list(cdata.get("aliases") or [])
        total_hits = 0
        first_pos = 10**9
        for nm in names_to_check:
            for m in re.finditer(rf"\b{re.escape(nm)}\b", spoken_text):
                total_hits += 1
                first_pos = min(first_pos, m.start())
        if total_hits > 0:
            entry = dict(cdata)
            entry["source"] = "canonical_universe_registry"
            entry["mention_count"] = total_hits
            entry["first_char_offset"] = first_pos
            entry["dna_sha256"] = compute_dna_hash(entry)
            cast[cid] = entry

    for m in re.finditer(r"CHAR:\s*([^|\n]+)\|\s*([^|\n]+)(?:\|\s*([^\n]+))?", raw):
        nm = m.group(1).strip()
        role = m.group(2).strip()
        prop = (m.group(3) or "").strip()
        cid = slugify_vi(nm)
        if cid not in cast:
            dna = synthesize_deterministic_dna(nm, role_hint=role, prop_hint=prop)
            hits = len(re.findall(rf"\b{re.escape(nm)}\b", spoken_text))
            dna["mention_count"] = max(1, hits)
            dna["first_char_offset"] = spoken_text.find(nm) if nm in spoken_text else 999999
            cast[cid] = dna

    ordered_cast = sorted(cast.values(), key=lambda x: (x.get("first_char_offset", 999999), -x.get("mention_count", 0)))
    ledger = {
        "script_path": str(script_md_path.resolve()),
        "style_engine": "volamlanloc_modular_svg_lat_dat_v1",
        "character_count": len(ordered_cast),
        "spelling_drift_warnings": spelling_warnings,
        "characters": {c["char_id"]: c for c in ordered_cast},
        "cast_order": [c["char_id"] for c in ordered_cast],
    }
    if out_json_path:
        out_json_path.parent.mkdir(parents=True, exist_ok=True)
        out_json_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    return ledger


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract & lock Võ Lâm Lăn Lóc Character Cast Ledger from spoken_script.md")
    ap.add_argument("spoken_script", help="Path to spoken_script.md")
    ap.add_argument("-o", "--out", default="", help="Output character_cast_ledger.json path")
    args = ap.parse_args()

    sp = Path(args.spoken_script).resolve()
    out_p = Path(args.out).resolve() if args.out else (sp.parent / "character_cast_ledger.json")
    ledger = extract_cast_from_script(sp, out_p)
    print(f"[CHARACTER LEDGER LOCKED] {ledger['character_count']} characters synchronized -> {out_p}")
    for cid in ledger["cast_order"]:
        c = ledger["characters"][cid]
        print(f"  - {c['display_name']} ({cid}) | headgear={c['headgear']} | robe={c['primary_robe_hex']} | prop={c['signature_prop']} | sha={c['dna_sha256']} | mentions={c['mention_count']}")
    if ledger["spelling_drift_warnings"]:
        print("[WARN] Spelling drift detected:", ledger["spelling_drift_warnings"])


if __name__ == "__main__":
    main()

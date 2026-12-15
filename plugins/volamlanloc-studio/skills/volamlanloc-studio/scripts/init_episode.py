"""Initialize a Võ Lâm Lăn Lóc episode workspace, lock 100% verbatim spoken script & lock Character Synchronization Bible."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def _extract_spoken_section(raw_md: str) -> str:
    if not re.search(r"^#{1,3}\s+", raw_md, flags=re.MULTILINE):
        return raw_md.strip()
    lines, cur = [], None
    for ln in raw_md.splitlines():
        hm = re.match(r"^#{1,3}\s+(.+)$", ln.strip())
        if hm:
            tl = hm.group(1).lower()
            if any(k in tl for k in ("kịch bản nói", "lời đọc", "lời bình", "spoken", "voiceover")):
                cur = "spoken"
            else:
                cur = "other"
            continue
        if ln.strip().startswith("---"):
            continue
        if cur == "spoken":
            lines.append(re.sub(r"^>\s?", "", ln))
    out = "\n".join(lines).strip()
    return out if out else "\n".join(x for x in raw_md.splitlines() if not x.strip().startswith("#")).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--title", default="Võ Lâm Lăn Lóc Tập Mới")
    ap.add_argument("--spoken-script", help="Path to certified spoken_script.md from volamlanloc-scriptwriter")
    ap.add_argument("--character-ledger", help="Path to character_cast_ledger.json from volamlanloc-scriptwriter")
    ap.add_argument("--projects-root", default=str(Path.home() / "Downloads" / "volamlanloc-studio-projects"))
    args = ap.parse_args()

    proj = Path(args.projects_root) / args.slug
    for sub in ("assets/characters", "qc", "out", "runtime"):
        (proj / sub).mkdir(parents=True, exist_ok=True)

    for fn in ("style.css", "character_rig.js", "scenes.js", "engine.js"):
        shutil.copy2(SKILL_DIR / "runtime" / fn, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        shutil.copy2(SKILL_DIR / "runtime" / fn, proj / fn)

    if args.character_ledger and Path(args.character_ledger).exists():
        shutil.copy2(args.character_ledger, proj / "character_cast_ledger.json")
    elif args.spoken_script and (Path(args.spoken_script).parent / "character_cast_ledger.json").exists():
        shutil.copy2(Path(args.spoken_script).parent / "character_cast_ledger.json", proj / "character_cast_ledger.json")

    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))

    seeded_scenes = []
    if args.spoken_script and Path(args.spoken_script).exists():
        raw_s = Path(args.spoken_script).read_text(encoding="utf-8")
        spoken_clean = _extract_spoken_section(raw_s)
        (proj / "spoken_script_lock.txt").write_text(spoken_clean + "\n", encoding="utf-8")
        sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", spoken_clean) if s.strip()]
        for idx, st in enumerate(sents, 1):
            seeded_scenes.append({
                "id": f"sc{idx:02d}",
                "type": "parchmentFocusStage",
                "mood": "scheming_pizzicato",
                "transition": "cut",
                "topBeat": "",
                "actors": [],
                "narration": [{"id": f"n{idx}", "text": st}],
            })

    ep_path = proj / "episode.json"
    if not ep_path.exists():
        sample = {
            "meta": {
                "title": args.title,
                "voice": profile["audio_locks"]["default_voice"],
                "rate": profile["audio_locks"]["tts_rate"],
            },
            "sources": [],
            "thumbnail": {
                "topTag": "VÕ LÂM LĂN LÓC",
                "line1": args.title.upper()[:28],
                "line2": "",
                "characters": [],
                "parodyLabels": {},
            },
            "scenes": seeded_scenes,
        }
        ep_path.write_text(json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8")

    (proj / "timing_data.js").write_text("window.TIMING_DATA = {duration: 5, sentences: [], words: []};\n", encoding="utf-8")
    (proj / "clip_manifest.js").write_text("window.CLIP_MANIFEST = {};\n", encoding="utf-8")
    (proj / "vision_manifest.js").write_text("window.VISION_MANIFEST = {};\n", encoding="utf-8")
    subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "build_character_bible.py"), str(proj)], check=True)
    print(f"Initialized Võ Lâm Lăn Lóc project -> {proj}" + (f" (locked {len(seeded_scenes)} spoken sentences verbatim!)" if seeded_scenes else ""))


if __name__ == "__main__":
    main()

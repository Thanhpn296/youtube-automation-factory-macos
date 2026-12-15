"""Initialize a standalone Misha AI episode workspace for AI-Agent video authoring."""
import argparse
import json
import shutil
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--title", default="Tập mới Misha AI")
    ap.add_argument("--repo", default="", help="Optional owner/repo on GitHub (e.g. debpalash/VoiceStudio)")
    ap.add_argument("--projects-root", default=str(Path.home() / "Downloads" / "misha-ai-projects"))
    args = ap.parse_args()

    proj = Path(args.projects_root) / args.slug
    for sub in (
        "assets/github",
        "assets/logos",
        "assets/characters",
        "assets/panels",
        "assets/clips",
        "assets/harvest",
        "assets/clip_frames",
        "qc",
        "out",
        "runtime",
    ):
        (proj / sub).mkdir(parents=True, exist_ok=True)

    for fn in ("style.css", "draw_kit.js", "scenes.js", "engine.js"):
        shutil.copy2(SKILL_DIR / "runtime" / fn, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        shutil.copy2(SKILL_DIR / "runtime" / fn, proj / fn)

    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    ep_path = proj / "episode.json"
    if not ep_path.exists():
        repo_clean = args.repo.strip()
        sources = [{"title": repo_clean, "url": f"https://github.com/{repo_clean}"}] if repo_clean else []
        sample = {
            "meta": {
                "title": args.title,
                "brandName": "MISHA AI",
                "brandTag": "AI",
                "voice": profile["audio_locks"]["default_voice"],
                "temperature": profile["audio_locks"].get("tts_temperature", 0.58),
                "rate": profile["audio_locks"]["tts_rate"],
                "hardsub": False,
                "showMarquee": False,
            },
            "sources": sources,
            "thumbnail": {
                "topTag": "★ Khám phá Repo AI miễn phí",
                "stampText": "MÃ NGUỒN MỞ MIỄN PHÍ",
                "line1": args.title,
                "line2": "dùng ngay trong 3 bước",
                "subtitle": f"Repo {repo_clean}" if repo_clean else "Mẹo & công cụ AI thực chiến từ Misha AI",
                "chips": ["miễn phí 100%", "dễ áp dụng", "mã nguồn mở"],
            },
            "scenes": [],
        }
        ep_path.write_text(json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "timing_data.js").write_text("window.TIMING_DATA = {duration: 5, sentences: [], words: []};\n", encoding="utf-8")
    (proj / "clip_manifest.js").write_text("window.CLIP_MANIFEST = {};\n", encoding="utf-8")
    print(f"Initialized Misha AI project -> {proj}")


if __name__ == "__main__":
    main()

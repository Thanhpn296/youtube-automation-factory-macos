"""Create a new canvas-explainer project folder (self-contained copy of the engine).

  python new_project.py <slug> [--root C:\\Users\\quyen\\Downloads\\canvas-explainer]
"""
import argparse, os, shutil, json

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INDEX = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="engine/style.css"></head>
<body><div id="stage"></div>
<script>window.ASSET_BASE = 'engine/assets';</script>
<script src="engine/engine.js"></script>
<script src="engine/components.js"></script>
<script src="timing.js"></script>
<script src="scene.js"></script>
</body></html>
"""

SCRIPT = {
    "topic": "",
    "voice": "vi-VN-NamMinhNeural",
    "rate": "+0%",
    "pause_sentence": 0.28,
    "pause_section": 0.22,
    "sections": [
        {"id": "hook", "title": "Hook & nghịch lý", "sentences": ["Câu mở đầu."]}
    ],
}

SCENE = """// scene.js — written by the agent from beats.md. All times come from TIMING (voice is the master clock).
const T = Explainer.Timing(window.TIMING);
const S = Explainer.create({ duration: T.duration, theme: 'spotlight' }); // 'grid' (Rust) or 'spotlight' (Dec 2026)
const P = C.P;

// --- example beat ---
const chip = S.add({ id: 'chip', x: 0, y: 0, html: C.chip(C.logo('rust'), 150) });
chip.show(T.s('hook.1'), 'pop');
S.cam(0, { x: 0, y: 0, z: 1 }, .01);

S.ready();
"""

THUMB = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="engine/style.css">
<style>
  #thumb { width:1280px; height:720px; position:relative; overflow:hidden; display:flex; align-items:center;
    background: radial-gradient(ellipse 65% 75% at 74% 50%, #172336 0%, #0d1016 65%, #090b10 100%);
    font-family: BVP, sans-serif; color:#f4f4f5; }
  #thumb::before { content:''; position:absolute; inset:0; background-image: radial-gradient(rgba(255,255,255,.06) 1px, transparent 1px); background-size: 36px 36px; }
  .left { position:relative; z-index:2; width:52%; padding: 0 40px 0 72px; box-sizing:border-box; }
  .left h1 { margin:0; font-size:74px; font-weight:800; line-height:1.12; letter-spacing:-1px; }
  .left .accent { color:#f0b54a; }
  .left .bar { width:110px; height:6px; border-radius:4px; background:#d9774a; margin:24px 0; }
  .left .sub { font-size:46px; font-weight:700; line-height:1.22; color:#d7dae0; }
  .left .sub em { font-family: LoraI, serif; font-style:italic; color:#d9774a; font-weight:600; }
  .right { position:relative; z-index:2; width:48%; height:100%; display:flex; align-items:center; justify-content:center; padding-right:56px; box-sizing:border-box; }
  .frame { width:500px; height:520px; border-radius:26px; background:rgba(20,24,33,.68); border:1.5px solid #262e3d;
    display:flex; flex-direction:column; align-items:center; justify-content:center; gap:26px; box-shadow: 0 24px 60px rgba(0,0,0,.55); }
</style></head>
<body><div id="thumb">
  <div class="left">
    <h1>Tiêu Đề <span class="accent">Nghịch Lý</span></h1>
    <div class="bar"></div>
    <div class="sub">Dòng phụ ngắn <em>nhấn mạnh</em></div>
  </div>
  <div class="right"><div class="frame" id="visual"></div></div>
</div>
<script>window.ASSET_BASE = 'engine/assets';</script>
<script src="engine/components.js"></script>
<script>
  document.getElementById('visual').innerHTML = C.chip(C.logo('redis'), 190) + C.concept('1 Luồng', 'nhanh nhất hệ thống');
</script>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--root", default=os.path.join(os.path.expanduser("~"), "Downloads", "canvas-explainer"))
    a = ap.parse_args()
    P = os.path.join(a.root, a.slug); os.makedirs(P, exist_ok=True)
    eng = os.path.join(P, "engine")
    if os.path.exists(eng):
        shutil.rmtree(eng)
    shutil.copytree(os.path.join(SKILL, "engine"), eng, ignore=shutil.ignore_patterns("raw"))
    for name, content in [("index.html", INDEX), ("scene.js", SCENE), ("thumb.html", THUMB)]:
        fp = os.path.join(P, name)
        if not os.path.exists(fp):
            open(fp, "w", encoding="utf-8").write(content)
    fp = os.path.join(P, "script.json")
    if not os.path.exists(fp):
        json.dump(SCRIPT, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for name in ["sources.md", "beats.md"]:
        fp = os.path.join(P, name)
        if not os.path.exists(fp):
            open(fp, "w", encoding="utf-8").write(f"# {name[:-3]}\n")
    print(P)


if __name__ == "__main__":
    main()

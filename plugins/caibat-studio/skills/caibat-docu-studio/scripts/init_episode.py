"""Scaffold a self-contained @cáibát5.0 documentary video project.

Usage:
  python init_episode.py <slug> [--out <parent_dir>] [--title "..."]
"""
import argparse
import json
import os
import shutil

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME_SRC = os.path.join(SKILL_ROOT, "runtime")

INDEX_HTML = """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <title>Cái Bát Docu Studio</title>
  <link rel="stylesheet" href="runtime/caibat.css">
</head>
<body>
  <div id="stage"></div>
  <script src="episode_data.js"></script>
  <script src="clip_manifest.js"></script>
  <script src="timing.js"></script>
  <script src="runtime/mascot-vectors.js"></script>
  <script src="runtime/scenes.js"></script>
  <script src="runtime/engine.js"></script>
  <script src="runtime/preview-ui.js"></script>
  <script>window.CaibatEngine.boot();</script>
</body>
</html>
"""

THUMB_HTML = """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <title>Cái Bát Thumbnail (1280x720)</title>
  <link rel="stylesheet" href="runtime/caibat.css">
  <style>
    body { margin: 0; background: #000; }
    .cb-thumb-arrow {
      position: absolute;
      z-index: 26;
      filter: drop-shadow(0 8px 16px rgba(0,0,0,0.65));
    }
    .cb-thumb-subcard {
      position: absolute;
      z-index: 20;
      border: 4px solid #ffffff;
      border-radius: 10px;
      overflow: hidden;
      box-shadow: 0 16px 38px rgba(0,0,0,0.65);
    }
    .cb-thumb-subcard img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .cb-thumb-tag {
      position: absolute;
      top: 22px;
      right: 26px;
      background: #dc2626;
      color: #ffffff;
      font-size: 24px;
      font-weight: 800;
      padding: 8px 18px;
      border-radius: 8px;
      border: 3px solid #ffd400;
      text-transform: uppercase;
      z-index: 30;
      box-shadow: 0 8px 20px rgba(0,0,0,0.55);
    }
  </style>
</head>
<body>
  <div id="thumb-root" class="cb-thumb"></div>
  <script src="episode_data.js"></script>
  <script src="runtime/mascot-vectors.js"></script>
  <script>
    (function () {
      const th = (window.EPISODE_SPEC && window.EPISODE_SPEC.thumbnail) || {};
      const root = document.getElementById('thumb-root');
      const photoUrl = ref => !ref ? '' : (/^(https?:|assets\/|runtime\/)/.test(ref) ? ref : 'assets/media/' + ref);
      const esc = s => String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;');

      let html = '';
      if (th.bgPhoto) {
        const bgFilter = th.bgBw ? 'filter:grayscale(0.85) contrast(1.22) brightness(0.86)' : 'filter:contrast(1.14) saturate(1.16)';
        html += `<img class="cb-thumb-bg" style="${bgFilter}" src="${photoUrl(th.bgPhoto)}" alt="">`;
      }
      html += `<div class="cb-thumb-drama"></div>`;

      // Signature crimson storm sky & dual jagged lightning arcs (all_12_thumbs.jpg: Viễn Thông A / Tiki)
      if (th.storm !== false) {
        html += `<div class="cb-thumb-storm"></div>
          <svg class="cb-thumb-bolts" viewBox="0 0 1280 720">
            <polyline points="210,0 165,115 225,135 145,275" fill="none" stroke="#ffe066" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>
            <polyline points="165,115 110,165" fill="none" stroke="#ffe066" stroke-width="2.5" stroke-linecap="round" opacity="0.72"/>
            <polyline points="995,0 1045,105 980,130 1065,260" fill="none" stroke="#ffe066" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>
          </svg>`;
      }

      // Optional inset secondary photo (left card) & right documentary card (collages)
      if (th.insetPhoto) {
        const pos = th.insetPos || 'left:34px;top:110px;width:360px;height:250px;transform:rotate(-5deg)';
        html += `<div class="cb-thumb-subcard" style="${pos}"><img src="${photoUrl(th.insetPhoto)}" alt=""></div>`;
      }
      if (th.rightPhoto) {
        const rpos = th.rightPos || 'right:34px;top:118px;width:360px;height:245px;transform:rotate(4.5deg)';
        html += `<div class="cb-thumb-subcard" style="${rpos}"><img src="${photoUrl(th.rightPhoto)}" alt=""></div>`;
      }
      if (th.stampText) {
        html += `<div style="position:absolute;right:46px;bottom:192px;background:#dc2626;color:#ffe000;font-size:38px;font-weight:800;padding:10px 24px;border:4px solid #ffe000;border-radius:10px;transform:rotate(-4deg);box-shadow:0 14px 32px rgba(0,0,0,0.75);z-index:28;text-transform:uppercase">${esc(th.stampText)}</div>`;
      }

      // Optional dramatic red curved arrow pointing at key evidence
      if (th.arrow !== false) {
        const ax = th.arrowX ?? 420, ay = th.arrowY ?? 170, arot = th.arrowRotate ?? 12;
        html += `<div class="cb-thumb-arrow" style="left:${ax}px;top:${ay}px;transform:rotate(${arot}deg)">
          <svg width="210" height="120" viewBox="0 0 210 120">
            <path d="M18 96 Q98 10 176 48" fill="none" stroke="#111" stroke-width="24" stroke-linecap="round"/>
            <path d="M18 96 Q98 10 176 48" fill="none" stroke="#ef233c" stroke-width="15" stroke-linecap="round"/>
            <path d="M150 18 L196 54 L142 74 Z" fill="#ef233c" stroke="#111" stroke-width="5" stroke-linejoin="round"/>
          </svg>
        </div>`;
      }

      // Channel badge top-left
      html += `<div class="cb-thumb-badge">${window.CaibatArt.badgeSvg(54)}</div>`;

      // Optional top-right tag
      if (th.topTag) {
        html += `<div class="cb-thumb-tag">${esc(th.topTag)}</div>`;
      }

      // Mascot reacting (opt-in only in v4.0 — corporate dossiers default to crisp real-photo collages)
      if (th.mascot === true) {
        const mSide = th.mascotSide === 'left' ? ' left' : '';
        html += `<div class="cb-thumb-mascot${mSide}">${window.CaibatArt.mascotSvg(th.mascotPose || 'shrug', th.mascotHeight || 390, th.mascotSide === 'left')}</div>`;
      }

      // 2-line massive yellow/white Vietnamese headline with thick black outline
      html += `<div class="cb-thumb-titles">
        <div class="cb-thumb-l1" style="font-size:${th.line1Size || 62}px">${esc(th.line1 || 'SỰ THẬT PHÍA SAU')}</div>
        <div class="cb-thumb-l2" style="font-size:${th.line2Size || 74}px">${esc(th.line2 || 'CÚ LỪA CHẤN ĐỘNG!')}</div>
      </div>`;

      root.innerHTML = html;
      document.fonts.ready.then(() => { window.__ready = true; });
    })();
  </script>
</body>
</html>
"""


def default_episode(title):
    return {
        "meta": {
            "title": title,
            "voice": "vieneu:Adam",
            "speed": 1.04,
            "pauseSentence": 0.16,
            "pauseScene": 0.26,
            "bgm": True,
            "bgmBpm": 88,
            "sfx": True,
        },
        "sources": [],
        "media": [],
        "thumbnail": {
            "line1": "SỰ THẬT CHƯA KỂ",
            "line2": "CÂU CHUYỆN KINH DOANH!",
            "mascotPose": "shrug",
            "mascotSide": "right",
            "arrow": True,
        },
        "scenes": [
            {
                "id": "hook",
                "title": "Mở đầu",
                "type": "chapterBumper",
                "palette": "olive",
                "icon": "storefront",
                "kicker": "PHÂN TÍCH KINH DOANH",
                "title": title,
                "narration": [
                    {
                        "id": "hook.1",
                        "text": "Chào các sếp, hôm nay chúng ta cùng bóc tách một câu chuyện cực kỳ thú vị trên thương trường.",
                    }
                ],
            }
        ],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--out", default=os.path.join(os.path.expanduser("~"), "Downloads", "caibat-videos"))
    ap.add_argument("--title", default=None)
    a = ap.parse_args()

    proj = os.path.abspath(os.path.join(a.out, a.slug))
    os.makedirs(proj, exist_ok=True)
    for sub in ("assets/media", "audio_cache", "qc", "out"):
        os.makedirs(os.path.join(proj, sub), exist_ok=True)

    dst_rt = os.path.join(proj, "runtime")
    if os.path.exists(dst_rt):
        shutil.rmtree(dst_rt)
    shutil.copytree(RUNTIME_SRC, dst_rt)

    with open(os.path.join(proj, "index.html"), "w", encoding="utf-8") as f:
        f.write(INDEX_HTML)
    with open(os.path.join(proj, "clip_manifest.js"), "w", encoding="utf-8") as f:
        f.write("window.CLIP_MANIFEST = {};\n")
    with open(os.path.join(proj, "thumb.html"), "w", encoding="utf-8") as f:
        f.write(THUMB_HTML)

    ep_path = os.path.join(proj, "episode.json")
    if not os.path.exists(ep_path):
        spec = default_episode(a.title or a.slug)
        json.dump(spec, open(ep_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        with open(os.path.join(proj, "episode_data.js"), "w", encoding="utf-8") as f:
            f.write("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n")

    src_md = os.path.join(proj, "sources.md")
    if not os.path.exists(src_md):
        open(src_md, "w", encoding="utf-8").write(f"# Hồ sơ nguồn báo chí — {a.title or a.slug}\n\n| Nguồn | Con số / Trích dẫn | URL | Ngày kiểm |\n|---|---|---|---|\n")

    print(proj)


if __name__ == "__main__":
    main()

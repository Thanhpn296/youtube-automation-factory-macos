"""Clean Web / SaaS / Channel Case-Study Retina Screenshot Harvester (`capture_web_showcase.py`).

Used by AI Agents when a `Misha AI` Reel NEEDS real visual proof outside GitHub:
  - SaaS / AI web app landing page or live demo studio (e.g., hyperframes.studio, uupm.cc, elevenlabs.io)
  - YouTube / TikTok / Facebook Case-Study channel header & video grid (like `Paper Billions` case study)
  - Official benchmark / product announcement page

Automatically strips cookie banners / newsletter popups, captures a crisp 2x Retina 16:10 browser frame
into `assets/web/<slug>_showcase.png`, scores mobile 9:16 legibility, and writes `assets/web/<slug>_meta.json`.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import os
import re
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageFilter, ImageStat
from playwright.sync_api import sync_playwright


def launch_browser(p):
    for exe in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(exe):
            return p.chromium.launch(
                executable_path=exe,
                headless=True,
                args=["--no-sandbox", "--force-color-profile=srgb", "--hide-scrollbars"],
            )
    return p.chromium.launch(headless=True)


def assess_mobile_legibility(im: Image.Image) -> dict:
    w, h = im.size
    ratio = w / float(max(1, h))
    g = im.convert("L").resize((200, 120))
    px = list(g.tobytes())
    white_frac = sum(1 for v in px if v > 236) / float(max(1, len(px)))
    edges = g.filter(ImageFilter.FIND_EDGES)
    edge_mean = float(ImageStat.Stat(edges).mean[0])
    sat = im.convert("HSV").resize((200, 120)).split()[1]
    sat_mean = float(ImageStat.Stat(sat).mean[0])

    if w < 600 or h < 330:
        return {"usable_for_mobile_reel": False, "reason": "low_resolution", "ratio": round(ratio, 2)}
    if ratio > 3.2 or ratio < 0.52:
        return {"usable_for_mobile_reel": False, "reason": "extreme_aspect_ratio", "ratio": round(ratio, 2)}
    if white_frac >= 0.78 and sat_mean < 13.0 and edge_mean > 13.5:
        return {
            "usable_for_mobile_reel": False,
            "reason": "dense_tiny_text_sheet_prefer_chart_or_before_after_card",
            "white_frac": round(white_frac, 2),
            "sat_mean": round(sat_mean, 1),
        }
    return {
        "usable_for_mobile_reel": True,
        "reason": "clean_visual_showcase",
        "ratio": round(ratio, 2),
        "white_frac": round(white_frac, 2),
        "sat_mean": round(sat_mean, 1),
    }


def capture_web_showcase(proj: Path, url: str, slug: str | None = None) -> dict:
    parsed = urlparse(url.strip())
    if not slug:
        host = re.sub(r"^www\.", "", parsed.netloc.lower())
        slug = re.sub(r"[^a-z0-9]+", "_", f"{host}_{parsed.path}".strip("_"))[:40] or "web_tool"

    out_dir = proj / "assets" / "web"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_png = out_dir / f"{slug}_showcase.png"

    with sync_playwright() as p:
        b = launch_browser(p)
        ctx = b.new_context(
            viewport={"width": 1120, "height": 720},
            device_scale_factor=2,
            color_scheme="light",
            locale="en-US",
        )
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(2200)
        title = (pg.title() or "").strip()
        pg.add_style_tag(
            content="""
            [id*="cookie" i], [class*="cookie" i], [id*="consent" i], [class*="consent" i],
            [class*="newsletter" i], [aria-label*="cookie" i] { display: none !important; }
            body { overflow: hidden !important; }
            """
        )
        pg.wait_for_timeout(300)
        cdp = ctx.new_cdp_session(pg)
        shot = cdp.send("Page.captureScreenshot", {"format": "png"})
        b.close()

    im = Image.open(io.BytesIO(base64.b64decode(shot["data"]))).convert("RGB")
    if im.width > 1600:
        im = im.resize((1600, max(1, int(round(im.height * 1600.0 / im.width)))), Image.LANCZOS)
    im.save(out_png, optimize=True)
    quality = assess_mobile_legibility(im)

    rel_file = f"assets/web/{out_png.name}"
    meta = {
        "url": url,
        "title": title,
        "file": rel_file,
        "width": im.width,
        "height": im.height,
        "quality": quality,
        "captured_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    (out_dir / f"{slug}_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  [Web Showcase Captured] {url} -> {rel_file} | usable={quality['usable_for_mobile_reel']} ({quality['reason']})")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("url")
    ap.add_argument("--slug", default=None)
    args = ap.parse_args()
    res = capture_web_showcase(Path(args.project_dir).resolve(), args.url, args.slug)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

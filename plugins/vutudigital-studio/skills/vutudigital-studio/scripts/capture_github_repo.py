"""Live GitHub Repository Star Verifier & Retina Screenshot Harvester (`capture_github_repo.py`).

Mandatory whenever a VUTU Digital Reel introduces or cites a GitHub repository (`https://github.com/<owner>/<repo>`):
  1. Queries GitHub's live public endpoint (`api.github.com/repos/<owner>/<repo>`) + live DOM to read the exact real-time Star & Fork count.
  2. Launches headless Chromium (2x Retina, clean light mode) on the live GitHub URL, strips distracting cookie/signup banners, and captures a crystal-clear mobile-legible screenshot (`assets/github/<repo>_live.png`) showing the real repo name, live Star badge, description, and folder tree.
  3. Writes `assets/github/<repo>_meta.json` so both `vutudigital-scriptwriter` and `vutudigital-studio` ground spoken numbers and `vutuRepoSkillCard` visuals on 100% real live proof.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import os
import re
import urllib.request
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat
from playwright.sync_api import sync_playwright


def parse_owner_repo(url: str) -> tuple[str, str]:
    m = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", url.strip())
    if not m:
        raise ValueError(f"Not a valid GitHub repository URL: {url}")
    owner, repo = m.group(1), re.sub(r"\.git$", "", m.group(2))
    return owner, repo


def fetch_github_api_meta(owner: str, repo: str) -> dict:
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) VutuDigitalStudio/1.3",
            "Accept": "application/vnd.github+json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8"))
        return {
            "stars": int(data.get("stargazers_count") or 0),
            "forks": int(data.get("forks_count") or 0),
            "watchers": int(data.get("subscribers_count") or 0),
            "description": str(data.get("description") or "").strip(),
            "homepage": str(data.get("homepage") or "").strip(),
            "license": str((data.get("license") or {}).get("spdx_id") or "").strip(),
            "topics": list(data.get("topics") or []),
            "html_url": str(data.get("html_url") or f"https://github.com/{owner}/{repo}"),
        }
    except Exception as exc:
        print(f"  [Warn] GitHub API fallback to DOM scraping ({exc})")
        return {
            "stars": 0,
            "forks": 0,
            "watchers": 0,
            "description": "",
            "homepage": "",
            "license": "",
            "topics": [],
            "html_url": f"https://github.com/{owner}/{repo}",
        }


def format_vi_dot(n: int) -> str:
    return f"{n:,}".replace(",", ".")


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


NOISE_IMG_TOKENS = (
    "shields.io",
    "star-history",
    "trendshift",
    "supermetry",
    "avatars.githubusercontent.com",
    "contrib.rocks",
    "opencollective",
    "ko-fi",
    "buymeacoffee",
    "paypal",
    "sponsor",
    "badge",
    "dancing-rock",
    "repopulse",
    "ossinsight",
    "gitrollup",
    "vercel.com/button",
    "netlify.com/img/deploy",
    "colab-badge",
)


def _to_clean_rgb(im: Image.Image) -> Image.Image:
    if getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) > 1:
        n_f = int(getattr(im, "n_frames", 1))
        step = max(1, n_f // 16)
        best_score, best_frame = -1.0, None
        for f_idx in range(0, n_f, step):
            try:
                im.seek(f_idx)
                rgb_f = im.convert("RGB")
                tw = 320
                th = max(1, int(round(tw * rgb_f.height / float(max(1, rgb_f.width)))))
                edges = rgb_f.resize((tw, th), Image.BILINEAR).filter(ImageFilter.FIND_EDGES)
                score = sum(ImageStat.Stat(edges).rms)
                if score > best_score:
                    best_score = score
                    best_frame = rgb_f
            except Exception:
                continue
        if best_frame is not None:
            im = best_frame
        else:
            im.seek(0)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > 1600:
        nh = max(1, int(round(im.height * (1600.0 / im.width))))
        im = im.resize((1600, nh), Image.LANCZOS)
    return im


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
        return {"usable_for_mobile_reel": False, "reason": "low_res_or_meme_thumbnail"}
    if ratio > 3.2 or ratio < 0.52:
        return {"usable_for_mobile_reel": False, "reason": "extreme_aspect_ratio"}
    if white_frac >= 0.78 and sat_mean < 13.0 and edge_mean > 13.5:
        return {"usable_for_mobile_reel": False, "reason": "dense_tiny_text_sheet_use_chart_or_before_after_card"}
    return {"usable_for_mobile_reel": True, "reason": "clean_visual_ui_or_showcase"}


def harvest_readme_illustrations(pg, cdp, out_dir: Path, slug: str, max_count: int = 3) -> list[dict]:
    pg.add_style_tag(content="body { overflow: auto !important; }")
    for frac in (0.22, 0.48, 0.78, 0.0):
        pg.evaluate(f"window.scrollTo(0, Math.max(800, document.body.scrollHeight) * {frac})")
        pg.wait_for_timeout(320)

    raw_imgs = pg.evaluate(
        """() => {
            const els = Array.from(document.querySelectorAll('article.markdown-body img'));
            return els.map((img, domIdx) => {
                const r = img.getBoundingClientRect();
                return {
                    domIdx,
                    src: img.currentSrc || img.src || '',
                    canonical: img.getAttribute('data-canonical-src') || '',
                    alt: (img.getAttribute('alt') || '').trim(),
                    w: img.naturalWidth || Math.round(r.width) || 0,
                    h: img.naturalHeight || Math.round(r.height) || 0
                };
            });
        }"""
    )

    primary, fallback_wide = [], []
    seen_urls = set()
    for item in raw_imgs or []:
        key_url = (item.get("canonical") or item.get("src") or "").strip()
        if not key_url or key_url in seen_urls:
            continue
        blob_low = f"{item.get('src', '')} {item.get('canonical', '')} {item.get('alt', '')}".lower()
        if any(tok in blob_low for tok in NOISE_IMG_TOKENS):
            continue
        w, h = int(item.get("w") or 0), int(item.get("h") or 0)
        if w < 460 or h < 210:
            continue
        if abs(w - h) <= 16 and w <= 640:
            continue
        ratio = w / float(max(1, h))
        if ratio < 0.50 or ratio > 3.85:
            continue
        seen_urls.add(key_url)
        if ratio <= 3.05:
            primary.append(item)
        else:
            fallback_wide.append(item)

    chosen = (primary if primary else fallback_wide)[:max_count]
    for old_f in out_dir.glob(f"{slug}_illust_*.png"):
        old_f.unlink()

    saved: list[dict] = []
    for idx, cand in enumerate(chosen, start=1):
        im_obj = None
        for u in (cand.get("src"), cand.get("canonical")):
            if not u or not str(u).startswith("http"):
                continue
            try:
                req = urllib.request.Request(
                    u,
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MishaAIStudio/2.0"},
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    im_obj = _to_clean_rgb(Image.open(io.BytesIO(resp.read())))
                break
            except Exception:
                continue

        if im_obj is None:
            try:
                box = pg.evaluate(
                    """(domIdx) => {
                        const el = document.querySelectorAll('article.markdown-body img')[domIdx];
                        if (!el) return null;
                        el.scrollIntoView({block: 'center'});
                        const r = el.getBoundingClientRect();
                        return { x: Math.max(0, r.left + window.scrollX), y: Math.max(0, r.top + window.scrollY), width: r.width, height: r.height };
                    }""",
                    int(cand["domIdx"]),
                )
                if box and box["width"] >= 200 and box["height"] >= 100:
                    pg.wait_for_timeout(180)
                    clip_res = cdp.send(
                        "Page.captureScreenshot",
                        {
                            "format": "png",
                            "captureBeyondViewport": True,
                            "clip": {"x": box["x"], "y": box["y"], "width": box["width"], "height": box["height"], "scale": 1},
                        },
                    )
                    im_obj = _to_clean_rgb(Image.open(io.BytesIO(base64.b64decode(clip_res["data"]))))
            except Exception as exc:
                print(f"  [Warn] Failed to harvest illustration #{idx}: {exc}")

        if im_obj is not None:
            out_name = f"{slug}_illust_{idx:02d}.png"
            im_obj.save(out_dir / out_name, optimize=True)
            qual = assess_mobile_legibility(im_obj)
            saved.append(
                {
                    "file": f"assets/github/{out_name}",
                    "width": im_obj.width,
                    "height": im_obj.height,
                    "alt": cand.get("alt") or "",
                    "usable_for_mobile_reel": qual["usable_for_mobile_reel"],
                    "quality_reason": qual["reason"],
                }
            )
    return saved


def capture_live_github(proj: Path, repo_url: str) -> dict:
    owner, repo = parse_owner_repo(repo_url)
    clean_url = f"https://github.com/{owner}/{repo}"
    meta = fetch_github_api_meta(owner, repo)

    out_dir = proj / "assets" / "github"
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9_.-]+", "_", repo.lower())
    raw_shot = out_dir / f"{slug}_raw.png"
    final_shot = out_dir / f"{slug}_live.png"

    with sync_playwright() as p:
        b = launch_browser(p)
        ctx = b.new_context(
            viewport={"width": 980, "height": 680},
            device_scale_factor=2,
            color_scheme="light",
            locale="en-US",
        )
        pg = ctx.new_page()
        pg.goto(clean_url, wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(1800)

        # Fallback star extraction from live DOM if API was rate-limited
        if not meta["stars"]:
            dom_star_txt = pg.evaluate(
                """() => {
                    const el = document.querySelector('#repo-stars-counter-star, [href$="/stargazers"] strong, [id*="stars-counter"]');
                    return el ? (el.getAttribute('title') || el.innerText || '') : '';
                }"""
            )
            digits = re.sub(r"[^\d]", "", str(dom_star_txt or ""))
            if digits:
                meta["stars"] = int(digits)

        # Clean distracting global chrome / cookie / signup banners so repo title + Star button + file tree pop on 9:16 mobile!
        pg.add_style_tag(
            content="""
            header.AppHeader .AppHeader-globalBar,
            #cookie-consent-banner,
            [data-testid="cookie-banner"],
            .js-signup-prompt,
            .signup-prompt-bg,
            .flash-warn,
            ghcc-consent { display: none !important; }
            body { background: #ffffff !important; overflow: hidden !important; }
            """
        )
        pg.wait_for_timeout(350)
        cdp = ctx.new_cdp_session(pg)
        shot_res = cdp.send("Page.captureScreenshot", {"format": "png"})
        raw_shot.write_bytes(base64.b64decode(shot_res["data"]))
        illustrations = harvest_readme_illustrations(pg, cdp, out_dir, slug, max_count=4)
        usable_illusts = [x["file"] for x in illustrations if x.get("usable_for_mobile_reel")]

        homepage_shot_info = None
        hp_url = str(meta.get("homepage") or "").strip()
        if not usable_illusts and hp_url.startswith("http") and "github.com" not in hp_url.lower():
            try:
                pg.goto(hp_url, wait_until="domcontentloaded", timeout=20000)
                pg.wait_for_timeout(1800)
                hp_res = cdp.send("Page.captureScreenshot", {"format": "png"})
                hp_im = _to_clean_rgb(Image.open(io.BytesIO(base64.b64decode(hp_res["data"]))))
                hp_out = out_dir / f"{slug}_homepage.png"
                hp_im.save(hp_out, optimize=True)
                hp_qual = assess_mobile_legibility(hp_im)
                homepage_shot_info = {
                    "url": hp_url,
                    "file": f"assets/github/{hp_out.name}",
                    "width": hp_im.width,
                    "height": hp_im.height,
                    "usable_for_mobile_reel": hp_qual["usable_for_mobile_reel"],
                    "quality_reason": hp_qual["reason"],
                }
                if hp_qual["usable_for_mobile_reel"]:
                    usable_illusts.append(homepage_shot_info["file"])
            except Exception as exc:
                print(f"  [Warn] Homepage fallback capture skipped ({hp_url}): {exc}")

        b.close()

    # Trim top 108px dark global GitHub bar (at 2x scale) so repo owner/name + live Star button fill the card cleanly
    im = Image.open(raw_shot).convert("RGB")
    w, h = im.size
    y0 = 108 if h > 500 else 0
    crop_h = min(h, y0 + int(w * 0.60))
    im_cropped = im.crop((0, y0, w, crop_h))
    im_cropped.save(final_shot, optimize=True)
    if raw_shot.exists():
        raw_shot.unlink()

    stars = int(meta["stars"])
    rel_shot = f"assets/github/{slug}_live.png"
    if any(x.get("usable_for_mobile_reel") for x in illustrations):
        rec_strategy = "repo_ui_showcase"
    elif homepage_shot_info and homepage_shot_info.get("usable_for_mobile_reel"):
        rec_strategy = "homepage_live_showcase"
    else:
        rec_strategy = "pure_kinetic_cards_no_readme_illust"

    payload = {
        "owner": owner,
        "repo": repo,
        "full_name": f"{owner}/{repo}",
        "url": clean_url,
        "homepage": meta.get("homepage") or "",
        "stars": stars,
        "stars_vi_dot": format_vi_dot(stars),
        "stars_rounded_thousand_vi": format_vi_dot((stars // 1000) * 1000) if stars >= 1000 else format_vi_dot(stars),
        "forks": int(meta["forks"]),
        "forks_vi_dot": format_vi_dot(int(meta["forks"])),
        "license": meta["license"],
        "description": meta["description"],
        "topics": meta["topics"],
        "screenshot": rel_shot,
        "illustrations": illustrations,
        "homepage_screenshot": homepage_shot_info,
        "usable_illustrations": usable_illusts,
        "recommended_visual_strategy": rec_strategy,
        "captured_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    meta_p = out_dir / f"{slug}_meta.json"
    meta_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"  [GitHub Live Captured] {owner}/{repo} | ★ {payload['stars_vi_dot']} stars | Forks: {payload['forks_vi_dot']} | Illustrations: {len(illustrations)} -> {rel_shot}"
    )
    return payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("repo_url", help="Full GitHub repository URL, e.g. https://github.com/coreyhaines31/marketingskills")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    res = capture_live_github(proj, args.repo_url)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

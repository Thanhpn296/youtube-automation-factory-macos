"""Adaptive Primary-Source Fact Dossier & Manga Reading-Sheet Extractor (`research_topic_dossier.py`, 100% Local/Keyless).

Supports all reference channel research methods:
  1. Web / Press / Docs / Case-Study URLs -> extracts verified titles, headings, concrete numbers/metrics,
     hands-on steps/commands, and honest Free-vs-Paid boundaries.
  2. GitHub Repository URLs (`https://github.com/<owner>/<repo>`) -> fetches live Star/Fork counts, license,
     and full README metrics without API keys.
  3. Comic / Manga Folders (`--comic-dir <dir> --direction rtl|ltr`) -> renders Ultra-HD 2x2 `reading_sheets/sheet_XXXX.jpg`
     with reading-direction arrows and flags `[DENSE-DIALOGUE — ZOOM FULL-RES]` pages for `story_ledger.md`.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageStat

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _http_get(url: str, accept: str = "text/html,application/json;q=0.9,*/*;q=0.8", timeout: int = 18) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, errors="replace")


def _strip_html(raw_html: str) -> tuple[str, str, list[str], str]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, flags=re.IGNORECASE | re.DOTALL)
    title = html.unescape(re.sub(r"\s+", " ", title_m.group(1)).strip()) if title_m else ""
    desc_m = re.search(r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]+content=["\']([^"\']+)["\']', raw_html, flags=re.IGNORECASE)
    desc = html.unescape(desc_m.group(1).strip()) if desc_m else ""
    headings = []
    for hm in re.finditer(r"<h[1-3][^>]*>(.*?)</h[1-3]>", raw_html, flags=re.IGNORECASE | re.DOTALL):
        ht = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", hm.group(1)))).strip()
        if 3 <= len(ht) <= 140 and ht not in headings:
            headings.append(ht)
    cleaned = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw_html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<(br|p|div|li|tr|h[1-6])[^>]*>", "\n", cleaned, flags=re.IGNORECASE)
    cleaned = html.unescape(re.sub(r"<[^>]+>", " ", cleaned))
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in cleaned.splitlines() if len(ln.strip()) >= 4]
    return title, desc, headings[:25], "\n".join(lines)


def _extract_fact_buckets(text: str) -> dict:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if 12 <= len(s.strip()) <= 300]
    metric_pat = re.compile(
        r"(?:\$\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s*(?:%|USD|đô|tỷ|triệu|nghìn|ngàn|đồng|k\b|M\b|sao|stars?|forks?|phút|giây|fps|cửa hàng|chi nhánh|năm \d{4}))",
        re.IGNORECASE,
    )
    honesty_pat = re.compile(
        r"\b(free|miễn phí|pricing|paid|trả phí|limit|giới hạn|open[- ]source|mã nguồn mở|rủi ro|lỗ|nợ|nhược điểm|đổi lại)\b",
        re.IGNORECASE,
    )
    years = sorted(set(re.findall(r"\b(?:19[4-9]\d|20[0-3]\d)\b", text)))
    return {
        "chronology_years": years,
        "numbers_and_metrics_sentences": [s for s in sentences if metric_pat.search(s)][:22],
        "boundaries_risks_and_nuance": [s for s in sentences if honesty_pat.search(s)][:14],
    }


def probe_github_repo(owner: str, repo: str, url: str) -> dict:
    repo = re.sub(r"\.git$", "", repo)
    info = {"kind": "github_repo", "url": url, "repo": f"{owner}/{repo}"}
    try:
        meta = json.loads(_http_get(f"https://api.github.com/repos/{owner}/{repo}", accept="application/vnd.github+json"))
        info.update({
            "description": meta.get("description") or "",
            "stars": meta.get("stargazers_count"),
            "forks": meta.get("forks_count"),
            "license": (meta.get("license") or {}).get("spdx_id") or "",
            "topics": meta.get("topics") or [],
            "default_branch": meta.get("default_branch") or "main",
        })
    except Exception as exc:
        info["api_note"] = str(exc)

    readme_txt = ""
    for br in (info.get("default_branch") or "main", "main", "master"):
        for fn in ("README.md", "readme.md"):
            try:
                readme_txt = _http_get(f"https://raw.githubusercontent.com/{owner}/{repo}/{br}/{fn}", accept="text/plain")
                if len(readme_txt) > 80:
                    break
            except Exception:
                continue
        if len(readme_txt) > 80:
            break
    if readme_txt:
        info["headings"] = [ln.lstrip("# ").strip() for ln in readme_txt.splitlines() if ln.strip().startswith("#")][:25]
        info["fact_buckets"] = _extract_fact_buckets(readme_txt)
        info["excerpt"] = readme_txt[:4000]
    return info


def probe_url_or_file(target: str) -> dict:
    p = Path(target)
    if p.exists() and p.is_file():
        raw = p.read_text(encoding="utf-8", errors="ignore")
        return {"kind": "local_document", "path": str(p.resolve()), "fact_buckets": _extract_fact_buckets(raw), "excerpt": raw[:4000]}
    parsed = urllib.parse.urlparse(target)
    gh_m = re.match(r"^/([^/]+)/([^/]+)/?$", parsed.path)
    if parsed.netloc.lower() in ("github.com", "www.github.com") and gh_m:
        return probe_github_repo(gh_m.group(1), gh_m.group(2), target)
    out = {"kind": "web_page", "url": target, "domain": parsed.netloc.lower()}
    try:
        title, desc, headings, body = _strip_html(_http_get(target))
        out.update({"title": title, "meta_description": desc, "headings": headings, "fact_buckets": _extract_fact_buckets(body), "excerpt": body[:4000]})
    except Exception as exc:
        out["error"] = str(exc)
    return out


def prepare_comic_reading_ledger(comic_dir: Path, out_json: Path, direction: str = "rtl") -> dict:
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    pages = sorted([p for p in comic_dir.rglob("*") if p.suffix.lower() in exts and "reading_sheets" not in p.parts])
    ws_dir = out_json.parent
    sheets_dir = ws_dir / "reading_sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    cw, ch = 960, 1360
    page_records = []

    for s_idx in range(0, len(pages), 4):
        chunk = pages[s_idx : s_idx + 4]
        sheet = Image.new("RGB", (cw * 2, ch * 2), (16, 18, 24))
        dr = ImageDraw.Draw(sheet)
        # In RTL Japanese manga, top-right is read first, then top-left, bottom-right, bottom-left
        slot_order = [(1, 0), (0, 0), (1, 1), (0, 1)] if direction == "rtl" else [(0, 0), (1, 0), (0, 1), (1, 1)]
        for i, pg_p in enumerate(chunk):
            im = Image.open(pg_p).convert("RGB")
            edges = im.resize((320, 460), Image.BILINEAR).filter(ImageFilter.FIND_EDGES)
            edge_rms = float(sum(ImageStat.Stat(edges).rms))
            dense_flag = edge_rms >= 92.0
            col, row = slot_order[i]
            x0, y0 = col * cw, row * ch
            sheet.paste(im.resize((cw - 12, ch - 44), Image.LANCZOS), (x0 + 6, y0 + 38))
            lbl = f"[#{s_idx+i+1:03d} | {direction.upper()} Step {i+1}] {pg_p.parent.name}/{pg_p.name}" + (" [DENSE-DIALOGUE — ZOOM FULL-RES]" if dense_flag else "")
            dr.rectangle([x0 + 4, y0 + 4, x0 + cw - 4, y0 + 34], fill=(120, 22, 22) if dense_flag else (24, 30, 44))
            dr.text((x0 + 12, y0 + 10), lbl[:92], fill=(255, 220, 80) if dense_flag else (235, 240, 250))
            page_records.append({
                "index": s_idx + i + 1,
                "file": str(pg_p.resolve()),
                "chapter": pg_p.parent.name,
                "dense_dialogue_zoom_required": dense_flag,
            })
        sp = sheets_dir / f"sheet_{(s_idx // 4) + 1:04d}.jpg"
        sheet.save(sp, quality=90)

    return {
        "kind": "comic_manga_ledger",
        "reading_direction": direction,
        "total_pages": len(page_records),
        "reading_sheets_dir": str(sheets_dir),
        "dense_pages_requiring_fullres_zoom": [r["file"] for r in page_records if r["dense_dialogue_zoom_required"]],
        "pages": page_records,
    }


def main():
    ap = argparse.ArgumentParser(description="Extract primary-source fact dossier or comic reading ledger before writing spoken script.")
    ap.add_argument("targets", nargs="*", help="URLs (GitHub, press, docs) or local files to inspect")
    ap.add_argument("--comic-dir", help="Optional manga/manhwa chapter directory for 2x2 HD reading sheets")
    ap.add_argument("--direction", choices=["rtl", "ltr"], default="rtl")
    ap.add_argument("-o", "--out", required=True, help="Output research_dossier.json path")
    args = ap.parse_args()

    out_p = Path(args.out).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    payload: dict = {"sources": []}
    if args.comic_dir:
        payload["comic_ledger"] = prepare_comic_reading_ledger(Path(args.comic_dir).resolve(), out_p, direction=args.direction)
    for t in args.targets:
        payload["sources"].append(probe_url_or_file(t))

    out_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Research Dossier Locked] {len(payload['sources'])} source(s) -> {out_p}")


if __name__ == "__main__":
    main()

"""Primary-Source Research Dossier Extractor for Misha AI (`vutudigital-scriptwriter`, 100% Keyless / Local).

Given 1 or more primary URLs (GitHub repositories, AI tool docs/pricing pages, case-study articles,
or AI news posts), fetches public metadata & page text without any API keys and extracts the
exact 4 fact buckets an AI Agent needs before authoring a Misha AI script:
  1. Exact tool/repo name, stars, license & URLs
  2. Concrete numbers, prices, library counts & unit-economics clues
  3. Hands-on UI buttons, steps & install commands
  4. Honest boundaries (Free tier vs Paid tier / API key requirements / setup caveats)

Usage:
  python research_topic_dossier.py "<url_1>" ["<url_2>" ...] [-o research_dossier.json]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _http_get(url: str, accept: str = "text/html,application/json;q=0.9,*/*;q=0.8", timeout: int = 18) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, errors="replace")


def _strip_html(raw_html: str) -> tuple[str, str, list[str], str]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, flags=re.IGNORECASE | re.DOTALL)
    title = html.unescape(re.sub(r"\s+", " ", title_m.group(1)).strip()) if title_m else ""

    desc_m = re.search(
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']',
        raw_html,
        flags=re.IGNORECASE,
    )
    if not desc_m:
        desc_m = re.search(
            r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)["\']',
            raw_html,
            flags=re.IGNORECASE,
        )
    desc = html.unescape(desc_m.group(1).strip()) if desc_m else ""

    headings = []
    for hm in re.finditer(r"<h[1-3][^>]*>(.*?)</h[1-3]>", raw_html, flags=re.IGNORECASE | re.DOTALL):
        ht = html.unescape(re.sub(r"<[^>]+>", " ", hm.group(1)))
        ht = re.sub(r"\s+", " ", ht).strip()
        if 3 <= len(ht) <= 140 and ht not in headings:
            headings.append(ht)

    cleaned = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw_html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<(br|p|div|li|tr|h[1-6])[^>]*>", "\n", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html.unescape(cleaned)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in cleaned.splitlines()]
    lines = [ln for ln in lines if len(ln) >= 4]
    return title, desc, headings[:25], "\n".join(lines)


def _extract_vutu_fact_clues(text: str) -> dict:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if 12 <= len(s.strip()) <= 280]

    numbers_and_metrics = []
    metric_pat = re.compile(
        r"(?:\$\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s*(?:%|USD|đô|k\b|K\b|M\b|triệu|nghìn|ngàn|styles?|voices?|languages?|giọng|phong cách|phút|giây|fps|views?|subs?))",
        re.IGNORECASE,
    )
    for s in sentences:
        if metric_pat.search(s) and len(numbers_and_metrics) < 18:
            numbers_and_metrics.append(s)

    free_paid_boundaries = []
    honesty_pat = re.compile(
        r"\b(free|miễn phí|pricing|paid|trả phí|pro plan|api key|no api|không cần|limit|giới hạn|open[- ]source|mit license|credit card)\b",
        re.IGNORECASE,
    )
    for s in sentences:
        if honesty_pat.search(s) and len(free_paid_boundaries) < 12:
            free_paid_boundaries.append(s)

    commands_and_steps = []
    cmd_pat = re.compile(r"(?:`[^`]{4,90}`|\b(?:pip install|npx |npm i|git clone|claude |/[a-z][-a-z0-9_]+)\b)", re.IGNORECASE)
    for m in cmd_pat.finditer(text):
        val = m.group(0).strip("` ").strip()
        if val and val not in commands_and_steps and len(commands_and_steps) < 15:
            commands_and_steps.append(val)

    return {
        "numbers_and_metrics_sentences": numbers_and_metrics,
        "free_vs_paid_and_requirements": free_paid_boundaries,
        "commands_or_ui_triggers": commands_and_steps,
    }


def probe_github_repo(owner: str, repo: str, url: str) -> dict:
    repo = re.sub(r"\.git$", "", repo)
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    info = {"kind": "github_repo", "url": url, "repo": f"{owner}/{repo}"}
    try:
        meta = json.loads(_http_get(api_url, accept="application/vnd.github+json"))
        info.update({
            "description": meta.get("description") or "",
            "stars": meta.get("stargazers_count"),
            "forks": meta.get("forks_count"),
            "license": (meta.get("license") or {}).get("spdx_id") or "",
            "topics": meta.get("topics") or [],
            "homepage": meta.get("homepage") or "",
            "default_branch": meta.get("default_branch") or "main",
        })
    except Exception as exc:
        info["api_note"] = f"Public API fallback to HTML ({exc})"

    readme_txt = ""
    branch = info.get("default_branch") or "main"
    for br in (branch, "main", "master"):
        for fn in ("README.md", "readme.md"):
            raw_u = f"https://raw.githubusercontent.com/{owner}/{repo}/{br}/{fn}"
            try:
                readme_txt = _http_get(raw_u, accept="text/plain")
                if len(readme_txt) > 80:
                    break
            except Exception:
                continue
        if len(readme_txt) > 80:
            break

    if not readme_txt:
        try:
            _, desc, headings, body = _strip_html(_http_get(url))
            readme_txt = body
            if not info.get("description"):
                info["description"] = desc
            info["headings"] = headings
        except Exception as exc:
            info["error"] = str(exc)

    if readme_txt:
        md_headings = [ln.lstrip("# ").strip() for ln in readme_txt.splitlines() if ln.strip().startswith("#")]
        info["headings"] = md_headings[:25]
        info["fact_clues"] = _extract_vutu_fact_clues(readme_txt)
        info["excerpt"] = readme_txt[:3800]
    return info


def probe_web_url(url: str) -> dict:
    parsed = urllib.parse.urlparse(url)
    gh_m = re.match(r"^/([^/]+)/([^/]+)/?$", parsed.path)
    if parsed.netloc.lower() in ("github.com", "www.github.com") and gh_m:
        return probe_github_repo(gh_m.group(1), gh_m.group(2), url)

    out = {"kind": "web_page", "url": url, "domain": parsed.netloc.lower()}
    try:
        raw_html = _http_get(url)
        title, desc, headings, body = _strip_html(raw_html)
        out.update({
            "title": title,
            "meta_description": desc,
            "headings": headings,
            "fact_clues": _extract_vutu_fact_clues(body),
            "excerpt": body[:3800],
        })
    except Exception as exc:
        out["error"] = str(exc)
    return out


def main():
    ap = argparse.ArgumentParser(description="Extract primary-source fact dossier for vutudigital-scriptwriter.")
    ap.add_argument("urls", nargs="+", help="One or more GitHub / tool / article URLs to inspect")
    ap.add_argument("-o", "--out", help="Optional path to save research_dossier.json")
    args = ap.parse_args()

    sources = [probe_web_url(u) for u in args.urls]
    dossier = {"source_count": len(sources), "sources": sources}

    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(dossier, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[Dossier Saved] {out_p}")

    for s in sources:
        print(f"\n=== SOURCE: {s.get('url')} ({s.get('kind')}) ===")
        if s.get("repo"):
            print(f"  Repo   : {s.get('repo')} | Stars: {s.get('stars')} | License: {s.get('license')}")
            print(f"  Desc   : {s.get('description')}")
        else:
            print(f"  Title  : {s.get('title')}")
            print(f"  Desc   : {s.get('meta_description')}")
        clues = s.get("fact_clues") or {}
        if clues.get("numbers_and_metrics_sentences"):
            print("  Metrics:", " | ".join(clues["numbers_and_metrics_sentences"][:5]))
        if clues.get("free_vs_paid_and_requirements"):
            print("  Honesty:", " | ".join(clues["free_vs_paid_and_requirements"][:4]))
        if clues.get("commands_or_ui_triggers"):
            print("  UI/Cmd :", ", ".join(clues["commands_or_ui_triggers"][:8]))


if __name__ == "__main__":
    main()

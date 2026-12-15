"""Harvest real Vietnamese press articles, brand photos & CEO portraits for caibat-docu-studio v3.0.

Zero external search keys required:
  1. Bing News RSS (`mkt=vi-VN`) -> unwraps real Vietnamese press URLs (VnExpress, CafeF,
     VietNamNet, Tuoi Tre, Dan Tri, Kenh14, Vietstock, Markettimes, BrandsVietnam) ->
     scrapes og:title, og:description, og:image, article/figure images & captions.
  2. Playwright Headless Chrome on Bing Images -> collects high-res brand/billboard/app shots.
  3. Filters out blocked/foreign political sites, tiny UI thumbnails & duplicate images (dHash),
     saving candidates to `assets/harvest/cand_XX.jpg`, metadata to `articles.json`/`manifest.json`,
     and a 4-column visual contact sheet `assets/harvest/candidates_sheet.jpg`.

Usage:
  python harvest_sources.py <project_dir> --queries "q1" "q2" ... [--max 24]
"""
import argparse
import io
import json
import math
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
}

BLOCKED_DOMAINS = (
    "rfa.org", "voanews.com", "bbc.com", "bbc.co.uk", "youtube.com",
    "tiktok.com", "facebook.com", "instagram.com", "pinterest.com", "pinimg.com",
    "shutterstock.com", "istockphoto.com", "dreamstime.com", "123rf.com", "alamy.com", "depositphotos.com", "vecteezy.com",
)
BAD_IMG_PARTS = (
    "logo", "avatar", "icon", "banner", "ads", "thumb", "100x", "50x",
    "zoom/220", "zoom/180", "common/", "favicon", "sprite", "placeholder", "pixel",
)


def http_get(url, timeout=10):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def compute_dhash(im):
    g = im.convert("L").resize((17, 8), Image.BILINEAR)
    px = list(g.getdata())
    bits = []
    for y in range(8):
        row = px[y * 17 : (y + 1) * 17]
        for x in range(16):
            bits.append(1 if row[x] < row[x + 1] else 0)
    return bits


def hamming(a, b):
    return sum(x != y for x, y in zip(a, b))


def is_blocked_domain(url):
    host = urllib.parse.urlparse(url).netloc.lower()
    return any(b in host for b in BLOCKED_DOMAINS)


def is_bad_img_url(url):
    u = url.lower()
    if any(b in u for b in BAD_IMG_PARTS):
        return True
    if u.endswith(".svg") or u.endswith(".gif"):
        return True
    return False


def upgrade_cdn_url(url):
    """Strip or upgrade CDN thumbnail/width-capping parameters on Vietnamese news sites to fetch native HD."""
    u = str(url).replace("&amp;", "&")
    low = u.lower()
    if "vnn-imgs" in low or "vnncdn.net" in low:
        u = re.sub(r"([?&])width=\d+", r"\1width=0", u)
        u = re.sub(r"([?&])s=[^&]+", "", u).rstrip("?&") if "width=0" in u and "vgcloud" in low else u
    elif "vnecdn.net" in low:
        u = re.sub(r"([?&])w=\d+", r"\1w=1600", u)
        u = re.sub(r"([?&])h=\d+", "", u)
    else:
        u = re.sub(r"/thumb_w/\d+/", "/", u)
        u = re.sub(r"/zoom/\d+_\d+/", "/", u)
        u = re.sub(r"([?&])(?:width|w)=\d+(&|$)", lambda m: m.group(1) if m.group(2) else "", u).rstrip("?&")
    return u


def fetch_bing_news_rss(query):
    rss_url = "https://www.bing.com/news/search?" + urllib.parse.urlencode({
        "q": query,
        "format": "rss",
        "mkt": "vi-VN",
    })
    try:
        xml_bytes = http_get(rss_url, timeout=12)
        root = ET.fromstring(xml_bytes)
    except Exception:
        return []
    arts = []
    for it in root.findall(".//item"):
        link = it.findtext("link") or ""
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
        real_url = qs.get("url", [link])[0]
        if not real_url or is_blocked_domain(real_url):
            continue
        low_u = real_url.lower()
        if "-tag" in low_u or "/tag/" in low_u or "/chu-de/" in low_u:
            continue
        arts.append({
            "title": (it.findtext("title") or "").strip(),
            "url": real_url,
            "pubDate": (it.findtext("pubDate") or "").strip(),
            "domain": urllib.parse.urlparse(real_url).netloc.lower(),
            "query": query,
        })
    return arts


def scrape_article(art):
    try:
        html = http_get(art["url"], timeout=10).decode("utf-8", "ignore")
    except Exception:
        return None
    if "captcha" in html.lower() and len(html) < 8000:
        return None

    def meta_val(prop):
        m = (
            re.search(rf'<meta[^>]+property=["\']{prop}["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
            or re.search(rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']{prop}["\']', html, re.I)
            or re.search(rf'<meta[^>]+name=["\']{prop}["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
        )
        return m.group(1).strip() if m else ""

    og_title = meta_val("og:title") or art["title"]
    og_desc = meta_val("og:description") or meta_val("description")
    og_img = meta_val("og:image")

    # Collect body / article images cleanly
    art_slice = html
    m_art = re.search(r"<article[\s\S]*?</article>", html, re.I)
    if m_art:
        art_slice = m_art.group(0)

    imgs = []
    if og_img and not is_bad_img_url(og_img):
        imgs.append((og_img, og_title))

    for fm in re.findall(r"<figure[\s\S]*?</figure>", art_slice, re.I):
        um = re.search(r'(?:data-src|data-original|src)=["\'](https?://[^"\']+\.(?:jpg|jpeg|png|webp)(?:\?[^"\']*)?)["\']', fm, re.I)
        cm = re.search(r"<figcaption[^>]*>([\s\S]*?)</figcaption>", fm, re.I)
        cap = re.sub(r"<[^>]+>", " ", cm.group(1)).strip() if cm else og_title
        if um and not is_bad_img_url(um.group(1)):
            imgs.append((um.group(1), cap))

    for u in re.findall(r'(?:data-src|data-original|src)=["\'](https?://[^"\']+\.(?:jpg|jpeg|png|webp)(?:\?[^"\']*)?)["\']', art_slice, re.I):
        if not is_bad_img_url(u):
            imgs.append((u, og_title))

    seen = set()
    uniq_imgs = []
    for u, cap in imgs:
        clean_u = u.replace("&amp;", "&")
        if clean_u not in seen:
            seen.add(clean_u)
            uniq_imgs.append({"url": clean_u, "caption": cap[:120]})

    return {
        "title": og_title,
        "description": og_desc[:320],
        "url": art["url"],
        "domain": art["domain"],
        "pubDate": art["pubDate"],
        "images": uniq_imgs[:8],
    }


def search_bing_images_pw(queries):
    out = []
    exe = None
    for cand in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(cand):
            exe = cand
            break
    with sync_playwright() as p:
        kw = {"headless": True, "args": ["--no-sandbox"]}
        if exe:
            kw["executable_path"] = exe
        b = p.chromium.launch(**kw)
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        for q in queries:
            try:
                u = "https://www.bing.com/images/search?" + urllib.parse.urlencode({
                    "q": q,
                    "mkt": "vi-VN",
                    "setlang": "vi",
                    "cc": "VN",
                    "ensearch": "0",
                    "qft": "+filterui:imagesize-large",
                })
                pg.goto(u, wait_until="domcontentloaded", timeout=15000)
                pg.wait_for_timeout(1200)
                items = pg.evaluate("""() => {
                    return Array.from(document.querySelectorAll('a.iusc')).slice(0, 14).map(a => {
                        try {
                            const m = JSON.parse(a.getAttribute('m') || '{}');
                            return { url: m.murl, title: m.t || '', purl: m.purl || '' };
                        } catch(e) { return null; }
                    }).filter(x => x && x.url);
                }""")
                for it in items:
                    if not is_blocked_domain(it["url"]) and not is_bad_img_url(it["url"]):
                        out.append({
                            "url": it["url"],
                            "title": it["title"][:120],
                            "domain": urllib.parse.urlparse(it.get("purl") or it["url"]).netloc.lower(),
                            "source": "bing_images",
                        })
            except Exception:
                continue
        b.close()
    return out


def build_contact_sheet(cands, sheet_path):
    if not cands:
        return
    cols = 4
    rows = int(math.ceil(len(cands) / cols))
    cw, ch = 480, 270
    sheet = Image.new("RGB", (cols * cw, rows * ch), (14, 16, 22))
    draw = ImageDraw.Draw(sheet)
    for idx, c in enumerate(cands):
        im = Image.open(c["path"]).convert("RGB")
        # Cover-fit thumbnail inside cell
        scale = max(cw / im.width, ch / im.height)
        nw, nh = int(im.width * scale), int(im.height * scale)
        im_r = im.resize((nw, nh), Image.LANCZOS)
        left, top = (nw - cw) // 2, (nh - ch) // 2
        cell = im_r.crop((left, top, left + cw, top + ch))
        x, y = (idx % cols) * cw, (idx // cols) * ch
        sheet.paste(cell, (x, y))
        draw.rectangle([x, y, x + cw, y + 26], fill=(12, 14, 18))
        w_px, h_px = c.get("width", im.width), c.get("height", im.height)
        tier = "HD" if w_px >= 1200 else "CARD"
        ow = int(c.get("ocr_words", 0))
        txt_flag = f" [TEXT:{ow}w!]" if ow >= 18 else (f" [{ow}w]" if ow >= 6 else "")
        tag_col = (248, 113, 113) if ow >= 18 else ((74, 222, 128) if tier == "HD" else (255, 212, 0))
        draw.text((x + 8, y + 6), f"{c['id']} · {w_px}x{h_px} [{tier}]{txt_flag} · {c['domain'][:15]}", fill=tag_col)
        draw.rectangle([x, y + ch - 26, x + cw, y + ch], fill=(12, 14, 18))
        cap = c.get("caption", "")[:56].encode("ascii", "replace").decode("ascii")
        draw.text((x + 8, y + ch - 20), cap, fill=(235, 238, 245))
    sheet.save(sheet_path, quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--queries", nargs="+", required=True)
    ap.add_argument("--max", type=int, default=32)
    ap.add_argument("--min-width", type=int, default=800, help="Minimum pixel width for newly harvested photos (e.g. 1150 for hero B-roll)")
    ap.add_argument("--append", action="store_true", help="Keep existing cand_XX.jpg and append newly harvested unique photos")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    hdir = os.path.join(proj, "assets", "harvest")
    os.makedirs(hdir, exist_ok=True)

    accepted = []
    hashes = []
    seen_img_u = set()
    prev_arts = []
    next_idx = 1

    man_p = os.path.join(hdir, "manifest.json")
    art_p = os.path.join(hdir, "articles.json")
    if a.append and os.path.exists(man_p):
        try:
            old_man = json.load(open(man_p, encoding="utf-8"))
            for item in old_man:
                dst = os.path.join(hdir, item.get("file", ""))
                if not os.path.exists(dst):
                    continue
                try:
                    im = Image.open(dst).convert("RGB")
                    hashes.append(compute_dhash(im))
                    item["path"] = dst
                    accepted.append(item)
                    if item.get("url"):
                        seen_img_u.add(item["url"])
                    m_num = re.search(r"(\d+)", item.get("id", ""))
                    if m_num:
                        next_idx = max(next_idx, int(m_num.group(1)) + 1)
                except Exception:
                    continue
            if os.path.exists(art_p):
                prev_arts = json.load(open(art_p, encoding="utf-8"))
            print(f">>> [Append Mode] Loaded {len(accepted)} existing photos (next index cand_{next_idx:02d})", flush=True)
        except Exception:
            accepted = []
            hashes = []
            seen_img_u = set()
            next_idx = 1
    else:
        for fn in os.listdir(hdir):
            if fn.startswith("cand_") and fn.endswith(".jpg"):
                os.remove(os.path.join(hdir, fn))

    print(f">>> [Harvest Press Articles & Brand Photos] queries={len(a.queries)} (max={a.max})", flush=True)
    raw_arts = []
    for q in a.queries:
        raw_arts.extend(fetch_bing_news_rss(q))
    seen_urls = {x.get("url") for x in prev_arts if x.get("url")}
    uniq_arts = [x for x in raw_arts if not (x["url"] in seen_urls or seen_urls.add(x["url"]))]

    scraped_arts = list(prev_arts)
    pool = []
    for art in uniq_arts[:24]:
        res = scrape_article(art)
        if res:
            scraped_arts.append(res)
            for im_info in res["images"]:
                pool.append({
                    "url": im_info["url"],
                    "caption": im_info["caption"] or res["title"],
                    "domain": res["domain"],
                    "source": "press_article",
                    "article_url": res["url"],
                })

    print(f"  press articles scraped: {len(scraped_arts) - len(prev_arts)} new ({len(pool)} image URLs)", flush=True)
    json.dump(scraped_arts, open(art_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    bing_imgs = search_bing_images_pw(a.queries)
    print(f"  bing images scraped:    {len(bing_imgs)}", flush=True)
    for bi in bing_imgs:
        pool.append({
            "url": bi["url"],
            "caption": bi["title"],
            "domain": bi["domain"],
            "source": "bing_images",
            "article_url": "",
        })

    # Download, validate dimensions/aspect, deduplicate via dHash (prefer CDN HD originals!)
    for item in pool:
        if len(accepted) >= a.max:
            break
        u = item["url"]
        if u in seen_img_u or is_blocked_domain(u):
            continue
        seen_img_u.add(u)
        up_u = upgrade_cdn_url(u)
        candidates_u = [up_u, u] if up_u != u else [u]
        im = None
        used_u = u
        for cand_u in candidates_u:
            try:
                raw = http_get(cand_u, timeout=10)
                test_im = Image.open(io.BytesIO(raw)).convert("RGB")
                if test_im.width >= a.min_width and test_im.height >= 360:
                    im = test_im
                    used_u = cand_u
                    break
                if im is None or test_im.width > im.width:
                    im = test_im
                    used_u = cand_u
            except Exception:
                continue
        if im is None or im.width < a.min_width or im.height < 360:
            continue
        ratio = im.width / max(1, im.height)
        if ratio < 0.65 or ratio > 2.6:
            continue
        dh = compute_dhash(im)
        if any(hamming(dh, old) <= 6 for old in hashes):
            continue
        hashes.append(dh)

        cid = f"cand_{next_idx:02d}"
        next_idx += 1
        if im.width > 1920:
            im = im.resize((1920, int(im.height * 1920 / im.width)), Image.LANCZOS)
        dst = os.path.join(hdir, f"{cid}.jpg")
        im.save(dst, quality=95, subsampling=0)
        ocr_words_cnt = 0
        ocr_prev = ""
        try:
            import winocr as _wocr
            _r = _wocr.recognize_pil_sync(im, "en")
            _ot = (_r.get("text") if isinstance(_r, dict) else getattr(_r, "text", "")) or ""
            ocr_prev = re.sub(r"\s+", " ", _ot).strip()[:140]
            ocr_words_cnt = len(re.findall(r"[A-Za-zÀ-ỹ]{3,}", ocr_prev))
        except Exception:
            pass
        accepted.append({
            "id": cid,
            "file": f"{cid}.jpg",
            "rel_path": f"assets/harvest/{cid}.jpg",
            "path": dst,
            "width": im.width,
            "height": im.height,
            "domain": item["domain"],
            "caption": item["caption"],
            "source": item["source"],
            "url": used_u,
            "article_url": item["article_url"],
            "ocr_words": ocr_words_cnt,
            "ocr_preview": ocr_prev,
        })
        warn_ocr = f" [WARN TEXT:{ocr_words_cnt}w]" if ocr_words_cnt >= 18 else ""
        print(f"  + {cid} ({im.width}x{im.height}){warn_ocr} [{item['domain']}] {item['caption'][:42]}", flush=True)

    json.dump([{k: v for k, v in x.items() if k != "path"} for x in accepted], open(man_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sheet_p = os.path.join(hdir, "candidates_sheet.jpg")
    build_contact_sheet(accepted, sheet_p)
    print(f"Total unique real photos: {len(accepted)} -> {sheet_p}", flush=True)


if __name__ == "__main__":
    main()

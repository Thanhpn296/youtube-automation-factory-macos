"""Fetch and locally cache real documentary photos & stitched dark maps for caibat-docu-studio v3.0.

Multi-source high-reliability real media pipeline:
  1. Relative or absolute local file (`local`: "assets/harvest/cand_02.jpg" or "C:/path/to/photo.jpg")
  2. Real stitched Web-Mercator CartoDB dark/warm documentary map (`map`: {"lat": 16.0, "lon": 107.0, "zoom": 6})
  3. Direct image URL (`url`: "https://...")
  4. Wikimedia Commons API search (`wikimedia`: "query")
  5. Openverse CC image search API fallback (`https://api.openverse.org/v1/images/`)
  6. Only if completely offline, generates a styled editorial backdrop card.

Usage:
  python fetch_media.py <project_dir> [--force]
"""
import argparse
import io
import json
import math
import os
import time
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CaibatDocuStudio/3.0 (documentary research)"
}


def http_get_bytes(url, timeout=20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def lonlat_to_world_px(lon, lat, zoom, tile_px=512):
    scale = (1 << zoom) * tile_px
    x = (lon + 180.0) / 360.0 * scale
    sin_lat = math.sin(math.radians(lat))
    sin_lat = max(-0.9999, min(0.9999, sin_lat))
    y = (0.5 - math.log((1.0 + sin_lat) / (1.0 - sin_lat)) / (4.0 * math.pi)) * scale
    return x, y


def fetch_stitched_map(cfg, dst_path):
    lat = float(cfg.get("lat", 16.3))
    lon = float(cfg.get("lon", 106.8))
    zoom = int(cfg.get("zoom", 6))
    theme = cfg.get("theme", "dark_warm")
    tile_px = 256
    w_out, h_out = 1920, 1080

    cx, cy = lonlat_to_world_px(lon, lat, zoom, tile_px)
    x0, y0 = cx - w_out / 2.0, cy - h_out / 2.0
    x1, y1 = cx + w_out / 2.0, cy + h_out / 2.0

    tx0, tx1 = int(math.floor(x0 / tile_px)), int(math.floor(x1 / tile_px))
    ty0, ty1 = int(math.floor(y0 / tile_px)), int(math.floor(y1 / tile_px))
    n_tiles = 1 << zoom

    canvas = Image.new("RGB", ((tx1 - tx0 + 1) * tile_px, (ty1 - ty0 + 1) * tile_px), (28, 32, 36))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            wtx = tx % n_tiles
            if ty < 0 or ty >= n_tiles:
                continue
            urls = [
                f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{zoom}/{ty}/{wtx}",
                f"https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{zoom}/{ty}/{wtx}",
            ]
            for url in urls:
                try:
                    raw = http_get_bytes(url, timeout=12)
                    tim = Image.open(io.BytesIO(raw)).convert("RGB")
                    if tim.size != (tile_px, tile_px):
                        tim = tim.resize((tile_px, tile_px), Image.LANCZOS)
                    canvas.paste(tim, ((tx - tx0) * tile_px, (ty - ty0) * tile_px))
                    break
                except Exception:
                    continue

    left = int(round(x0 - tx0 * tile_px))
    top = int(round(y0 - ty0 * tile_px))
    cropped = canvas.crop((left, top, left + w_out, top + h_out))

    if theme == "dark_warm":
        cropped = ImageEnhance.Color(cropped).enhance(0.55)
        cropped = ImageEnhance.Brightness(cropped).enhance(0.46)
        cropped = ImageEnhance.Contrast(cropped).enhance(1.18)
        warm_overlay = Image.new("RGB", (w_out, h_out), (46, 43, 34))
        cropped = Image.blend(cropped, warm_overlay, 0.25)
    elif theme == "dark":
        cropped = ImageEnhance.Color(cropped).enhance(0.45)
        cropped = ImageEnhance.Brightness(cropped).enhance(0.40)
        cropped = ImageEnhance.Contrast(cropped).enhance(1.20)

    cropped.save(dst_path, quality=92)
    meta_path = dst_path + ".meta.json"
    json.dump({"lat": lat, "lon": lon, "zoom": zoom, "tilePx": tile_px, "width": w_out, "height": h_out}, open(meta_path, "w", encoding="utf-8"), indent=2)
    return cropped.size


def search_wikimedia_once(query):
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": query,
        "gsrlimit": "10",
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "1400",
        "format": "json",
    })
    url = "https://commons.wikimedia.org/w/api.php?" + params
    data = json.loads(http_get_bytes(url).decode("utf-8"))
    pages = list((data.get("query", {}).get("pages") or {}).values())
    best = None
    best_score = -1
    for p in pages:
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        if ii.get("mime", "") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 640 or h < 360:
            continue
        ratio = w / max(1, h)
        score = (1200 if 1.2 <= ratio <= 2.1 else 250) + min(w, 2000) / 10.0
        if score > best_score:
            best_score = score
            best = ii.get("thumburl") or ii.get("url")
    return best


def search_wikimedia_image(query):
    words = query.strip().split()
    candidates = [query.strip()]
    if len(words) > 3:
        candidates.append(" ".join(words[:3]))
    if len(words) > 2:
        candidates.append(" ".join(words[:2]))
    for q in candidates:
        try:
            u = search_wikimedia_once(q)
            if u:
                return u
        except Exception:
            pass
        time.sleep(0.6)
    return None


def search_openverse_image(query):
    words = query.strip().split()
    for q in [query.strip(), " ".join(words[:2])]:
        try:
            params = urllib.parse.urlencode({"q": q, "page_size": "8", "aspect_ratio": "wide"})
            url = "https://api.openverse.org/v1/images/?" + params
            data = json.loads(http_get_bytes(url, timeout=15).decode("utf-8"))
            for item in data.get("results", []):
                u = item.get("url")
                if u and (item.get("width") or 0) >= 640:
                    return u
        except Exception:
            pass
        time.sleep(0.4)
    return None


def save_validated_image(raw_bytes, dst_path):
    im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    if im.width < 320 or im.height < 200:
        raise ValueError("image too small")
    if im.width > 1920:
        nh = int(im.height * 1920 / im.width)
        im = im.resize((1920, nh), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.05, percent=120, threshold=3))
    im.save(dst_path, quality=95, subsampling=0)
    return im.size


def make_fallback_photo(dst_path, label):
    im = Image.new("RGB", (1280, 720), (32, 38, 52))
    d = ImageDraw.Draw(im)
    for y in range(0, 720, 4):
        c = int(26 + (y / 720) * 32)
        d.line([(0, y), (1280, y)], fill=(c, c + 6, c + 16))
    d.rectangle([48, 48, 1232, 672], outline=(255, 212, 0), width=4)
    d.text((88, 330), str(label)[:60], fill=(240, 240, 245))
    im.save(dst_path, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    spec = json.load(open(os.path.join(proj, "episode.json"), encoding="utf-8"))
    media_dir = os.path.join(proj, "assets", "media")
    os.makedirs(media_dir, exist_ok=True)

    for idx, m in enumerate(spec.get("media", [])):
        fn = m.get("file")
        if not fn:
            continue
        dst = os.path.join(media_dir, fn)
        src_sig = json.dumps({
            "local": m.get("local"),
            "url": m.get("url"),
            "map": m.get("map"),
            "wikimedia": m.get("wikimedia"),
            "query": m.get("query"),
        }, sort_keys=True)
        meta_p = dst + ".meta.json"
        cached_sig = None
        if os.path.exists(meta_p):
            try:
                cached_sig = json.load(open(meta_p, encoding="utf-8")).get("source_sig")
            except Exception:
                cached_sig = None
        if not a.force and os.path.exists(dst) and os.path.getsize(dst) > 4000 and cached_sig == src_sig:
            print(f"  media:{fn:<24s} -> cached", flush=True)
            continue

        if idx > 0:
            time.sleep(0.15 if m.get("local") else 0.35)

        ok = False
        local_ref = m.get("local")
        if local_ref:
            lp = local_ref if os.path.isabs(local_ref) else os.path.join(proj, local_ref)
            if os.path.exists(lp):
                raw = open(lp, "rb").read()
                sz = save_validated_image(raw, dst)
                print(f"  media:{fn:<24s} -> local {sz}", flush=True)
                ok = True

        if not ok and isinstance(m.get("map"), dict):
            try:
                sz = fetch_stitched_map(m["map"], dst)
                print(f"  media:{fn:<24s} -> CartoDB map {sz}", flush=True)
                ok = True
            except Exception as e:
                print(f"  media:{fn:<24s} -> map err ({e})", flush=True)

        if not ok and m.get("url"):
            try:
                raw = http_get_bytes(m["url"])
                sz = save_validated_image(raw, dst)
                print(f"  media:{fn:<24s} -> downloaded URL {sz}", flush=True)
                ok = True
            except Exception as e:
                print(f"  media:{fn:<24s} -> URL err ({e})", flush=True)

        q = m.get("wikimedia") or m.get("query") or ""
        if not ok and q:
            u = search_wikimedia_image(q)
            if u:
                try:
                    raw = http_get_bytes(u)
                    sz = save_validated_image(raw, dst)
                    print(f"  media:{fn:<24s} -> Wikimedia {sz}", flush=True)
                    ok = True
                except Exception as e:
                    print(f"  media:{fn:<24s} -> Wikimedia dl err ({e})", flush=True)

        if not ok and q:
            u = search_openverse_image(q)
            if u:
                try:
                    raw = http_get_bytes(u)
                    sz = save_validated_image(raw, dst)
                    print(f"  media:{fn:<24s} -> Openverse {sz}", flush=True)
                    ok = True
                except Exception as e:
                    print(f"  media:{fn:<24s} -> Openverse dl err ({e})", flush=True)

        if ok:
            if not isinstance(m.get("map"), dict):
                json.dump({"source_sig": src_sig}, open(meta_p, "w", encoding="utf-8"))
        else:
            print(f"  media:{fn:<24s} -> WARN fallback card generated", flush=True)
            make_fallback_photo(dst, m.get("caption") or fn)


if __name__ == "__main__":
    main()

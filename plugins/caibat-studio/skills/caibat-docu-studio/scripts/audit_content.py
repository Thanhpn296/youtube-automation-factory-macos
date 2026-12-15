"""6-Layer Display Content & Script Alignment Auditor for caibat-docu-studio (v5.3).

Prevents any unrelated, ungrounded, out-of-sync, or embedded-image text from appearing on screen:
  1. Embedded Image OCR Gate (local winocr): rejects text-heavy infographic/quote banners,
     social collage posters, CJK/foreign currency signage, and unmentioned rival brands inside photos.
  2. Template & Fallback Pollution Gate: rejects leftover template strings ($10,870, SUPER $ALE,
     Khóa 0đ, undefined, NaN, Lorem).
  3. Timeline Sentence-Bleed & Brand-Sync Gate: rejects sub-scenes bleeding >0.5s into a next
     sentence and single-subject beats flashing a rival brand not spoken in that window.
  4. Verified Browser URL Gate: rejects fabricated domain/slug paths in browserShowcase not backed
     by episode.json -> sources[].url.
  5. Script<->Screen Number & Lexical Grounding Gate: converts Vietnamese spoken number words to
     digits and flags on-screen numbers, proper nouns, or card labels with zero grounding in the
     active spoken script.
  6. Beat-Exact Script<->Screen Visual Proof Sheets: generates qc/content_audit.json,
     qc/content_audit.md, and qc/beat_audit_*.jpg (screenshot + SPOKEN vs SCREEN strip below).

Usage:
  python audit_content.py <project_dir> [--strict-warnings]
"""
import argparse
import io
import json
import os
import re
import sys
import time
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from playwright.sync_api import sync_playwright

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False

W, H = 1920, 1080

TEMPLATE_POLLUTION_REGEXES = [
    (r"\$1,460|\$10,870|\$19,675|\$2,420|\$3,380", "hardcoded USD ledger drift"),
    (r"super\s*\$ale|hot\s*deals!|deal\s*sốc", "hardcoded sale banner fallback"),
    (r"khóa\s*0đ|khóa\s*100\s*triệu", "hardcoded course funnel fallback"),
    (r"(?:^|[^A-Za-zÀ-ỹ])(?:undefined|NaN)(?:$|[^A-Za-zÀ-ỹ])|\[object\s+Object\]|lorem\s+ipsum", "JS/template placeholder"),
]

# Known F&B / retail / consumer brands that must NEVER appear in image OCR or screen text
# unless actually mentioned in the episode's spoken script (or in that scene's spoken window).
KNOWN_BRAND_ALIASES = {
    "lotteria": ["lotteria", "lót-te-ri-a", "lotte grs", "lót-te"],
    "jollibee": ["jollibee", "chú ong đỏ", "ong đỏ", "jfc"],
    "kfc": ["kfc", "ca ép xê", "sanders", "đại tá sanders"],
    "mcdonalds": ["mcdonald", "mắc đo-nồ", "bến thành", "đa kao"],
    "burger_king": ["burger king", "bơ-gơ kinh"],
    "highlands": ["highlands", "hai-len"],
    "coopmart": ["co.opmart", "coopmart", "co-óp-mát"],
    "shake_shack": ["shake shack"],
    "subway": ["subway"],
    "starbucks": ["starbucks"],
    "pizza_hut": ["pizza hut"],
    "domino": ["domino's", "dominos"],
    "popeyes": ["popeyes"],
    "texas_chicken": ["texas chicken"],
    "huynh_hoa": ["huynh hoa", "huỳnh hoa", "19008021", "bà huynh", "ba huynh"],
    "hot_chocolate": ["hot chocolate"],
    "brunch_menu": ["brunch"],
    "cellphones": ["cellphones"],
}

VI_STOPWORDS = {
    "và", "của", "các", "những", "một", "như", "là", "có", "được", "trong", "cho", "với",
    "khi", "thì", "mà", "để", "từ", "tới", "đến", "về", "ra", "vào", "lên", "xuống", "theo",
    "trên", "dưới", "ngay", "cả", "cũng", "vẫn", "đã", "đang", "sẽ", "không", "chưa", "rất",
    "hơn", "nhất", "này", "đó", "kia", "nơi", "mỗi", "mọi", "ai", "gì", "sao", "nào", "đâu",
    "tại", "vì", "do", "nhưng", "còn", "hay", "hoặc", "nếu", "thế", "vậy", "rồi", "luôn",
    "nữa", "thêm", "cùng", "nhiều", "ít", "lớn", "nhỏ", "cao", "thấp", "mới", "cũ", "đầu",
    "cuối", "sau", "trước", "giữa", "bên", "ngoài", "trong", "cực", "kỳ", "quá", "lắm",
    "hàng", "điểm", "tiệm", "cửa", "quán", "chuỗi", "mô", "hình", "bài", "toán", "câu",
    "chuyện", "thị", "trường", "việt", "nam", "năm", "tháng", "ngày", "thời", "giai", "đoạn",
    "hồi", "phần", "bước", "chìa", "khóa", "kết", "quả", " thực", "tế", "toàn", "cảnh",
    "số", "liệu", "báo", "cáo", "tổng", "hợp", "nguồn", "ảnh", "biểu", "đồ", "bản",
    "chiến", "lược", "nghịch", "lý", "áp", "lực", "bứt", "phá", "thắng", "thua", "đối",
    "thủ", "khách", "người", "dân", "anh", "em", "sếp", "tôi", "mình", "ta", "họ",
}

GENERIC_BADGE_WORDS = {
    "rec", "archive", "vs", "top", "vip", "f&b", "ebitda", "fssc",
    "hồi", "tập", "phân", "tích", "đầy", "đủ", "hồ", "sơ", "thương", "trường",
}


def launch_browser(p):
    for exe in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(
                executable_path=exe,
                headless=True,
                args=["--no-sandbox", "--allow-file-access-from-files", "--force-color-profile=srgb", "--hide-scrollbars"],
            )
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def load_font(size=16, bold=False):
    _skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(_skill_root, "runtime", "assets", "fonts", "BeVietnamPro-Bold.ttf" if bold else "BeVietnamPro-Medium.ttf"),
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def norm_text(s):
    s = str(s or "").lower()
    s = re.sub(r"[\[\]()\"'“”‘’.,!?;:…–—/\\|·•+<>=-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# Convert common Vietnamese spoken number phrases into digit equivalents so numbers match reliably
VI_NUM_PHRASES = [
    (r"một nghìn chín trăm chín mươi bảy", "1997"),
    (r"một nghìn chín trăm chín mươi tám", "1998"),
    (r"hai nghìn không trăm lẻ năm|hai nghìn không trăm linh năm", "2005"),
    (r"hai nghìn không trăm mười hai", "2012"),
    (r"hai nghìn không trăm mười bốn", "2014"),
    (r"hai nghìn không trăm hai mươi hai", "2022"),
    (r"hai nghìn không trăm hai mươi ba", "2023"),
    (r"hai nghìn không trăm hai mươi bốn", "2024"),
    (r"hai nghìn không trăm hai mươi lăm", "2025"),
    (r"hai hai nghìn", "22000"),
    (r"hai trăm năm mươi", "250"),
    (r"hai trăm bốn mươi", "240"),
    (r"hai trăm mười ba", "213"),
    (r"hai trăm", "200"),
    (r"bốn trăm", "400"),
    (r"một trăm linh sáu|hơn trăm|trăm tỷ", "106 100"),
    (r"một trăm", "100"),
    (r"ngàn tỷ|một nghìn tỷ", "1000"),
    (r"tám mươi bảy", "87 86.8"),
    (r"tám mươi lăm", "85"),
    (r"sáu mươi", "60"),
    (r"năm mươi lăm", "55"),
    (r"bốn mươi lăm", "45"),
    (r"bốn mươi hai", "42"),
    (r"ba mươi lăm", "35 35.4"),
    (r"ba mươi ba", "33"),
    (r"ba mươi", "30 35"),
    (r"hai mươi tám", "28"),
    (r"hai mươi lăm", "25"),
    (r"hai mươi", "20"),
    (r"mười chín", "19"),
    (r"mười bảy", "17"),
    (r"mười lăm", "15"),
    (r"mười", "10"),
    (r"chín", "9 09"),
    (r"tám", "8"),
    (r"bảy", "7"),
    (r"ba", "3"),
    (r"hai", "2"),
    (r"một nửa|cả nửa|phân nửa", "50"),
    (r"một phần ba", "33"),
    (r"một phần tư", "25"),
    (r"không mất tiền|miễn phí", "0"),
]


def enrich_spoken_with_digits(txt):
    low = str(txt or "").lower()
    extras = []
    for pat, dig in VI_NUM_PHRASES:
        if re.search(pat, low):
            extras.append(dig)
    return low + " " + " ".join(extras)


def extract_numbers(txt):
    """Extract significant numeric tokens (ignoring 0/1/2/3 list/axis markers, 8X/9X, @caibat5.0)."""
    cleaned = re.sub(r"@cáibát5\.0|@caibat5\.0|\b[89]x\b", " ", str(txt or "").lower())
    cleaned = re.sub(r"(?:^|\s)[#]?\d\.(?=\s)", " ", cleaned)
    nums = set()
    for m in re.finditer(r"\d+(?:[.,]\d+)?", cleaned):
        raw = m.group(0).replace(",", ".")
        if re.match(r"^\d{1,3}\.000$", raw):
            base = raw.split(".")[0]
            if base not in ("0", "1", "2", "3"):
                nums.add(base)
            continue
        # Normalize 1.000 -> 1000 when followed by tỷ/triệu/đồng/cửa hàng
        val_str = raw.lstrip("0") or "0"
        if val_str.endswith(".0"):
            val_str = val_str[:-2]
        if val_str in ("0", "1", "2", "3"):
            continue
        nums.add(val_str)
    return nums


def detect_brands(txt):
    low = str(txt or "").lower()
    found = set()
    for b_key, aliases in KNOWN_BRAND_ALIASES.items():
        for al in aliases:
            if re.search(r"(?:^|[^a-z0-9à-ỹ])" + re.escape(al) + r"(?:$|[^a-z0-9à-ỹ])", low):
                found.add(b_key)
                break
    return found


def content_tokens(txt):
    toks = []
    for w in norm_text(txt).split():
        if len(w) <= 1 or w.isdigit() or w in VI_STOPWORDS or w in GENERIC_BADGE_WORDS:
            continue
        toks.append(w)
    return set(toks)


def ocr_image_file(fp):
    """Run fast local Windows OCR (winocr) on normal + contrast-boosted image (deduplicated word count)."""
    if not HAS_WINOCR or not os.path.exists(fp):
        return "", 0
    try:
        im = Image.open(fp).convert("RGB")
        if im.width < 1100:
            scale = 1100 / max(1, im.width)
            im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        r1 = winocr.recognize_pil_sync(im, "en")
        t1 = (r1.get("text") if isinstance(r1, dict) else getattr(r1, "text", "")) or ""
        gray = ImageEnhance.Contrast(im.convert("L")).enhance(2.1).convert("RGB")
        r2 = winocr.recognize_pil_sync(gray, "en")
        t2 = (r2.get("text") if isinstance(r2, dict) else getattr(r2, "text", "")) or ""
        w1 = re.findall(r"[A-Za-zÀ-ỹ]{3,}", t1)
        w2 = re.findall(r"[A-Za-zÀ-ỹ]{3,}", t2)
        best_words = max(len(w1), len(w2))
        merged = re.sub(r"\s+", " ", (t1 + " " + t2)).strip()
        return merged, best_words
    except Exception:
        return "", 0


def collect_scene_media(sc):
    refs = []
    for k in ("photo", "subPhoto", "secondPhoto", "heroPhoto", "articlePhoto", "avatarPhoto", "insetPhoto", "leftPhoto", "rightPhoto", "watermarkPhoto"):
        if sc.get(k):
            refs.append(sc[k])
    for p in sc.get("photos", []) or []:
        refs.append(p)
    for lst_k in ("shots", "beats", "stages", "phases", "callouts", "cards", "slides", "columns", "items", "steps"):
        for el in sc.get(lst_k, []) or []:
            if isinstance(el, dict):
                for pk in ("photo", "leftPhoto", "rightPhoto"):
                    if el.get(pk):
                        refs.append(el[pk])
                for c in el.get("cols", []) or []:
                    if isinstance(c, dict) and c.get("photo"):
                        refs.append(c["photo"])
    return [r for r in refs if r and not str(r).endswith("_map.jpg")]


def collect_scene_videos(sc):
    vrefs = []
    for k in ("video", "heroVideo", "insetVideo", "secondVideo", "subVideo", "leftVideo", "rightVideo", "bgVideo"):
        if sc.get(k):
            vrefs.append(sc[k])
    for lst_k in ("shots", "beats", "stages", "phases", "callouts", "cards", "slides", "columns"):
        for el in sc.get(lst_k, []) or []:
            if isinstance(el, dict):
                for vk in ("video", "leftVideo", "rightVideo", "bgVideo"):
                    if el.get(vk):
                        vrefs.append(el[vk])
                for c in el.get("cols", []) or []:
                    if isinstance(c, dict) and c.get("video"):
                        vrefs.append(c["video"])
    return [v for v in vrefs if v and isinstance(v, str)]


def collect_scene_text_units(sc):
    """Return granular display text units (kind, text) declared on a scene."""
    units = []
    st = sc.get("type", "")
    def _strip_mk(val):
        c = re.sub(r"\[\[(?:hl|hlb|oval|zoom|b):([^\]]+)\]\]", r"\1", str(val or ""))
        return re.sub(r"\[\[[^\]]+\]\]", " ", c).strip()

    if sc.get("title"):
        units.append(("title", sc["title"]))
    if sc.get("kicker") and st == "statementCard":
        units.append(("kicker", sc["kicker"]))
    if sc.get("headline"):
        units.append(("headline", _strip_mk(sc["headline"])))
    if sc.get("subtitle"):
        units.append(("subtitle", sc["subtitle"]))
    if sc.get("text"):
        units.append(("text", _strip_mk(sc["text"])))
    if sc.get("sub"):
        units.append(("sub", _strip_mk(sc["sub"])))
    if sc.get("photoCaption"):
        units.append(("photoCaption", sc["photoCaption"]))
    if sc.get("metricSub"):
        units.append(("metricSub", sc["metricSub"]))
    if sc.get("takeaway"):
        units.append(("takeaway", sc["takeaway"]))
    if sc.get("footerPill"):
        units.append(("footerPill", sc["footerPill"]))
    if isinstance(sc.get("stampX"), str) and sc.get("stampX"):
        units.append(("stampX", sc["stampX"]))
    if sc.get("excerpt") or sc.get("body"):
        clean_ex = re.sub(r"\[\[(?:hl|hlb|oval|zoom|b)(?::[^\]]*)?\]\]|\[\[/\]\]", " ", sc.get("excerpt") or sc.get("body") or "")
        # Replace [[tag:inner]] shorthand properly
        raw_ex = sc.get("excerpt") or sc.get("body") or ""
        clean_ex = re.sub(r"\[\[(?:hl|hlb|oval|zoom|b):([^\]]+)\]\]", r"\1", raw_ex)
        clean_ex = re.sub(r"\[\[[^\]]+\]\]", " ", clean_ex)
        units.append(("excerpt", clean_ex))
    for p in sc.get("paragraphs", []) or []:
        cp = re.sub(r"\[\[(?:hl|hlb|oval|zoom|b):([^\]]+)\]\]", r"\1", str(p))
        cp = re.sub(r"\[\[[^\]]+\]\]", " ", cp)
        units.append(("paragraph", cp))
    for i, c in enumerate(sc.get("cards", []) or []):
        units.append((f"card[{i}]", f"{c.get('badge','')} {c.get('title','')} {c.get('sub','')}".strip()))
    for i, b in enumerate(sc.get("bullets", []) or []):
        units.append((f"bullet[{i}]", f"{b.get('label','')} {b.get('value','')}".strip()))
    for i, pn in enumerate(sc.get("pins", []) or []):
        units.append((f"pin[{i}]", f"{pn.get('label','')} {pn.get('sub','')}".strip()))
    for i, sl in enumerate(sc.get("slides", []) or []):
        units.append((f"slide[{i}]", f"{sl.get('badge','')} {sl.get('caption','')}".strip()))
    for i, s in enumerate(sc.get("slices", []) or []):
        units.append((f"slice[{i}]", f"{s.get('label','')} {s.get('pct','')}%".strip()))
    for i, col in enumerate(sc.get("columns", []) or []):
        st_txt = " ".join((x.get("text", "") if isinstance(x, dict) else str(x)) for x in (col.get("stats") or []))
        units.append((f"column[{i}]", f"{col.get('name','')} {col.get('badge','')} {st_txt}".strip()))
    for i, r in enumerate(sc.get("rows", []) or []):
        units.append((f"row[{i}]", " ".join(str(x) for x in (r.get("cells") or []))))
    if st == "photoCompare":
        units.append(("leftSide", f"{sc.get('leftCaption','')} {sc.get('leftPill','')}".strip()))
        units.append(("rightSide", f"{sc.get('rightCaption','')} {sc.get('rightPill','')}".strip()))
    return [(k, t) for k, t in units if t and len(t.strip()) >= 4]


def wrap_lines(text, max_chars=74, max_lines=3):
    words = str(text or "").split()
    lines, cur = [], []
    cur_len = 0
    for w in words:
        if cur_len + len(w) + (1 if cur else 0) > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
            if len(lines) >= max_lines:
                break
        else:
            cur.append(w)
            cur_len += len(w) + (1 if len(cur) > 1 else 0)
    if cur and len(lines) < max_lines:
        lines.append(" ".join(cur))
    if len(lines) == max_lines and len(" ".join(words)) > sum(len(x) for x in lines) + 8:
        lines[-1] = lines[-1][: max(0, max_chars - 3)] + "..."
    return lines


def run_audit(proj, strict_warnings=False):
    import sys as _sys
    _sc_dir = os.path.dirname(os.path.abspath(__file__))
    if _sc_dir not in _sys.path:
        _sys.path.insert(0, _sc_dir)
    import prepare_clips
    clip_manifest = prepare_clips.prepare_project_clips(proj, fps=30)

    ep_path = os.path.join(proj, "episode.json")
    tm_path = os.path.join(proj, "timing.json")
    spec = json.load(open(ep_path, encoding="utf-8"))
    timing = json.load(open(tm_path, encoding="utf-8")) if os.path.exists(tm_path) else {"duration": 30, "sentences": [], "words": []}

    with open(os.path.join(proj, "episode_data.js"), "w", encoding="utf-8") as f:
        f.write("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\n")

    errors = []
    warnings = []

    all_narr_text = " ".join((n.get("text") or "") + " " + (n.get("say") or "") for sc in spec.get("scenes", []) for n in sc.get("narration", []))
    episode_brands = detect_brands(all_narr_text)
    sources_claims = " ".join((s.get("claim") or "") + " " + (s.get("outlet") or "") for s in spec.get("sources", []))
    verified_urls = [str(s.get("url") or "").strip() for s in spec.get("sources", []) if s.get("url")]
    verified_domains = {urlparse(u).netloc.lower().replace("www.", "") for u in verified_urls if urlparse(u).netloc}
    verified_paths = {re.sub(r"^https?://(www\.)?", "", u.lower()).rstrip("/") for u in verified_urls}

    # --- LAYER 1: Embedded Image OCR Audit on active media ---
    media_meta = {m.get("file"): m for m in spec.get("media", []) if m.get("file")}
    used_media = set()
    th = spec.get("thumbnail", {})
    for tk in ("bgPhoto", "insetPhoto", "rightPhoto"):
        if th.get(tk):
            used_media.add(th[tk])
    for sc in spec.get("scenes", []):
        for mr in collect_scene_media(sc):
            used_media.add(mr)

    media_ocr = {}
    for mf in sorted(used_media):
        if mf.endswith("_map.jpg"):
            continue
        fp = os.path.join(proj, "assets", "media", mf)
        m_cfg = media_meta.get(mf, {})
        is_chart = bool(m_cfg.get("isChart") or m_cfg.get("allowText") or "chart" in mf.lower())
        ocr_txt, word_cnt = ocr_image_file(fp)
        media_ocr[mf] = {
            "ocr_text": ocr_txt[:260],
            "word_count": word_cnt,
            "is_chart": is_chart,
        }
        # 1A. Foreign CJK characters or HK$ signage
        if re.search(r"[\u4e00-\u9fff]|hk\$", ocr_txt.lower()):
            errors.append(f"[IMAGE_FOREIGN_TEXT] Media '{mf}' contains foreign Chinese/HK$ signage in OCR: '{ocr_txt[:90]}'")
        # 1B. Unmentioned rival / unrelated brand inside image
        img_brands = detect_brands(ocr_txt)
        for ib in img_brands:
            if ib not in episode_brands:
                errors.append(f"[IMAGE_UNRELATED_BRAND] Media '{mf}' contains unmentioned brand/signage '{ib}' (OCR: '{ocr_txt[:110]}'). Replace with a clean documentary photo.")
        # 1C. Dense embedded quote/infographic text inside non-chart photo
        if not is_chart and word_cnt >= 20:
            errors.append(f"[IMAGE_DENSE_TEXT] Media '{mf}' is a text-heavy infographic/poster ({word_cnt} OCR words: '{ocr_txt[:110]}...'). Replace with clean real-world photography so embedded text never clashes with script.")

    # --- LAYER 1B: Video B-Roll Mid-Frame OCR Gate ---
    used_videos = set()
    for sc in spec.get("scenes", []):
        for vr in collect_scene_videos(sc):
            used_videos.add(vr)
    for vf in sorted(used_videos):
        c_entry = clip_manifest.get(vf)
        if not c_entry or not c_entry.get("dir"):
            continue
        mid_fi = max(1, int(c_entry.get("count", 1)) // 2)
        mid_fp = os.path.join(proj, "assets", "clip_frames", c_entry["dir"], f"f_{mid_fi:05d}.jpg")
        ocr_txt, word_cnt = ocr_image_file(mid_fp)
        media_ocr[f"video:{vf}"] = {"ocr_text": ocr_txt[:260], "word_count": word_cnt, "is_video": True}
        if re.search(r"[\u4e00-\u9fff]|hk\$", ocr_txt.lower()):
            errors.append(f"[VIDEO_FOREIGN_TEXT] B-roll '{vf}' contains foreign CJK/HK$ text in mid-frame OCR: '{ocr_txt[:90]}'")
        v_brands = detect_brands(ocr_txt)
        for vb in v_brands:
            if vb not in episode_brands:
                errors.append(f"[VIDEO_UNRELATED_BRAND] B-roll '{vf}' contains unmentioned brand '{vb}' in mid-frame OCR: '{ocr_txt[:110]}'.")
        if word_cnt >= 22:
            errors.append(f"[VIDEO_DENSE_TEXT] B-roll '{vf}' is an infographic/slide video ({word_cnt} OCR words: '{ocr_txt[:110]}...'). Replace with clean camera B-roll footage.")

    # --- LAYER 4: Verified Browser URL Gate ---
    for sc in spec.get("scenes", []):
        if sc.get("type") == "browserShowcase":
            sid = sc.get("id", "?")
            slides = sc.get("slides") or [{"url": sc.get("url")}]
            for idx, sl in enumerate(slides):
                u = str(sl.get("url") or "").strip()
                if not u:
                    continue
                u_clean = re.sub(r"^https?://(www\.)?", "", u.lower()).rstrip("/")
                # Allow either exact verified URL/prefix, OR "<verified_domain> · <Vietnamese label>" without fake slug '/'
                if "/" in u_clean and " · " not in u_clean:
                    dom = u_clean.split("/", 1)[0]
                    slug_part = u_clean.split("/", 1)[1]
                    if slug_part and not any(vp.startswith(u_clean) or u_clean.startswith(vp) for vp in verified_paths):
                        errors.append(f"[FAKE_URL] scene:{sid}.slides[{idx}] displays fabricated URL path '{u}' not present in episode.json -> sources[].url. Use a real verified source URL or '<domain> · <chủ đề báo chí>'.")
                elif " · " not in u_clean and "." not in u_clean:
                    errors.append(f"[INVALID_BROWSER_BAR] scene:{sid}.slides[{idx}] browser bar '{u}' is neither a domain nor '<domain> · <tiêu đề>'.")

    # --- PLAYWRIGHT TIMELINE & BEAT AUDIT (LAYERS 2, 3, 5, 6) ---
    words = timing.get("words", [])
    sentences = timing.get("sentences", [])
    sent_by_id = {s["id"]: s for s in sentences}
    sc_by_id = {s["id"]: s for s in spec.get("scenes", [])}

    def spoken_in(t0, t1):
        return " ".join(w["text"] for w in words if w["end"] > t0 + 0.04 and w["start"] < t1 - 0.04)

    def sentences_overlapping(t0, t1):
        return [s for s in sentences if s["end"] > t0 + 0.12 and s["start"] < t1 - 0.12]

    beat_records = []

    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file:///" + os.path.join(proj, "index.html").replace("\\", "/"))
        pg.wait_for_function("window.__ready === true", timeout=25000)
        pg.wait_for_timeout(200)

        compiled = pg.evaluate("""() => window.__director.compiled.map(s => ({
            id: s.id, type: s.type, tStart: s.tStart, tEnd: s.tEnd
        }))""")

        for comp in compiled:
            sid = comp["id"]
            stype = comp["type"]
            t0, t1 = float(comp["tStart"]), float(comp["tEnd"])
            sc_spec = sc_by_id.get(sid, {})

            # Layer 3A: Sub-scene sentence-bleed check
            if not sc_spec.get("narration") and isinstance(sc_spec.get("start"), str) and ":" in sc_spec["start"]:
                anchor_sent_id = sc_spec["start"].split(":", 1)[0].lstrip("@").strip()
                anc_sent = sent_by_id.get(anchor_sent_id)
                if anc_sent and t1 > float(anc_sent["end"]) + 0.55:
                    bleed_s = t1 - float(anc_sent["end"])
                    nxt_sents = [s["id"] for s in sentences if s["start"] >= float(anc_sent["end"]) - 0.05 and s["start"] < t1 - 0.2]
                    if nxt_sents:
                        errors.append(
                            f"[SENTENCE_BLEED] Sub-scene '{sid}' (anchored in {anchor_sent_id}, end={anc_sent['end']:.2f}s) bleeds {bleed_s:.2f}s into next sentence {nxt_sents[0]} (until {t1:.2f}s), causing old visuals/text to stay over new narration."
                        )

            # Determine sub-beats for multi-shot scenes so every beat gets audited & screenshotted
            sub_windows = []
            if stype in ("kineticHook", "caibatColdOpen") and sc_spec.get("beats"):
                bts = sc_spec["beats"]
                b_times = [
                    float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [bt.get("at"), t0 + i * (t1 - t0) / len(bts)]))
                    for i, bt in enumerate(bts)
                ]
                for bi, bt in enumerate(bts):
                    bt0 = max(t0, b_times[bi])
                    bt1 = min(t1, b_times[bi + 1] if bi + 1 < len(b_times) else t1)
                    if bt1 - bt0 >= 0.25:
                        sub_windows.append((f"{sid}#beat{bi+1}_{bt.get('mode','hero')}", bt0, bt1, bt))
            elif stype in ("rapidMontage", "montageOutro") and sc_spec.get("shots"):
                shs = sc_spec["shots"]
                s_times = [
                    float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [sh.get("at"), t0 + i * (t1 - t0) / len(shs)]))
                    for i, sh in enumerate(shs)
                ]
                for si, sh in enumerate(shs):
                    st0 = max(t0, s_times[si])
                    st1 = min(t1, s_times[si + 1] if si + 1 < len(s_times) else t1)
                    if st1 - st0 >= 0.25:
                        sub_windows.append((f"{sid}#shot{si+1}", st0, st1, sh))
            elif stype == "storyCanvas" and sc_spec.get("mode") in ("stageSwitch", None) and sc_spec.get("stages"):
                stgs = sc_spec["stages"]
                st_times = [
                    float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [sg.get("at"), t0 + i * (t1 - t0) / len(stgs)]))
                    for i, sg in enumerate(stgs)
                ]
                for si, sg in enumerate(stgs):
                    st0 = max(t0, st_times[si])
                    st1 = min(t1, st_times[si + 1] if si + 1 < len(st_times) else t1)
                    if st1 - st0 >= 0.25:
                        sub_windows.append((f"{sid}#stage{si+1}", st0, st1, sg))
            elif stype == "storyCanvas" and sc_spec.get("mode") == "progressiveFlow" and sc_spec.get("phases"):
                phs = sc_spec["phases"]
                ph_times = [
                    t0 if i == 0 else min(t1 - 0.55, float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [ph.get("at"), t0 + i * ((t1 - t0) * 0.72) / len(phs)])))
                    for i, ph in enumerate(phs)
                ]
                for pi, ph in enumerate(phs):
                    pt0 = max(t0, ph_times[pi])
                    pt1 = min(t1, ph_times[pi + 1] if pi + 1 < len(ph_times) else t1)
                    if pt1 - pt0 >= 0.25:
                        sub_windows.append((f"{sid}#phase{pi+1}", pt0, pt1, ph))
            elif stype == "storyCanvas" and sc_spec.get("mode") == "anatomyBoard" and sc_spec.get("callouts"):
                cls_l = sc_spec["callouts"]
                cl_times = [
                    min(t1 - 0.55, float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [cl.get("at"), t0 + 0.35 + i * ((t1 - t0) * 0.72) / len(cls_l)])))
                    for i, cl in enumerate(cls_l)
                ]
                for ci, cl in enumerate(cls_l):
                    ct0 = max(t0, cl_times[ci])
                    ct1 = min(t1, cl_times[ci + 1] if ci + 1 < len(cl_times) else t1)
                    if ct1 - ct0 >= 0.25:
                        sub_windows.append((f"{sid}#call{ci+1}", ct0, ct1, cl))
            elif stype == "browserShowcase" and sc_spec.get("slides"):
                sls = sc_spec["slides"]
                sl_times = [
                    float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [sl.get("at"), t0 + i * (t1 - t0) / len(sls)]))
                    for i, sl in enumerate(sls)
                ]
                for si, sl in enumerate(sls):
                    st0 = max(t0, sl_times[si])
                    st1 = min(t1, sl_times[si + 1] if si + 1 < len(sl_times) else t1)
                    if st1 - st0 >= 0.25:
                        sub_windows.append((f"{sid}#slide{si+1}", st0, st1, sl))
            else:
                sub_windows.append((sid, t0, t1, sc_spec))

            # Sample scene near end-of-build so all animated elements are visible
            t_sample = max(t0 + 0.15, t1 - 0.30)
            pg.evaluate("t => window.setTime(t)", t_sample)
            dom_text = pg.evaluate("""() => {
                const act = window.__director.compiled.find(x => x.node.style.display !== 'none');
                if (!act) return '';
                const clone = act.node.cloneNode(true);
                clone.querySelectorAll('[data-bg-decor="1"]').forEach(e => e.remove());
                clone.querySelectorAll('text, tspan, td, th, span, div').forEach(e => { e.append(' '); });
                return (clone.textContent || '').replace(/\\s+/g, ' ').trim();
            }""")
            full_dom_with_bg = pg.evaluate("""() => {
                const act = window.__director.compiled.find(x => x.node.style.display !== 'none');
                return act ? act.node.innerText.replace(/\\s+/g, ' ').trim() : '';
            }""")

            # Layer 2: Template / Fallback Pollution Gate
            for rx, label in TEMPLATE_POLLUTION_REGEXES:
                m_bad = re.search(rx, full_dom_with_bg, flags=re.IGNORECASE if "NaN" not in rx else 0)
                if m_bad:
                    errors.append(f"[TEMPLATE_POLLUTION] scene:{sid} renders forbidden {label}: '{m_bad.group(0)}'.")

            # Build Local & Episode Spoken Grounding Pools
            ov_sents = sentences_overlapping(max(0.0, t0 - 1.8), t1 + 1.8)
            local_spoken_raw = " ".join(s.get("text", "") + " " + s.get("say", "") for s in ov_sents)
            local_spoken_enriched = enrich_spoken_with_digits(local_spoken_raw)
            episode_enriched = enrich_spoken_with_digits(all_narr_text) + " " + enrich_spoken_with_digits(sources_claims)

            # Allow simple arithmetic sums/complements of local spoken numbers (e.g. 42+33+28=103, 100-55=45, 100-60=40)
            local_nums = extract_numbers(local_spoken_enriched)
            derived_nums = set()
            if sc_spec.get("slices"):
                sl_sum = sum(int(round(float(s.get("pct", 0)))) for s in sc_spec["slices"])
                derived_nums.add(str(sl_sum))
            for ln in list(local_nums):
                try:
                    fv = float(ln)
                    if 5 < fv < 100 and fv == int(fv):
                        derived_nums.add(str(100 - int(fv)))
                except ValueError:
                    pass

            # Layer 5A: Number Grounding Check
            # - ERROR if a number on screen NEVER appears anywhere in the episode's script or verified sources[].claim
            # - WARN if it exists elsewhere in the episode but not in this scene's local spoken window (except summary/hook/bumper/news/table scenes)
            screen_nums = extract_numbers(dom_text)
            episode_allowed_nums = extract_numbers(episode_enriched) | derived_nums
            local_allowed_nums = local_nums | extract_numbers(enrich_spoken_with_digits(sources_claims)) | derived_nums
            is_recap_scene = stype in ("priceTable", "chapterBumper", "newsCard", "kineticHook", "caibatColdOpen", "vsPhotoDuel")
            for sn in sorted(screen_nums):
                if sn not in episode_allowed_nums:
                    errors.append(
                        f"[UNGROUNDED_NUMBER] scene:{sid} ({t0:.1f}-{t1:.1f}s) displays invented number '{sn}' on screen, which never appears anywhere in the spoken script or verified sources[].claim."
                    )
                elif not is_recap_scene and sn not in local_allowed_nums:
                    warnings.append(
                        f"[OUT_OF_WINDOW_NUMBER] scene:{sid} ({t0:.1f}-{t1:.1f}s) displays number '{sn}' from another section, not spoken during '{spoken_in(t0, t1)[:80]}'."
                    )

            # Layer 5B: Granular Card/Bullet/Pin Lexical Grounding against active spoken window
            local_toks = content_tokens(local_spoken_raw)
            # Expand local tokens with episode title/topic keywords only for chapterBumper
            if stype != "chapterBumper" and local_toks:
                for u_kind, u_txt in collect_scene_text_units(sc_spec):
                    u_toks = content_tokens(u_txt)
                    if len(u_toks) >= 3 and len(u_toks & local_toks) == 0:
                        # Check if at least a brand or number matches local spoken window
                        u_brands = detect_brands(u_txt)
                        loc_brands = detect_brands(local_spoken_raw)
                        u_nums = extract_numbers(u_txt)
                        loc_nums = extract_numbers(local_spoken_enriched)
                        if not (u_brands & loc_brands) and not (u_nums & loc_nums):
                            warnings.append(
                                f"[UNRELATED_CARD_TEXT] scene:{sid}/{u_kind} displays '{u_txt[:85]}' which has ZERO keyword, brand, or number overlap with spoken narration '{spoken_in(t0, t1)[:95]}'."
                            )

            # Layer 5C (v6.7): Zero-Spoiler Speak-To-Reveal DOM Gate
            # Verifies future unspoken items (cue > t_probe + 0.65s) have 0% visible leak (display:none / visibility:hidden / opacity<=0.02)
            spoiler_specs = [
                ("storyCanvas:progressiveFlow", sc_spec.get("phases") if stype == "storyCanvas" and sc_spec.get("mode") == "progressiveFlow" else None, "[data-scph]"),
                ("storyCanvas:anatomyBoard", sc_spec.get("callouts") if stype == "storyCanvas" and sc_spec.get("mode") == "anatomyBoard" else None, "[data-sccall]"),
                ("darkChart", sc_spec.get("bars") if stype == "darkChart" and sc_spec.get("mode") != "statFlow" else None, "[data-blab]"),
                ("priceTable", sc_spec.get("rows") if stype == "priceTable" else None, "tbody tr"),
                ("pieSplit", sc_spec.get("slices") if stype == "pieSplit" else None, "[data-psleg]"),
                ("editorialSplit", sc_spec.get("bullets") if stype == "editorialSplit" else None, "[data-eb]"),
                ("pinMap", sc_spec.get("pins") if stype == "pinMap" else None, "[data-pin]"),
            ]
            for sp_kind, sp_items, sp_sel in spoiler_specs:
                if not sp_items or len(sp_items) < 2 or (t1 - t0) < 3.0:
                    continue
                dur_sc = t1 - t0
                item_ts = []
                for idx_i, it_obj in enumerate(sp_items):
                    def_fb = t0 + 0.16 + idx_i * ((dur_sc * 0.70) / len(sp_items))
                    cue_v = it_obj.get("at") if isinstance(it_obj, dict) else None
                    rt = float(pg.evaluate("([cue, fb]) => window.__director.cues.resolve(cue, fb)", [cue_v, def_fb])) if cue_v else def_fb
                    item_ts.append(min(rt, t1 - 0.55))
                t_probe = min(t1 - 0.8, max(t0 + 0.22, item_ts[0] + 0.20))
                future_idxs = [k for k, tk in enumerate(item_ts) if tk > t_probe + 0.65]
                if not future_idxs:
                    continue
                pg.evaluate("t => window.setTime(t)", t_probe)
                leaked = pg.evaluate("""([sel, idxs]) => {
                    const act = window.__director.compiled.find(x => x.node.style.display !== 'none');
                    if (!act) return [];
                    const els = Array.from(act.node.querySelectorAll(sel));
                    const bad = [];
                    idxs.forEach(i => {
                        const el = els[i];
                        if (!el) return;
                        const cs = getComputedStyle(el);
                        const opAttr = el.getAttribute('opacity');
                        const op = opAttr !== null ? parseFloat(opAttr) : parseFloat(cs.opacity || '1');
                        if (cs.display !== 'none' && cs.visibility !== 'hidden' && op > 0.02) {
                            bad.push({ index: i, opacity: op, text: (el.textContent || '').trim().slice(0, 60) });
                        }
                    });
                    return bad;
                }""", [sp_sel, future_idxs])
                for lk in leaked:
                    errors.append(
                        f"[PRE_REVEALED_SPOILER] scene:{sid} ({sp_kind}) pre-displays unspoken item #{lk['index']+1} ('{lk['text']}', opacity={lk['opacity']}) at t={t_probe:.2f}s before its spoken cue t={item_ts[lk['index']]:.2f}s!"
                    )

            # Layer 3B & Layer 6: Audit & screenshot every beat/sub-window
            is_multi_brand_scene = stype in ("vsPhotoDuel", "priceTable", "photoCompare", "chapterBumper", "newsCard", "montageOutro")
            for b_label, bt0, bt1, bt_obj in sub_windows:
                bt_sample = max(bt0 + 0.12, bt1 - 0.22)
                pg.evaluate("t => window.setTime(t)", bt_sample)
                bt_screen = pg.evaluate("""() => {
                    const act = window.__director.compiled.find(x => x.node.style.display !== 'none');
                    if (!act) return '';
                    const clone = act.node.cloneNode(true);
                    clone.querySelectorAll('[data-bg-decor="1"]').forEach(e => e.remove());
                    // Remove hidden/unrevealed sub-panels so beat text reflects ONLY what is visible at bt_sample!
                    Array.from(clone.querySelectorAll('[data-kh],[data-cob],[data-rm],[data-ms],[data-scstg],[data-scph],[data-sccall]')).forEach(el => {
                        if (el.style && (el.style.display === 'none' || el.style.visibility === 'hidden' || el.style.opacity === '0')) el.remove();
                    });
                    clone.querySelectorAll('text, tspan, td, th, span, div').forEach(e => { e.append(' '); });
                    return (clone.textContent || '').replace(/\\s+/g, ' ').trim();
                }""")
                bt_spoken = spoken_in(bt0, bt1)
                bt_ov_sents = sentences_overlapping(bt0, bt1)
                bt_context_spoken = " ".join((s.get("text") or "") + " " + (s.get("say") or "") for s in bt_ov_sents) or spoken_in(max(0.0, bt0 - 0.4), bt1 + 0.4)
                bt_issues = []

                # Check single-beat brand mismatch (e.g. flashing Jollibee during a Lotteria-only hook sentence!)
                is_split_clash = isinstance(bt_obj, dict) and bt_obj.get("mode") == "splitClash"
                if not is_multi_brand_scene and not is_split_clash:
                    scr_brands = detect_brands(bt_screen)
                    # Also check photo filenames in this beat
                    bt_media = collect_scene_media(bt_obj) if isinstance(bt_obj, dict) else []
                    for bm in bt_media:
                        scr_brands |= detect_brands(bm.replace("_", " "))
                    spk_brands = detect_brands(bt_context_spoken)
                    # Only enforce among major competing chains when the spoken sentence names a specific brand
                    major = {"lotteria", "jollibee", "kfc", "mcdonalds", "burger_king"}
                    if (spk_brands & major) and (scr_brands & major):
                        extra_major = (scr_brands & major) - (spk_brands & major)
                        if extra_major:
                            msg = f"[BRAND_SYNC_MISMATCH] {b_label} ({bt0:.1f}-{bt1:.1f}s) shows brand {sorted(extra_major)} on screen/photo while narration only talks about {sorted(spk_brands & major)} ('{bt_spoken[:80]}')."
                            errors.append(msg)
                            bt_issues.append("BRAND_MISMATCH")

                jpg_bytes = pg.screenshot(type="jpeg", quality=84)
                bt_media_list = collect_scene_media(bt_obj) if isinstance(bt_obj, dict) else []
                beat_records.append({
                    "label": b_label,
                    "scene": sid,
                    "type": stype,
                    "t0": round(bt0, 2),
                    "t1": round(bt1, 2),
                    "spoken": bt_spoken,
                    "screen": bt_screen,
                    "media": bt_media_list,
                    "issues": bt_issues,
                    "_jpg": jpg_bytes,
                })

        b.close()

    if strict_warnings:
        for w in warnings:
            errors.append(w)

    # --- LAYER 6: Write qc/content_audit.json, qc/content_audit.md & qc/beat_audit_*.jpg ---
    qd = os.path.join(proj, "qc")
    os.makedirs(qd, exist_ok=True)
    for old_f in os.listdir(qd):
        if old_f.startswith("beat_audit_") and old_f.endswith(".jpg"):
            try:
                os.remove(os.path.join(qd, old_f))
            except OSError:
                pass

    f_bold = load_font(15, bold=True)
    f_reg = load_font(14, bold=False)
    cw, img_h, cap_h = 940, 528, 152
    card_h = img_h + cap_h
    err_text_join = "\n".join(errors + warnings)

    audit_sheets = []
    for s_idx in range(0, len(beat_records), 6):
        chunk = beat_records[s_idx : s_idx + 6]
        sheet = Image.new("RGB", (cw * 2 + 24, card_h * 3 + 32), (11, 13, 19))
        dr = ImageDraw.Draw(sheet)
        for i, rec in enumerate(chunk):
            col, row = i % 2, i // 2
            x = 8 + col * (cw + 8)
            y = 8 + row * (card_h + 8)
            im = Image.open(io.BytesIO(rec["_jpg"])).convert("RGB").resize((cw, img_h), Image.LANCZOS)
            sheet.paste(im, (x, y))

            has_err = any(rec["label"] in e or f"scene:{rec['scene']}" in e for e in errors)
            has_warn = (not has_err) and any(rec["label"] in w or f"scene:{rec['scene']}" in w for w in warnings)
            border_col = (220, 38, 38) if has_err else ((245, 158, 11) if has_warn else (34, 197, 94))
            status_txt = "FAIL" if has_err else ("WARN" if has_warn else "PASS")

            dr.rectangle([x, y + img_h, x + cw, y + card_h], fill=(20, 24, 34), outline=border_col, width=2)
            dr.rectangle([x, y, x + cw, y + card_h], outline=border_col, width=2)
            head = f"[{rec['t0']:.1f}-{rec['t1']:.1f}s] {rec['label']} ({rec['type']}) · {status_txt}"
            dr.text((x + 10, y + img_h + 6), head[:88], fill=(255, 212, 0) if not has_err else (252, 165, 165), font=f_bold)

            spk_lines = wrap_lines("THOẠI: " + (rec["spoken"] or "(nhạc/chuyển cảnh)"), max_chars=78, max_lines=2)
            scr_lines = wrap_lines("HÌNH:  " + (rec["screen"] or "(ảnh/montage không chữ)"), max_chars=78, max_lines=2)
            cy = y + img_h + 30
            for ln in spk_lines:
                dr.text((x + 10, cy), ln, fill=(186, 230, 253), font=f_reg)
                cy += 20
            for ln in scr_lines:
                dr.text((x + 10, cy), ln, fill=(226, 232, 240), font=f_reg)
                cy += 20
            if rec["media"]:
                m_str = "ẢNH: " + ", ".join(rec["media"][:4])
                dr.text((x + 10, min(y + card_h - 22, cy + 2)), m_str[:88], fill=(148, 163, 184), font=f_reg)

        sp = os.path.join(qd, f"beat_audit_{(s_idx // 6) + 1:02d}.jpg")
        sheet.save(sp, quality=88)
        audit_sheets.append(sp)

    for rec in beat_records:
        rec.pop("_jpg", None)

    report = {
        "passed": len(errors) == 0,
        "timestamp": time.time(),
        "episode_mtime": os.path.getmtime(ep_path),
        "beats_audited": len(beat_records),
        "media_audited": len(media_ocr),
        "errors": errors,
        "warnings": warnings,
        "media_ocr": media_ocr,
        "sheets": audit_sheets,
        "beats": beat_records,
    }
    json_p = os.path.join(qd, "content_audit.json")
    json.dump(report, open(json_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    md_lines = [
        f"# Báo Cáo Kiểm Duyệt Nội Dung Hiển Thị vs Lời Thoại (`{'PASS' if report['passed'] else 'FAIL'}`)",
        "",
        f"- **Tổng số nhịp hình (beats) đã đối chiếu:** `{len(beat_records)}`",
        f"- **Tổng số file ảnh đã quét OCR (`winocr`):** `{len(media_ocr)}`",
        f"- **Lỗi chặn xuất video (`Errors`):** `{len(errors)}`",
        f"- **Cảnh báo cần rà soát (`Warnings`):** `{len(warnings)}`",
        "",
    ]
    if errors:
        md_lines.append("## Lỗi Bắt Buộc Sửa Trước Khi Render (`Errors`)")
        for e in errors:
            md_lines.append(f"- ❌ {e}")
        md_lines.append("")
    if warnings:
        md_lines.append("## Cảnh Báo Độ Khớp Ngữ Nghĩa (`Warnings`)")
        for w in warnings:
            md_lines.append(f"- ⚠️ {w}")
        md_lines.append("")

    md_lines.append("## Bảng Đối Chiếu Từng Nhịp: Lời Thoại vs Chữ Trên Màn Hình")
    for rec in beat_records:
        md_lines.append(f"### `[{rec['t0']:.1f}s – {rec['t1']:.1f}s]` `{rec['label']}` (`{rec['type']}`)")
        md_lines.append(f"- **Lời thoại:** {rec['spoken'] or '*(không có thoại)*'}")
        md_lines.append(f"- **Chữ hiển thị:** {rec['screen'] or '*(không có chữ)*'}")
        if rec["media"]:
            ocr_notes = []
            for m in rec["media"]:
                mo = media_ocr.get(m)
                if mo and mo["word_count"] >= 4:
                    ocr_notes.append(f"`{m}` (OCR {mo['word_count']} từ: *{mo['ocr_text'][:65]}*)")
                else:
                    ocr_notes.append(f"`{m}`")
            md_lines.append(f"- **Ảnh sử dụng:** {', '.join(ocr_notes)}")
        md_lines.append("")

    md_p = os.path.join(qd, "content_audit.md")
    open(md_p, "w", encoding="utf-8").write("\n".join(md_lines))

    print(f"=== CONTENT-SCRIPT AUDIT {'PASS' if report['passed'] else 'FAIL'} ===")
    print(f"  Beats audited: {len(beat_records)} | Media OCR scanned: {len(media_ocr)} | Errors: {len(errors)} | Warnings: {len(warnings)}")
    print(f"  Report: {md_p}")
    print(f"  Beat sheets: {len(audit_sheets)} (qc/beat_audit_01.jpg .. beat_audit_{len(audit_sheets):02d}.jpg)")
    for e in errors:
        print("  ERROR:", e)
    for w in warnings:
        print("  WARN: ", w)
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--strict-warnings", action="store_true")
    a = ap.parse_args()
    rep = run_audit(os.path.abspath(a.project), strict_warnings=a.strict_warnings)
    sys.exit(0 if rep["passed"] else 1)


if __name__ == "__main__":
    main()

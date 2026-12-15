"""
Misha Tóm Tắt — YouTube Thumbnail (1280x720) & SEO Metadata Packager
--------------------------------------------------------------------
Builds a ready_to_publish/<job_id>/ bundle containing:
  - thumbnail.jpg   (1280x720 high-contrast manga recap thumbnail + Misha badge)
  - metadata.json   (YouTube Title <= 100 chars, Misha bio-aligned Description, Tags, Schedule)
  - upload_checklist.md
Validates the rendered MP4 via ffprobe before packaging.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import subprocess
import sys
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AUTO_ROOT = pathlib.Path(__file__).resolve().parent.parent
QUEUE_FILE = AUTO_ROOT / "queue.json"
STATE_FILE = AUTO_ROOT / "state.json"
READY_ROOT = AUTO_ROOT / "ready_to_publish"
TZ_VN = dt.timezone(dt.timedelta(hours=7))

FONT_CANDIDATES = [
    # macOS fonts (Vietnamese-safe bold sans)
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Tahoma Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/SFNS.ttf",
    # Windows fonts
    r"C:\Windows\Fonts\seguibl.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\tahomabd.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for fp in FONT_CANDIDATES:
        if pathlib.Path(fp).exists():
            return ImageFont.truetype(fp, size=size)
    return ImageFont.load_default()


def probe_video(video_path: pathlib.Path) -> dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,sample_rate",
        "-of", "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream or not a_stream:
        raise RuntimeError(f"Video {video_path} is missing video or audio stream!")
    return {
        "duration_sec": round(float(fmt.get("duration", 0.0)), 2),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "video_codec": v_stream.get("codec_name"),
        "audio_codec": a_stream.get("codec_name"),
        "sample_rate": a_stream.get("sample_rate"),
    }


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.strip().split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), cand, font=font, stroke_width=6)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_viral_text(
    base_img: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    y_center: int,
    top_color: tuple[int, int, int],
    bot_color: tuple[int, int, int],
    glow_color: tuple[int, int, int, int],
    stroke_w: int = 11,
) -> Image.Image:
    W, H = base_img.size
    tmp_draw = ImageDraw.Draw(base_img)
    bb = tmp_draw.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2 - bb[0]
    y = y_center - th // 2 - bb[1]

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.text((x, y), text, font=font, fill=glow_color, stroke_width=stroke_w + 5, stroke_fill=glow_color)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    base_img = Image.alpha_composite(base_img, glow)

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sh)
    sdraw.text((x + 5, y + 7), text, font=font, fill=(0, 0, 0, 215), stroke_width=stroke_w + 2, stroke_fill=(0, 0, 0, 215))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=5))
    base_img = Image.alpha_composite(base_img, sh)

    stroke_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    st_draw = ImageDraw.Draw(stroke_layer)
    st_draw.text((x, y), text, font=font, fill=(0, 0, 0, 255), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 255))
    base_img = Image.alpha_composite(base_img, stroke_layer)

    glyph_mask = Image.new("L", (W, H), 0)
    mdraw = ImageDraw.Draw(glyph_mask)
    mdraw.text((x, y), text, font=font, fill=255)

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grdraw = ImageDraw.Draw(grad)
    y0, y1 = max(0, y + bb[1]), min(H - 1, y + bb[3])
    span = max(1, y1 - y0)
    for yy in range(y0, y1 + 1):
        t = (yy - y0) / span
        r = int(top_color[0] + (bot_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bot_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bot_color[2] - top_color[2]) * t)
        grdraw.line([(0, yy), (W, yy)], fill=(r, g, b, 255))
    grad.putalpha(glyph_mask)
    return Image.alpha_composite(base_img, grad)


def build_viral_thumbnail(
    art_path: pathlib.Path,
    logo_path: pathlib.Path | None,
    line1: str,
    line2: str,
    duration_min: int,
    out_path: pathlib.Path,
) -> pathlib.Path:
    """Genz Tóm Tắt viral 3-character triptych thumbnail: full-bleed art + bottom gradient impact text + top-left Misha + top-right duration pill."""
    W, H = 1280, 720
    canvas = Image.open(art_path).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    # 1. Smooth dark bottom vignette
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vig)
    start_y = int(H * 0.48)
    for y in range(start_y, H):
        t = (y - start_y) / (H - start_y)
        a = int(240 * (t ** 1.45))
        vdraw.line([(0, y), (W, y)], fill=(5, 5, 8, a))
    canvas = Image.alpha_composite(canvas, vig)

    # 2. Auto-fit 2-line massive viral Vietnamese impact typography
    def fit_font(txt: str, start_sz: int, max_w: int, sw: int) -> ImageFont.FreeTypeFont:
        sz = start_sz
        tmp = ImageDraw.Draw(canvas)
        while sz >= 40:
            f = load_font(sz)
            bb = tmp.textbbox((0, 0), txt, font=f, stroke_width=sw)
            if (bb[2] - bb[0]) <= max_w:
                return f
            sz -= 4
        return load_font(40)

    l1 = line1.strip().upper()
    l2 = line2.strip().upper()
    f_top = fit_font(l1, 66, int(W * 0.88), 9)
    f_bot = fit_font(l2, 102, int(W * 0.92), 12)

    canvas = _draw_viral_text(canvas, l1, f_top, 512, (255, 255, 255), (232, 238, 248), (220, 30, 45, 190), 9)
    canvas = _draw_viral_text(canvas, l2, f_bot, 622, (255, 245, 180), (255, 65, 45), (255, 28, 28, 215), 12)

    # 3. Top-left circular Misha badge
    if logo_path and logo_path.exists():
        bsz = 104
        logo = Image.open(logo_path).convert("RGBA").resize((bsz, bsz), Image.Resampling.LANCZOS)
        mask = Image.new("L", (bsz, bsz), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, bsz, bsz), fill=255)
        rsz = bsz + 10
        ring = Image.new("RGBA", (rsz, rsz), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((0, 0, rsz, rsz), fill=(255, 110, 40, 255))
        ring.paste(logo, (5, 5), mask)
        canvas.alpha_composite(ring, (28, 24))

    # 4. Top-right fiery duration pill: TÓM TẮT FULL XX PHÚT
    badge_txt = f"TÓM TẮT FULL {duration_min} PHÚT" if duration_min > 0 else "TÓM TẮT FULL TRỌN BỘ"
    f_badge = load_font(34)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(ov)
    bb = odraw.textbbox((0, 0), badge_txt, font=f_badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 24, 14
    x1 = W - 28
    x0 = x1 - bw - pad_x * 2
    y0 = 28
    y1 = y0 + bh + pad_y * 2
    odraw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=16, fill=(0, 0, 0, 170))
    odraw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(215, 28, 36, 248), outline=(255, 224, 72, 255), width=4)
    odraw.text((x0 + pad_x - bb[0], y0 + pad_y - bb[1]), badge_txt, font=f_badge, fill=(255, 250, 220, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
    canvas = Image.alpha_composite(canvas, ov)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, format="JPEG", quality=95, optimize=True)
    return out_path


def build_thumbnail(
    hero_path: pathlib.Path,
    logo_path: pathlib.Path | None,
    headline: str,
    subline: str,
    out_path: pathlib.Path,
) -> pathlib.Path:
    W, H = 1280, 720
    src = Image.open(hero_path).convert("RGB")

    # 1. Cinematic blurred dark background
    bg = src.resize((W, H), Image.Resampling.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=22))
    bg = ImageEnhance.Brightness(bg).enhance(0.38)
    bg = ImageEnhance.Contrast(bg).enhance(1.18)
    canvas = bg.convert("RGBA")

    # 2. Crisp right-aligned hero artwork panel with soft left-edge feather (no hard vertical seam)
    hero_h = H
    hero_w = int(src.width * (hero_h / src.height))
    if hero_w > int(W * 0.68):
        hero_w = int(W * 0.68)
        hero_h = int(src.height * (hero_w / src.width))
    hero_img = src.resize((hero_w, hero_h), Image.Resampling.LANCZOS)
    hero_img = ImageEnhance.Contrast(hero_img).enhance(1.10)
    hero_img = ImageEnhance.Sharpness(hero_img).enhance(1.15)
    hero_rgba = hero_img.convert("RGBA")
    feather_px = min(130, hero_w // 4)
    alpha_mask = Image.new("L", (hero_w, hero_h), 255)
    adraw = ImageDraw.Draw(alpha_mask)
    for x in range(feather_px):
        a = int(255 * ((x / feather_px) ** 1.4))
        adraw.line([(x, 0), (x, hero_h)], fill=a)
    hero_rgba.putalpha(alpha_mask)
    hx = W - hero_w
    hy = (H - hero_h) // 2
    canvas.alpha_composite(hero_rgba, (hx, hy))

    # 3. Left-to-right dramatic gradient overlay for crisp Vietnamese text readability
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grad)
    fade_end = int(W * 0.72)
    for x in range(fade_end):
        t = x / fade_end
        alpha = int(238 * (1.0 - t) ** 1.35)
        gdraw.line([(x, 0), (x, H)], fill=(10, 12, 18, alpha))
    # Subtle bottom bar darkness
    for y in range(H - 120, H):
        t = (y - (H - 120)) / 120.0
        alpha = int(170 * t)
        gdraw.line([(0, y), (W, y)], fill=(8, 10, 14, alpha))
    canvas = Image.alpha_composite(canvas, grad)

    draw = ImageDraw.Draw(canvas)

    # 4. Top-left red accent pill ("MISHA TÓM TẮT")
    pill_font = load_font(34)
    pill_text = "MISHA TÓM TẮT"
    pb = draw.textbbox((0, 0), pill_text, font=pill_font)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px, py = 54, 48
    draw.rounded_rectangle(
        [px, py, px + pw + 44, py + ph + 24],
        radius=14,
        fill=(220, 38, 38, 245),
        outline=(255, 255, 255, 220),
        width=3,
    )
    draw.text((px + 22, py + 8), pill_text, font=pill_font, fill=(255, 255, 255, 255))

    # 5. Bold main headline (white + golden yellow punch; respects explicit \n line breaks)
    max_text_w = int(W * 0.54)
    head_font = load_font(92)
    raw_lines = [p.strip() for p in headline.upper().split("\n") if p.strip()]
    lines: list[str] = []
    for rl in raw_lines:
        lines.extend(wrap_lines(draw, rl, head_font, max_text_w))
    if len(lines) > 3:
        head_font = load_font(72)
        lines = []
        for rl in raw_lines:
            lines.extend(wrap_lines(draw, rl, head_font, max_text_w))
        lines = lines[:3]

    y_cur = 185
    for i, line in enumerate(lines):
        fill_col = (255, 214, 10, 255) if i == len(lines) - 1 else (255, 255, 255, 255)
        draw.text(
            (54, y_cur),
            line,
            font=head_font,
            fill=fill_col,
            stroke_width=8,
            stroke_fill=(0, 0, 0, 255),
        )
        lb = draw.textbbox((0, 0), line, font=head_font, stroke_width=8)
        y_cur += (lb[3] - lb[1]) + 16

    # 6. Bottom-left subline badge (e.g., "TÓM TẮT FULL 162 CHƯƠNG")
    if subline:
        sub_font = load_font(40)
        sb = draw.textbbox((0, 0), subline.upper(), font=sub_font)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        sy = min(y_cur + 28, H - sh - 68)
        draw.rounded_rectangle(
            [54, sy, 54 + sw + 44, sy + sh + 26],
            radius=12,
            fill=(255, 214, 10, 248),
        )
        draw.text((76, sy + 9), subline.upper(), font=sub_font, fill=(15, 18, 24, 255))

    # 7. Circular Misha mascot emblem top-right
    if logo_path and logo_path.exists():
        badge_sz = 128
        logo = Image.open(logo_path).convert("RGBA").resize((badge_sz, badge_sz), Image.Resampling.LANCZOS)
        mask = Image.new("L", (badge_sz, badge_sz), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, badge_sz, badge_sz), fill=255)
        ring_sz = badge_sz + 10
        ring = Image.new("RGBA", (ring_sz, ring_sz), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((0, 0, ring_sz, ring_sz), fill=(255, 255, 255, 245))
        ring.paste(logo, (5, 5), mask)
        canvas.alpha_composite(ring, (W - ring_sz - 32, 28))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, format="JPEG", quality=93, optimize=True)
    return out_path


def format_hms(seconds: float) -> str:
    s = int(round(seconds))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h > 0 else f"{m:02d}:{sec:02d}"


def build_description(job: dict, yt_cfg: dict, duration_sec: float) -> str:
    hook = yt_cfg.get("hook_summary", "").strip()
    vn_name = job.get("vietnamese_name") or job["title"]
    total_ch = job.get("total_chapters") or ""
    ch_note = f" (Full {total_ch} chương)" if total_ch else " (Full trọn bộ)"
    tags_line = " ".join(
        "#" + "".join(ch for ch in t.lower() if ch.isalnum())
        for t in yt_cfg.get("tags", [])[:5]
    )
    return (
        f"{hook}\n\n"
        f"📖 Bộ truyện: {vn_name}{ch_note}\n"
        f"⏱️ Thời lượng trọn bộ: {format_hms(duration_sec)}\n\n"
        f"Chào mừng bạn đến với Misha Tóm Tắt!\n"
        f"Kênh chuyên tóm tắt và review những bộ manga, manhwa siêu cuốn theo phong cách gần gũi, dễ hiểu và giữ trọn cảm xúc từng khung truyện.\n"
        f"Nếu thấy hay đừng quên nhấn Like, Đăng ký kênh và bật chuông để đón xem 2 video mới mỗi ngày lúc 11:30 trưa và 19:30 tối nhé!\n\n"
        f"📌 Lưu ý: Nội dung tóm tắt phục vụ mục đích giải trí & bình luận. Toàn bộ bản quyền hình ảnh và cốt truyện gốc thuộc về tác giả và nhà xuất bản.\n\n"
        f"{tags_line}\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build YouTube Thumbnail + SEO Metadata Package for Misha Tóm Tắt")
    parser.add_argument("job_id", help="Job ID in queue.json")
    parser.add_argument("--video", required=True, help="Path to final rendered MP4 (or omit with --preview-thumb)")
    parser.add_argument("--hero", default="", help="Override cover/hero image path for thumbnail")
    parser.add_argument("--viral-base", default="", help="Full-bleed 16:9 3-character viral triptych art path (recommended)")
    parser.add_argument("--line1", default="", help="Viral thumbnail top line (e.g. TRỌN BỘ ERASED)")
    parser.add_argument("--line2", default="", help="Viral thumbnail bottom punch line (e.g. QUAY NGƯỢC THỜI GIAN)")
    parser.add_argument("--target-date", default="", help="YYYY-MM-DD (default next available 11:30 / 19:30 VN slot)")
    parser.add_argument("--target-time", default="", help="HH:MM local VN time (default auto from queue.json publish_times_local)")
    parser.add_argument("--skip-video-probe", action="store_true", help="Test thumbnail/metadata generation without an MP4")
    args = parser.parse_args()

    queue = json.loads(QUEUE_FILE.read_text(encoding="utf-8"))
    job = next((j for j in queue.get("jobs", []) if j["id"] == args.job_id), None)
    if not job:
        raise SystemExit(f"[ERROR] Job '{args.job_id}' not found in {QUEUE_FILE}")

    yt_cfg = job.get("youtube", {})
    out_dir = READY_ROOT / job["id"]
    out_dir.mkdir(parents=True, exist_ok=True)

    video_path = pathlib.Path(args.video)
    if args.skip_video_probe:
        vinfo = {"duration_sec": 0.0, "size_mb": 0.0, "width": 1920, "height": 1080}
    else:
        if not video_path.exists():
            raise SystemExit(f"[ERROR] Video file not found: {video_path}")
        vinfo = probe_video(video_path)

    logo_str = queue.get("channel", {}).get("logo_path", "")
    logo_path = pathlib.Path(logo_str) if logo_str else None
    dur_min = max(0, int(round(vinfo["duration_sec"] / 60.0)))

    viral_art = pathlib.Path(args.viral_base) if args.viral_base else (out_dir / "thumb_art_base.jpg")
    if viral_art.exists():
        short_title = job["title"].split("(")[0].strip()
        l1 = args.line1 or f"TRỌN BỘ {short_title}"
        l2 = args.line2 or yt_cfg.get("thumb_headline", job["title"]).replace("\\n", " ").replace("\n", " ")
        thumb_path = build_viral_thumbnail(
            art_path=viral_art,
            logo_path=logo_path,
            line1=l1,
            line2=l2,
            duration_min=dur_min,
            out_path=out_dir / "thumbnail.jpg",
        )
    else:
        hero_path = pathlib.Path(args.hero) if args.hero else pathlib.Path(job.get("cover_image", ""))
        if not hero_path.exists():
            raise SystemExit(f"[ERROR] Hero/cover image not found: {hero_path}")
        thumb_path = build_thumbnail(
            hero_path=hero_path,
            logo_path=logo_path,
            headline=yt_cfg.get("thumb_headline", job["title"]),
            subline=f"TÓM TẮT FULL {dur_min} PHÚT" if dur_min > 0 else yt_cfg.get("thumb_subline", "TÓM TẮT FULL TRỌN BỘ"),
            out_path=out_dir / "thumbnail.jpg",
        )

    now = dt.datetime.now(TZ_VN)
    sched = queue.get("schedule", {})
    raw_slots = sched.get("publish_times_local") or [sched.get("publish_time_local", "11:30")]
    if args.target_time:
        slots = [f"{int(args.target_time.split(':')[0]):02d}:{int(args.target_time.split(':')[1]):02d}"]
    else:
        slots = sorted([f"{int(s.split(':')[0]):02d}:{int(s.split(':')[1]):02d}" for s in raw_slots])

    if args.target_date:
        target_date = args.target_date
        chosen_hm = slots[0]
    else:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {"jobs": {}}
        booked_slots = set()
        for jid, st in state.get("jobs", {}).items():
            if jid == job["id"]:
                continue
            if st.get("publish_status") in ("published", "scheduled", "ready_to_publish"):
                tp = str(st.get("target_publish") or "")
                if len(tp) >= 16 and tp[4] == "-" and tp[7] == "-" and tp[10] == "T":
                    booked_slots.add((tp[:10], tp[11:16]))
        min_dt = now + dt.timedelta(minutes=30)
        target_date = (now.date() + dt.timedelta(days=1)).strftime("%Y-%m-%d")
        chosen_hm = slots[0]
        found_slot = False
        for day_offset in range(0, 365):
            d = now.date() + dt.timedelta(days=day_offset)
            d_str = d.strftime("%Y-%m-%d")
            for hm in slots:
                sh, sm = [int(x) for x in hm.split(":")]
                cand = dt.datetime(d.year, d.month, d.day, sh, sm, 0, tzinfo=TZ_VN)
                if cand < min_dt:
                    continue
                if (d_str, hm) in booked_slots:
                    continue
                target_date, chosen_hm = d_str, hm
                found_slot = True
                break
            if found_slot:
                break
    hh, mm = [int(x) for x in chosen_hm.split(":")]

    raw_title = yt_cfg.get("title", f"Tóm Tắt FULL {job['title']}")
    if dur_min > 0 and "phút" not in raw_title.lower() and ":" in raw_title:
        head, tail = raw_title.split(":", 1)
        raw_title = f"{head.strip()} Trong {dur_min} Phút: {tail.strip()}"
    title = raw_title[:100]
    description = build_description(job, yt_cfg, vinfo["duration_sec"])
    tags = yt_cfg.get("tags", [])

    meta = {
        "job_id": job["id"],
        "channel_name": queue.get("channel", {}).get("name", "Misha Tóm Tắt"),
        "studio_url": queue.get("channel", {}).get("studio_url"),
        "video_path": str(video_path.resolve()) if video_path.exists() else str(video_path),
        "thumbnail_path": str(thumb_path.resolve()),
        "video_info": vinfo,
        "title": title,
        "description": description,
        "tags": tags,
        "tags_csv": ", ".join(tags),
        "made_for_kids": False,
        "target_publish_date": target_date,
        "target_publish_time": f"{hh:02d}:{mm:02d}",
        "target_publish_iso": f"{target_date}T{hh:02d}:{mm:02d}:00+07:00",
        "generated_at": now.isoformat(timespec="seconds"),
    }

    meta_path = out_dir / "metadata.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    checklist = (
        f"# YouTube Upload Package — {job['title']}\n\n"
        f"- **Kênh:** {meta['channel_name']} (`{meta['studio_url']}`)\n"
        f"- **Video:** `{meta['video_path']}` ({vinfo['duration_sec']}s / {vinfo['size_mb']} MB)\n"
        f"- **Thumbnail:** `{meta['thumbnail_path']}`\n"
        f"- **Lịch công chiếu mục tiêu:** `{target_date} {hh:02d}:{mm:02d}` (Asia/Ho_Chi_Minh)\n"
        f"- **Tiêu đề:** {title}\n"
        f"- **Trẻ em:** Không, nội dung này không dành cho trẻ em\n"
        f"- **Tags:** `{meta['tags_csv']}`\n"
    )
    (out_dir / "upload_checklist.md").write_text(checklist, encoding="utf-8")

    print(json.dumps({
        "ok": True,
        "metadata_path": str(meta_path),
        "thumbnail_path": str(thumb_path),
        "video_info": vinfo,
        "target_publish_iso": meta["target_publish_iso"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

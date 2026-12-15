"""Vision-Aware Source Analyzer & Face-Safe Framing Engine for caibat-docu-studio v6.5.

Solves off-center face cropping (e.g., wide 2-person interview shots or rule-of-thirds portraits
placed into 4:3 / 1:1 / split containers) by running local OpenCV multi-cascade face detection
(frontal + alt2 + left/right profile) and edge-saliency detection on every photo in `assets/media/`
and every video in `assets/broll/`:
  1. Detects all human faces [cx, cy, w, h] in normalized [0..1] coordinates.
  2. Flags `wide_split_two_shot` when faces sit on opposite left/right thirds with an empty center
     (which would slice BOTH faces in half under naive center-crop!) and locks `focalX/focalY`
     onto the primary speaker instead of the empty gap between them.
  3. Computes headroom-aware `focalX` (0..100%) and `focalY` (0..100%) for CSS `object-position`
     and FFmpeg smart cropping.
  4. Writes `vision_manifest.json`, `vision_manifest.js` (`window.VISION_MANIFEST`), and
     `qc/vision_sources_sheet.jpg` (showing green face boxes + simulated 4:3 container crops).

Usage:
  python vision_sources.py <project_dir>
"""
import argparse
import glob
import json
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw


def _load_cascades():
    base = cv2.data.haarcascades
    names = [
        "haarcascade_frontalface_default.xml",
        "haarcascade_frontalface_alt2.xml",
        "haarcascade_profileface.xml",
    ]
    out = []
    for n in names:
        p = os.path.join(base, n)
        if os.path.exists(p):
            c = cv2.CascadeClassifier(p)
            if not c.empty():
                out.append((n, c))
    return out


CASCADES = _load_cascades()


def _iou(a, b):
    ax1, ay1, ax2, ay2 = a[0] - a[2] / 2, a[1] - a[3] / 2, a[0] + a[2] / 2, a[1] + a[3] / 2
    bx1, by1, bx2, by2 = b[0] - b[2] / 2, b[1] - b[3] / 2, b[0] + b[2] / 2, b[1] + b[3] / 2
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    area_a = a[2] * a[3]
    area_b = b[2] * b[3]
    return inter / max(1e-6, area_a + area_b - inter)


def _is_plausible_face_patch(small_bgr, x, y, rw, rh):
    patch = small_bgr[max(0, y):y + rh, max(0, x):x + rw]
    if patch.size == 0:
        return False
    # Check if grayscale/B&W image
    b, g, r = cv2.split(patch)
    sat_diff = float(np.mean(np.abs(r.astype(np.int16) - b.astype(np.int16))))
    if sat_diff < 7.5:
        # B&W archival photo: require moderate internal texture variance (not flat Diagram/circle)
        std_v = float(np.std(patch))
        return 24.0 <= std_v <= 88.0
    # Color image: check YCrCb skin-pixel ratio inside central 70% of face box
    ch, cw = patch.shape[:2]
    core = patch[int(ch * 0.15):int(ch * 0.85), int(cw * 0.15):int(cw * 0.85)]
    if core.size == 0:
        return False
    ycrcb = cv2.cvtColor(core, cv2.COLOR_BGR2YCrCb)
    skin = cv2.inRange(ycrcb, (35, 131, 75), (250, 180, 132))
    skin_ratio = float(np.count_nonzero(skin)) / max(1, skin.size)
    return skin_ratio >= 0.18


def detect_faces_bgr(bgr):
    if bgr is None or bgr.size == 0:
        return []
    h, w = bgr.shape[:2]
    scale = min(1.0, 960.0 / max(w, h))
    small = cv2.resize(bgr, (max(32, int(w * scale)), max(32, int(h * scale)))) if scale < 1.0 else bgr
    sh, sw = small.shape[:2]
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    min_sz = max(32, int(min(sw, sh) * 0.075))
    raw = []
    for name, cas in CASCADES:
        nb = 7 if "profile" in name else 6
        rects = cas.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=nb, minSize=(min_sz, min_sz))
        for (x, y, rw, rh) in rects:
            cx, cy = (x + rw / 2.0) / sw, (y + rh / 2.0) / sh
            nw, nh = rw / sw, rh / sh
            if cy > 0.82 or nh > 0.72 or not _is_plausible_face_patch(small, x, y, rw, rh):
                continue
            raw.append((cx, cy, nw, nh))
        if "profile" in name:
            flip_bgr = cv2.flip(small, 1)
            flip = cv2.flip(gray, 1)
            rects_f = cas.detectMultiScale(flip, scaleFactor=1.12, minNeighbors=nb, minSize=(min_sz, min_sz))
            for (x, y, rw, rh) in rects_f:
                cx = 1.0 - (x + rw / 2.0) / sw
                cy = (y + rh / 2.0) / sh
                nw, nh = rw / sw, rh / sh
                if cy > 0.82 or nh > 0.72 or not _is_plausible_face_patch(flip_bgr, x, y, rw, rh):
                    continue
                raw.append((cx, cy, nw, nh))

    # Deduplicate overlapping detections (largest first)
    raw.sort(key=lambda r: r[2] * r[3], reverse=True)
    merged = []
    for cand in raw:
        if all(_iou(cand, m) < 0.32 for m in merged):
            merged.append(cand)
    return [
        {"cx": round(x, 4), "cy": round(y, 4), "w": round(fw, 4), "h": round(fh, 4)}
        for (x, y, fw, fh) in merged[:6]
    ]


def saliency_center_bgr(bgr):
    if bgr is None or bgr.size == 0:
        return 50.0, 48.0
    small = cv2.resize(bgr, (160, 90))
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    # Mild center prior so corner logos/watermarks don't pull focal point
    yy, xx = np.mgrid[0:90, 0:160]
    prior = np.exp(-(((xx - 80.0) / 68.0) ** 2 + ((yy - 43.0) / 40.0) ** 2))
    wmap = mag * prior
    tot = float(wmap.sum())
    if tot <= 1e-3:
        return 50.0, 48.0
    fx = float((wmap * xx).sum() / tot) / 160.0 * 100.0
    fy = float((wmap * yy).sum() / tot) / 90.0 * 100.0
    return round(max(20.0, min(80.0, fx)), 1), round(max(22.0, min(72.0, fy)), 1)


def compute_focal_from_faces(faces, fallback_xy=(50.0, 48.0)):
    if not faces:
        return fallback_xy[0], fallback_xy[1], "object_or_scene", False

    # Check for dangerous wide split two-shot (faces on left & right thirds, empty middle)
    xs = [f["cx"] for f in faces]
    has_left = any(f["cx"] < 0.34 for f in faces)
    has_right = any(f["cx"] > 0.66 for f in faces)
    has_mid = any(0.36 <= f["cx"] <= 0.64 for f in faces)
    if len(faces) >= 2 and has_left and has_right and not has_mid and (max(xs) - min(xs)) > 0.42:
        # Lock onto primary (largest area) face so we NEVER slice both people in half!
        prim = max(faces, key=lambda f: f["w"] * f["h"])
        head_top = max(0.04, prim["cy"] - prim["h"] * 0.68)
        chin_bot = min(0.95, prim["cy"] + prim["h"] * 0.55)
        fx = max(10.0, min(90.0, prim["cx"] * 100.0))
        fy = max(14.0, min(82.0, ((head_top + chin_bot) / 2.0) * 100.0))
        return round(fx, 1), round(fy, 1), "wide_split_two_shot", True

    # Single face or clustered group
    # Filter faces within reasonable cluster around primary face if 1 tiny background face exists
    prim = max(faces, key=lambda f: f["w"] * f["h"])
    prim_area = prim["w"] * prim["h"]
    active = [f for f in faces if (f["w"] * f["h"]) >= prim_area * 0.38 and abs(f["cx"] - prim["cx"]) <= 0.44]

    x1 = min(f["cx"] - f["w"] * 0.55 for f in active)
    x2 = max(f["cx"] + f["w"] * 0.55 for f in active)
    y1 = min(max(0.02, f["cy"] - f["h"] * 0.72) for f in active)  # headroom above hair/forehead
    y2 = max(min(0.96, f["cy"] + f["h"] * 0.58) for f in active)

    fx = max(8.0, min(92.0, ((x1 + x2) / 2.0) * 100.0))
    fy = max(12.0, min(82.0, ((y1 + y2) / 2.0) * 100.0))
    layout = "single_face" if len(active) == 1 else "grouped_faces"
    return round(fx, 1), round(fy, 1), layout, False


def simulate_cover_crop_box(src_w, src_h, dst_aspect, fx_pct, fy_pct):
    """Return normalized [x1, y1, x2, y2] in source image kept by CSS object-fit:cover + object-position."""
    src_aspect = src_w / max(1.0, float(src_h))
    if abs(src_aspect - dst_aspect) < 1e-3:
        return (0.0, 0.0, 1.0, 1.0)
    if src_aspect > dst_aspect:
        # Wider than container -> horizontal crop
        keep_w = dst_aspect / src_aspect
        slack = 1.0 - keep_w
        x1 = slack * (fx_pct / 100.0)
        return (x1, 0.0, x1 + keep_w, 1.0)
    else:
        # Taller than container -> vertical crop
        keep_h = src_aspect / dst_aspect
        slack = 1.0 - keep_h
        y1 = slack * (fy_pct / 100.0)
        return (0.0, y1, 1.0, y1 + keep_h)


def check_face_clipped_in_crop(faces, crop_box, layout):
    """Check whether any primary face is sliced by the container's cover crop edges."""
    if not faces:
        return None
    cx1, cy1, cx2, cy2 = crop_box
    prim = max(faces, key=lambda f: f["w"] * f["h"])
    targets = [prim] if layout == "wide_split_two_shot" else [
        f for f in faces if (f["w"] * f["h"]) >= (prim["w"] * prim["h"]) * 0.45
    ]
    for f in targets:
        fx1 = f["cx"] - f["w"] * 0.40
        fx2 = f["cx"] + f["w"] * 0.40
        fy1 = f["cy"] - f["h"] * 0.42
        fy2 = f["cy"] + f["h"] * 0.38
        # Straddling edge or pushed outside crop
        if fx1 < cx1 - 0.015 or fx2 > cx2 + 0.015 or fy1 < cy1 - 0.02 or fy2 > cy2 + 0.025:
            return f"Face ({f['cx']:.2f},{f['cy']:.2f}) clipped by crop [{cx1:.2f}..{cx2:.2f}, {cy1:.2f}..{cy2:.2f}]"
    return None


def analyze_image(path):
    arr = np.fromfile(path, dtype=np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if bgr is None:
        return None
    h, w = bgr.shape[:2]
    faces = detect_faces_bgr(bgr)
    sal_xy = saliency_center_bgr(bgr)
    fx, fy, layout, split_warn = compute_focal_from_faces(faces, sal_xy)
    crop_43 = simulate_cover_crop_box(w, h, 4.0 / 3.0, fx, fy)
    clip_err = check_face_clipped_in_crop(faces, crop_43, layout)
    return {
        "kind": "image",
        "width": w,
        "height": h,
        "aspect": round(w / max(1.0, h), 3),
        "faces": faces,
        "focalX": fx,
        "focalY": fy,
        "layout": layout,
        "splitTwoShot": split_warn,
        "crop43Clip": clip_err,
    }, bgr


def analyze_video(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return None
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n_fr = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080)
    dur = round(n_fr / max(1.0, fps), 2)

    sample_frames = []
    best_faces = []
    mid_bgr = None
    for ratio in (0.15, 0.35, 0.50, 0.68, 0.85):
        cap.set(cv2.CAP_PROP_POS_MSEC, dur * ratio * 1000.0)
        ok, fr = cap.read()
        if ok and fr is not None:
            sample_frames.append(fr)
            if ratio == 0.50 or mid_bgr is None:
                mid_bgr = fr
            fcs = detect_faces_bgr(fr)
            if len(fcs) > len(best_faces):
                best_faces = fcs
    cap.release()
    if mid_bgr is None:
        return None

    sal_xy = saliency_center_bgr(mid_bgr)
    fx, fy, layout, split_warn = compute_focal_from_faces(best_faces, sal_xy)
    crop_43 = simulate_cover_crop_box(w, h, 4.0 / 3.0, fx, fy)
    clip_err = check_face_clipped_in_crop(best_faces, crop_43, layout)
    return {
        "kind": "video",
        "width": w,
        "height": h,
        "aspect": round(w / max(1.0, h), 3),
        "duration": dur,
        "faces": best_faces,
        "focalX": fx,
        "focalY": fy,
        "layout": layout,
        "splitTwoShot": split_warn,
        "crop43Clip": clip_err,
    }, mid_bgr


def build_vision_sheet(thumbs, dst_path):
    if not thumbs:
        return
    cols = 4
    cw, ch = 360, 225
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cw + 12) + 12, rows * (ch + 36) + 12), (16, 19, 26))
    dr = ImageDraw.Draw(sheet)

    for idx, (name, meta, bgr) in enumerate(thumbs):
        r, c = idx // cols, idx % cols
        x0 = 12 + c * (cw + 12)
        y0 = 12 + r * (ch + 36)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb).resize((cw, ch), Image.LANCZOS)
        imd = ImageDraw.Draw(im)

        # Draw simulated 4:3 crop box in cyan/yellow
        cx1, cy1, cx2, cy2 = simulate_cover_crop_box(meta["width"], meta["height"], 4.0 / 3.0, meta["focalX"], meta["focalY"])
        imd.rectangle([cx1 * cw, cy1 * ch, cx2 * cw, cy2 * ch], outline=(56, 189, 248), width=2)

        # Draw detected faces
        for f in meta["faces"]:
            fx1 = (f["cx"] - f["w"] / 2) * cw
            fy1 = (f["cy"] - f["h"] / 2) * ch
            fx2 = (f["cx"] + f["w"] / 2) * cw
            fy2 = (f["cy"] + f["h"] / 2) * ch
            imd.rectangle([fx1, fy1, fx2, fy2], outline=(74, 222, 128), width=3)

        # Draw focal point crosshair
        px = meta["focalX"] / 100.0 * cw
        py = meta["focalY"] / 100.0 * ch
        imd.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(250, 204, 21), outline=(0, 0, 0))

        sheet.paste(im, (x0, y0 + 24))
        status_col = (248, 113, 113) if (meta["splitTwoShot"] or meta["crop43Clip"]) else (74, 222, 128)
        lbl = f"{name[:24]} · ({meta['focalX']}%,{meta['focalY']}%) · {meta['layout']}"
        dr.text((x0 + 2, y0 + 4), lbl, fill=status_col)

    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    sheet.save(dst_path, quality=88)


def analyze_project(proj):
    proj = os.path.abspath(proj)
    manifest = {}
    thumbs = []

    media_dir = os.path.join(proj, "assets", "media")
    if os.path.isdir(media_dir):
        for fn in sorted(os.listdir(media_dir)):
            if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                res = analyze_image(os.path.join(media_dir, fn))
                if res:
                    meta, bgr = res
                    manifest[fn] = meta
                    thumbs.append((fn, meta, bgr))

    broll_dir = os.path.join(proj, "assets", "broll")
    if os.path.isdir(broll_dir):
        for fn in sorted(os.listdir(broll_dir)):
            if fn.lower().endswith(".mp4") and fn.startswith("broll_"):
                res = analyze_video(os.path.join(broll_dir, fn))
                if res:
                    meta, bgr = res
                    manifest[fn] = meta
                    thumbs.append((fn, meta, bgr))

    with open(os.path.join(proj, "vision_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    with open(os.path.join(proj, "vision_manifest.js"), "w", encoding="utf-8") as f:
        f.write("window.VISION_MANIFEST = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n")

    sheet_p = os.path.join(proj, "qc", "vision_sources_sheet.jpg")
    build_vision_sheet(thumbs, sheet_p)

    split_cnt = sum(1 for m in manifest.values() if m.get("splitTwoShot"))
    face_cnt = sum(1 for m in manifest.values() if m.get("faces"))
    print(f"  [vision_sources] analyzed {len(manifest)} sources ({face_cnt} with faces, {split_cnt} wide-two-shots) -> {sheet_p}", flush=True)
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    a = ap.parse_args()
    analyze_project(a.project)


if __name__ == "__main__":
    main()

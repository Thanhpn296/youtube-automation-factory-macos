"""Universal deterministic 30fps Video B-Roll Frame Extractor for caibat-docu-studio v6.0.

Scans every scene and sub-element (kineticHook, recFootage, rapidMontage, editorialSplit,
vsPhotoDuel, browserShowcase, photoCollage, chapterBumper, pinMap, montageOutro) for any
`video` / `heroVideo` / `insetVideo` / `secondVideo` / `leftVideo` / `rightVideo` / `bgVideo`
reference, extracts cached 30fps JPEG frame sequences into `assets/clip_frames/<hash>/`,
and writes `clip_manifest.js` for 100% deterministic frame-exact Playwright rendering.
"""
import hashlib
import json
import os
import subprocess
import sys


def resolve_video_path(proj, vref):
    if not vref or not isinstance(vref, str):
        return None
    if os.path.isabs(vref) and os.path.exists(vref):
        return vref
    for cand in (
        os.path.join(proj, vref),
        os.path.join(proj, "assets", "broll", vref),
        os.path.join(proj, "assets", "media", vref),
    ):
        if os.path.exists(cand):
            return cand
    return None


def make_clip_key(vref, clip_start=0.0, clip_end=None):
    cs = round(float(clip_start or 0.0), 2)
    ce = "end" if clip_end is None else f"{float(clip_end):.2f}"
    return f"{vref}@{cs:.2f}-{ce}"


def collect_video_requests(spec, sec_map):
    reqs = []

    def add_req(vref, cs, ce, default_dur, full_hd=True, legacy_id=None):
        if not vref or not isinstance(vref, str):
            return
        cs_f = float(cs or 0.0)
        dur = max(1.0, (float(ce) - cs_f) if ce is not None else float(default_dur))
        dur = min(dur, 18.0)
        key = make_clip_key(vref, cs_f, ce)
        reqs.append({
            "key": key,
            "vref": vref,
            "clipStart": cs_f,
            "clipEnd": ce,
            "dur": dur,
            "w": 1920 if full_hd else 1280,
            "h": 1080 if full_hd else 720,
            "legacy_id": legacy_id,
        })

    for sc in spec.get("scenes", []):
        sid = sc.get("id", "")
        st = sc.get("type", "")
        sec = sec_map.get(sid)
        sc_dur = (float(sec["end"]) - float(sec["start"]) + 1.2) if sec else 8.0

        if sc.get("video"):
            is_hd = st in ("recFootage", "kineticHook", "caibatColdOpen", "rapidMontage", "montageOutro", "statementCard", "typewriterBeat", "laptopShowcase")
            add_req(sc["video"], sc.get("clipStart", 0.0), sc.get("clipEnd"), sc_dur, full_hd=is_hd, legacy_id=sid if st == "recFootage" else None)
        for k, is_hd in (
            ("heroVideo", False),
            ("insetVideo", False),
            ("secondVideo", False),
            ("subVideo", False),
            ("leftVideo", False),
            ("rightVideo", False),
            ("bgVideo", True),
        ):
            if sc.get(k):
                cs_k = sc.get("bgClipStart", sc.get("clipStart", 0.0)) if k == "bgVideo" else sc.get("clipStart", 0.0)
                ce_k = sc.get("bgClipEnd", sc.get("clipEnd")) if k == "bgVideo" else sc.get("clipEnd")
                add_req(sc[k], cs_k, ce_k, sc_dur, full_hd=is_hd)

        for lst_k, is_hd in (
            ("beats", True),
            ("shots", True),
            ("stages", True),
            ("phases", False),
            ("cards", False),
            ("slides", False),
            ("columns", False),
        ):
            arr = sc.get(lst_k) or []
            sub_dur = max(3.5, sc_dur / max(1, len(arr)) + 1.5) if arr else sc_dur
            for el in arr:
                if not isinstance(el, dict):
                    continue
                for vk in ("video", "leftVideo", "rightVideo", "bgVideo"):
                    if el.get(vk):
                        add_req(el[vk], el.get("clipStart", 0.0), el.get("clipEnd"), sub_dur, full_hd=is_hd)
                for col in el.get("cols") or []:
                    if isinstance(col, dict) and col.get("video"):
                        add_req(col["video"], col.get("clipStart", 0.0), col.get("clipEnd"), sub_dur, full_hd=False)

    return reqs


def prepare_project_clips(proj, fps=30):
    ep_p = os.path.join(proj, "episode.json")
    if not os.path.exists(ep_p):
        return {}
    spec = json.load(open(ep_p, encoding="utf-8"))
    tm_p = os.path.join(proj, "timing.json")
    sec_map = {}
    if os.path.exists(tm_p):
        timing = json.load(open(tm_p, encoding="utf-8"))
        sec_map = {s["id"]: s for s in timing.get("sections", [])}

    vman_p = os.path.join(proj, "vision_manifest.json")
    vman = json.load(open(vman_p, encoding="utf-8")) if os.path.exists(vman_p) else {}

    reqs = collect_video_requests(spec, sec_map)
    manifest = {}
    base_out = os.path.join(proj, "assets", "clip_frames")
    if reqs:
        os.makedirs(base_out, exist_ok=True)

    seen_keys = {}
    for rq in reqs:
        vp = resolve_video_path(proj, rq["vref"])
        if not vp:
            print(f"  WARN B-roll video missing: {rq['vref']}", flush=True)
            continue
        vbase = os.path.basename(vp)
        vinfo = vman.get(vbase) or vman.get(rq["vref"]) or {}
        src_dur = float(vinfo.get("duration") or 0.0)
        if src_dur <= 0:
            try:
                import cv2 as _cv2
                _cap = _cv2.VideoCapture(vp)
                if _cap.isOpened():
                    _fps = _cap.get(_cv2.CAP_PROP_FPS) or 30.0
                    _nfr = _cap.get(_cv2.CAP_PROP_FRAME_COUNT) or 0
                    src_dur = round(_nfr / max(1.0, _fps), 2)
                _cap.release()
            except Exception:
                src_dur = 8.5
        avail_dur = max(1.0, src_dur - rq["clipStart"]) if src_dur > 0 else rq["dur"]
        extract_dur = min(rq["dur"], avail_dur)
        fx = float(vinfo.get("focalX", 50.0))
        fy = float(vinfo.get("focalY", 48.0))

        mtime = int(os.path.getmtime(vp))
        sig = f"{os.path.abspath(vp)}|{mtime}|{rq['clipStart']:.2f}|{extract_dur:.2f}|{rq['w']}x{rq['h']}|{fx:.0f}x{fy:.0f}|{fps}"
        folder = "c_" + hashlib.md5(sig.encode("utf-8")).hexdigest()[:12]
        out_dir = os.path.join(base_out, folder)
        meta_p = os.path.join(out_dir, "_meta.json")

        cnt = 0
        if os.path.exists(meta_p):
            try:
                m = json.load(open(meta_p, encoding="utf-8"))
                cnt = int(m.get("count", 0))
            except Exception:
                cnt = 0

        if cnt <= 0:
            os.makedirs(out_dir, exist_ok=True)
            for old in os.listdir(out_dir):
                try:
                    os.remove(os.path.join(out_dir, old))
                except OSError:
                    pass
            tw, th = rq["w"], rq["h"]
            crop_expr = f"crop={tw}:{th}:(in_w-{tw})*{fx/100.0:.3f}:(in_h-{th})*{fy/100.0:.3f}"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{rq['clipStart']:.2f}",
                    "-t", f"{extract_dur:.2f}",
                    "-i", vp,
                    "-vf", f"fps={fps},scale={tw}:{th}:force_original_aspect_ratio=increase,{crop_expr}",
                    "-q:v", "3",
                    os.path.join(out_dir, "f_%05d.jpg"),
                ],
                check=True,
            )
            cnt = len([f for f in os.listdir(out_dir) if f.endswith(".jpg")])
            json.dump({"count": cnt, "fps": fps, "vref": rq["vref"], "srcDur": round(avail_dur, 2), "focalX": fx, "focalY": fy}, open(meta_p, "w", encoding="utf-8"))
            print(f"  broll:{rq['vref']:<24s} -> extracted {cnt} frames ({tw}x{th} @ {fps}fps, focal={fx:.0f}%/{fy:.0f}%)", flush=True)

        entry = {"dir": folder, "fps": fps, "count": cnt, "srcDur": round(avail_dur, 2), "focalX": fx, "focalY": fy}
        manifest[rq["key"]] = entry
        # Also register bare filename fallback so `resolveClipMeta(vref)` always finds it
        if rq["vref"] not in manifest:
            manifest[rq["vref"]] = entry
        if rq["legacy_id"]:
            manifest[rq["legacy_id"]] = entry
        seen_keys[rq["key"]] = entry

    with open(os.path.join(proj, "clip_manifest.js"), "w", encoding="utf-8") as f:
        f.write("window.CLIP_MANIFEST = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n")
    return manifest


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python prepare_clips.py <project_dir>")
    prepare_project_clips(os.path.abspath(sys.argv[1]))

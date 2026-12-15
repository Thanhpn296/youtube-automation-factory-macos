"""
Compile a human-readable Vietnamese Manga Recap script.md (AL Tổng Hợp style,
no episode divisions!) directly into a ready-to-render storyboard.json.

Markdown Script Format (`script.md`):
-------------------------------------
# Project Title
watermark: Genz
thematic_backdrop: horror_fog
tts_voice: vi-VN-NamMinhNeural
tts_rate: +28%

### [HOOK] panels/00_hook_color.png | hook_kenburns
Tại một khu chung cư vắng ở Nhật Bản...

### [HOOK2] panels/00b_tremble_eyes.png | hook_tremble
Hơi thở dồn dập...

### [SCENE 1] board_reset | bgm: ../assets/bgm/dark_aminor_suspense.wav
- `panels/01_rooftop_night.png` [left | blur_fade | angle=-2.0]: Đêm khuya thanh vắng...
- `panels/01b_rooftop_stare.png` [center_right | wipe_left]: Nhìn cái dáng ngồi thu mình...
- `panels/02_vampire_leap.png` [tall_right | from_top | bgm_drop=0.45]: Chưa kịp hoàn hồn thì...

### [OUTRO] panels/07_outro_sky.png | outro_scroll
Và đó là khởi đầu cho hành trình...
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys

# Forbidden episode/chapter-divider regex (per user hard rule: NEVER divide episodes/chapters in narration!)
EPISODE_PAT = re.compile(
    r"\b(tập\s*\d+|chương\s*\d+|chap\s*\d+|phần\s*\d+|"
    r"tập\s*(một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)|"
    r"chương\s*(một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)|"
    r"kết\s*thúc\s*(tập|chương|chap)|sang\s*(tập|chương|chap)|hết\s*(tập|chương|chap))\b",
    re.IGNORECASE,
)


def parse_kv_options(tokens: list[str]) -> dict:
    opts: dict = {}
    for tok in tokens:
        tok = tok.strip()
        if not tok:
            continue
        if "=" in tok:
            k, v = tok.split("=", 1)
            k, v = k.strip(), v.strip()
            if v.lower() in ("true", "false"):
                opts[k] = (v.lower() == "true")
            elif v.startswith("["):
                opts[k] = json.loads(v)
            else:
                try:
                    opts[k] = float(v) if "." in v else int(v)
                except ValueError:
                    opts[k] = v
        else:
            opts[tok] = True
    return opts


def _parse_chapter_count(meta: dict[str, str], lines: list[str], explicit_chapters: int = 0) -> tuple[int, str]:
    if explicit_chapters > 0:
        return explicit_chapters, meta.get("chapter_range", f"count={explicit_chapters}")
    cr = (meta.get("chapter_range") or meta.get("chapters_range") or "").strip()
    if cr:
        m = re.match(r"^(\d+)\s*[-–..]+\s*(\d+)$", cr)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if b >= a:
                return (b - a + 1), f"{a}-{b}"
        if cr.isdigit():
            return int(cr), cr
    cc = (meta.get("chapters_count") or meta.get("chapters") or "").strip()
    if cc.isdigit() and int(cc) > 0:
        return int(cc), f"count={cc}"
    # Fallback: detect '(Ch. 21-25 ...)' or 'Chapters 21-25' in top comment lines
    for ln in lines[:5]:
        if ln.strip().startswith("#"):
            m = re.search(r"(?:ch(?:apters?|\.)?)\s*(\d+)\s*[-–]\s*(\d+)", ln, re.IGNORECASE)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                if b >= a:
                    return (b - a + 1), f"{a}-{b}"
    return 0, ""


def compile_script_md(
    md_path: pathlib.Path,
    out_json: pathlib.Path,
    strict_words: bool = False,
    max_words_per_panel: int = 18,
    explicit_chapters: int = 0,
    require_chapters: bool = False,
    min_panels_per_ch: float = 9.0,
    max_panels_per_ch: float = 13.0,
    min_words_per_ch: float = 130.0,
    max_words_per_ch: float = 210.0,
    max_sibling_drift: float = 0.18,
) -> dict:
    raw = md_path.read_text(encoding="utf-8")
    lines = raw.splitlines()

    # Check hard rule: no episode division phrases!
    bad_hits = []
    for ln_no, ln in enumerate(lines, start=1):
        if ln.strip().startswith("#"):
            continue
        m = EPISODE_PAT.search(ln)
        if m:
            bad_hits.append((ln_no, m.group(0), ln.strip()))
    if bad_hits:
        print("[WARNING] Phát hiện cụm phân chia tập (vi phạm quy tắc không chia tập):", file=sys.stderr)
        for ln_no, hit, txt in bad_hits:
            print(f"  Line {ln_no}: '{hit}' -> {txt}", file=sys.stderr)
        raise ValueError("Script contains episode division phrases! Remove them for seamless continuous storytelling.")

    meta: dict[str, str] = {
        "project_name": md_path.stem,
        "watermark": "Misha",
        "watermark_logo": "",
        "thematic_backdrop": "horror_fog",
        "tts_engine": "vieneu",
        "tts_voice": "Hải Đăng",
        "tts_rate": "-3%",
        "tts_precision": "fp32",
        "tts_temperature": "0.45",
        "tts_top_k": "10",
        "tts_top_p": "0.82",
        "tts_repetition_penalty": "1.15",
        "pronounce": "",
        "ref_audio": "my_voice_profile.json",
        "sentence_pause_sec": "0.28",
        "clause_pause_sec": "0.09",
        "chapter_range": "",
        "chapters_count": "",
        "pages_count": "",
        "voice_audio": "",
        "srt_path": "",
    }

    items: list[dict] = []
    bgm_tracks: list[dict] = []

    section_re = re.compile(r"^###\s+\[([^\]]+)\]\s*(.*)$")
    # Supports single panel (`img.png`) OR multi-panel animated chain (`p1.png` >> `p2.png` >> `p3.png`)
    bullet_re = re.compile(r"^-\s+((?:`[^`]+`(?:\s*>>\s*)?)+)\s*(?:\[(.+)\])?\s*:\s*(.+)$")

    cur_section: dict | None = None
    cur_text_lines: list[str] = []
    scene_idx = 0
    panel_idx = 0

    def flush_section() -> None:
        nonlocal cur_section, cur_text_lines
        if cur_section is None:
            return
        stype = cur_section["kind"]
        if stype in ("hook_kenburns", "hook_tremble", "outro_scroll"):
            narration = " ".join(t.strip() for t in cur_text_lines if t.strip())
            item = {
                "id": cur_section["id"],
                "type": stype,
                "image": cur_section["image"],
                "narration": narration,
                "pause_after": cur_section["opts"].get("pause_after", 0.35 if stype == "outro_scroll" else 0.24),
            }
            if stype == "hook_kenburns":
                item.update({"fade_in": 0.30, "fade_out": 0.25, "zoom_start": 1.05, "zoom_end": 1.18, "pan_start": [0.50, 0.35], "pan_end": [0.50, 0.65]})
            elif stype == "hook_tremble":
                item.update({"fade_in": 0.25, "fade_out": 0.25, "zoom_start": 1.06, "zoom_end": 1.14, "tremble_amp": 0.8, "grayscale_manga": True})
            elif stype == "outro_scroll":
                item.update({"fade_in": 0.35, "fade_out": 0.95, "zoom_start": 1.14, "zoom_end": 1.04, "pan_start": [0.50, 0.72], "pan_end": [0.50, 0.22], "grayscale_manga": True})
            for k, v in cur_section["opts"].items():
                if k not in ("bgm", "bgm_vol"):
                    item[k] = v
            items.append(item)
        elif stype == "scene" and cur_section["panels"]:
            items.append({
                "id": cur_section["id"],
                "type": "beat_group",
                "pause_after": cur_section["opts"].get("pause_after", 0.36),
                "panels": cur_section["panels"],
            })
        cur_section = None
        cur_text_lines = []

    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if cur_section is None and not s.startswith("#") and ":" in s and not s.startswith("-"):
            k, v = s.split(":", 1)
            meta[k.strip().lower()] = v.strip()
            continue

        ms = section_re.match(s)
        if ms:
            flush_section()
            tag = ms.group(1).strip()
            rest = [r.strip() for r in ms.group(2).split("|") if r.strip()]
            low_tag = tag.lower()

            if any(x in rest for x in ("hook_kenburns", "hook_tremble", "outro_scroll")) or low_tag.startswith(("hook", "outro")):
                img_p = rest[0] if rest else ""
                kind = "hook_kenburns"
                for cand in ("hook_kenburns", "hook_tremble", "outro_scroll"):
                    if cand in rest:
                        kind = cand
                        break
                extra = [r for r in rest[1:] if r != kind]
                opts = parse_kv_options(extra)
                sid = re.sub(r"[^a-z0-9_]+", "_", low_tag).strip("_") or f"sec_{len(items)+1}"
                if "bgm" in opts:
                    bgm_tracks.append({"path": opts["bgm"], "start_item": sid, "volume_db": float(opts.get("bgm_vol", -16.5))})
                cur_section = {"id": sid, "kind": kind, "image": img_p, "opts": opts}
                cur_text_lines = []
            else:
                scene_idx += 1
                opts = parse_kv_options(rest)
                sid = re.sub(r"[^a-z0-9_]+", "_", low_tag).strip("_") or f"scene_{scene_idx}"
                cur_section = {
                    "id": sid,
                    "kind": "scene",
                    "board_reset": bool(opts.get("board_reset", True)),
                    "bgm": opts.get("bgm"),
                    "bgm_vol": float(opts.get("bgm_vol", -16.0)),
                    "opts": opts,
                    "panels": [],
                }
            continue

        if cur_section is None:
            continue

        if cur_section["kind"] == "scene":
            mb = bullet_re.match(s)
            if mb:
                raw_imgs = [im.strip() for im in re.findall(r"`([^`]+)`", mb.group(1))]
                bracket = (mb.group(2) or "").strip()
                spoken_text = mb.group(3).strip()

                parts = [p.strip() for p in bracket.split("|") if p.strip()]
                slots_raw = ["left"]
                enters_raw = ["auto"]
                if len(parts) >= 1 and "=" not in parts[0]:
                    slots_raw = [x.strip() for x in parts[0].split(",") if x.strip()]
                    parts = parts[1:]
                if len(parts) >= 1 and "=" not in parts[0]:
                    enters_raw = [x.strip() for x in parts[0].split(",") if x.strip()]
                    parts = parts[1:]
                popts = parse_kv_options(parts)

                # Split spoken_text across N panels (animated comic strip flow!)
                n_pan = len(raw_imgs)
                if n_pan == 1:
                    clauses = [spoken_text]
                elif "//" in spoken_text:
                    clauses = [c.strip() for c in spoken_text.split("//") if c.strip()]
                    while len(clauses) < n_pan:
                        clauses.append("")
                    if len(clauses) > n_pan:
                        clauses = clauses[:n_pan - 1] + [" ".join(clauses[n_pan - 1:])]
                else:
                    # Auto-split cleanly across words into n_pan natural sub-beats
                    words = spoken_text.split()
                    clauses = []
                    for ci in range(n_pan):
                        a = int(round(ci * len(words) / n_pan))
                        b = int(round((ci + 1) * len(words) / n_pan))
                        clauses.append(" ".join(words[a:b]))

                default_slot_cycle = ["left", "top_right", "center_left", "right", "bottom_left", "top_left"]
                default_angles = [-1.8, 1.7, -1.5, 1.9, -1.6, 1.8]

                for sub_i, (img_p, clause_txt) in enumerate(zip(raw_imgs, clauses)):
                    panel_idx += 1
                    pid = f"p_{panel_idx:02d}"
                    w_cnt = len(clause_txt.split())
                    if w_cnt > max_words_per_panel:
                        msg = f"  [OVERLOAD] {pid} (`{img_p}`) has {w_cnt} words (> {max_words_per_panel} max ~{w_cnt/4.3:.1f}s on 1 panel) -> split into 2+ panels with `>>` and `//`!"
                        print(msg, file=sys.stderr)
                        if strict_words:
                            raise ValueError(msg)
                    slot = slots_raw[sub_i] if sub_i < len(slots_raw) else default_slot_cycle[(panel_idx - 1) % len(default_slot_cycle)]
                    enter = enters_raw[sub_i] if sub_i < len(enters_raw) else (enters_raw[-1] if enters_raw else "auto")
                    p_obj: dict = {
                        "id": pid,
                        "text": clause_txt,
                        "image": img_p,
                        "slot": slot,
                        "enter": enter,
                        "angle": popts.get("angle", default_angles[(panel_idx - 1) % len(default_angles)]),
                    }
                    if len(cur_section["panels"]) == 0:
                        if cur_section["board_reset"]:
                            p_obj["board_reset"] = True
                        if cur_section.get("bgm"):
                            bgm_tracks.append({
                                "path": cur_section["bgm"],
                                "start_item": pid,
                                "volume_db": cur_section["bgm_vol"],
                            })
                    # Natural breathing rhythm from script metadata (default 0.09s clause, 0.28s sentence)
                    c_pause = float(meta.get("clause_pause_sec", 0.09))
                    s_pause = float(meta.get("sentence_pause_sec", 0.28))
                    if sub_i < n_pan - 1:
                        p_obj["pause_after"] = c_pause
                    elif clause_txt.endswith((".", "!", "?")) and "pause_after" not in popts:
                        p_obj["pause_after"] = s_pause
                    for k, v in popts.items():
                        if k != "angle" or n_pan == 1:
                            p_obj[k] = v
                    cur_section["panels"].append(p_obj)
        else:
            cur_text_lines.append(s)

    flush_section()

    if not bgm_tracks:
        bgm_tracks = [{"path": "../assets/bgm/dark_aminor_suspense.wav", "start_item": items[0]["id"] if items else "hook_01", "volume_db": -16.5}]

    storyboard = {
        "project_name": meta["project_name"],
        "video": {
            "width": 1280,
            "height": 720,
            "fps": 30,
            "crf": 18,
            "dim_factor": 0.34,
            "enter_duration": 0.25,
            "reset_duration": 0.24,
            "visual_lead_sec": 0.16,
            "micro_zoom": 0.015,
            "panel_border_px": 0,
            "shadow_opacity": 0.82,
            "shadow_blur": 22,
            "vignette_strength": 0.34,
            "grayscale_manga": True,
            "thematic_backdrop": meta["thematic_backdrop"],
        },
        "watermark": {
            "enabled": (meta["watermark"].lower() != "none") or bool(meta.get("watermark_logo")),
            "text": meta["watermark"],
            "logo_path": meta.get("watermark_logo") or None,
            "logo_circle": True,
            "logo_height_ratio": 0.088,
            "position": "top_left",
            "font_size_ratio": 0.064 if meta.get("watermark_logo") else 0.072,
            "stroke_width_ratio": 0.0095,
            "opacity": 0.98,
        },
        "audio": {
            "tts_enabled": not bool(meta["voice_audio"]),
            "tts_engine": meta["tts_engine"],
            "tts_voice": meta["tts_voice"],
            "tts_rate": meta["tts_rate"],
            "tts_precision": meta["tts_precision"],
            "tts_temperature": float(meta.get("tts_temperature", 0.45)),
            "tts_top_k": int(meta.get("tts_top_k", 10)),
            "tts_top_p": float(meta.get("tts_top_p", 0.82)),
            "tts_repetition_penalty": float(meta.get("tts_repetition_penalty", 1.15)),
            "pronunciation_map": {
                kv.split("=", 1)[0].strip(): kv.split("=", 1)[1].strip()
                for kv in meta.get("pronounce", "").split("|")
                if "=" in kv
            },
            "tts_pitch": "+0Hz",
            "ref_audio": meta["ref_audio"] or None,
            "sentence_pause_sec": float(meta.get("sentence_pause_sec", 0.24)),
            "clause_pause_sec": float(meta.get("clause_pause_sec", 0.07)),
            "voice_audio": meta["voice_audio"] or None,
            "srt_path": meta["srt_path"] or None,
            "bgm_tracks": bgm_tracks,
            "bgm_fade_out": 1.8,
            "auto_slide_sfx": True,
            "slide_sfx": "panel_slide",
            "slide_sfx_volume_db": -32.0,
            "sfx_volume_db": -22.0,
            "target_lufs": -15.0,
        },
        "items": items,
    }

    total_panels = sum(len(it["panels"]) if it["type"] == "beat_group" else 1 for it in items)
    panel_words = [
        len((p.get("text") or "").split())
        for it in items if it.get("type") == "beat_group"
        for p in it.get("panels", [])
    ]
    story_panels = len(panel_words)
    story_words = sum(panel_words)
    avg_w = (story_words / story_panels) if story_panels else 0.0
    max_w = max(panel_words) if panel_words else 0

    ch_count, ch_label = _parse_chapter_count(meta, lines, explicit_chapters=explicit_chapters)
    if require_chapters and ch_count <= 0:
        msg = (
            f"  [MISSING CHAPTER_RANGE] {md_path.name} must declare `chapter_range: <start>-<end>` "
            f"(or pass `--chapters <N>`) so per-chapter density uniformity can be enforced!"
        )
        print(msg, file=sys.stderr)
        raise ValueError(msg)

    density_note = ""
    if ch_count > 0:
        # Optional page-count normalization for double-sized (>38p) or extra-short (<15p) chapters
        raw_pages = str(meta.get("pages_count") or "").strip()
        page_scale = 1.0
        if raw_pages.isdigit() and int(raw_pages) > 0:
            avg_pg = int(raw_pages) / float(ch_count)
            if avg_pg < 15.0 or avg_pg > 38.0:
                page_scale = max(0.60, min(1.70, avg_pg / 24.0))
        eff_ch = ch_count * page_scale
        ppc = story_panels / eff_ch
        wpc = story_words / eff_ch

        storyboard["density_meta"] = {
            "chapters_count": ch_count,
            "chapter_range": ch_label,
            "page_scale": round(page_scale, 3),
            "story_panels": story_panels,
            "story_words": story_words,
            "panels_per_chapter": round(ppc, 2),
            "words_per_chapter": round(wpc, 1),
        }
        density_note = f" | density {ppc:.1f}p/ch, {wpc:.0f}w/ch ({ch_count}ch)"

        density_errors: list[str] = []
        if ppc < min_panels_per_ch:
            need_p = int(round(min_panels_per_ch * eff_ch)) - story_panels
            density_errors.append(
                f"  [DENSITY UNDERFLOW] {md_path.name} ({ch_label}, {ch_count}ch) has only {story_panels} story panels "
                f"({ppc:.1f}p/ch < {min_panels_per_ch:.1f} min) -> add at least +{max(1, need_p)} panels so middle/late chapters are NOT rushed!"
            )
        elif ppc > max_panels_per_ch:
            trim_p = story_panels - int(round(max_panels_per_ch * eff_ch))
            density_errors.append(
                f"  [DENSITY OVERFLOW] {md_path.name} ({ch_label}, {ch_count}ch) has {story_panels} story panels "
                f"({ppc:.1f}p/ch > {max_panels_per_ch:.1f} max) -> trim ~{max(1, trim_p)} panels so early chapters are NOT bloated vs later ones!"
            )

        if wpc < min_words_per_ch:
            need_w = int(round(min_words_per_ch * eff_ch)) - story_words
            density_errors.append(
                f"  [WORD UNDERFLOW] {md_path.name} ({ch_label}, {ch_count}ch) has only {story_words} story words "
                f"({wpc:.0f}w/ch < {min_words_per_ch:.0f} min) -> expand detail by ~+{max(10, need_w)} words!"
            )
        elif wpc > max_words_per_ch:
            trim_w = story_words - int(round(max_words_per_ch * eff_ch))
            density_errors.append(
                f"  [WORD OVERFLOW] {md_path.name} ({ch_label}, {ch_count}ch) has {story_words} story words "
                f"({wpc:.0f}w/ch > {max_words_per_ch:.0f} max) -> tighten by ~-{max(10, trim_w)} words!"
            )

        # Cross-chunk drift guard: compare against sibling ../chunk_*/storyboard.json in same work_dir
        if max_sibling_drift > 0:
            work_root = out_json.resolve().parent.parent
            sib_ppcs: list[float] = []
            sib_wpcs: list[float] = []
            if work_root.exists():
                for sib_sb in sorted(work_root.glob("chunk_*/storyboard.json")):
                    if sib_sb.resolve() == out_json.resolve():
                        continue
                    try:
                        sd = json.loads(sib_sb.read_text(encoding="utf-8"))
                        dm = sd.get("density_meta")
                        if dm and dm.get("panels_per_chapter") and dm.get("words_per_chapter"):
                            sib_ppcs.append(float(dm["panels_per_chapter"]))
                            sib_wpcs.append(float(dm["words_per_chapter"]))
                    except Exception:
                        continue
            if sib_ppcs:
                med_ppc = statistics.median(sib_ppcs)
                med_wpc = statistics.median(sib_wpcs)
                p_drift = (ppc - med_ppc) / max(0.1, med_ppc)
                w_drift = (wpc - med_wpc) / max(1.0, med_wpc)
                density_note += f" [vs median {med_ppc:.1f}p/ch ({p_drift:+.0%}), {med_wpc:.0f}w/ch ({w_drift:+.0%})]"
                if abs(p_drift) > max_sibling_drift:
                    lo_p = int(round(med_ppc * (1.0 - max_sibling_drift) * eff_ch))
                    hi_p = int(round(med_ppc * (1.0 + max_sibling_drift) * eff_ch))
                    density_errors.append(
                        f"  [DENSITY DRIFT] {md_path.name} panels/ch={ppc:.1f} drifts {p_drift:+.1%} from sibling median {med_ppc:.1f}p/ch "
                        f"(allowed ±{max_sibling_drift:.0%} -> target {lo_p}..{hi_p} story panels for {ch_count}ch)!"
                    )
                if abs(w_drift) > max_sibling_drift:
                    lo_w = int(round(med_wpc * (1.0 - max_sibling_drift) * eff_ch))
                    hi_w = int(round(med_wpc * (1.0 + max_sibling_drift) * eff_ch))
                    density_errors.append(
                        f"  [WORD DRIFT] {md_path.name} words/ch={wpc:.0f} drifts {w_drift:+.1%} from sibling median {med_wpc:.0f}w/ch "
                        f"(allowed ±{max_sibling_drift:.0%} -> target {lo_w}..{hi_w} story words for {ch_count}ch)!"
                    )

        if density_errors:
            for derr in density_errors:
                print(derr, file=sys.stderr)
            if strict_words:
                raise ValueError("\n".join(density_errors))

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(storyboard, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Compiled {md_path.name} -> {out_json} ({len(items)} sections, {total_panels} visual beats, avg {avg_w:.1f}w/panel, max {max_w}w/panel{density_note}, 0 episode dividers)")
    return storyboard


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile script.md (AL Tổng Hợp style v5.4 Uniform Density) -> storyboard.json")
    parser.add_argument("script_md", help="Path to human-readable script.md")
    parser.add_argument("-o", "--output", required=True, help="Output storyboard.json path")
    parser.add_argument("--strict", action="store_true", help="Fail compilation on word-per-panel overload OR per-chapter/cross-chunk density violations")
    parser.add_argument("--max-words", type=int, default=18, help="Max Vietnamese words per single panel (default 18)")
    parser.add_argument("--chapters", type=int, default=0, help="Explicit chapter count covered by this script (overrides chapter_range header)")
    parser.add_argument("--require-chapters", action="store_true", help="Require chapter_range header or --chapters so density lock cannot be skipped")
    parser.add_argument("--min-panels-per-ch", type=float, default=9.0, help="Min story panels per chapter in --strict mode (default 9.0)")
    parser.add_argument("--max-panels-per-ch", type=float, default=13.0, help="Max story panels per chapter in --strict mode (default 13.0)")
    parser.add_argument("--min-words-per-ch", type=float, default=130.0, help="Min story words per chapter in --strict mode (default 130.0)")
    parser.add_argument("--max-words-per-ch", type=float, default=210.0, help="Max story words per chapter in --strict mode (default 210.0)")
    parser.add_argument("--max-drift", type=float, default=0.18, help="Max allowed relative drift vs sibling chunks median (default 0.18 = ±18%%; 0 to disable)")
    args = parser.parse_args()
    compile_script_md(
        pathlib.Path(args.script_md),
        pathlib.Path(args.output),
        strict_words=args.strict,
        max_words_per_panel=args.max_words,
        explicit_chapters=args.chapters,
        require_chapters=args.require_chapters,
        min_panels_per_ch=args.min_panels_per_ch,
        max_panels_per_ch=args.max_panels_per_ch,
        min_words_per_ch=args.min_words_per_ch,
        max_words_per_ch=args.max_words_per_ch,
        max_sibling_drift=args.max_drift,
    )


if __name__ == "__main__":
    main()

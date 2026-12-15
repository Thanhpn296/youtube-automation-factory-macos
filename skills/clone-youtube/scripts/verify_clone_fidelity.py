"""Phase 7 (clone-youtube v3.0): 10-Axis Quantitative Dual-Skill (Scriptwriter + Studio) Clone Fidelity Verifier.

Evaluates BOTH the certified spoken script (`--script-audit-json`) AND the rendered calibration video (`--clone`)
against the Competitor Reference (`--orig`) across 10 quantitative axes (/100 points):
  1. Format, Resolution, Orientation & FPS Match (8 pts)
  2. Visual Beat Pacing & Anti-Static-Hold Match (15 pts)
  3. Visual Creation & Source Method Match — B-Roll vs Drawn Flat/Neo-Brutalist Cards Share (14 pts)
  4. Transition & Hardsub Grammar Match — Cut / Flash / Wipe + Hardsub ON/OFF Parity (8 pts)
  5. Surface Color, Luminance & Saturation Match (10 pts)
  6. Voice Pitch (F0 Archetype) & Speech Activity Ratio Match (10 pts)
  7. Micro-Pause Timing (Sentence Pause Rhythm) Match (7 pts)
  8. Broadcast Loudness (LUFS) & BGM Strategy (ON vs 0% BGM) Match (8 pts)
  9. Companion `<slug>-scriptwriter` 10-Axis Spoken-Script Audit Score (10 pts)
 10. Companion `<slug>-studio` 8-Layer Zero-Spoiler & Content Hard Gate (10 pts)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from env_resolver import resolve_toolchain
from forensic_probe import probe_single_video


def _load_font(size: int, bold: bool = False):
    candidates = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    )
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _ratio_score(orig_v: float | None, clone_v: float | None, max_pts: float, tol_rel: float = 0.16) -> float:
    if orig_v is None or clone_v is None or orig_v <= 0:
        return round(max_pts * 0.80, 2)
    rel_err = abs(clone_v - orig_v) / max(1e-6, orig_v)
    if rel_err <= tol_rel:
        return max_pts
    penalty = min(1.0, (rel_err - tol_rel) / max(0.22, tol_rel * 2.5))
    return round(max(0.0, max_pts * (1.0 - penalty)), 2)


def score_fidelity(
    orig_rep: dict,
    clone_rep: dict,
    audit_passed: bool = True,
    script_audit_score: float | None = None,
    script_audit_passed: bool = True,
) -> dict:
    axes, prescriptions = [], []

    # 1. Format & FPS (8 pts)
    om, cm = orig_rep["media_info"], clone_rep["media_info"]
    fmt_pts = 8.0 if (om["orientation"] == cm["orientation"] and abs(om["fps"] - cm["fps"]) <= 1.5) else 2.5
    if om["width"] != cm["width"] or om["height"] != cm["height"]:
        fmt_pts = max(0.0, fmt_pts - 2.0)
        prescriptions.append(f"Chỉnh kích thước xuất hình về đúng {om['width']}x{om['height']} @ {round(om['fps'])}fps.")
    axes.append({"axis": "Format & FPS", "score": fmt_pts, "max": 8.0, "orig": f"{om['width']}x{om['height']}@{om['fps']}", "clone": f"{cm['width']}x{cm['height']}@{cm['fps']}"})

    # 2. Visual Beat Pacing (15 pts — clamps ultra-fast <0.9s karaoke micro-flicker floor so Speak-To-Reveal cards stay legible)
    ob_raw = orig_rep["visual_forensics"]["pacing_by_zone"]["full_video_visual_beats"]["median_sec"]
    cb_raw = clone_rep["visual_forensics"]["pacing_by_zone"]["full_video_visual_beats"]["median_sec"]
    ob_eff = max(0.90, float(ob_raw or 2.0))
    cb_eff = max(0.90, float(cb_raw or 2.0))
    pace_pts = _ratio_score(ob_eff, cb_eff, 15.0, tol_rel=0.28)
    if pace_pts < 11.5:
        direction = "tách thêm sub-beats / bật thẻ dày hơn" if cb_eff > ob_eff else "giãn bớt nhịp cắt"
        prescriptions.append(f"Nhịp hình đang là {cb_raw}s/nhịp so với kênh gốc {ob_raw}s/nhịp -> cần {direction}.")
    axes.append({"axis": "Visual Pacing", "score": pace_pts, "max": 15.0, "orig": ob_raw, "clone": cb_raw})

    # 3. Visual Creation & Source Method Match — B-Roll vs Drawn Flat/Code Cards (14 pts)
    osrc_d = orig_rep["visual_forensics"]["source_mix_dna"]
    csrc_d = clone_rep["visual_forensics"]["source_mix_dna"]
    o_broll, c_broll = osrc_d["video_broll_share"], csrc_d["video_broll_share"]
    o_flat, c_flat = osrc_d.get("flat_drawn_frame_share", 0.0), csrc_d.get("flat_drawn_frame_share", 0.0)
    broll_gap = abs(o_broll - c_broll)
    flat_gap = abs(o_flat - c_flat)
    src_pts = round(
        max(0.0, 8.0 * (1.0 - max(0.0, broll_gap - 0.16) / 0.50))
        + max(0.0, 6.0 * (1.0 - max(0.0, flat_gap - 0.20) / 0.55)),
        2,
    )
    if o_broll >= 0.20 and c_broll + 0.16 < o_broll:
        prescriptions.append(f"Kênh gốc dùng {o_broll:.0%} Video B-Roll nhưng bản clone mới đạt {c_broll:.0%} -> chạy `research_videos.py` + `harvest_sources.py` bổ sung B-roll thật!")
    if o_flat >= 0.45 and c_flat + 0.20 < o_flat:
        prescriptions.append(f"Kênh gốc vẽ đồ họa phẳng/thẻ UI ở {o_flat:.0%} thời lượng nhưng bản clone mới đạt {c_flat:.0%} -> dùng `brutalistCard` / `codeCanvasDiagram` / `prepare_canvas_assets.py`!")
    axes.append({
        "axis": "Method (Draw vs B-Roll)",
        "score": src_pts,
        "max": 14.0,
        "orig": f"broll={o_broll:.0%},drawn={o_flat:.0%}",
        "clone": f"broll={c_broll:.0%},drawn={c_flat:.0%}",
    })

    # 4. Transition & Hardsub Grammar (8 pts)
    ot_d = orig_rep["visual_forensics"]["transition_mix"]
    ct_d = clone_rep["visual_forensics"]["transition_mix"]
    o_fx = ot_d["flash_share"] + ot_d.get("wipe_share", 0.0)
    c_fx = ct_d["flash_share"] + ct_d.get("wipe_share", 0.0)
    # Small-sample tolerance when short-form clips only have 1-4 scene transitions
    n_trans = min(
        orig_rep["visual_forensics"]["event_counts"]["hard_cuts"] + orig_rep["visual_forensics"]["event_counts"].get("wipe_transitions", 0) + orig_rep["visual_forensics"]["event_counts"]["flash_transitions"],
        clone_rep["visual_forensics"]["event_counts"]["hard_cuts"] + clone_rep["visual_forensics"]["event_counts"].get("wipe_transitions", 0) + clone_rep["visual_forensics"]["event_counts"]["flash_transitions"],
    )
    tol_fx = 0.32 if n_trans <= 4 else 0.15
    tr_pts = round(max(0.0, 5.0 * (1.0 - max(0.0, abs(o_fx - c_fx) - tol_fx) / 0.55)), 2)
    o_hs = bool(orig_rep["visual_forensics"]["onscreen_ocr_dna"].get("hardsub_detected", False))
    c_hs = bool(clone_rep["visual_forensics"]["onscreen_ocr_dna"].get("hardsub_detected", False))
    hs_pts = 3.0 if (o_hs == c_hs) else 1.0
    if o_hs != c_hs:
        prescriptions.append(f"Khác biệt phụ đề đáy (`hardsub`): kênh gốc={o_hs}, bản clone={c_hs} -> đồng bộ `design_tokens.hardsub_enabled`.")
    axes.append({"axis": "Transition & Hardsub", "score": round(tr_pts + hs_pts, 2), "max": 8.0, "orig": f"fx={o_fx:.2f},sub={o_hs}", "clone": f"fx={c_fx:.2f},sub={c_hs}"})

    # 5. Color & Surface (10 pts)
    oc, cc = orig_rep["visual_forensics"]["color_and_surface"], clone_rep["visual_forensics"]["color_and_surface"]
    luma_diff = abs(oc["mean_luma_0_255"] - cc["mean_luma_0_255"])
    sat_diff = abs(oc["mean_saturation_0_255"] - cc["mean_saturation_0_255"])
    col_pts = round(max(0.0, 10.0 - max(0.0, luma_diff - 18.0) * 0.10 - max(0.0, sat_diff - 20.0) * 0.07), 2)
    axes.append({"axis": "Color & Surface", "score": col_pts, "max": 10.0, "orig": f"L={oc['mean_luma_0_255']}", "clone": f"L={cc['mean_luma_0_255']}"})

    # 6. Voice Pitch & Activity (10 pts)
    oa, ca = orig_rep["audio_forensics"]["voice_dna"], clone_rep["audio_forensics"]["voice_dna"]
    f0_pts = _ratio_score(oa["pitch"]["median_hz"], ca["pitch"]["median_hz"], 6.0, tol_rel=0.22)
    sp_pts = _ratio_score(oa["speech_activity_ratio"], ca["speech_activity_ratio"], 4.0, tol_rel=0.15)
    axes.append({"axis": "Voice F0 & Ratio", "score": round(f0_pts + sp_pts, 2), "max": 10.0, "orig": oa["pitch"]["median_hz"], "clone": ca["pitch"]["median_hz"]})

    # 7. Sentence Micro-Pause (7 pts)
    op = oa["pause_architecture"]["sentence_pause_median_sec"]
    cp = ca["pause_architecture"]["sentence_pause_median_sec"]
    p_pts = round(max(0.0, 7.0 * (1.0 - max(0.0, abs(op - cp) - 0.05) / 0.22)), 2)
    axes.append({"axis": "Micro-Pause", "score": p_pts, "max": 7.0, "orig": op, "clone": cp})

    # 8. Broadcast LUFS & BGM Strategy (8 pts)
    ol = orig_rep["audio_forensics"]["loudness"]["integrated_lufs"]
    cl = clone_rep["audio_forensics"]["loudness"]["integrated_lufs"]
    obgm = orig_rep["audio_forensics"]["bgm_and_ducking_dna"]["has_bgm"]
    cbgm = clone_rep["audio_forensics"]["bgm_and_ducking_dna"]["has_bgm"]
    l_pts = 5.0 if (ol is None or cl is None or abs(ol - cl) <= 1.8) else max(1.0, 5.0 - abs(ol - cl) * 1.0)
    b_pts = 3.0 if (obgm == cbgm) else 0.0
    axes.append({"axis": "LUFS & BGM", "score": round(l_pts + b_pts, 2), "max": 8.0, "orig": f"{ol}LUFS,bgm={obgm}", "clone": f"{cl}LUFS,bgm={cbgm}"})

    # 9. Scriptwriter Skill 10-Axis Gate (10 pts)
    if script_audit_score is not None:
        sw_pts = round((max(0.0, min(100.0, script_audit_score)) / 100.0) * 10.0, 2) if script_audit_passed else round(min(4.0, script_audit_score / 25.0), 2)
    else:
        sw_pts = 8.5 if script_audit_passed else 0.0
    if not script_audit_passed:
        prescriptions.append("Chạy `<slug>-scriptwriter/scripts/audit_spoken_script.py` và sửa tới khi đạt >= 90/100, 0 Errors!")
    axes.append({"axis": "Scriptwriter Gate", "score": sw_pts, "max": 10.0, "orig": ">=90/100", "clone": f"{script_audit_score}/100" if script_audit_score is not None else "PASS"})

    # 10. Studio 8-Layer Hard Gate (10 pts)
    gate_pts = 10.0 if audit_passed else 0.0
    if not audit_passed:
        prescriptions.append("BẮT BUỘC sửa sạch lỗi trong `<slug>-studio/scripts/audit_and_validate.py` (Zero-Spoiler, khóa nguyên văn, khung mặt Vision)!")
    axes.append({"axis": "Studio 8-Layer Gate", "score": gate_pts, "max": 10.0, "orig": "PASS", "clone": "PASS" if audit_passed else "FAIL"})

    total = round(sum(a["score"] for a in axes), 1)
    verdict = "CERTIFIED_PRODUCTION_READY" if (total >= 85.0 and audit_passed and script_audit_passed) else "NEEDS_CALIBRATION_TUNING"
    return {"total_score_100": total, "verdict": verdict, "axes": axes, "tuning_prescriptions": prescriptions}


def render_side_by_side_board(orig_mp4: Path, clone_mp4: Path, scorecard: dict, out_jpg: Path, rows: int = 6) -> None:
    def _grab_frames(mp4: Path, n: int):
        cap = cv2.VideoCapture(str(mp4))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
        dur = total / max(1.0, fps)
        ts = np.linspace(min(0.8, dur * 0.05), max(0.9, dur * 0.92), n)
        out = []
        for t in ts:
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(total - 1, int(round(t * fps))))
            ok, bgr = cap.read()
            if ok:
                out.append((float(t), Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))))
        cap.release()
        return out

    o_frames = _grab_frames(orig_mp4, rows)
    c_frames = _grab_frames(clone_mp4, rows)
    n_rows = min(len(o_frames), len(c_frames))
    is_vert = bool(o_frames and o_frames[0][1].height > o_frames[0][1].width)

    cw, ch = (420, 746) if is_vert else (760, 428)
    header_h = 160
    board_w = max(1160, cw * 2 + 48)
    board = Image.new("RGB", (board_w, header_h + n_rows * (ch + 14) + 20), (13, 14, 19))
    draw = ImageDraw.Draw(board)
    f_title = _load_font(25, bold=True)
    f_sub = _load_font(17, bold=True)
    f_small = _load_font(14, bold=False)

    score = scorecard["total_score_100"]
    badge_col = (46, 204, 113) if score >= 85 else (255, 180, 0)
    draw.text((24, 18), f"CLONE-YOUTUBE v3.0 DUAL-SKILL FIDELITY EXAM: {score}/100  [{scorecard['verdict']}]", fill=badge_col, font=f_title)
    draw.text((24, 58), "  |  ".join(f"{a['axis']}: {a['score']}/{int(a['max'])}" for a in scorecard["axes"][:5]), fill=(225, 230, 240), font=f_small)
    draw.text((24, 82), "  |  ".join(f"{a['axis']}: {a['score']}/{int(a['max'])}" for a in scorecard["axes"][5:]), fill=(225, 230, 240), font=f_small)

    x_left = (board_w - (cw * 2 + 24)) // 2
    x_right = x_left + cw + 24
    draw.text((x_left, 120), f"LEFT: REFERENCE ORIGINAL ({orig_mp4.name})", fill=(255, 214, 10), font=f_sub)
    draw.text((x_right, 120), f"RIGHT: DUAL-SKILL CLONE ({clone_mp4.name})", fill=(80, 220, 255), font=f_sub)

    for i in range(n_rows):
        ot, oim = o_frames[i]
        ct, cim = c_frames[i]
        y = header_h + i * (ch + 14)
        board.paste(oim.resize((cw, ch), Image.LANCZOS), (x_left, y))
        board.paste(cim.resize((cw, ch), Image.LANCZOS), (x_right, y))
        draw.rectangle([x_left + 8, y + 8, x_left + 150, y + 36], fill=(0, 0, 0))
        draw.text((x_left + 14, y + 12), f"REF @ {ot:.1f}s", fill=(255, 214, 10), font=f_small)
        draw.rectangle([x_right + 8, y + 8, x_right + 162, y + 36], fill=(0, 0, 0))
        draw.text((x_right + 14, y + 12), f"CLONE @ {ct:.1f}s", fill=(80, 220, 255), font=f_small)

    board.save(out_jpg, quality=90)


def main() -> None:
    ap = argparse.ArgumentParser(description="Phase 7 (clone-youtube v3.0): 10-Axis Dual-Skill Clone Fidelity Verifier.")
    ap.add_argument("--orig", required=True)
    ap.add_argument("--clone", required=True)
    ap.add_argument("--audit-json", help="Path to <slug>-studio project qc/audit_status.json")
    ap.add_argument("--script-audit-json", help="Optional JSON report from <slug>-scriptwriter/scripts/audit_spoken_script.py --json")
    ap.add_argument("-o", "--out-dir")
    args = ap.parse_args()

    tc = resolve_toolchain()
    orig_p = Path(args.orig).resolve()
    clone_p = Path(args.clone).resolve()
    out_dir = Path(args.out_dir).resolve() if args.out_dir else clone_p.parent / "fidelity_exam"
    out_dir.mkdir(parents=True, exist_ok=True)

    orig_rep = probe_single_video(orig_p, out_dir / "probe_orig", tc, max_sheets=2, skip_rea_decompose=True, fast_stems=True)
    clone_rep = probe_single_video(clone_p, out_dir / "probe_clone", tc, max_sheets=2, skip_rea_decompose=True, fast_stems=True)

    audit_ok = True
    if args.audit_json and os.path.exists(args.audit_json):
        audit_ok = bool(json.loads(Path(args.audit_json).read_text(encoding="utf-8")).get("passed", False))

    sw_score, sw_ok = None, True
    if args.script_audit_json and os.path.exists(args.script_audit_json):
        sw_data = json.loads(Path(args.script_audit_json).read_text(encoding="utf-8"))
        sw_score = float(sw_data.get("score") or 0.0)
        sw_ok = bool(sw_data.get("passed", False))

    scorecard = score_fidelity(orig_rep, clone_rep, audit_passed=audit_ok, script_audit_score=sw_score, script_audit_passed=sw_ok)
    board_jpg = out_dir / "calibration_vs_competitor.jpg"
    render_side_by_side_board(orig_p, clone_p, scorecard, board_jpg)
    scorecard["comparison_board_jpg"] = str(board_jpg)

    (out_dir / "fidelity_report.json").write_text(json.dumps(scorecard, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== CLONE-YOUTUBE v3.0 DUAL-SKILL FIDELITY SCORE: {scorecard['total_score_100']}/100 [{scorecard['verdict']}] ===", flush=True)
    for rx in scorecard["tuning_prescriptions"]:
        print(f"  -> {rx}", flush=True)
    print(f"  Board saved -> {board_jpg}", flush=True)
    if scorecard["total_score_100"] < 85.0 or not audit_ok or not sw_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()

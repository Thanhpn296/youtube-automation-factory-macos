"""10-Axis / 100-Point Quantitative Spoken-Script Hard Auditor for "Võ Lâm Lăn Lóc" (`volamlanloc-scriptwriter`)."""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

STAGE_DIRECTION_PATTERNS = [
    (r"\[\s*(?:cảnh|scene|shot|b-roll|broll|cut|wipe|sfx|âm\s*thanh|tiếng|hình\s*ảnh|màn\s*hình|chèn|slide|zoom|nhạc)[^\]]*\]", "thẻ chỉ dẫn cảnh/âm thanh trong ngoặc vuông"),
    (r"(?:^|\n)\s*(?:cảnh|scene|shot)\s*\d+\s*[:\-–]", "tiêu đề đánh số Cảnh/Scene của kịch bản dựng"),
    (r"(?:^|\n)\s*(?:hình\s*ảnh|visual|b-roll|âm\s*thanh|sfx)\s*:", "cột chỉ dẫn Hình ảnh/Âm thanh"),
]

FORBIDDEN_CLICHES = [
    "tại hạ",
    "chư vị bằng hữu",
    "chư vị huynh đệ",
    "bổn tọa",
    "các sếp",
    "các bro",
    "xin chào quý vị và các bạn",
    "kính chào quý vị",
    "chào mừng các bạn đã quay trở lại",
    "trong kỷ nguyên bùng nổ",
    "đóng vai trò vô cùng quan trọng",
    "như chúng ta đã biết",
    "tóm lại có thể khẳng định rằng",
]

BANNED_HASHTAGS = re.compile(r"#(?:fyp|fypシ|viral|viralvideo|viralvideos|foryou|foryoupage)\b", re.IGNORECASE)

HUMOR_AND_BRIDGE_PATTERNS = [
    r"\bvậy\s+mà\b", r"\bthế\s+mà\b", r"\bthế\s+là\b", r"\blúc\s+này\b",
    r"\bđúng\s+kiểu\b", r"\bđúng\s+chuẩn\b", r"\bngười\s+chơi\s+hệ\b", r"\bkhông\s+phải\s+dạng\s+vừa\b",
    r"\bnghịch\s+lý\b", r"\btrớ\s+trêu\b", r"\bnghe\s+thì\b", r"\btức\s+là\b",
    r"\bđúng\s+lúc\s+đó\b", r"\bchưa\s+kịp\b", r"\bnhưng\s+đời\b", r"\btỉnh\s+bơ\b",
    r"\bnói\s+dối\s+như\s+cuội\b", r"\bcòn\s+nhanh\s+hơn\b", r"\bngoài\s+đời\s+thật\b",
]

WUXIA_FIDELITY_PATTERNS = [
    r"\bkim\s+dung\b", r"\btam\s+quốc\b", r"\bla\s+quán\s+trung\b", r"\btrần\s+thọ\b",
    r"\btiểu\s+thuyết\b", r"\bnguyên\s+tác\b", r"\bchính\s+sử\b",
    r"\blệch\s+so\s+với\s+sử\b", r"\bngoài\s+sử\b", r"\bkhác\s+(?:với\s+)?(?:phim|truyện|sử)\b", r"\bbản\s+phim\b",
    r"\bgiang\s+hồ\b", r"\bvõ\s+lâm\b", r"\bvõ\s+công\b", r"\bchiến\s+thần\b", r"\bchư\s+hầu\b",
    r"\bchưởng\b", r"\bkiếm\b", r"\bđao\b", r"\bthương\b", r"\bkích\b", r"\bmâu\b", r"\bxích\s+thố\b",
    r"\bbang\s+chủ\b", r"\bchưởng\s+môn\b", r"\btriều\s+đình\b", r"\bthừa\s+tướng\b", r"\bthái\s+sư\b",
    r"\bnhà\s+(?:hán|tống|thanh|minh|nguyên|liêu|kim|thục|ngụy|ngô)\b", r"\bnăm\s+\d{3,4}\b",
]


def split_sections(raw: str) -> dict[str, str]:
    if not re.search(r"^#{1,3}\s+", raw, flags=re.MULTILINE):
        return {"spoken": raw.strip(), "caption": "", "cover": "", "dossier": ""}
    secs: dict[str, list[str]] = {"spoken": [], "caption": [], "cover": [], "dossier": []}
    cur = None
    for ln in raw.splitlines():
        s = ln.strip()
        hm = re.match(r"^#{1,3}\s+(.+)$", s)
        if hm:
            tl = hm.group(1).lower()
            if any(k in tl for k in ("kịch bản nói", "lời đọc", "lời bình", "spoken", "voiceover")):
                cur = "spoken"
            elif any(k in tl for k in ("caption", "bài đăng", "mô tả")):
                cur = "caption"
            elif any(k in tl for k in ("chữ bìa", "cover", "thumbnail", "hook đề xuất", "tiêu đề")):
                cur = "cover"
            elif any(k in tl for k in ("hồ sơ", "nguồn", "phiên âm", "đồng bộ nhân vật", "pronunciation", "dossier")):
                cur = "dossier"
            continue
        if s.startswith("---"):
            continue
        if cur in secs:
            secs[cur].append(ln)
    spoken = "\n".join(re.sub(r"^>\s?", "", x) for x in secs["spoken"]).strip()
    if not spoken:
        spoken = "\n".join(ln for ln in raw.splitlines() if not ln.strip().startswith("#")).strip()
    return {
        "spoken": spoken,
        "caption": "\n".join(secs["caption"]).strip(),
        "cover": "\n".join(secs["cover"]).strip(),
        "dossier": "\n".join(secs["dossier"]).strip(),
    }


def audit_script(raw_text: str, prof: dict, archetype: str = "auto", min_words_override: int = 0) -> dict:
    parts = split_sections(raw_text)
    spoken = parts["spoken"]
    caption = parts["caption"]
    low = spoken.lower()
    errors, advisories = [], []
    breakdown: dict[str, int] = {}

    # 1. Pure Spoken Cleanliness (10 pts)
    leaks = []
    for pat, desc in STAGE_DIRECTION_PATTERNS:
        m = re.search(pat, spoken, flags=re.IGNORECASE)
        if m:
            leaks.append(f"{desc}: '{m.group(0).strip()}'")
    if leaks:
        breakdown["1_pure_spoken_cleanliness"] = 0
        for lk in leaks:
            errors.append(f"[STAGE_DIRECTION_LEAK] Phát hiện chỉ dẫn dựng hình trong lời đọc ({lk}).")
    else:
        breakdown["1_pure_spoken_cleanliness"] = 10

    # 2. Anti-Cliche & Wuxia Persona Gate (10 pts)
    bad_hits = [p for p in FORBIDDEN_CLICHES if re.search(rf"\b{re.escape(p)}\b", low)]
    if bad_hits:
        breakdown["2_anti_cliche_persona"] = max(0, 10 - 5 * len(bad_hits))
        for bh in bad_hits:
            errors.append(f"[FORBIDDEN_PERSONA_CLICHE] Cụm từ cấm '{bh}' phá vỡ giọng kể hiện đại 'mình - bạn' của Võ Lâm Lăn Lóc!")
    else:
        breakdown["2_anti_cliche_persona"] = 10

    # 3. Archetype Word-Count & Timing @ 240 SPM (10 pts)
    words = re.findall(r"[0-9A-Za-zÀ-ỹ]+(?:[.,:/][0-9A-Za-zÀ-ỹ]+)*", spoken)
    wc = len(words)
    spm = float(prof.get("target_syllables_per_min") or 240.0)
    est_sec = round((wc / spm) * 60.0, 1)
    archs = {a["id"]: a for a in (prof.get("discovered_archetypes") or [])}
    if min_words_override > 0:
        lo_w, hi_w = min_words_override, int(min_words_override * 2.5)
    elif archetype in archs:
        lo_w, hi_w = int(archs[archetype]["min_words"]), int(archs[archetype]["max_words"])
    else:
        lo_w, hi_w = 340, 12800

    if lo_w <= wc <= hi_w:
        breakdown["3_archetype_length_timing"] = 10
    elif int(lo_w * 0.8) <= wc <= int(hi_w * 1.2):
        breakdown["3_archetype_length_timing"] = 7
        advisories.append(f"[WORD_RANGE_DRIFT] Kịch bản dài {wc} từ (~{est_sec}s); dải chuẩn của khuôn mẫu '{archetype}' là {lo_w}–{hi_w} từ.")
    else:
        breakdown["3_archetype_length_timing"] = 3
        errors.append(f"[WORD_COUNT_MISMATCH] Kịch bản dài {wc} từ (~{est_sec}s) lệch xa dải chuẩn ({lo_w}–{hi_w} từ).")

    # 4. Opening Hook & Signature Võ Lâm Lăn Lóc Entry Bridge (10 pts)
    open_slice = " ".join(words[: min(wc, 175)]).lower()
    has_contrast = any(k in open_slice for k in ("vậy mà", "thế mà", "không biết", "đáng sợ", "tiêu chí", "đứng một mình", "không có lấy", "nghịch lý", "vì sao", "?"))
    has_bridge = any(k in open_slice for k in ("vào chuyện luôn", "bắt đầu thôi", "lùi lại từ đầu", "hôm nay mình", "đếm ngược từ"))
    breakdown["4_cold_open_and_bridge"] = 10 if (has_contrast and has_bridge) else (7 if (has_contrast or has_bridge) else 4)
    if breakdown["4_cold_open_and_bridge"] < 10:
        advisories.append("[COLD_OPEN_BRIDGE] Mở đầu cần có nghịch lý/khoảnh khắc đóng băng + câu chuyển thương hiệu ('Rồi, vào chuyện luôn.' / 'Bắt đầu thôi.').")

    # 5. 240-SPM Breathing Sentence Cadence (12 pts)
    sents = [s.strip() for s in re.split(r"[.!?…]+|\n+", spoken) if len(s.strip().split()) >= 2]
    sent_lens = [len(s.split()) for s in sents]
    med_len = round(statistics.median(sent_lens), 1) if sent_lens else 0.0
    max_len = max(sent_lens) if sent_lens else 0
    short_share = round(sum(1 for x in sent_lens if 2 <= x <= 12) / max(1, len(sent_lens)), 3)
    if max_len > 42:
        breakdown["5_sentence_cadence"] = 4
        errors.append(f"[SENTENCE_TOO_LONG] Có câu dài {max_len} từ (> 42 từ) khiến TTS hụt hơi và lệch nhịp câu 17 từ của Võ Lâm Lăn Lóc.")
    elif 12.5 <= med_len <= 21.5 and max_len <= 35 and short_share >= 0.08:
        breakdown["5_sentence_cadence"] = 12
    elif 11.0 <= med_len <= 24.0 and max_len <= 38:
        breakdown["5_sentence_cadence"] = 9
        advisories.append(f"[CADENCE_TUNE] Trung vị câu hiện tại {med_len} từ (chuẩn kênh 17.0 từ, max {max_len} từ, câu ngắn {short_share*100:.1f}%).")
    else:
        breakdown["5_sentence_cadence"] = 6

    # 6. Original-Novel & Historical Fidelity Anchors (10 pts)
    fid_hits = sum(len(re.findall(p, low)) for p in WUXIA_FIDELITY_PATTERNS)
    min_fid = max(4, wc // 110)
    breakdown["6_novel_historical_fidelity"] = 10 if fid_hits >= min_fid else (7 if fid_hits >= max(2, min_fid // 2) else 4)

    # 7. Deadpan Modern Humor & Causal Story Bridges (10 pts)
    hum_hits = sum(len(re.findall(p, low)) for p in HUMOR_AND_BRIDGE_PATTERNS)
    min_hum = max(3, wc // 130)
    breakdown["7_deadpan_humor_and_bridges"] = 10 if hum_hits >= min_hum else (7 if hum_hits >= max(2, min_hum // 2) else 4)
    if breakdown["7_deadpan_humor_and_bridges"] < 10:
        advisories.append("[DEADPAN_HUMOR] Tăng thêm các câu bình tỉnh bơ hiện đại ('vậy mà', 'đúng kiểu', 'người chơi hệ', 'tức là') đúng chất Võ Lâm Lăn Lóc.")

    # 8. Uniform 1.00 : 1.00 : 1.00 Three-Part Pacing Balance (8 pts)
    if len(sents) >= 9:
        k = len(sents) // 3
        w1 = sum(sent_lens[:k])
        w2 = sum(sent_lens[k:2*k])
        w3 = sum(sent_lens[2*k:])
        avg_third = max(1.0, (w1 + w2 + w3) / 3.0)
        r3 = w3 / avg_third
        if 0.78 <= r3 <= 1.25:
            breakdown["8_uniform_three_part_pacing"] = 8
        else:
            breakdown["8_uniform_three_part_pacing"] = 5
            advisories.append(f"[PACING_IMBALANCE] Mật độ phần cuối đang bằng {r3:.2f}x trung bình (chuẩn Võ Lâm Lăn Lóc là 1.00:1.00:1.00, không tóm lướt đoạn kết).")
    else:
        breakdown["8_uniform_three_part_pacing"] = 8

    # 9. 'Mình - Bạn' Narrator Lock & Character Spelling Sync (10 pts)
    minh_cnt = len(re.findall(r"\bmình\b", low))
    ban_cnt = len(re.findall(r"\bbạn\b", low))
    canon_p = SKILL_DIR / "references" / "canonical_wuxia_characters.json"
    drift_hits = []
    if canon_p.exists():
        cdb = json.loads(canon_p.read_text(encoding="utf-8"))
        for wrong, right in cdb.get("canonical_spelling_corrections", {}).items():
            if re.search(rf"\b{re.escape(wrong)}\b", spoken):
                drift_hits.append(f"'{wrong}' -> chuẩn là '{right}'")
    if drift_hits:
        breakdown["9_persona_and_char_name_sync"] = 4
        for dh in drift_hits:
            errors.append(f"[CHARACTER_NAME_DRIFT] Lệch chính tả tên riêng nhân vật/tác phẩm: {dh}.")
    elif minh_cnt >= 2 and ban_cnt >= 1:
        breakdown["9_persona_and_char_name_sync"] = 10
    else:
        breakdown["9_persona_and_char_name_sync"] = 6
        advisories.append("[PERSONA_LOCK] Bắt buộc xưng 'mình' và trò chuyện trực tiếp với 'bạn' đúng giọng kể Võ Lâm Lăn Lóc.")

    # 10. Signature Debate CTA + Lingering Reflection + Clean Caption (10 pts)
    close_slice = " ".join(words[max(0, wc - 140):]).lower()
    has_debate_q = ("bình luận" in close_slice) and ("?" in raw_text[-650:] or "ai " in close_slice or "bậc nào" in close_slice or "chọn " in close_slice)
    has_reflection = any(k in close_slice for k in ("riêng mình", "còn mình", "nhìn lại cả danh sách", "quy luật", "có những anh hùng", "có lẽ"))
    if BANNED_HASHTAGS.search(caption) or BANNED_HASHTAGS.search(spoken):
        breakdown["10_debate_cta_and_aftertaste"] = 0
        errors.append("[BANNED_HASHTAG] Cấm tuyệt đối dùng #fyp, #viral trong kịch bản hoặc caption!")
    elif has_debate_q and has_reflection:
        breakdown["10_debate_cta_and_aftertaste"] = 10
    elif has_debate_q or has_reflection:
        breakdown["10_debate_cta_and_aftertaste"] = 7
        advisories.append("[OUTRO_SIGNATURE] Kết bài cần đủ bộ đôi: 1 câu hỏi tranh luận ('... Bình luận cho mình biết nhé.') + 1 suy ngẫm lắng đọng ('Riêng mình thì...' / 'Còn mình thì...').")
    else:
        breakdown["10_debate_cta_and_aftertaste"] = 4
        advisories.append("[MISSING_DEBATE_CTA] Thiếu câu hỏi tranh luận mở mời khán giả bình luận ở cuối bài.")

    total = sum(breakdown.values())
    passed = (total >= 90) and (len(errors) == 0)
    return {
        "passed": passed,
        "status": "PASS [CERTIFIED_SPOKEN_SCRIPT]" if passed else "FAIL [REVISION_REQUIRED]",
        "score": total,
        "max_score": 100,
        "word_count": wc,
        "estimated_duration_sec_at_240spm": est_sec,
        "sentence_count": len(sents),
        "median_sentence_words": med_len,
        "max_sentence_words": max_len,
        "short_punchline_share": short_share,
        "breakdown": breakdown,
        "errors": errors,
        "advisories": advisories,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="10-Axis Spoken-Script Hard Auditor for Võ Lâm Lăn Lóc")
    ap.add_argument("script_path", help="Path to spoken_script.md")
    ap.add_argument("--archetype", default="auto", help="Archetype ID or 'auto'")
    ap.add_argument("--min-words", type=int, default=0, help="Optional min word override")
    args = ap.parse_args()

    sp = Path(args.script_path).resolve()
    prof = json.loads((SKILL_DIR / "channel_script_profile.json").read_text(encoding="utf-8"))
    rep = audit_script(sp.read_text(encoding="utf-8"), prof, archetype=args.archetype, min_words_override=args.min_words)
    out_rep = sp.parent / "script_audit_report.json"
    out_rep.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if not rep["status"].startswith("PASS"):
        sys.exit(1)


if __name__ == "__main__":
    main()

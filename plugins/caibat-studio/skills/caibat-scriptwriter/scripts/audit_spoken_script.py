"""Quantitative Spoken-Script Auditor for `caibat-scriptwriter` (100-Point @caibat5.0 DNA Gate).

Audits a pure spoken Vietnamese YouTube script (.md or .txt) against 10 structural & linguistic
dimensions calibrated from 34,450 words of 11 verbatim @caibat5.0 transcripts:
  1. Pure Spoken Format Gate (HARD ERROR if visual/camera/SFX stage tags leak into speech)
  2. Anti-AI / Anti-Textbook Tone Gate (HARD ERROR if stiff broadcast/AI essay clichés appear)
  3. Length & Spoken Read Time (target 2,200-3,800 words ~ 9-15.5 mins @ 245 wpm; configurable)
  4. 5-Beat Cold-Open Ritual (paradox/quote/skit + central question + invite + launch cue)
  5. Hard Fact & Chronology Density (numbers/min + historical year milestones)
  6. Human-Scale Number Translation ('tức là', per-100đ, per-day, per-customer, months of salary)
  7. Domino Cliffhanger Bridges & Spoken Chapter Signposts
  8. Audience Address Rotation & Anti-Robotic Repetition ('tôi' + mix of các sếp/các bro/anh em/các ông/các bạn)
  9. Oral Cadence, Short Punch Lines (4-10 words) & Fair Two-Sided Nuance
 10. Signature @caibat5.0 Outro (personal audience question + comment CTA + bye bye sign-off)

Usage:
  python audit_spoken_script.py <script_file.md|.txt> [--min-words 2200] [--json]
"""
import argparse
import json
import os
import re
import sys

STAGE_DIRECTION_PATTERNS = [
    (r"\[\s*(?:cảnh|scene|shot|b-roll|broll|cut\s*to|sfx|âm\s*thanh|hình\s*ảnh|slide|biểu\s*đồ|chèn\s*clip|màn\s*hình)[^\]]*\]", "bracketed visual/SFX stage direction"),
    (r"(?:^|\n)\s*(?:scene|cảnh|shot)\s*\d+\s*[:\-]", "numbered scene camera heading"),
    (r"(?:^|\n)\s*(?:hình\s*ảnh|visual|video\s*minh\s*họa|b-roll)\s*:", "two-column AV script visual cue"),
]

FORBIDDEN_AI_PHRASES = [
    "quý vị và các bạn",
    "kính chào quý vị",
    "chúng ta có thể dễ dàng nhận thấy",
    "chúng ta có thể thấy rằng",
    "đóng vai trò vô cùng quan trọng",
    "đóng vai trò then chốt",
    "trong bối cảnh hội nhập",
    "bức tranh đa sắc màu",
    "như đã trình bày ở trên",
    "tóm lại có thể khẳng định rằng",
    "bài học rút ra ở đây là thứ nhất",
    "xin trân trọng cảm ơn",
]

HUMAN_SCALE_PATTERNS = [
    r"\btức\s+là\b",
    r"\bđồng\s+nghĩa\s+với\b",
    r"\btương\s+đương\b",
    r"\b100\s*đồng\b|\bmột\s+trăm\s+đồng\b",
    r"\bbán\s+(?:một|1)\s+đồng\b|\bthu\s+(?:1\.000|1000|100)\s*đồng\b",
    r"\bmỗi\s+ngày\b|\bmột\s+ngày\b|\bmỗi\s+tháng\b|\bmột\s+tháng\b",
    r"\bmỗi\s+cửa\s+hàng\b|\bmỗi\s+tiệm\b|\bmỗi\s+điểm\s+bán\b|\bmỗi\s+bộ\b|\bmỗi\s+ly\b|\bmỗi\s+chiếc\b",
    r"\bchia\s+đều\b|\bđiểm\s+hòa\s+vốn\b|\bchưa\s+bằng\s+một\b|\blời\s+gấp\b",
    r"\bkhông\s+ăn\s+không\s+tiêu\b|\btháng\s+đi\s+làm\b|\bnăm\s+thu\s+nhập\b",
]

DOMINO_BRIDGES = [
    "chưa kịp vui",
    "niềm vui chưa",
    "chưa hết",
    "bước ngoặt",
    "đảo chiều",
    "ngã ba đường",
    "nghe thì tưởng",
    "trên giấy tờ",
    "nghe thì",
    "trớ trêu",
    "nghịch lý",
    "cái bẫy",
    "cú tát",
    "cục tạ",
    "canh bạc",
    "bất quá tam",
    "cố đấm ăn xôi",
    "đứng mũi chịu sào",
    "thắt lưng buộc bụng",
    "ngồi trên đống lửa",
    "bỏ cũng chết",
    "ăn mòn",
    "xóa sổ",
    "cò mồi",
    "phun tiền",
    "chí mạng",
    "chết lâm sàng",
    "lộ rõ",
    "sụp đổ",
    "thao túng",
    "đằng sau",
]

CHAPTER_SIGNPOSTS = [
    "chặng đầu tiên",
    "chặng thứ",
    "cú tát thứ",
    "điều đầu tiên",
    "thứ nhất",
    "thứ hai",
    "thứ ba",
    "mặt thứ nhất",
    "mặt thứ hai",
    "giai đoạn",
    "quay ngược",
    "quay lại với",
    "bước sang",
    "nhìn rộng ra",
]

BALANCE_MARKERS = [
    "hai mặt",
    "mặt thứ nhất",
    "mặt thứ hai",
    "công bằng",
    "khách quan",
    "ngược lại",
    "tuy nhiên",
    "nhưng ở chiều ngược lại",
    "đổi lại",
    "điểm yếu",
    "rủi ro thực sự",
]

ORAL_PARTICLES = [
    "cái đã",
    "nè",
    "nha",
    "đâu",
    "cơ",
    "chẳng hạn",
    "nôm na",
    "thực tế",
    "bó tay",
    "xin chia buồn",
    "xin chúc mừng",
]


def extract_spoken_body(raw_text):
    """Strip non-spoken markdown metadata / title suggestions / reference appendix."""
    lines = raw_text.splitlines()
    out = []
    skip_section = False
    for ln in lines:
        s = ln.strip()
        # Strip timestamp prefixes like [00:15] when auditing raw transcripts
        s_notime = re.sub(r"^\[\d{1,2}:\d{2}\]\s*", "", s)
        s_notime = re.sub(r"\[âm nhạc\]", "", s_notime, flags=re.IGNORECASE).strip()

        if re.match(r"^#{1,3}\s*(?:gợi\s*ý\s*tiêu\s*đề|tiêu\s*đề\s*đề\s*xuất|phụ\s*lục|nguồn\s*tham\s*khảo|nguồn\s*đối\s*chiếu|hồ\s*sơ\s*nguồn|metadata|thông\s*tin\s*kịch\s*bản)", s_notime, flags=re.IGNORECASE):
            skip_section = True
            continue
        if re.match(r"^#{1,3}\s+", s_notime):
            # Entering a new heading: if it's the script body or an act heading, resume!
            skip_section = False
            # Don't count pure structural markdown headers like "# KỊCH BẢN NÓI:" as spoken words unless it's spoken text
            continue
        if skip_section:
            continue
        if s_notime.startswith(("---", "===")) or re.match(r"^>\s*\*\*(?:Thời lượng|Số từ|Khuôn|Giọng đọc)", s_notime, flags=re.IGNORECASE):
            continue
        if s_notime:
            out.append(s_notime)
    return "\n".join(out)


def audit_text(raw_text, min_words=2200):
    errors = []
    advisories = []
    breakdown = {}

    # 1. Pure Spoken Format Gate (10 pts)
    stage_leaks = []
    body_for_leak_check = re.sub(r"^\[\d{1,2}:\d{2}\]\s*", "", raw_text, flags=re.MULTILINE)
    body_for_leak_check = re.sub(r"\[âm nhạc\]", "", body_for_leak_check, flags=re.IGNORECASE)
    for pat, desc in STAGE_DIRECTION_PATTERNS:
        m = re.search(pat, body_for_leak_check, flags=re.IGNORECASE)
        if m:
            stage_leaks.append(f"{desc}: '{m.group(0).strip()}'")
    if stage_leaks:
        breakdown["1_pure_spoken_format"] = 0
        for sl in stage_leaks:
            errors.append(f"[STAGE_DIRECTION_LEAK] Found non-spoken video/stage cue ({sl}). Keep output 100% pure spoken script!")
    else:
        breakdown["1_pure_spoken_format"] = 10

    spoken = extract_spoken_body(raw_text)
    low = spoken.lower()
    words = re.findall(r"[0-9A-Za-zÀ-ỹ]+(?:[.,][0-9]+)?", spoken)
    word_count = len(words)
    est_minutes = round(word_count / 245.0, 2)

    # 2. Anti-AI / Anti-Textbook Tone Gate (10 pts)
    ai_hits = [p for p in FORBIDDEN_AI_PHRASES if p in low]
    if ai_hits:
        breakdown["2_anti_ai_tone"] = max(0, 10 - 5 * len(ai_hits))
        for ah in ai_hits:
            errors.append(f"[AI_TEXTBOOK_TONE] Forbidden stiff/AI phrase '{ah}' detected. Rewrite in natural @caibat5.0 spoken voice.")
    else:
        breakdown["2_anti_ai_tone"] = 10

    # 3. Length & Spoken Duration (10 pts)
    if word_count >= min_words:
        breakdown["3_length_duration"] = 10
    elif word_count >= int(min_words * 0.80):
        breakdown["3_length_duration"] = 7
        advisories.append(f"[SLIGHTLY_SHORT] {word_count} words (~{est_minutes:.1f} min); full @caibat5.0 target is >= {min_words} words (10-14 mins).")
    else:
        breakdown["3_length_duration"] = 3
        advisories.append(f"[TOO_SHORT] Only {word_count} words (~{est_minutes:.1f} min); expand backstory, P&L unit math, and rival comparison to >= {min_words} words.")

    # 4. 5-Beat Cold-Open Ritual (10 pts)
    open_words = " ".join(spoken.split()[:310])
    open_low = open_words.lower()
    open_pts = 0
    open_nums = re.findall(r"\d+(?:[.,]\d+)?", open_low)
    has_conflict_hook = len(open_nums) >= 2 or any(k in open_low for k in ("nghịch lý", "bất ngờ", "trớ trêu", "bình luận", "cái chén", "bánh mì"))
    if has_conflict_hook:
        open_pts += 3
    else:
        advisories.append("[COLD_OPEN_HOOK] Opening 60s needs sharper numeric paradoxes, real customer quotes, or a Cái Bát vs Cái Chén mini-skit.")
    if "?" in open_words or any(q in open_low for q in ("tại sao", "vì sao", "bằng cách nào", "chuyện gì", "đâu là")):
        open_pts += 3
    else:
        advisories.append("[COLD_OPEN_QUESTION] Opening lacks a clear central investigative question.")
    if any(k in open_low for k in ("bóc tách", "nhìn lại", "tìm hiểu", "sự thật", "ngay sau đây")):
        open_pts += 2
    if any(k in open_low for k in ("bắt đầu cùng tôi", "rồi ok", "đầu tiên")):
        open_pts += 2
    else:
        advisories.append("[COLD_OPEN_LAUNCH] Missing signature launch cue ('Rồi, bắt đầu cùng tôi luôn các sếp / các bro ơi!').")
    breakdown["4_cold_open_5beats"] = open_pts

    # 5. Hard Fact & Chronology Density (10 pts)
    all_nums = re.findall(r"\b\d+(?:[.,]\d+)?\b", spoken)
    years = sorted(set(re.findall(r"\b(?:19[4-9]\d|20[0-3]\d)\b", spoken)))
    nums_per_min = len(all_nums) / max(1.0, est_minutes)
    fact_pts = 0
    if nums_per_min >= 3.2:
        fact_pts += 6
    elif nums_per_min >= 2.0:
        fact_pts += 4
        advisories.append(f"[FACT_DENSITY] Numeric anchor density is {nums_per_min:.1f}/min (target >= 3.2 concrete numbers/min).")
    else:
        fact_pts += 1
        advisories.append(f"[LOW_FACT_DENSITY] Only {nums_per_min:.1f} numbers/min; research concrete BCTC figures, prices, shares, and dates.")
    if len(years) >= 4 or len(all_nums) >= 35:
        fact_pts += 4
    elif len(years) >= 2:
        fact_pts += 2
        advisories.append(f"[THIN_TIMELINE] Only {len(years)} distinct years found ({years}); anchor milestones to specific months/years.")
    breakdown["5_hard_fact_density"] = fact_pts

    # 6. Human-Scale Number Translation (10 pts)
    trans_hits = sum(len(re.findall(pat, low)) for pat in HUMAN_SCALE_PATTERNS)
    if trans_hits >= 6:
        breakdown["6_human_scale_math"] = 10
    elif trans_hits >= 3:
        breakdown["6_human_scale_math"] = 7
        advisories.append(f"[MORE_UNIT_MATH] Found {trans_hits} human-scale conversions; add 'tức là bán 100 đồng lời X đồng' or per-day/per-store break-even math.")
    else:
        breakdown["6_human_scale_math"] = 3
        advisories.append("[MISSING_UNIT_MATH] Macro numbers are left raw! Translate billions into per-100đ, per-day opening cost, per-customer profit, or months of salary.")

    # 7. Domino Cliffhanger Bridges & Spoken Chapter Signposts (10 pts)
    domino_cnt = sum(low.count(m) for m in DOMINO_BRIDGES)
    signpost_cnt = sum(low.count(m) for m in CHAPTER_SIGNPOSTS)
    dom_pts = 5 if domino_cnt >= 6 else (3 if domino_cnt >= 3 else 1)
    sig_pts = 5 if signpost_cnt >= 5 else (3 if signpost_cnt >= 3 else 1)
    if domino_cnt < 5:
        advisories.append(f"[WEAK_DOMINO_BRIDGES] Only {domino_cnt} domino pivots found; weave causal cliffhangers ('Nhưng chưa kịp vui đâu...', 'Nghe thì tưởng rẻ nhưng...', 'Cục tạ trói chân...').")
    if signpost_cnt < 4:
        advisories.append(f"[WEAK_CHAPTER_SIGNPOSTS] Only {signpost_cnt} spoken chapter signposts found; read act titles aloud ('Chặng đầu tiên...', 'Chặng thứ hai...').")
    breakdown["7_domino_and_signposts"] = dom_pts + sig_pts

    # 8. Audience Address Rotation & Anti-Robotic Spam (10 pts)
    addr = {
        "các sếp": len(re.findall(r"\bcác\s+sếp\b", low)),
        "các bro": len(re.findall(r"\bcác\s+(?:bro|pro|bờ-rô|bồ)\b", low)),
        "anh em": len(re.findall(r"\banh\s+em\b", low)),
        "các ông": len(re.findall(r"\bcác\s+ông\b", low)),
        "các bạn": len(re.findall(r"\bcác\s+bạn\b", low)),
    }
    tot_addr = sum(addr.values())
    distinct_addr = sum(1 for v in addr.values() if v > 0)
    self_toi = len(re.findall(r"\btôi\b|\btui\b", low))
    addr_pts = 10
    if self_toi < 3:
        addr_pts -= 3
        advisories.append("[NARRATOR_PERSONA] Narrator rarely uses first-person 'tôi'; @caibat5.0 always speaks personally as 'tôi'.")
    if tot_addr < 7:
        addr_pts -= 4
        advisories.append(f"[LOW_AUDIENCE_ADDRESS] Only {tot_addr} audience calls ({addr}); aim for 12-26 calls across a full script.")
    elif distinct_addr < 2:
        addr_pts -= 3
        advisories.append(f"[MONOTONE_ADDRESS] Only 1 address term used ({addr}); rotate naturally across 'các sếp', 'các bro', 'anh em', 'các ông'.")
    for tic in ("nè các sếp", "đó các sếp", "nha các sếp"):
        tc = low.count(tic)
        if tc > 6:
            addr_pts -= 4
            errors.append(f"[ROBOTIC_ADDRESS_SPAM] Fixed suffix '{tic}' repeated {tc} times (>6 limit). Rotate phrasing naturally!")
    breakdown["8_address_rotation"] = max(0, addr_pts)

    # 9. Oral Cadence, Short Punch Lines & Two-Sided Nuance (10 pts)
    raw_sents = [s.strip() for s in re.split(r"[.!?…]+|\n+", spoken) if len(s.strip().split()) >= 3]
    short_punches = [s for s in raw_sents if 4 <= len(s.split()) <= 10]
    bal_cnt = sum(low.count(m) for m in BALANCE_MARKERS)
    oral_cnt = sum(low.count(m) for m in ORAL_PARTICLES)
    cad_pts = 0
    if len(short_punches) >= 5:
        cad_pts += 4
    elif len(short_punches) >= 2:
        cad_pts += 2
        advisories.append(f"[FEW_PUNCH_LINES] Only {len(short_punches)} short punch sentences (4-10 words); drop crisp verdict punches after long analysis runs.")
    if bal_cnt >= 3:
        cad_pts += 3
    else:
        cad_pts += 1
        advisories.append("[THIN_TWO_SIDED_NUANCE] Add fair two-sided analysis ('Mặt thứ nhất... Mặt thứ hai...', risks alongside wins).")
    if oral_cnt >= 6:
        cad_pts += 3
    elif oral_cnt >= 3:
        cad_pts += 2
    breakdown["9_oral_cadence_and_nuance"] = cad_pts

    # 10. Signature @caibat5.0 Outro (10 pts — checks final 380 words in case of trailing sponsor/disclaimer)
    tail_low = " ".join(spoken.split()[-380:]).lower()
    out_pts = 0
    if any(k in tail_low for k in ("còn các", "còn anh em", "nghĩ sao", "như thế nào", "lần nào chưa", "kỷ niệm")):
        out_pts += 4
    else:
        advisories.append("[OUTRO_QUESTION] Final paragraph lacks a personal question to the viewer ('Còn các bro / các sếp nghĩ sao...?').")
    if any(k in tail_low for k in ("bình luận", "comment")):
        out_pts += 3
    else:
        advisories.append("[OUTRO_COMMENT_CTA] Missing 'Để lại ý kiến bên dưới phần bình luận nha'.")
    if any(k in tail_low for k in ("bye bye", "bai bai", "hẹn gặp")):
        out_pts += 3
    else:
        advisories.append("[OUTRO_SIGNOFF] Missing signature sign-off ('Còn bây giờ thì bye bye và hẹn gặp lại các sếp trong video lần sau nhé!').")
    breakdown["10_signature_outro"] = out_pts

    total_score = sum(breakdown.values())
    passed = (len(errors) == 0) and (total_score >= 88)

    return {
        "passed": passed,
        "score": total_score,
        "word_count": word_count,
        "estimated_minutes_at_245wpm": est_minutes,
        "distinct_years": years,
        "numeric_anchors": len(all_nums),
        "human_scale_conversions": trans_hits,
        "domino_pivots": domino_cnt,
        "short_punch_sentences": len(short_punches),
        "address_counts": addr,
        "breakdown": breakdown,
        "errors": errors,
        "advisories": advisories,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script_path", help="Path to spoken script (.md or .txt)")
    ap.add_argument("--min-words", type=int, default=2200, help="Target minimum spoken word count (default 2200 ~ 9+ mins)")
    ap.add_argument("--json", action="store_true", help="Output JSON report")
    a = ap.parse_args()

    fp = os.path.abspath(a.script_path)
    if not os.path.exists(fp):
        raise SystemExit(f"File not found: {fp}")
    raw = open(fp, encoding="utf-8").read()
    rep = audit_text(raw, min_words=a.min_words)

    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if rep["passed"] else "NEEDS_POLISH"
        print(f"=== CAIBAT SPOKEN-SCRIPT AUDIT: {status} ({rep['score']}/100) ===")
        print(
            f"  Words: {rep['word_count']} (~{rep['estimated_minutes_at_245wpm']:.1f} mins @ 245 wpm) | "
            f"Numbers: {rep['numeric_anchors']} | Years: {len(rep['distinct_years'])} | "
            f"Unit-Math: {rep['human_scale_conversions']} | Domino Pivots: {rep['domino_pivots']} | "
            f"Punch Lines: {rep['short_punch_sentences']}"
        )
        print(f"  Audience Calls: {rep['address_counts']}")
        print(f"  Score Breakdown: {rep['breakdown']}")
        for e in rep["errors"]:
            print("  ERROR:   ", e)
        for w in rep["advisories"]:
            print("  ADVISORY:", w)

    sys.exit(0 if rep["passed"] else 1)


if __name__ == "__main__":
    main()

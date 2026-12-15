"""Quantitative Script & Reels-Caption Auditor for `vutudigital-scriptwriter` — Misha AI 100-Point AI-Agent Gate.

Enforces all 10 Misha AI quality axes whenever an AI Agent authors a script:
  1. Pure Spoken Cleanliness Gate (10 pts — HARD ERROR if [Cảnh], [SFX], [B-roll], Scene X: leak into spoken script)
  2. Anti-AI / Natural Tech Terminology Gate (10 pts — HARD ERROR on greetings, AI clichés, 'ngôi sao' for GitHub Star, 'lượng chữ tiêu tốn' for token, or coined phrases like 'mẫu việc')
  3. Archetype Word-Count & 40-60s Duration Discipline (10 pts — 150-235 words @ +14% speed -> 40-60s sweet spot)
  4. 3-Second Zero-Fluff Hook (10 pts — result+number OR sharp pain diagnosis in first 22 words)
  5. Crisp Short-Sentence TTS Cadence (10 pts — median 8-16 words/sentence, HARD ERROR if any sentence > 22 words)
  6. Concrete Numbers, Unit Math & Step Structure (12 pts — >= 4 concrete numbers + Bước 1..3 / 1..3 structure)
  7. Practical AI & Real-Work Grounding (10 pts — concrete AI tools/repos/tokens/stars + real work examples)
  8. Credibility Lever: Self-Proof OR Zero-Hype Honesty (8 pts — local privacy / free boundary / measured report)
  9. Persona Lock "mình" - "bạn" (10 pts — consistent Misha AI peer creator voice)
 10. Open Repo-Search CTA & Companion Facebook Reels Caption (10 pts — HARD ERROR on gatekeeping 'comment KEYWORD for link'; requires direct repo search + Like/Comment/Follow recommendation persuasion, 0 #fyp/#viral)

Usage:
  python audit_vutu_script.py <script.md|.txt> [--archetype auto|tool_demo|case_study|prompt_contrast|series_lesson|daily_digest] [--spoken-only] [--json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys

ARCHETYPE_WORD_RANGES = {
    "tool_demo": (150, 235, "40–60s Giới thiệu Repo GitHub / Công cụ AI miễn phí & Ví dụ đầu ra (@ +14% speed)"),
    "case_study": (155, 240, "40–60s Case Study Kênh AI / Bóc Sổ Chi Phí & Tăng Trưởng (@ +14% speed)"),
    "prompt_contrast": (155, 235, "40–60s Giao Việc AI & Giải Thích Khép Kín Ví Dụ Trước/Sau (@ +14% speed)"),
    "series_lesson": (250, 360, "65–90s Tập Bài Học Series Tập X + Bài Tập 5 Phút"),
    "daily_digest": (145, 225, "40–55s Bản Tin AI Đáng Chú Ý Hôm Nay"),
    "auto": (150, 235, "Chuẩn Reels Misha AI Cân Đối 40–60s (@ +14% speed)"),
}

STAGE_DIRECTION_PATTERNS = [
    (r"\[\s*(?:cảnh|scene|shot|b-roll|broll|cut|wipe|sfx|âm\s*thanh|tiếng|hình\s*ảnh|màn\s*hình|chèn|slide|zoom)[^\]]*\]", "thẻ chỉ dẫn cảnh/âm thanh trong ngoặc vuông"),
    (r"(?:^|\n)\s*(?:cảnh|scene|shot)\s*\d+\s*[:\-–]", "tiêu đề đánh số Cảnh/Scene của kịch bản quay dựng"),
    (r"(?:^|\n)\s*(?:hình\s*ảnh|visual|b-roll|âm\s*thanh|sfx)\s*:", "cột chỉ dẫn Hình ảnh/Âm thanh"),
]

FORBIDDEN_GREETINGS_AND_AI = [
    "xin chào các bạn",
    "xin chào mọi người",
    "chào mừng các bạn",
    "quý vị và các bạn",
    "kính chào",
    "trong kỷ nguyên",
    "thời đại bùng nổ",
    "đóng vai trò vô cùng quan trọng",
    "đóng vai trò then chốt",
    "chúng ta có thể dễ dàng nhận thấy",
    "như chúng ta đã biết",
    "tóm lại có thể thấy",
    "bức tranh toàn cảnh",
    "nhanh tay đăng ký mua ngay",
    "ưu đãi có một không hai",
]

WRONG_CHANNEL_VOCATIVES = [
    (r"\bcác\s+sếp\b", "các sếp (khẩu ngữ kênh Cái Bát, cấm dùng trong kênh Misha AI)"),
    (r"\bcác\s+bro\b", "các bro (khẩu ngữ kênh khác, cấm dùng trong kênh Misha AI)"),
    (r"\banh\s+em\s+ơi\b|\banh\s+em\s+ạ\b", "anh em ơi/ạ (không đúng giọng Misha AI)"),
    (r"\bbà\s+con\b|\bcác\s+bác\b", "bà con / các bác (không đúng giọng Misha AI)"),
]

DEV_JARGON_BLOCKLIST = [
    (r"\bnpx\b|\bnpm\b|\bpip\s+install\b|\bgit\s+clone\b", "lệnh cài đặt lập trình (npx/npm/pip/git) gây khó hiểu cho người xem Reels"),
    (r"\bcửa\s+sổ\s+lệnh\b|\bterminal\b|\bcommand\s+line\b|\bcli\b", "thuật ngữ Terminal / cửa sổ lệnh xa lạ với người xem phổ thông"),
    (r"\bmit\s+license\b|\bapache\s+2\.0\b", "tên giấy phép pháp lý khô khan trong lời đọc (chỉ cần nói 'mã nguồn mở miễn phí')"),
    (r"\bđuôi\s+[-a-z]+\b|\bthư\s+mục\s+khác\b", "chi tiết cờ lệnh / thư mục kỹ thuật vụn vặt làm người nghe không hiểu gì"),
    (r"\bmẫu\s+việc\b|\bbản\s+mẫu\s+chốt\s+đơn\b|\bkhung\s+trò\s+chuyện\b|\bkhông\s+còn\s+kiểu\s+sách\b", "từ ghép tự chế / câu cụt thiếu tường minh (hãy dùng 'mẫu câu lệnh viết sẵn', 'ô chat ChatGPT hoặc Claude', 'AI trả lời chung chung, sáo rỗng')"),
    (r"\b(?:\d+[.,\d]*\s+|hàng\s+nghìn\s+|nhiều\s+)ngôi\s+sao\b|\bngôi\s+sao\s+trên\s+github\b", "dịch sai thuật ngữ GitHub Star thành 'ngôi sao' (bắt buộc dùng 'sao trên GitHub', 'lượt sao' hoặc 'star')"),
    (r"\blượng\s+chữ\s+tiêu\s*(?:tốn|hao)\b|\btốn\s+lượng\s+chữ\b", "dịch gượng thuật ngữ 'token' thành 'lượng chữ tiêu tốn' (bắt buộc dùng đúng thuật ngữ 'token', ví dụ 'giảm 43% lượng token tiêu hao')"),
]

AVOIDABLE_ENGLISH_MIX = [
    "cro", "ab-testing", "storyboard", "deliverable", "onboarding",
]

BANNED_HASHTAGS = re.compile(r"#(?:fyp|fypシ|viral|viralvideo|viralvideos|foryou|foryoupage)\b", re.IGNORECASE)

STEP_MARKERS = re.compile(
    r"\b(?:bước\s*[1-5]|câu\s*[1-5]|dòng\s*[1-5]|điểm\s*[1-5]|thứ\s*(?:nhất|hai|ba)|một\s+là|hai\s+là|ba\s+là|tin\s*[1-5]|ngày\s*\d+|tập\s*\d+|[1-5]\s*\.)\b",
    re.IGNORECASE,
)

MARKETER_GROUNDING_TERMS = [
    "marketer", "marketing", "caption", "bài đăng", "bài bán hàng", "quảng cáo", "ads", "khách hàng", "khách",
    "mẹ bỉm", "sữa hạt", "nhãn hàng", "thương hiệu", "shop", "đơn", "chốt đơn", "doanh thu", "báo cáo",
    "view", "lượt xem", "reach", "follow", "theo dõi", "người đăng ký", "sub", "reel", "clip", "video",
    "kịch bản", "câu lệnh", "câu giao việc", "nội dung", "trang bán hàng", "claude", "chatgpt", "youtube", "facebook",
    "github", "sao", "lượt sao", "repo", "token", "mã nguồn mở", "giọng đọc", "lồng tiếng", "giao diện", "trang web", "máy tính", "phần mềm", "misha",
]

CREDIBILITY_PATTERNS = [
    r"\bclip\s+(?:này|bạn\s+đang\s+xem)\s+cũng\b",
    r"\bvoice\s+của\s+clip\s+này\s+cũng\b",
    r"\bchính\s+các\s+video\b",
    r"\bmình\s+cũng\s+(?:làm|dựng)\s+bằng\b",
    r"\briêng\s+.{3,45}\s+thì\s+phải\s+trả\s+phí\b",
    r"\bbản\s+miễn\s+phí\s+là\s+đủ\b",
    r"\bkhông\s+cần\s+api\s*key\b",
    r"\bkhông\s+tốn\s+đồng\s+nào\b|\bmiễn\s+phí\b",
    r"\bcái\s+giá\s+thật\s+nằm\s+ở\b",
    r"\blần\s+lỗi\b|\bchưa\s+lỗi\s+lần\s+nào\b",
    r"\bsố\s+liệu\s+thật\b|\bmở\s+sổ\s+chạy\b",
    r"\bchia\s+đều\s+cho\b",
]


def split_markdown_sections(raw: str) -> dict[str, str]:
    """Extract spoken_body, caption_body, cover_body, and dossier_body from structured .md (or plain .txt)."""
    if not re.search(r"^#{1,3}\s+", raw, flags=re.MULTILINE):
        return {"spoken": raw.strip(), "caption": "", "cover": "", "dossier": ""}

    sections = {"spoken": [], "caption": [], "cover": [], "dossier": []}
    current = None
    for ln in raw.splitlines():
        s = ln.strip()
        hm = re.match(r"^#{1,3}\s+(.+)$", s)
        if hm:
            title_low = hm.group(1).lower()
            if any(k in title_low for k in ("kịch bản nói", "lời đọc", "lời bình", "spoken", "voiceover")):
                current = "spoken"
            elif any(k in title_low for k in ("caption", "bài đăng", "mô tả reel")):
                current = "caption"
            elif any(k in title_low for k in ("chữ bìa", "cover", "thumbnail", "tiêu đề bìa")):
                current = "cover"
            elif any(k in title_low for k in ("hồ sơ", "nguồn", "kiểm chứng", "dossier", "research", "metadata")):
                current = "dossier"
            else:
                # Top-level document title before subsections
                if current is None:
                    current = None
            continue
        if s.startswith("---"):
            continue
        if current in sections:
            sections[current].append(ln)

    spoken_joined = "\n".join(sections["spoken"]).strip()
    if not spoken_joined:
        # Fallback: treat non-header lines as spoken body
        spoken_joined = "\n".join(ln for ln in raw.splitlines() if not ln.strip().startswith("#")).strip()

    # Strip optional blockquote markers '>' inside spoken block so clean blockquoted scripts work too
    spoken_clean = "\n".join(re.sub(r"^>\s?", "", ln) for ln in spoken_joined.splitlines()).strip()
    caption_clean = "\n".join(re.sub(r"^>\s?", "", ln) for ln in "\n".join(sections["caption"]).splitlines()).strip()
    return {
        "spoken": spoken_clean,
        "caption": caption_clean,
        "cover": "\n".join(sections["cover"]).strip(),
        "dossier": "\n".join(sections["dossier"]).strip(),
    }


def audit_vutu_script(raw_text: str, archetype: str = "auto", spoken_only: bool = False) -> dict:
    parts = split_markdown_sections(raw_text)
    spoken = parts["spoken"]
    caption = parts["caption"]
    low = spoken.lower()

    errors: list[str] = []
    advisories: list[str] = []
    breakdown: dict[str, int] = {}

    # 1. Pure Spoken Cleanliness Gate (10 pts)
    leaks = []
    for pat, desc in STAGE_DIRECTION_PATTERNS:
        m = re.search(pat, spoken, flags=re.IGNORECASE)
        if m:
            leaks.append(f"{desc}: '{m.group(0).strip()}'")
    if leaks:
        breakdown["1_pure_spoken_cleanliness"] = 0
        for lk in leaks:
            errors.append(f"[STAGE_DIRECTION_LEAK] Phát hiện chỉ dẫn dựng hình trong lời đọc ({lk}). Phần Kịch bản nói phải là 100% lời thu âm thuần túy!")
    else:
        breakdown["1_pure_spoken_cleanliness"] = 10

    # 2. Anti-AI / Anti-Greeting / Plain-Vietnamese Clarity Gate (10 pts)
    cliche_hits = [p for p in FORBIDDEN_GREETINGS_AND_AI if p in low]
    wrong_vocs = [desc for pat, desc in WRONG_CHANNEL_VOCATIVES if re.search(pat, low)]
    jargon_hits = [desc for pat, desc in DEV_JARGON_BLOCKLIST if re.search(pat, low)]
    eng_mix_hits = [w for w in AVOIDABLE_ENGLISH_MIX if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", low)]

    if cliche_hits or wrong_vocs or jargon_hits:
        breakdown["2_anti_ai_and_zero_fluff"] = max(0, 10 - 4 * (len(cliche_hits) + len(wrong_vocs) + len(jargon_hits)))
        for ch in cliche_hits:
            errors.append(f"[AI_TEXTBOOK_CLICHE] Cụm từ cấm '{ch}' (0 lời chào, 0 văn sách giáo khoa).")
        for wv in wrong_vocs:
            errors.append(f"[WRONG_PERSONA] Sai hệ xưng hô: {wv}. Luôn xưng 'mình' - 'bạn'.")
        for jh in jargon_hits:
            errors.append(f"[TERMINOLOGY_OR_CLARITY_ERROR] Vi phạm chuẩn thuật ngữ & độ tường minh của Misha AI ({jh}). Hãy sửa đúng theo hướng dẫn trong ngoặc!")
    elif len(eng_mix_hits) > 2:
        breakdown["2_anti_ai_and_zero_fluff"] = 5
        errors.append(
            f"[ENGLISH_MIX_OVERLOAD] Lời đọc trộn quá nhiều từ tiếng Anh ({eng_mix_hits}) vừa gây rối tai vừa làm TTS phát âm sai! Hãy Việt hóa tự nhiên: prompt->câu giao việc, caption->bài đăng, brand->nhãn hàng, follow/comment->theo dõi/bình luận."
        )
    else:
        breakdown["2_anti_ai_and_zero_fluff"] = 10
        if eng_mix_hits:
            advisories.append(f"[PREFER_PURE_VIETNAMESE] Nên Việt hóa nốt {eng_mix_hits} trong lời đọc để giọng TTS tròn chữ 100%.")

    # 3. Archetype Word-Count & Duration Discipline (10 pts)
    words = re.findall(r"[0-9A-Za-zÀ-ỹ]+(?:[.,:/][0-9A-Za-zÀ-ỹ]+)*", spoken)
    wc = len(words)
    est_sec = round((wc / 225.0) * 60.0, 1)
    lo_w, hi_w, arch_label = ARCHETYPE_WORD_RANGES.get(archetype, ARCHETYPE_WORD_RANGES["auto"])
    if lo_w <= wc <= hi_w:
        breakdown["3_word_count_and_timing"] = 10
    elif int(lo_w * 0.82) <= wc <= int(hi_w * 1.18):
        breakdown["3_word_count_and_timing"] = 7
        advisories.append(f"[WORD_RANGE_DRIFT] Kịch bản dài {wc} từ (~{est_sec}s); khung chuẩn của '{archetype}' là {lo_w}–{hi_w} từ.")
    else:
        breakdown["3_word_count_and_timing"] = 3
        advisories.append(f"[WORD_COUNT_MISMATCH] Kịch bản dài {wc} từ (~{est_sec}s) lệch xa khung chuẩn '{archetype}' ({lo_w}–{hi_w} từ).")

    # 4. 3-Second Zero-Fluff Hook (10 pts)
    first_22 = " ".join(words[:22]).lower()
    has_early_num = bool(re.search(r"\d+", first_22))
    has_pain_or_action = any(
        k in first_22
        for k in ("gõ", "cài", "không cần", "ai cũng khen", "bạn hỏi", "bạn thả", "dán", "bạn làm ra", "có người đang", "kênh", "tốn bao nhiêu", "từ ", "lưu ", "nhờ ")
    )
    if has_early_num and has_pain_or_action:
        breakdown["4_three_second_hook"] = 10
    elif has_early_num or has_pain_or_action:
        breakdown["4_three_second_hook"] = 8
        advisories.append("[HOOK_SHARPNESS] Câu mở màn 3s nên kết hợp cả Hành động/Nỗi đau lẫn Con số cụ thể ngay trong 18 chữ đầu.")
    else:
        breakdown["4_three_second_hook"] = 3
        advisories.append("[WEAK_HOOK] 20 từ đầu chưa nổ thẳng kết quả có số hoặc nỗi đau mở tool không biết gõ gì.")

    # 5. Crisp Short-Sentence Cadence (10 pts)
    sents = [s.strip() for s in re.split(r"[.!?…]+|\n+", spoken) if len(s.strip().split()) >= 3]
    sent_lens = [len(s.split()) for s in sents]
    med_len = round(statistics.median(sent_lens), 1) if sent_lens else 0.0
    max_len = max(sent_lens) if sent_lens else 0
    short_punches = sum(1 for ln in sent_lens if 4 <= ln <= 11)

    if max_len > 22:
        errors.append(f"[SENTENCE_TOO_LONG] Có câu dài tới {max_len} từ (> 22 từ) làm giọng đọc hụt hơi và người nghe khó hiểu! Hãy tách thành 2 câu ngắn 7–15 từ, mỗi câu chỉ 1 ý duy nhất.")
    cad_pts = 0
    if 7.0 <= med_len <= 15.5:
        cad_pts += 7
    elif 6.0 <= med_len <= 18.0:
        cad_pts += 4
        advisories.append(f"[SENTENCE_LENGTH] Độ dài câu trung vị đang là {med_len} từ (chuẩn dễ nghe nhất là 8–14 từ/câu).")
    else:
        cad_pts += 1
        advisories.append(f"[SENTENCE_LENGTH] Độ dài câu trung vị {med_len} từ chưa khớp nhịp thở ngắn dễ hiểu.")
    if short_punches >= 2:
        cad_pts += 3
    elif short_punches == 1:
        cad_pts += 2
    else:
        advisories.append("[NO_SHORT_PUNCH] Thêm ít nhất 2 câu chốt ngắn đanh (5–10 từ), ví dụ: 'Đừng hỏi nó như hỏi Google.'")
    breakdown["5_short_sentence_cadence"] = cad_pts

    # 6. Concrete Numbers, Unit Math & Step Structure (12 pts)
    nums = re.findall(r"\b\d+(?:[.,:/]\d+)?\+?\b", spoken)
    step_hits = STEP_MARKERS.findall(spoken)
    num_pts = 7 if len(nums) >= 4 else (5 if len(nums) >= 2 else 1)
    if len(nums) < 4:
        advisories.append(f"[LOW_NUMBER_DENSITY] Mới có {len(nums)} con số ({nums}); hãy bổ sung số bước, thời gian, số mẫu, chi phí xu/đô hoặc số liệu lẻ.")
    st_pts = 5 if len(step_hits) >= 2 else (2 if len(step_hits) == 1 else 0)
    if len(step_hits) < 2:
        advisories.append("[MISSING_STEP_STRUCTURE] Thiếu cấu trúc đánh số rành mạch ('Bước 1.. Bước 2.. Bước 3..' hoặc 'Câu 1.. Câu 2..' hoặc '1.. 2.. 3..').")
    breakdown["6_numbers_and_step_structure"] = num_pts + st_pts

    # 7. Practical Vietnamese Marketer Grounding (10 pts)
    mkt_hits = sorted({t for t in MARKETER_GROUNDING_TERMS if t in low})
    if len(mkt_hits) >= 6:
        breakdown["7_marketer_grounding"] = 10
    elif len(mkt_hits) >= 4:
        breakdown["7_marketer_grounding"] = 7
        advisories.append("[THIN_MARKETER_EXAMPLE] Nên đưa ví dụ sát sườn công việc Marketer Việt hơn (caption, báo cáo tuần, shop, mẹ bỉm, Ads Manager...).")
    else:
        breakdown["7_marketer_grounding"] = 3
        advisories.append("[GENERIC_CONTENT] Nội dung còn chung chung, thiếu chất thực chiến AI cho Marketer.")

    # 8. VUTU Credibility Lever: Self-Proof OR Zero-Hype Honesty (8 pts)
    cred_matches = [pat for pat in CREDIBILITY_PATTERNS if re.search(pat, low)]
    if cred_matches:
        breakdown["8_self_proof_or_honesty"] = 8
    else:
        breakdown["8_self_proof_or_honesty"] = 3
        advisories.append(
            "[MISSING_CREDIBILITY_LEVER] Thiếu chi tiết tin cậy thực chiến của Misha AI: hãy nêu rõ tính chất miễn phí/mã nguồn mở, xử lý trực tiếp trên máy hoặc số liệu đo kiểm thực tế."
        )

    # 9. Persona Lock "mình" - "bạn" (10 pts)
    minh_cnt = len(re.findall(r"\bmình\b", low))
    ban_cnt = len(re.findall(r"\bbạn\b", low))
    toi_cnt = len(re.findall(r"\btôi\b", low))
    p_pts = 10
    if minh_cnt < 1:
        p_pts -= 5
        advisories.append("[MISSING_MINH] Người dẫn chưa xưng 'mình'.")
    if ban_cnt < 1:
        p_pts -= 3
        advisories.append("[MISSING_BAN] Chưa gọi người nghe là 'bạn'.")
    if toi_cnt > 0:
        p_pts -= 4
        advisories.append("[TOI_DETECTED] Phát hiện chữ 'tôi' trong lời đọc — Misha AI luôn xưng 'mình', không xưng 'tôi'.")
    breakdown["9_persona_minh_ban"] = max(0, p_pts)

    # 10. Signature Open Value-First CTA & Companion Reels Caption (10 pts)
    tail_low = " ".join(words[-55:]).lower()
    if re.search(r"\b(?:comment|bình\s+luận|nhắn)\s+chữ\b|\bmình\s+gửi\s+(?:ngay\s+)?link\b", low):
        errors.append(
            "[GATEKEEPING_COMMENT_CTA_FORBIDDEN] Không bắt người xem 'bình luận chữ KEYWORD để gửi link'! Hãy chỉ rõ cách tìm trực tiếp theo tên repo trên GitHub và thuyết phục người xem thả Like + bình luận để được đề xuất thêm nhiều mẹo AI hữu ích."
        )

    has_direct_find = any(k in tail_low for k in ("tìm đúng tên repo", "tìm tên repo", "tìm theo tên repo", "lên github tìm", "tìm trên github", "áp dụng ngay"))
    has_like_comment = ("like" in tail_low or "thích" in tail_low or "thả tim" in tail_low) and ("bình luận" in tail_low or "comment" in tail_low or "theo dõi" in tail_low)
    has_recommend_reason = ("đề xuất" in tail_low) and any(k in tail_low for k in ("mẹo", "công cụ", "hữu ích", "hay"))
    cta_pts = 0
    if has_direct_find:
        cta_pts += 3
    else:
        advisories.append("[CTA_DIRECT_SEARCH] Cuối kịch bản hãy hướng dẫn người xem tìm trực tiếp theo tên repo hiển thị trên màn hình (không giấu tên/link).")
    if has_like_comment and has_recommend_reason:
        cta_pts += 3
    elif has_like_comment:
        cta_pts += 2
        advisories.append("[CTA_RECOMMEND_REASON] Hãy thuyết phục rõ lý do: thả Like & để lại bình luận để thuật toán 'đề xuất thêm nhiều mẹo AI hữu ích'.")
    else:
        advisories.append("[MISSING_ENGAGEMENT_CTA] Cuối kịch bản nên thuyết phục người xem thả Like, để lại bình luận và theo dõi Misha AI để được đề xuất thêm các mẹo hữu ích.")

    if BANNED_HASHTAGS.search(raw_text):
        errors.append("[BANNED_HASHTAG] Cấm tuyệt đối dùng #fyp, #viral, #foryou trong kịch bản và caption!")

    if spoken_only:
        cta_pts += 4
    else:
        cap_low = caption.lower()
        if re.search(r"\b(?:comment|bình\s+luận)\s+chữ\b|\bmình\s+gửi\s+(?:ngay\s+)?link\b", cap_low):
            errors.append("[CAPTION_GATEKEEPING_FORBIDDEN] Caption không được bắt 'bình luận chữ KEYWORD để nhận link'! Hãy ghi rõ tên repo để người xem tự tìm và kêu gọi Like + bình luận để được đề xuất thêm mẹo AI.")
        if caption and len(caption.split()) >= 18 and "#" in caption and ("đề xuất" in cap_low or "like" in cap_low or "hữu ích" in cap_low):
            cta_pts += 4
        elif caption:
            cta_pts += 2
            advisories.append("[CAPTION_INCOMPLETE] Phần Caption Facebook Reels nên ghi sẵn tên repo dễ Lưu bài + lời mời thả Like/bình luận để được đề xuất thêm mẹo AI + 5 hashtag ngách.")
        else:
            advisories.append("[MISSING_COMPANION_CAPTION] Chưa có mục '## Caption Facebook Reels' đi kèm kịch bản.")
    breakdown["10_open_cta_and_caption"] = min(10, cta_pts)

    total_score = sum(breakdown.values())
    passed = (len(errors) == 0) and (total_score >= 90)

    return {
        "passed": passed,
        "score": total_score,
        "archetype": archetype,
        "archetype_description": arch_label,
        "spoken_word_count": wc,
        "estimated_duration_sec_at_225wpm": est_sec,
        "median_sentence_words": med_len,
        "max_sentence_words": max_len,
        "short_punch_count": short_punches,
        "concrete_numbers_found": nums,
        "persona_counts": {"mình": minh_cnt, "bạn": ban_cnt, "tôi": toi_cnt},
        "has_companion_caption": bool(caption),
        "breakdown": breakdown,
        "errors": errors,
        "advisories": advisories,
    }


def main():
    ap = argparse.ArgumentParser(description="100-Point Vũ Tú Digital Spoken Script & Reels Caption Auditor.")
    ap.add_argument("script_path", help="Path to .md or .txt script file")
    ap.add_argument("--archetype", choices=list(ARCHETYPE_WORD_RANGES.keys()), default="auto")
    ap.add_argument("--spoken-only", action="store_true", help="Audit pure spoken text without requiring a companion Reels caption block")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    fp = os.path.abspath(args.script_path)
    if not os.path.exists(fp):
        raise SystemExit(f"File not found: {fp}")
    raw = open(fp, encoding="utf-8").read()
    rep = audit_vutu_script(raw, archetype=args.archetype, spoken_only=args.spoken_only)

    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        verdict = "PASS [CERTIFIED_MISHA_AI_SCRIPT]" if rep["passed"] else "NEEDS_REVISION"
        print(f"=== MISHA AI SCRIPTWRITER AUDIT: {verdict} ({rep['score']}/100) ===")
        print(
            f"  Archetype : {rep['archetype']} ({rep['archetype_description']})\n"
            f"  Length    : {rep['spoken_word_count']} words (~{rep['estimated_duration_sec_at_225wpm']}s @ 225 wpm)\n"
            f"  Sentences : median {rep['median_sentence_words']} words | max {rep['max_sentence_words']} words | short punches: {rep['short_punch_count']}\n"
            f"  Numbers   : {len(rep['concrete_numbers_found'])} {rep['concrete_numbers_found'][:10]}\n"
            f"  Persona   : {rep['persona_counts']} | Companion Caption: {rep['has_companion_caption']}"
        )
        print(f"  Breakdown : {rep['breakdown']}")
        for e in rep["errors"]:
            print("  ERROR   :", e)
        for a in rep["advisories"]:
            print("  ADVISORY:", a)

    sys.exit(0 if rep["passed"] else 2)


if __name__ == "__main__":
    main()

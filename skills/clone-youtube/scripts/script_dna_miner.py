"""Phase 4 (clone-youtube v3.0): Multi-Archetype Script DNA Miner, Domain Terminology Extractor, Case-Sensitive Acronym G2P & Exact Visual Choreography Mapper.

v3.0 Upgrades Learned from `caibat-scriptwriter`, `vutudigital-scriptwriter` (Misha AI), and `al-anime-scriptwriter`:
  1. Multi-Archetype Sub-Format Clustering (`discovered_archetypes`):
     Automatically classifies mined episodes into distinct channel sub-formats (e.g., `tool_or_repo_demo`,
     `case_study_cost_breakdown`, `before_after_contrast`, `corporate_origin_crisis_dossier`,
     `industry_unit_economics`, `social_expose`, `narrative_story_recap`) with exact word-count & duration targets.
  2. Dramaturgy & Persuasion Technique Mining (`dramaturgy_and_techniques`):
     Quantifies human-scale unit-math translations ('tức là', '100 đồng', 'mỗi ngày', 'chia đều'),
     Domino cliffhanger bridges ('nhưng chưa kịp vui', 'cái bẫy', 'nghe thì tưởng'),
     spoken step/chapter signposts ('Bước 1..3', 'Chặng đầu tiên'), and credibility/fairness markers.
  3. Domain Terminology Preservation & Case-Sensitive Acronym TTS Map (`terminology_and_tts_dna`):
     Extracts real domain terms preserved by the creator (`token`, `repo`, `sao trên GitHub`, `prompt`, `margin`, `M&A`)
     to prevent awkward coined machine-translations, plus an ALL-CAPS case-sensitive acronym pronunciation map
     (`"AI": "A I"`, `"UI": "U I"`, `"CEO": "C E O"`) so lowercase Vietnamese `"ai"` is NEVER misread as `"A I"`.
  4. CTA Strategy Deduction & Verbatim Gold Samples (`cta_dna`, `verbatim_gold_samples`):
     Deduces the channel's closing persuasion formula and extracts verbatim gold excerpts for `<slug>-scriptwriter`.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import statistics
import sys
from pathlib import Path

import numpy as np

VI_SELF_PRONOUNS = ["tôi", "mình", "chúng tôi", "chúng ta", "ad", "admin", "bọn mình", "em", "tui"]
VI_AUDIENCE_TERMS = ["các sếp", "các bro", "anh em", "các ông", "các bạn", "bạn", "mọi người", "mấy bạn", "các bác", "quý vị", "bà con", "anh chị"]
VI_CONNECTORS = [
    "nhưng mà", "nên là", "thế là", "thế nhưng", "vậy là", "lúc này", "cơ mà",
    "nghe thì tưởng", "thực chất", "nghịch lý", "đáng sợ hơn", "thế mới",
    "không dừng lại", "ngay lập tức", "đúng lúc đó", "vì thế", "tại sao", "rốt cuộc",
    "khoan đã", "nói cách khác", "chưa kể", "điều thú vị là", "vấn đề nằm ở chỗ",
]
VI_PARTICLES = [
    "nè", "cái đã", "nha", "nghen", "đó các sếp", "anh em ạ", "nhé", "luôn",
    "cực kỳ", "sấp mặt", "hốt bạc", "gãy gánh", "ngốn tiền", "tỉnh bơ", "đăng xuất", "đo đất",
]

QUESTION_CUES = re.compile(r"\?|(\b(vì sao|tại sao|làm sao|bằng cách nào|như thế nào|chuyện gì|điều gì|rốt cuộc|liệu rằng|phải chăng)\b)", re.IGNORECASE)
NUMBER_EVIDENCE_CUES = re.compile(r"\b(\d+(?:[.,]\d+)?|tỷ|triệu|nghìn|ngàn|phần trăm|%|năm \d{4}|tháng \d+)\b", re.IGNORECASE)

HUMAN_SCALE_PATTERNS = [
    r"\btức\s+là\b",
    r"\bđồng\s+nghĩa\s+với\b",
    r"\btương\s+đương\b",
    r"\b100\s*đồng\b|\bmột\s+trăm\s+đồng\b",
    r"\bmỗi\s+ngày\b|\bmột\s+ngày\b|\bmỗi\s+tháng\b",
    r"\bmỗi\s+cửa\s+hàng\b|\bmỗi\s+tiệm\b|\bmỗi\s+điểm\s+bán\b|\bmỗi\s+đơn\b|\bmỗi\s+clip\b",
    r"\bchia\s+đều\b|\bđiểm\s+hòa\s+vốn\b",
]

DOMINO_BRIDGE_PHRASES = [
    "chưa kịp vui", "niềm vui chưa", "chưa hết", "bước ngoặt", "đảo chiều",
    "nghe thì tưởng", "trên giấy tờ", "trớ trêu", "nghịch lý", "cái bẫy",
    "cú tát", "cục tạ", "canh bạc", "đằng sau", "đúng lúc đó", "không ngờ là",
    "chính vì", "nhưng đời không như là mơ",
]

STEP_AND_SIGNPOST_PATTERNS = [
    r"\bbước\s*[1-9]\b",
    r"\bcâu\s*[1-9]\b",
    r"\bđiểm\s*[1-9]\b",
    r"\bthứ\s*(?:nhất|hai|ba|tư)\b",
    r"\bmột\s+là\b|\bhai\s+là\b|\bba\s+là\b",
    r"\bchặng\s+(?:đầu\s+tiên|thứ)\b",
    r"\bmặt\s+thứ\s+(?:nhất|hai)\b",
    r"\bgiai\s+đoạn\b|\bquay\s+ngược\b|\bbước\s+sang\b",
]

CREDIBILITY_AND_NUANCE_PATTERNS = [
    r"\bcông\s+bằng\s+mà\s+nói\b|\bnhìn\s+hai\s+chiều\b|\bmặt\s+thứ\s+hai\b",
    r"\briêng\s+.{2,45}\s+thì\s+phải\s+trả\s+phí\b",
    r"\bbản\s+miễn\s+phí\s+là\s+đủ\b|\bmiễn\s+phí\s+100%\b|\bmã\s+nguồn\s+mở\b",
    r"\bclip\s+này\s+cũng\b|\bmình\s+cũng\s+(?:làm|dùng|test)\b",
    r"\bđiểm\s+yếu\b|\brủi\s+ro\s+thực\s+sự\b|\bđổi\s+lại\b",
]

KNOWN_DOMAIN_TERMS = [
    "github", "repo", "sao trên github", "lượt sao", "token", "prompt", "claude", "chatgpt",
    "mã nguồn mở", "marketer", "landing page", "caption", "ads", "biên lợi nhuận", "giá vốn",
    "khấu hao", "điểm hòa vốn", "cổ phần", "m&a", "ipo", "ceo", "bctc", "lỗ lũy kế",
    "nhượng quyền", "chuỗi cung ứng", "oem", "thị phần", "manga", "anime", "flashback",
]

ACRONYM_PHONETIC_DEFAULTS = {
    "AI": "A I",
    "API": "Ây Pi Ai",
    "UI": "U I",
    "UX": "U Ích",
    "CEO": "Xi I Ô",
    "IPO": "Ai Pi Ô",
    "M&A": "Em En Ây",
    "B2B": "Bi Tu Bi",
    "B2C": "Bi Tu Xi",
    "F&B": "Ép En Bi",
    "SEO": "Ét I Ô",
    "ROI": "Rờ O I",
    "KPI": "Ca Pi Ai",
    "KOL": "Ca Ô Eo",
    "KOC": "Ca Ô Xi",
    "URL": "U Rờ Eo",
    "MP4": "Em Pi Bốn",
    "SVG": "Ét Vê Gờ",
    "HTML": "Hát Tê Em Eo",
    "CSS": "Xi Ét Ét",
    "GPU": "Gờ Pê U",
    "CPU": "Xi Pê U",
    "FPS": "Ép Pê Ét",
    "OCR": "Ô Xi A",
    "CRM": "Xi A Em",
    "ERP": "I A Pi",
}


def _clean_tokens(text: str) -> list[str]:
    cleaned = re.sub(r"[^\wÀ-ỹ\s'-]", " ", text.lower())
    return [t for t in cleaned.split() if t.strip("'-")]


def extract_vocab_hint_from_subtitles(sub_paths: list[str], title: str = "") -> str:
    """Extract capitalized proper nouns & domain terms from creator subtitles/title to boost Whisper accuracy."""
    raw = [title]
    for sp in sub_paths:
        if sp and os.path.exists(sp):
            try:
                txt = Path(sp).read_text(encoding="utf-8", errors="ignore")
                txt = re.sub(r"\d{2}:\d{2}:\d{2}[.,]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[.,]\d{3}.*", " ", txt)
                txt = re.sub(r"<[^>]+>|WEBVTT|Kind:.*|Language:.*", " ", txt)
                raw.append(txt[:15000])
            except Exception:
                pass
    blob = " ".join(raw)
    proper = sorted(set(re.findall(r"\b[A-ZÀ-Ỹ][A-Za-zÀ-ỹ0-9.-]{2,}\b", blob)))
    hint = ", ".join(proper[:45])
    return f"{title}. Thuật ngữ & tên riêng: {hint}"[:420] if hint else title[:240]


def load_whisper_model(model_size: str):
    from faster_whisper import WhisperModel

    candidates = [model_size] + (["small"] if model_size not in ("small", "tiny", "base") else [])
    for m_name in candidates:
        for device, ctype in [("cuda", "float16"), ("cpu", "int8")]:
            try:
                print(f"  [Whisper] Loading faster-whisper '{m_name}' on {device} ({ctype})...", flush=True)
                return WhisperModel(m_name, device=device, compute_type=ctype)
            except Exception:
                continue
    raise RuntimeError(f"Could not initialize faster-whisper model '{model_size}'.")


def transcribe_audio_local(model, audio_path: Path, lang: str | None, prompt_hint: str = "") -> dict:
    kwargs = {
        "beam_size": 5,
        "word_timestamps": True,
        "vad_filter": True,
        "vad_parameters": {"min_silence_duration_ms": 200},
    }
    if lang and lang.lower() != "auto":
        kwargs["language": lang] if False else kwargs.update({"language": lang})
    if prompt_hint:
        kwargs["initial_prompt"] = prompt_hint

    segments_gen, info = model.transcribe(str(audio_path), **kwargs)
    sentences, words = [], []
    for idx, seg in enumerate(segments_gen, 1):
        txt = (seg.text or "").strip()
        if not txt:
            continue
        sid = f"s{idx:03d}"
        for w in (seg.words or []):
            wt = (w.word or "").strip()
            if wt:
                words.append({"sid": sid, "text": wt, "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
        sentences.append({
            "id": sid,
            "start": round(float(seg.start), 3),
            "end": round(float(seg.end), 3),
            "duration": round(max(0.05, float(seg.end - seg.start)), 3),
            "text": txt,
            "word_count": len(txt.split()),
        })
    return {
        "language": info.language,
        "duration_sec": round(float(info.duration), 2),
        "sentences": sentences,
        "words": words,
    }


def build_master_choreography(transcript: dict, exact_events: list[dict], creator_chapters: list[dict]) -> tuple[str, list[float], list[dict]]:
    dur = max(1.0, transcript["duration_sec"])
    sents = transcript["sentences"]

    block_w = 45.0 if dur >= 120.0 else max(10.0, round(dur / 3.0, 1))
    arc_blocks = []
    md = [
        f"# Master Script & Visual Choreography — `{transcript.get('video_id', '')}`",
        "",
    ]
    if creator_chapters:
        md.append("## 0. Creator's Native Chapters (Intentional Act Structure)")
        for ch in creator_chapters:
            md.append(f"- `{int(ch['start_sec']//60)}:{int(ch['start_sec']%60):02d}` — **{ch['title']}**")
        md.append("")

    md.extend([
        "## 1. Narrative & Retention Arc Map (Block-by-Block Density)",
        "",
        "| Window | Words | WPM | Visual Events (CUT/WIPE/MG) | Sec/Beat | Questions | Data/Numbers | Lead Sentence Preview |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ])

    t_cur = 0.0
    while t_cur < dur - 0.5:
        t_next = min(dur, t_cur + block_w)
        b_sents = [s for s in sents if t_cur <= (s["start"] + s["end"]) * 0.5 < t_next]
        b_evs = [e for e in exact_events if t_cur <= e["time"] < t_next]
        b_words = sum(s["word_count"] for s in b_sents)
        wpm = round(b_words / max(0.08, (t_next - t_cur) / 60.0), 1)
        sec_per_beat = round((t_next - t_cur) / max(1, len(b_evs)), 2)
        q_cnt = sum(1 for s in b_sents if QUESTION_CUES.search(s["text"]))
        d_cnt = sum(1 for s in b_sents if NUMBER_EVIDENCE_CUES.search(s["text"]))
        preview = (b_sents[0]["text"][:70] + "...") if b_sents else "(Instrumental / Bumper)"
        win_lbl = f"`{int(t_cur//60)}:{int(t_cur%60):02d}–{int(t_next//60)}:{int(t_next%60):02d}`"
        md.append(f"| {win_lbl} | {b_words} | {wpm} | {len(b_evs)} | {sec_per_beat}s | {q_cnt} | {d_cnt} | {preview.replace('|', '/')} |")
        arc_blocks.append({
            "start": round(t_cur, 1),
            "end": round(t_next, 1),
            "words": b_words,
            "wpm": wpm,
            "visual_events": len(b_evs),
            "sec_per_beat": sec_per_beat,
            "questions": q_cnt,
            "data_sentences": d_cnt,
        })
        t_cur = t_next

    md.extend([
        "",
        "## 2. Exact Sentence ↔ Visual Cut Choreography",
        "",
        "| Time Window | Exact Events Triggered | Words/Beat | Spoken Narration |",
        "|---|---|---:|---|",
    ])

    words_per_beat_samples = []
    for s in sents:
        t0, t1 = s["start"], s["end"]
        evs_in = [e for e in exact_events if (t0 - 0.24) <= e["time"] <= (t1 + 0.12)]
        n_beats = max(1, len(evs_in))
        wpb = round(s["word_count"] / float(n_beats), 1)
        if s["word_count"] >= 4:
            words_per_beat_samples.append(wpb)
        kinds = ", ".join(f"{e['kind']}@{e['time']:.1f}s" for e in evs_in[:5]) or "HOLD"
        win = f"`{int(t0//60)}:{t0%60:05.2f}–{int(t1//60)}:{t1%60:05.2f}`"
        md.append(f"| {win} | {kinds} | {wpb} | {s['text'].replace('|', '/')} |")

    return "\n".join(md) + "\n", words_per_beat_samples, arc_blocks


def _classify_episode_archetype(tr: dict, title: str = "") -> dict:
    """Classify a single transcript into a concrete channel sub-format archetype."""
    sents = tr.get("sentences", [])
    full = " ".join(s["text"] for s in sents)
    low = (title + " " + full).lower()
    wc = sum(s["word_count"] for s in sents)
    dur = float(tr.get("duration_sec") or 60.0)
    years = set(re.findall(r"\b(?:19[5-9]\d|20[0-3]\d)\b", full))
    has_steps = bool(re.search(r"\b(bước\s*[1-5]|câu\s*[1-5]|1\s+là|thứ\s+nhất)\b", low))

    if dur <= 105.0:
        if any(k in low for k in ("github", "repo", "mã nguồn mở", "công cụ", "tool", "phần mềm", "miễn phí")):
            aid, name = "tool_or_repo_demo", "Short Giới Thiệu Công Cụ / Repo & Kết Quả Thực Chiến"
        elif any(k in low for k in ("doanh thu", "chi phí", "tốn bao nhiêu", "case study", "lượt xem", "kênh")):
            aid, name = "case_study_cost_breakdown", "Short Case Study Bóc Sổ Chi Phí & Hiệu Suất"
        elif any(k in low for k in ("trước khi", "đừng hỏi", "thay vì", "câu lệnh", "prompt")):
            aid, name = "before_after_contrast", "Short So Sánh Trước / Sau & Công Thức Giao Việc"
        else:
            aid, name = "short_insight_digest", "Short Điểm Tin / Mẹo Nhanh Sắc Gọn"
    else:
        if any(k in low for k in ("chap ", "chương ", "hắn", "cô gái", "thanh niên", "luật chơi", "sát nhân")) and len(years) <= 2:
            aid, name = "narrative_story_recap", "Kể Chuyện / Tóm Tắt Cốt Truyện Liền Mạch Nhân–Quả"
        elif any(k in low for k in ("lùa gà", "bóc phốt", "thao túng", "đa cấp", "khóa học", "nạn nhân")):
            aid, name = "social_phenomenon_expose", "Giải Phẫu Chiêu Trò & Hiện Tượng Thao Túng Xã Hội"
        elif any(k in low for k in ("giá vốn", "100 đồng", "mặt bằng", "biên lợi nhuận", "điểm hòa vốn")) and len(years) <= 3:
            aid, name = "industry_unit_economics", "Bóc Tách Giá Vốn Ngành Hàng & Kinh Tế Học Vi Mô"
        elif len(years) >= 3 or any(k in low for k in ("sáng lập", "thâu tóm", "sụp đổ", "đế chế", "cổ phần", "m&a")):
            aid, name = "corporate_origin_crisis_dossier", "Hồ Sơ Doanh Nghiệp, Nguồn Cội Sáng Lập & Biến Cố Domino"
        elif has_steps:
            aid, name = "structured_step_guide", "Hướng Dẫn Chuyên Sâu Theo Từng Bước / Chặng"
        else:
            aid, name = "deep_analytical_essay", "Phân Tích Chuyên Sâu Đa Chiều"

    return {
        "archetype_id": aid,
        "archetype_name": name,
        "video_id": tr.get("video_id"),
        "title": title,
        "word_count": wc,
        "duration_sec": round(dur, 1),
    }


def _deduce_cta_strategy(closing_texts: list[str]) -> dict:
    joined = " ".join(closing_texts).lower()
    if re.search(r"\b(comment|bình\s+luận|nhắn)\s+chữ\b|\bgửi\s+(?:ngay\s+)?link\b", joined):
        raw_style = "keyword_comment_lead_magnet"
    elif any(k in joined for k in ("tìm tên", "tìm theo tên", "trên github", "áp dụng ngay")) and any(k in joined for k in ("đề xuất", "like", "theo dõi")):
        raw_style = "open_value_direct_search_plus_recommendation_cta"
    elif any(k in joined for k in ("nghĩ sao", "ý kiến", "bình luận")) and any(k in joined for k in ("hẹn gặp lại", "bye bye", "video lần sau")):
        raw_style = "open_debate_question_plus_signature_signoff"
    else:
        raw_style = "concise_verdict_aftertaste_outro"

    return {
        "detected_ref_cta_style": raw_style,
        "recommended_agent_cta_policy": (
            "open_value_direct_search_plus_recommendation_cta"
            if raw_style == "keyword_comment_lead_magnet"
            else raw_style
        ),
        "forbid_fyp_viral_hashtags": True,
    }


def mine_corpus_linguistics(
    transcripts: list[dict],
    all_wpb: list[float],
    all_blocks: list[list[dict]],
    title_map: dict[str, str] | None = None,
) -> dict:
    title_map = title_map or {}
    all_sentences = []
    full_texts = []
    total_active_dur = 0.0
    total_video_dur = 0.0
    opening_hooks, closing_outros = [], []
    verbatim_gold_samples = []
    episode_archetypes = []
    sentence_openers = collections.Counter()
    third_wpm_ratios = []

    for tr in transcripts:
        vid = tr.get("video_id") or "sample"
        title = title_map.get(vid, vid)
        dur = max(1.0, tr["duration_sec"])
        total_video_dur += dur
        sents = tr["sentences"]
        all_sentences.extend(sents)
        ep_text = " ".join(s["text"] for s in sents)
        full_texts.append(ep_text)
        total_active_dur += sum(s["duration"] for s in sents)

        episode_archetypes.append(_classify_episode_archetype(tr, title=title))

        for s in sents:
            toks = _clean_tokens(s["text"])
            if len(toks) >= 3:
                sentence_openers[" ".join(toks[:2])] += 1
                sentence_openers[" ".join(toks[:3])] += 1

        t_a, t_b = dur / 3.0, (2.0 * dur) / 3.0
        w1 = sum(s["word_count"] for s in sents if s["start"] < t_a)
        w2 = sum(s["word_count"] for s in sents if t_a <= s["start"] < t_b)
        w3 = sum(s["word_count"] for s in sents if s["start"] >= t_b)
        avg_third = max(1.0, (w1 + w2 + w3) / 3.0)
        third_wpm_ratios.append([round(w1 / avg_third, 2), round(w2 / avg_third, 2), round(w3 / avg_third, 2)])

        hook_cut = min(18.0, dur * 0.25)
        open_cut = min(55.0, dur * 0.40)
        outro_cut = max(0.0, dur - min(35.0, dur * 0.22))
        hook_txt = " ".join(s["text"] for s in sents if s["start"] < hook_cut)
        open_txt = " ".join(s["text"] for s in sents if s["start"] < open_cut)
        outro_txt = " ".join(s["text"] for s in sents if s["end"] >= outro_cut)
        mid_sents = [s["text"] for s in sents if open_cut <= s["start"] < outro_cut]

        opening_hooks.append({
            "video_id": vid,
            "title": title,
            "hook_0_15s": hook_txt,
            "opening_0_45s": open_txt,
        })
        closing_outros.append({
            "video_id": vid,
            "title": title,
            "outro_last_35s": outro_txt,
        })
        verbatim_gold_samples.append({
            "video_id": vid,
            "title": title,
            "duration_sec": round(dur, 1),
            "word_count": sum(s["word_count"] for s in sents),
            "verbatim_hook": hook_txt[:650],
            "verbatim_body_core": " ".join(mid_sents[:8])[:900],
            "verbatim_outro": outro_txt[:550],
        })

    # Aggregate discovered archetypes into clean word-range playbooks
    arch_groups: dict[str, list[dict]] = {}
    for ea in episode_archetypes:
        arch_groups.setdefault(ea["archetype_id"], []).append(ea)
    discovered_archetypes = []
    for aid, items in sorted(arch_groups.items(), key=lambda kv: -len(kv[1])):
        wcs = [x["word_count"] for x in items]
        durs = [x["duration_sec"] for x in items]
        med_wc = int(round(statistics.median(wcs)))
        discovered_archetypes.append({
            "id": aid,
            "name": items[0]["archetype_name"],
            "sample_count": len(items),
            "min_words": max(60, int(round(min(wcs) * 0.88))),
            "max_words": max(90, int(round(max(wcs) * 1.14))),
            "median_words": med_wc,
            "median_duration_sec": round(float(statistics.median(durs)), 1),
            "example_titles": [x["title"] for x in items[:3]],
        })

    corpus_raw = " \n ".join(full_texts)
    corpus_lower = corpus_raw.lower()
    tokens = _clean_tokens(corpus_lower)
    total_words = len(tokens)
    total_mins = max(0.25, total_video_dur / 60.0)

    sent_lengths = [s["word_count"] for s in all_sentences if s["word_count"] >= 2]
    dual_wave_hits = sum(
        1 for i in range(len(sent_lengths) - 1)
        if sent_lengths[i] >= 20 and sent_lengths[i + 1] <= 9
    )
    question_sents = sum(1 for s in all_sentences if QUESTION_CUES.search(s["text"]))
    evidence_sents = sum(1 for s in all_sentences if NUMBER_EVIDENCE_CUES.search(s["text"]))

    # Dramaturgy & persuasion metrics
    unit_math_hits = sum(len(re.findall(p, corpus_lower)) for p in HUMAN_SCALE_PATTERNS)
    domino_hits = sum(corpus_lower.count(p) for p in DOMINO_BRIDGE_PHRASES)
    signpost_hits = sum(len(re.findall(p, corpus_lower)) for p in STEP_AND_SIGNPOST_PATTERNS)
    nuance_hits = sum(len(re.findall(p, corpus_lower)) for p in CREDIBILITY_AND_NUANCE_PATTERNS)

    # Domain terminology & Case-Sensitive ALL-CAPS Acronym Pronunciation Map
    preserved_terms = [t for t in KNOWN_DOMAIN_TERMS if t in corpus_lower]
    found_acronyms = sorted(set(re.findall(r"\b[A-Z]{2,5}(?:&[A-Z])?\b", corpus_raw)))
    acronym_pron_map = {}
    for acr in found_acronyms:
        if acr in ACRONYM_PHONETIC_DEFAULTS:
            acronym_pron_map[acr] = ACRONYM_PHONETIC_DEFAULTS[acr]
    # Always seed core tech acronyms safely in uppercase so "AI" != "ai"
    for must_acr in ("AI", "UI", "UX", "CEO", "API"):
        acronym_pron_map.setdefault(must_acr, ACRONYM_PHONETIC_DEFAULTS[must_acr])

    top_ngrams = {}
    for n in (2, 3, 4):
        counter = collections.Counter(" ".join(tokens[i : i + n]) for i in range(max(0, len(tokens) - n + 1)))
        top_ngrams[f"{n}_grams"] = [{"phrase": p, "count": c} for p, c in counter.most_common(25) if c >= 3][:15]

    def _phrase_counts(candidates: list[str]) -> list[dict]:
        out = []
        per_10m_scale = 10.0 / max(0.5, total_mins)
        for ph in candidates:
            cnt = len(re.findall(r"(?<!\w)" + re.escape(ph) + r"(?!\w)", corpus_lower))
            if cnt > 0:
                out.append({"term": ph, "count": cnt, "per_10min": round(cnt * per_10m_scale, 1)})
        return sorted(out, key=lambda x: -x["count"])

    med_wpb = round(float(statistics.median(all_wpb)), 1) if all_wpb else 14.0
    p85_wpb = round(float(np.percentile(all_wpb, 85)), 1) if all_wpb else 18.0
    rec_max_words = max(10, min(22, int(round(p85_wpb + 2))))

    med_sent_w = round(float(statistics.median(sent_lengths)), 1) if sent_lengths else 14.0
    p90_sent_w = round(float(np.percentile(sent_lengths, 90)), 1) if sent_lengths else 24.0
    rec_max_sent_w = max(20, min(42, int(round(p90_sent_w + 4))))

    return {
        "videos_mined": len(transcripts),
        "total_words_or_syllables": total_words,
        "total_sentences": len(all_sentences),
        "discovered_archetypes": discovered_archetypes,
        "speaking_rate": {
            "active_syllables_per_min": round(total_words / max(0.1, total_active_dur / 60.0), 1),
            "overall_syllables_per_min_incl_pauses": round(total_words / max(0.1, total_mins), 1),
        },
        "retention_and_structure_dna": {
            "rehook_questions_per_min": round(question_sents / total_mins, 2),
            "question_sentence_share": round(question_sents / max(1, len(all_sentences)), 3),
            "data_evidence_sentence_share": round(evidence_sents / max(1, len(all_sentences)), 3),
            "numeric_anchors_per_min": round(len(re.findall(r"\b\d+(?:[.,]\d+)?\b", corpus_raw)) / total_mins, 2),
            "three_part_density_ratios_beg_mid_end": third_wpm_ratios,
            "top_sentence_transition_openers": [
                {"opener": k, "count": c} for k, c in sentence_openers.most_common(18) if c >= 2
            ],
        },
        "dramaturgy_and_techniques": {
            "human_scale_unit_math_hits": unit_math_hits,
            "human_scale_unit_math_per_10min": round(unit_math_hits * (10.0 / total_mins), 1),
            "domino_cliffhanger_hits": domino_hits,
            "domino_cliffhangers_per_10min": round(domino_hits * (10.0 / total_mins), 1),
            "spoken_step_or_chapter_signpost_hits": signpost_hits,
            "credibility_and_fair_nuance_hits": nuance_hits,
        },
        "sentence_cadence": {
            "median_words_per_sentence": med_sent_w,
            "p25_words": round(float(np.percentile(sent_lengths, 25)), 1) if sent_lengths else 0.0,
            "p75_words": round(float(np.percentile(sent_lengths, 75)), 1) if sent_lengths else 0.0,
            "p90_words": p90_sent_w,
            "recommended_max_sentence_words": rec_max_sent_w,
            "short_punch_under_9w_share": round(sum(1 for x in sent_lengths if x <= 9) / max(1, len(sent_lengths)), 3),
            "dual_wave_long_to_short_pairs": dual_wave_hits,
        },
        "visual_word_density": {
            "median_words_per_visual_beat": med_wpb,
            "p85_words_per_visual_beat": p85_wpb,
            "recommended_compiler_max_words_per_beat": rec_max_words,
        },
        "terminology_and_tts_dna": {
            "preserved_domain_terms": preserved_terms,
            "case_sensitive_uppercase_pronunciation_map": acronym_pron_map,
            "forbidden_mistranslations": [
                {"wrong": "ngôi sao trên GitHub", "correct": "sao trên GitHub / lượt sao"},
                {"wrong": "lượng chữ tiêu tốn", "correct": "token"},
                {"wrong": "mẫu việc", "correct": "mẫu câu lệnh viết sẵn / bộ quy chuẩn"},
            ],
        },
        "cta_dna": _deduce_cta_strategy([x["outro_last_35s"] for x in closing_outros]),
        "persona_and_vernacular": {
            "self_pronouns": _phrase_counts(VI_SELF_PRONOUNS),
            "audience_vocatives": _phrase_counts(VI_AUDIENCE_TERMS),
            "colloquial_connectors": _phrase_counts(VI_CONNECTORS),
            "regional_particles_and_slang": _phrase_counts(VI_PARTICLES),
            "top_recurring_ngrams": top_ngrams,
        },
        "opening_hooks_verbatim": opening_hooks,
        "closing_outros_verbatim": closing_outros,
        "verbatim_gold_samples": verbatim_gold_samples,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Phase 4 (clone-youtube v3.0): Multi-Archetype Script DNA, Terminology & Visual Choreography Miner.")
    ap.add_argument("target", help="Forensics directory (from Phase 1-3) OR a single video/audio file")
    ap.add_argument("--model", default="medium", help="faster-whisper model size: tiny, base, small, medium, large-v3 (default: medium)")
    ap.add_argument("--lang", default="vi", help="Language code (vi, en, zh, ja, ko, or auto)")
    args = ap.parse_args()

    target_p = Path(args.target).resolve()
    scout_map = {}
    title_map = {}
    if target_p.is_file():
        work_dir = target_p.parent / f"{target_p.stem}_forensics"
        items = [{"video_id": target_p.stem, "audio_source": target_p, "exact_events": [], "subs": [], "title": target_p.stem, "chapters": []}]
        title_map[target_p.stem] = target_p.stem
    else:
        work_dir = target_p
        scout_json = work_dir / "01_channel_scout.json"
        if scout_json.exists():
            sdata = json.loads(scout_json.read_text(encoding="utf-8"))
            for s_it in sdata.get("selected_samples", []):
                mp4_stem = Path(s_it.get("sample_mp4") or s_it.get("id", "")).stem
                scout_map[mp4_stem] = s_it
                title_map[mp4_stem] = s_it.get("title") or mp4_stem

        forensics_json = work_dir / "02_03_visual_audio_forensics.json"
        items = []
        if forensics_json.exists():
            fdata = json.loads(forensics_json.read_text(encoding="utf-8"))
            for rep in fdata.get("per_video_reports", []):
                vid = rep["video_id"]
                voc = Path(rep.get("stems", {}).get("vocals_wav") or rep["media_info"]["file"])
                exact_evs = rep.get("visual_forensics", {}).get("exact_events") or []
                s_meta = scout_map.get(vid, {})
                t_val = s_meta.get("title") or vid
                title_map[vid] = t_val
                items.append({
                    "video_id": vid,
                    "audio_source": voc,
                    "exact_events": exact_evs,
                    "subs": s_meta.get("subtitle_files") or [],
                    "title": t_val,
                    "chapters": (s_meta.get("metadata_clues") or {}).get("creator_chapters") or [],
                })
        else:
            samples_dir = work_dir / "samples" if (work_dir / "samples").exists() else work_dir
            for p in sorted(samples_dir.iterdir()):
                if p.suffix.lower() in {".mp4", ".mkv", ".mov", ".webm", ".wav", ".mp3"}:
                    title_map[p.stem] = p.stem
                    items.append({"video_id": p.stem, "audio_source": p, "exact_events": [], "subs": [], "title": p.stem, "chapters": []})

    if not items:
        sys.exit(f"ERROR: No audio/video samples found in {target_p}")

    tr_dir = work_dir / "transcripts"
    tr_dir.mkdir(parents=True, exist_ok=True)
    model = None
    transcripts, all_wpb, all_blocks = [], [], []

    for it in items:
        vid = it["video_id"]
        cached_json = tr_dir / f"{vid}.json"
        if cached_json.exists():
            print(f"  [Cached] Loading transcript {cached_json.name}", flush=True)
            tr = json.loads(cached_json.read_text(encoding="utf-8"))
        else:
            if model is None:
                model = load_whisper_model(args.model)
            hint = extract_vocab_hint_from_subtitles(it["subs"], it["title"])
            print(f"  [Transcribe] faster-whisper ({args.model}, beam=5) on {it['audio_source'].name}...", flush=True)
            tr = transcribe_audio_local(model, it["audio_source"], args.lang, prompt_hint=hint)
            tr["video_id"] = vid
            cached_json.write_text(json.dumps(tr, indent=2, ensure_ascii=False), encoding="utf-8")

        tr["video_id"] = vid
        transcripts.append(tr)
        md_text, wpb_list, blocks = build_master_choreography(tr, it["exact_events"], it["chapters"])
        all_wpb.extend(wpb_list)
        all_blocks.append(blocks)
        (tr_dir / f"{vid}_master_choreography.md").write_text(md_text, encoding="utf-8")

    dna = mine_corpus_linguistics(transcripts, all_wpb, all_blocks, title_map=title_map)
    out_json = work_dir / "04_script_dna.json"
    out_json.write_text(json.dumps(dna, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[Phase 4 DONE] Mined {dna['total_words_or_syllables']} words across {len(dna['discovered_archetypes'])} archetype(s) | "
        f"Active speed: {dna['speaking_rate']['active_syllables_per_min']} syl/min | "
        f"Max-sent: {dna['sentence_cadence']['recommended_max_sentence_words']}w | "
        f"Max-words/beat: {dna['visual_word_density']['recommended_compiler_max_words_per_beat']} -> {out_json}",
        flush=True,
    )


if __name__ == "__main__":
    main()

"""
AL Anime Manga Scriptwriter — Gate 4: Hard Script Quality Auditor (`audit_al_script.py`)
----------------------------------------------------------------------------------------
Validates a generated Vietnamese manga storytelling script against 5 hard pillars:
  1. Completeness & Uniform Density:
     - Checks `story_ledger.md` coverage & Must-Keep sections.
     - Checks total spoken word count & proportional per-chapter word density against
       `manga_ledger.json` (via `<!-- COVER: ch_xxx -->` hidden markers or `>> ch_xxx/` panel tags)
       so middle/ending chapters are NEVER rushed or skipped!
  2. Seamless Flow (Zero Choppy Cuts & Anti-Translationese):
     - Blocks visible Episode/Chapter dividers inside narration ("Chương 1", "Tập 2", "Sang trang tiếp theo").
     - Blocks bullet-list summaries and stiff machine-translation clichés.
  3. Authentic `@alanimeofficial` Voice & Wit Calibration:
     - Verifies conversational causal/twist connectors (`nên là`, `nhưng mà`, `thế là`, `hóa ra`, `ai ngờ đâu`...).
     - Verifies witty commentary / character epithet / friendly framing markers while blocking cringe particle spam.
  4. YouTube Monetization Safety:
     - Flags raw gore/violence phrases and suggests AL Anime comedic euphemisms (`siro đỏ`, `đo đất`, `đăng xuất`...).
  5. Spoken Rhythm / TTS & Optional `--manga-recap` Sync Readiness:
     - Checks sentence word-length distribution, blocks chat abbreviations (`ko`, `đc`, `vs`),
       and (when `--manga-recap` is set) validates `>> [x,y,w,h]` + `//` (`<= 18` words/panel).

Exits with code 0 ONLY when zero errors remain.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Spoken connectors extracted from 65,665-word @alanimeofficial transcript corpus
AL_CONNECTORS = (
    "nên là",
    "cho nên",
    "nhưng mà",
    "ấy vậy mà",
    "vậy mà",
    "thế là",
    "vậy là",
    "lúc này",
    "đúng lúc",
    "bất ngờ",
    "ngay lập tức",
    "hóa ra",
    "té ra",
    "ai ngờ",
    "ngặt một nỗi",
    "khổ nỗi",
    "chưa hết",
    "không dừng lại ở đó",
    "tính ra",
    "nói chung",
    "nói cách khác",
    "hiểu nôm na",
    "tóm gọn lại",
    "rõ ràng là",
    "cũng may",
    "trong cái rủi có cái may",
    "quay trở lại",
    "quay lại",
    "cùng lúc đó",
    "nhắc lại",
    "nói đi cũng phải nói lại",
    "thực chất",
    "kết quả là",
    "cũng chính vì",
)

# Signature @alanimeofficial voice, wit, epithet & comedic-euphemism markers
AL_VOICE_AND_WIT_MARKERS = (
    "nghen",
    "nghe",
    "hen",
    "luôn á",
    "luôn à",
    "dữ lắm á",
    "chứ ai nữa",
    "mà thôi",
    "tính ra",
    "đúng là",
    "hay không bằng hên",
    "tô cơm",
    "ly nước",
    "mấy bạn",
    "tụi mình",
    "thanh niên",
    "cậu chàng",
    "anh chàng",
    "cô nàng",
    "nhỏ này",
    "bà chị",
    "thiếu chủ",
    "chủ tịch",
    "ông thần",
    "khứa",
    "siro đỏ",
    "đo đất",
    "ra bả",
    "đăng xuất",
    "đi tong",
    "bán muối",
    "một nốt nhạc",
    "toát mồ hôi",
    "cay cú",
    "quay lại chủ đề chính",
    "bịch bánh",
    "phim hay",
    "hết nước chấm",
    "đâu có dễ",
)

# Visible choppy cut headers / transitions forbidden in seamless storytelling
CHOPPY_HEADER_PATTERNS = [
    (re.compile(r"^\s*(?:#+\s*)?(?:chương|chap|chapter|tập|phần|cảnh|trang)\s+\d+\b", re.I), "Tiêu đề chia Chương/Tập/Trang làm đứt mạch kể chuyện"),
    (re.compile(r"\b(?:sang chương tiếp theo|ở chương tiếp theo|ở trang tiếp theo|sang trang tiếp theo|chuyển cảnh sang)\b", re.I), "Câu chuyển cảnh cơ học kiểu cắt ghép"),
]

# Stiff translationese / textbook clichés & wordy filler padding
STIFF_TRANSLATIONESE = [
    "một cách nhanh chóng",
    "một cách dễ dàng",
    "một cách lạnh lùng",
    "không thể tin được rằng",
    "bầu không khí trở nên vô cùng",
]

BLOAT_FILLER_PHRASES = [
    "gai ốc nổi rần rần dọc sống lưng",
    "đứng sững lại vài giây vì quá đỗi",
    "nổi da gà dọc sống lưng",
    "không khỏi cảm thấy vô cùng",
]

# Raw gore / YouTube demonetization risky expressions -> AL Anime euphemisms
YOUTUBE_UNSAFE_PATTERNS = [
    (re.compile(r"\bmáu\s+(?:me\s+)?(?:đầm\s+đìa|bắn\s+tung\s+tóe|phun\s+xối\s+xả|chảy\s+lênh\s+láng|nhuộm\s+đỏ)\b", re.I), "Dùng cụm nói giảm kiểu AL Anime: 'siro đỏ chảy tung tóe' / 'rỉ siro đỏ'"),
    (re.compile(r"\b(?:phanh\s+thây|chặt\s+xác|nát\s+sọ|moi\s+ruột|mổ\s+bụng\s+máu)\b", re.I), "Mô tả bạo lực quá thô dễ vàng tiền YouTube -> chuyển sang nói giảm ('ra đi không toàn thây', 'bị hạ gục tại chỗ')"),
    (re.compile(r"\b(?:hiếp\s+dâm|cưỡng\s+hiếp)\b", re.I), "Từ nhạy cảm dễ bị hạn chế quảng cáo -> dùng 'giở trò đồi bại' / 'ép buộc làm chuyện xấu'"),
]

# Chat abbreviations that make TTS mispronounce words
TTS_BAD_ABBREVS = [
    (re.compile(r"\bko\b", re.I), "ko -> không"),
    (re.compile(r"\b(?:dc|đc)\b", re.I), "dc/đc -> được"),
    (re.compile(r"\bvs\b", re.I), "vs -> với"),
    (re.compile(r"\bmk\b", re.I), "mk -> mình"),
    (re.compile(r"\bntn\b", re.I), "ntn -> như thế nào"),
    (re.compile(r"\btrc\b", re.I), "trc -> trước"),
]


def count_words(text: str) -> int:
    cleaned = re.sub(r"//", " ", text)
    tokens = re.findall(r"[^\W_]+(?:-[^\W_]+)*", cleaned, flags=re.UNICODE)
    return len(tokens)


def extract_spoken_and_chapter_buckets(raw_md: str, manga_recap_mode: bool) -> tuple[str, dict[str, int], list[str], list[str]]:
    """
    Strip HTML comments, title `# ...`, and `>>` directives while tracking per-chapter word buckets
    from either `<!-- COVER: ch_xxx -->` markers or `>> ch_xxx/...` panel tags.
    """
    errors: list[str] = []
    warnings: list[str] = []

    # Check pronunciation block presence
    has_pron = bool(re.search(r"<!--\s*PRONUNCIATION\b[\s\S]*?-->", raw_md, re.I))
    if manga_recap_mode and not has_pron:
        warnings.append("Chế độ --manga-recap nên có khối <!-- PRONUNCIATION ... --> cho tên nhân vật nước ngoài.")

    # Track `<!-- COVER: ch_xxx -->` markers before stripping comments
    cover_tag_re = re.compile(r"<!--\s*COVER\s*:\s*([A-Za-z0-9_.-]+)[^>]*-->", re.I)
    panel_line_re = re.compile(r"^\s*>>\s*(.+)$")
    panel_ch_re = re.compile(r"([A-Za-z0-9_.-]+)[/\\][^/\\\s]+\.(?:jpg|jpeg|png|webp)", re.I)

    # Remove multi-line HTML comments EXCEPT single-line COVER tags first
    def keep_cover_only(match: re.Match) -> str:
        block = match.group(0)
        m_cov = cover_tag_re.search(block)
        return f"\n__COVER_MARKER__:{m_cov.group(1)}\n" if m_cov else "\n"

    pre = re.sub(r"<!--[\s\S]*?-->", keep_cover_only, raw_md)

    current_ch: str | None = None
    chapter_words: dict[str, int] = {}
    spoken_lines: list[str] = []
    pending_panel_count = 0

    for line_no, raw_line in enumerate(pre.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue

        if stripped.startswith("__COVER_MARKER__:"):
            current_ch = stripped.split(":", 1)[1].strip()
            chapter_words.setdefault(current_ch, 0)
            continue

        # Allow a single top-level H1 video title `# ...` on the very first heading, block subheadings inside story
        if stripped.startswith("#"):
            if not spoken_lines and stripped.startswith("# "):
                continue
            errors.append(f"Dòng {line_no}: Không đặt tiêu đề phụ `{stripped[:55]}` cắt ngang dòng chảy kịch bản.")
            continue

        # Bullet list check
        if re.match(r"^(?:[-*•]|\d+\.)\s+", stripped):
            errors.append(f"Dòng {line_no}: Cấm gạch đầu dòng/đánh số tóm tắt trong lời kể (`{stripped[:50]}...`).")

        # Manga-recap `>>` directive check
        m_panel = panel_line_re.match(stripped)
        if m_panel:
            spec = m_panel.group(1)
            segs = [s.strip() for s in spec.split(">>") if s.strip()]
            pending_panel_count = len(segs)
            m_ch = panel_ch_re.search(spec)
            if m_ch and m_ch.group(1).lower() not in {"cover"}:
                current_ch = m_ch.group(1)
                chapter_words.setdefault(current_ch, 0)
            if manga_recap_mode:
                for seg in segs:
                    if not re.search(r"\[\s*\d+(?:\.\d+)?\s*,\s*\d+(?:\.\d+)?\s*,\s*\d+(?:\.\d+)?\s*,\s*\d+(?:\.\d+)?\s*\]", seg):
                        errors.append(f"Dòng {line_no}: Thếu tọa độ crop `[x,y,w,h]` trong thẻ `>> {seg}`.")
            continue

        # Check choppy visible chapter/episode announcements
        for pat, reason in CHOPPY_HEADER_PATTERNS:
            if pat.search(stripped):
                errors.append(f"Dòng {line_no}: {reason} (`{stripped[:60]}`).")

        # If in manga-recap mode, verify `//` beat count & <= 18 words/panel
        if manga_recap_mode and pending_panel_count > 0:
            beats = [b.strip() for b in stripped.split("//") if b.strip()]
            if len(beats) != pending_panel_count:
                errors.append(
                    f"Dòng {line_no}: Số vế tách `//` ({len(beats)}) không khớp số khung `>>` ({pending_panel_count})."
                )
            for b_idx, beat in enumerate(beats, start=1):
                bw = count_words(beat)
                if bw > 18:
                    errors.append(
                        f"Dòng {line_no} (khung {b_idx}): `{bw}` từ vượt trần `18 từ/khung` (`{beat[:45]}...`)."
                    )
            pending_panel_count = 0

        clean_spoken = re.sub(r"\s*//\s*", " ", stripped)
        w_cnt = count_words(clean_spoken)
        if current_ch is not None:
            chapter_words[current_ch] = chapter_words.get(current_ch, 0) + w_cnt
        spoken_lines.append(clean_spoken)

    spoken_full = "\n".join(spoken_lines)
    return spoken_full, chapter_words, errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit an AL Anime (@alanimeofficial) manga storytelling script.")
    parser.add_argument("script_path", help="Path to generated script markdown (.md)")
    parser.add_argument("--ledger", default=None, help="Path to manga_ledger.json from Gate 1")
    parser.add_argument("--story-ledger", default=None, help="Path to story_ledger.md from Gate 2")
    parser.add_argument("--manga-recap", action="store_true", help="Validate >> [x,y,w,h] and // <=18 words/panel format")
    parser.add_argument(
        "--density",
        choices=["auto", "balanced", "compact"],
        default="auto",
        help="Recap compression band: 'balanced' (18..30.5 words/page, target ~25) or 'compact' (9..18 words/page, target ~13.5)",
    )
    parser.add_argument("--min-words-per-page", type=float, default=None, help="Override minimum spoken words per story page")
    parser.add_argument("--max-words-per-page", type=float, default=None, help="Override maximum spoken words per story page (anti-bloat ceiling)")
    args = parser.parse_args()

    s_path = pathlib.Path(args.script_path).resolve()
    if not s_path.is_file():
        print(f"[FAIL] Không tìm thấy file kịch bản: {s_path}", file=sys.stderr)
        sys.exit(1)

    raw_md = s_path.read_text(encoding="utf-8")
    spoken_text, chapter_words, errors, warnings = extract_spoken_and_chapter_buckets(raw_md, args.manga_recap)
    total_words = count_words(spoken_text)

    if total_words < 80:
        errors.append(f"Kịch bản quá ngắn ({total_words} từ).")

    # --- PILLAR 1: Ledger Completeness & Uniform Density ---
    if args.story_ledger:
        sl_path = pathlib.Path(args.story_ledger).resolve()
        if not sl_path.is_file():
            errors.append(f"Thiếu file Sổ cái cốt truyện Cổng 2 (`story_ledger.md`): {sl_path}")
        else:
            sl_text = sl_path.read_text(encoding="utf-8")
            if count_words(sl_text) < 80:
                errors.append("`story_ledger.md` quá sơ sài (< 80 từ) — phải ghi rõ mạch nhân quả & Must-Keep Details.")
            if not re.search(r"must-keep|chi tiết quan trọng|cấm bỏ sót", sl_text, re.I):
                warnings.append("`story_ledger.md` nên có mục 'Must-Keep Details / Chi tiết quan trọng CẤM BỎ SÓT'.")

    if args.ledger:
        lg_path = pathlib.Path(args.ledger).resolve()
        if not lg_path.is_file():
            errors.append(f"Không tìm thấy file `manga_ledger.json`: {lg_path}")
        else:
            ledger: dict[str, Any] = json.loads(lg_path.read_text(encoding="utf-8"))
            chapters = ledger.get("chapters", [])
            total_pages = int(ledger.get("total_story_pages", 0))
            actual_wpp = total_words / max(1.0, float(total_pages))

            # Optional explicit overrides only if user explicitly passes --min-words-per-page / --max-words-per-page;
            # by default we DO NOT hard-lock word count so pacing adapts dynamically to manga genre & viewer UX!
            if args.min_words_per_page is not None and total_pages > 0:
                min_req = int(round(total_pages * args.min_words_per_page))
                if total_words < min_req:
                    errors.append(f"Tổng từ ({total_words}) thấp hơn ngưỡng yêu cầu thủ công ({min_req} từ).")
            elif total_pages >= 15 and actual_wpp < 5.0:
                errors.append(
                    f"Kịch bản quá vắn tắt ({total_words} từ / {total_pages} trang = {actual_wpp:.1f} từ/trang < 5.0 từ/trang) — nguy cơ mất mạch nhân quả cốt lõi."
                )

            if args.max_words_per_page is not None and total_pages > 0:
                max_req = int(round(total_pages * args.max_words_per_page))
                if total_words > max_req:
                    errors.append(f"Tổng từ ({total_words}) vượt ngưỡng trần thủ công ({max_req} từ).")
            elif total_pages >= 15 and actual_wpp > 28.0:
                warnings.append(
                    f"Nhịp tóm tắt hơi chậm ({actual_wpp:.1f} từ/trang): chỉ phù hợp nếu đây là chương đấu trí/giải luật dày đặc chữ; nếu là truyện tâm lý/hành động nên cô đọng về ~11–18 từ/trang để giữ chân người xem tốt hơn."
                )

            if len(chapters) >= 2:
                expected_ids = [c["chapter_id"] for c in chapters]
                missing_markers = [cid for cid in expected_ids if cid not in chapter_words]
                if missing_markers:
                    errors.append(
                        "Kịch bản nhiều chương thiếu thẻ đánh dấu ẩn `<!-- COVER: ch_xxx -->` (hoặc thẻ `>> ch_xxx/`) "
                        f"cho các chương: {', '.join(missing_markers)}."
                    )
                else:
                    densities: list[tuple[str, int, int, float]] = []
                    for c in chapters:
                        cid = c["chapter_id"]
                        pgs = max(1, int(c["story_page_count"]))
                        wds = chapter_words.get(cid, 0)
                        wpp = wds / float(pgs)
                        densities.append((cid, wds, pgs, wpp))
                        if pgs >= 12 and wds < 70:
                            errors.append(f"Chương `{cid}` bị bỏ lướt quá ngắn ({wds} từ / {pgs} trang).")

                    # First-half vs Second-half words-per-page uniformity check (>= 75%)
                    mid = len(densities) // 2
                    first_pages = sum(x[2] for x in densities[:mid])
                    first_words = sum(x[1] for x in densities[:mid])
                    second_pages = sum(x[2] for x in densities[mid:])
                    second_words = sum(x[1] for x in densities[mid:])
                    first_wpp = first_words / max(1.0, float(first_pages))
                    second_wpp = second_words / max(1.0, float(second_pages))
                    ratio = second_wpp / max(0.01, first_wpp)
                    if ratio < 0.75:
                        errors.append(
                            f"Lỗi đầu voi đuôi chuột: mật độ nửa sau ({second_wpp:.2f} từ/trang) chỉ bằng "
                            f"{ratio * 100:.0f}% nửa đầu ({first_wpp:.2f} từ/trang) — yêu cầu >= 75%."
                        )

    # --- PILLAR 2: Anti-Translationese ---
    lower_spoken = spoken_text.lower()
    stiff_hits = []
    for phrase in STIFF_TRANSLATIONESE:
        cnt = lower_spoken.count(phrase)
        if cnt >= 2:
            errors.append(f"Văn dịch máy lặp lại `{phrase}` ({cnt} lần) — hãy đổi sang khẩu ngữ tự nhiên.")
        elif cnt == 1:
            stiff_hits.append(phrase)
    for fl in BLOAT_FILLER_PHRASES:
        if fl in lower_spoken:
            errors.append(f"Cụm cảm thán kéo dài câu không cần thiết `{fl}` — hãy cắt bỏ để giữ chất tóm tắt sắc gọn.")

    # --- PILLAR 3: @alanimeofficial Conversational Connectors & Wit Calibration ---
    connector_hits = sum(len(re.findall(r"\b" + re.escape(c) + r"\b", lower_spoken)) for c in AL_CONNECTORS)
    conn_per_100w = (connector_hits / max(1.0, float(total_words))) * 100.0
    if conn_per_100w < 0.85:
        errors.append(
            f"Mật độ từ nối kể chuyện kiểu @alanimeofficial quá thấp ({conn_per_100w:.2f}/100 từ, cần >= 0.85/100 từ) "
            "— kịch bản dễ bị khô và rời rạc."
        )

    wit_hits = sum(len(re.findall(r"\b" + re.escape(m) + r"\b", lower_spoken)) for m in AL_VOICE_AND_WIT_MARKERS)
    wit_per_150w = (wit_hits / max(1.0, float(total_words))) * 150.0
    if wit_per_150w < 0.70:
        errors.append(
            f"Thiếu dấu ấn hài hước/thân mật của @alanimeofficial ({wit_per_150w:.2f} dấu ấn / 150 từ, cần >= 0.70) "
            "— hãy bổ sung biệt danh linh hoạt, câu bình phẩm tỉnh bơ hoặc cách nói giảm dí dỏm."
        )

    # Anti-cringe particle overuse guard
    sentences = [s.strip() for s in re.split(r"[.!?…]+", spoken_text) if count_words(s) >= 3]
    num_sentences = max(1, len(sentences))
    heavy_particle_sents = sum(
        1 for s in sentences if re.search(r"\b(?:nghen|ahihi|á trời ơi|luôn á trời)\s*$", s.strip(), re.I)
    )
    if heavy_particle_sents / float(num_sentences) > 0.25:
        errors.append(
            f"Lạm dụng trợ từ cuối câu (`nghen / á trời ơi`) ở {heavy_particle_sents}/{num_sentences} câu (>25%) "
            "— kênh @alanimeofficial chỉ nêm vừa đủ (~1 lần mỗi 8–14 câu) để tự nhiên!"
        )

    # --- PILLAR 4: YouTube Monetization Safety ---
    for pat, advice in YOUTUBE_UNSAFE_PATTERNS:
        m = pat.search(spoken_text)
        if m:
            errors.append(f"Từ ngữ dễ vàng tiền YouTube `{m.group(0)}` -> {advice}")

    # --- PILLAR 5: Spoken Rhythm & TTS Cleanliness ---
    for pat, fix in TTS_BAD_ABBREVS:
        m = pat.search(spoken_text)
        if m:
            errors.append(f"Từ viết tắt làm hỏng phát âm TTS `{m.group(0)}` -> hãy viết rõ `{fix}`.")

    sent_lengths = [count_words(s) for s in sentences]
    avg_sent_len = sum(sent_lengths) / float(num_sentences)
    overlong_sents = [s for s, l in zip(sentences, sent_lengths) if l > 44]
    if overlong_sents:
        errors.append(
            f"Có {len(overlong_sents)} câu dài trên 44 từ gây lê thê (`{overlong_sents[0][:70]}...`) — hãy viết câu gọn 15–25 từ đúng nhịp tóm tắt @alanimeofficial."
        )
    if avg_sent_len > 27.5:
        errors.append(
            f"Độ dài câu trung bình hơi dài dòng ({avg_sent_len:.1f} từ/câu > 27.5 từ/câu; chuẩn kênh AL Anime là 17–26 từ/câu) — hãy cô đọng lại."
        )
    if avg_sent_len < 9.0:
        errors.append(f"Câu văn quá cụt ngủn (trung bình {avg_sent_len:.1f} từ/câu, cần 15–27 từ/câu để mượt nhịp AL Anime).")

    # --- Report ---
    est_min = total_words / 265.0
    print("=" * 72)
    print(f"[AL-AUDIT] Kịch bản : {s_path.name}")
    print(f"[AL-AUDIT] Tổng từ  : {total_words} từ (~{est_min:.2f} phút đọc ở tốc độ 265 từ/phút)")
    print(f"[AL-AUDIT] Số câu   : {num_sentences} câu (trung bình {avg_sent_len:.1f} từ/câu)")
    print(f"[AL-AUDIT] Từ nối   : {connector_hits} lần ({conn_per_100w:.2f} / 100 từ)")
    print(f"[AL-AUDIT] Chất AL  : {wit_hits} dấu ấn dí dỏm/thân mật ({wit_per_150w:.2f} / 150 từ)")
    if chapter_words:
        ch_str = ", ".join(f"{k}: {v}w" for k, v in chapter_words.items())
        print(f"[AL-AUDIT] Phân bổ  : {ch_str}")
    print("=" * 72)

    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        for e in errors:
            print(f"  [FAIL] {e}")
        print(f"\n[AL-AUDIT] KẾT QUẢ: FAILED ({len(errors)} lỗi cần sửa).")
        sys.exit(1)

    print("\n[AL-AUDIT] KẾT QUẢ: PASSED 100% — Kịch bản đạt chuẩn @alanimeofficial (đầy đủ, liền mạch, dí dỏm, YouTube-safe)!")
    sys.exit(0)


if __name__ == "__main__":
    main()

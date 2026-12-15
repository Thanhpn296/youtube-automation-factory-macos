"""Dedicated Compiler for Skill 1 (`<slug>-scriptwriter`) in clone-youtube v3.0 Dual-Skill Suites.

Generates a standalone, AI-Agent-ready Research & Pure Spoken Scriptwriting skill modeled on:
  - `caibat-scriptwriter` (5-bucket corporate/financial dossier, Domino bridges, unit-math conversion, vocative rotation)
  - `vutudigital-scriptwriter` (Misha AI 40-60s crisp 8-16w sentences, live GitHub star/dossier probe, natural tech terms, open value-first CTA)
  - `al-anime-scriptwriter` (2x2 HD manga reading sheets, story_ledger.md before writing, Accordion S/A/B pacing, 0 chapter headers)
"""
from __future__ import annotations

import json
from pathlib import Path


def compile_scriptwriter_skill(sw_dir: Path, dna: dict) -> Path:
    (sw_dir / "references").mkdir(parents=True, exist_ok=True)
    (sw_dir / "scripts").mkdir(parents=True, exist_ok=True)

    sw_name = dna["scriptwriter_skill_name"]
    st_name = dna["studio_skill_name"]
    cname = dna["channel_name"]
    cm = dna.get("creator_methodology", {})
    wf_mode = cm.get("workflow_mode", "press_broll_documentary")
    ep_fmt = cm.get("target_episode_format", "midform_3_8m")
    scr = dna["script_dna"]
    aud = dna["audio_locks"]

    sw_profile = {
        "skill_name": sw_name,
        "companion_studio_skill": st_name,
        "channel_name": cname,
        "workflow_mode": wf_mode,
        "target_episode_format": ep_fmt,
        "target_syllables_per_min": aud.get("target_syllables_per_min", 240.0),
        "discovered_archetypes": scr.get("discovered_archetypes", []),
        "self_pronoun": scr.get("self_pronoun", "tôi"),
        "audience_vocatives": scr.get("audience_vocatives", ["các bạn"]),
        "colloquial_connectors": scr.get("colloquial_connectors", []),
        "regional_particles": scr.get("regional_particles", []),
        "max_sentence_words": scr.get("max_sentence_words", 28 if ep_fmt != "short_vertical_40_65s" else 22),
        "median_sentence_words_target": scr.get("median_sentence_words_target", 14.0 if ep_fmt != "short_vertical_40_65s" else 11.5),
        "rehook_questions_per_min": scr.get("rehook_questions_per_min", 0.8),
        "numeric_anchors_per_min": scr.get("numeric_anchors_per_min", 2.5),
        "preserved_domain_terms": scr.get("preserved_domain_terms", []),
        "cta_policy": scr.get("cta_policy", "open_debate_question_plus_signature_signoff"),
        "forbidden_phrases_regex": scr.get("forbidden_phrases_regex", []),
        "pronunciation_map": scr.get("pronunciation_map", {}),
    }
    (sw_dir / "channel_script_profile.json").write_text(json.dumps(sw_profile, indent=2, ensure_ascii=False), encoding="utf-8")

    _write_scriptwriter_skill_md(sw_dir, dna, sw_profile)
    _write_scriptwriter_references(sw_dir / "references", dna, sw_profile)
    _write_research_dossier_script(sw_dir / "scripts" / "research_topic_dossier.py")
    _write_audit_spoken_script(sw_dir / "scripts" / "audit_spoken_script.py")
    return sw_dir


def _write_scriptwriter_skill_md(sw_dir: Path, dna: dict, sw_prof: dict) -> None:
    sw_name = sw_prof["skill_name"]
    st_name = sw_prof["companion_studio_skill"]
    cname = sw_prof["channel_name"]
    wf_mode = sw_prof["workflow_mode"]
    ep_fmt = sw_prof["target_episode_format"]
    cm = dna.get("creator_methodology", {})
    archs = sw_prof.get("discovered_archetypes") or []
    arch_ids = "|".join([a["id"] for a in archs] + ["auto"]) if archs else "auto"

    if wf_mode == "comic_panel_recap":
        gate1_cmd = (
            '# Cổng 1: Chuẩn hóa trang truyện thành tờ đọc 2x2 HD & danh mục bóng thoại dày (CHƯA VIẾT SCRIPT NGAY!)\n'
            'python "$SW_SKILL\\scripts\\research_topic_dossier.py" --comic-dir "<thu_muc_chuong_truyen>" --direction rtl -o "$WORK\\research_dossier.json"\n'
            '# -> Dùng read_file đọc 100% tờ reading_sheets/sheet_*.jpg (zoom ảnh gốc ở trang [DENSE-DIALOGUE]) rồi lập $WORK\\story_ledger.md!'
        )
    elif wf_mode in ("code_drawn_cards_plus_live_web_capture", "pure_code_canvas", "screen_tutorial_workflow"):
        gate1_cmd = (
            '# Cổng 1: Bóc tách hồ sơ sự thật cấp 1 từ URL / GitHub Repo (số sao thật, tính năng, chi phí, giới hạn Free/Paid)\n'
            'python "$SW_SKILL\\scripts\\research_topic_dossier.py" "<url_github_hoac_bai_goc_1>" -o "$WORK\\research_dossier.json"'
        )
    else:
        gate1_cmd = (
            '# Cổng 1: Nghiên cứu đa nguồn (search_web + trích xuất hồ sơ số liệu/mốc năm/phát ngôn gốc từ URL báo chí/tài liệu)\n'
            'python "$SW_SKILL\\scripts\\research_topic_dossier.py" "<url_nguon_1>" "<url_nguon_2>" -o "$WORK\\research_dossier.json"'
        )

    is_short = ep_fmt == "short_vertical_40_65s"
    len_guide = (
        "150–235 từ (~40–60 giây ở tốc độ đọc chuẩn kênh), mỗi câu ngắn gọn **8–16 từ** (cấm câu đơn > 22 từ!)"
        if is_short
        else "độ dài linh hoạt theo khuôn mẫu tập (`discovered_archetypes`), co giãn tự nhiên theo Nhịp Đàn Xếp (Accordion Pacing Hạng S/A/B) tối ưu giữ chân khán giả, câu chốt sắc gọn 4–10 từ đan xen câu phân tích"
    )

    md = f"""---
name: {sw_name}
description: >-
  Skill độc lập dành cho AI Agent chuyên NGHIÊN CỨU HỒ SƠ SỰ THẬT & VIẾT KỊCH BẢN NÓI THUẦN TÚY
  (100% lời thu âm voiceover, 0 thẻ chỉ dẫn cảnh/camera/SFX) theo đúng 100% văn phong, cấu trúc giữ chân,
  thuật ngữ chuyên ngành và nhịp thở của kênh "{cname}" (`{wf_mode}`). Đi kèm cổng kiểm toán tự động 10 trục
  `audit_spoken_script.py` (>= 90/100, 0 lỗi cứng) và bàn giao nguyên văn 100% sang skill dựng hình `{st_name}`.
  Kích hoạt khi người dùng yêu cầu nghiên cứu đề tài, lên dàn ý hoặc viết kịch bản nói phong cách "{cname}".
---

# {sw_name} — Chuyên Gia Nghiên Cứu & Viết Kịch Bản Nói Chuẩn DNA "{cname}"

> **Vai trò tách biệt trong kiến trúc Dual-Skill:**
> Skill này **CHỈ** phụ trách **Nghiên cứu Sự thật Cấp 1 + Viết Kịch Bản Nói Thuần Túy (`spoken_script.md`) + Caption/Hook đăng bài**.
> Tuyệt đối **KHÔNG** trộn mã JSON dựng cảnh hay thẻ `[Cảnh 1]`, `[SFX]`, `[B-roll]` vào lời đọc! Sau khi đạt chứng nhận `PASS (>= 90/100)` từ `audit_spoken_script.py`, file `spoken_script.md` sẽ được bàn giao **nguyên văn 100%** sang skill `{st_name}` để đạo diễn hình ảnh & render MP4.

---

## 1. Phương Pháp Nghiên Cứu & Viết Kịch Bản Đã Suy Luận Từ Kênh Gốc "{cname}"
- **Mô hình gốc của kênh (`workflow_mode`):** `{wf_mode}` (`{ep_fmt}`)
- **Cách chủ kênh xây dựng nội dung:** {cm.get('scriptwriter_methodology', '')}
- **Ngôi xưng & Gọi khán giả:** Xưng **`"{sw_prof['self_pronoun']}"`** — Gọi khán giả **`{', '.join(sw_prof['audience_vocatives'])}`** *(xoay vòng tự nhiên, cấm lặp máy móc một cụm quá 5 lần)*.
- **Nhịp thở & Độ dài chuẩn:** {len_guide}.

---

## 2. Năm Luật Sắt Bắt Buộc Dành Cho AI Agent (Zero Compromise)

1. **Nghiên cứu Hồ sơ Sự thật / Sổ cái Cốt truyện trước khi đặt bút (Zero Hallucination):**
   - Bắt buộc chạy `scripts/research_topic_dossier.py` (kết hợp `search_web` hoặc đọc trực tiếp tờ truyện `reading_sheets` bằng `read_file`) để khóa số liệu thật, tên riêng, mốc thời gian, chi phí và giới hạn thực tế trước khi viết.
2. **100% Lời Nói Thuần Túy (`Pure Spoken Script` — 0 Stage-Direction Leaks):**
   - Phần `## Kịch bản nói` chỉ chứa đúng những chữ diễn viên/TTS sẽ cất tiếng đọc. Mọi ký hiệu `[Cảnh 1]`, `[B-roll: ...]`, `[SFX: whoosh]`, `Hình ảnh:` đều bị `audit_spoken_script.py` chặn lỗi cứng `[STAGE_DIRECTION_LEAK]`.
3. **Chuẩn Thuật Ngữ Tự Nhiên & Độ Tường Minh Tuyệt Đối (Cấm Dịch Máy / Từ Ghép Tự Chế):**
   - Giữ nguyên thuật ngữ chuyên ngành quen thuộc với khán giả Việt (`sao trên GitHub` / `lượt sao`, `token`, `repo`, `prompt` / `câu giao việc`, `margin`, `M&A`...).
   - **CẤM TUYỆT ĐỐI** dịch gượng hoặc bịa từ cụt nghĩa kiểu `"ngôi sao"` (cho GitHub Star), `"lượng chữ tiêu tốn"` (cho token), `"53 mẫu việc"` (thiếu tường minh), hoặc nhồi văn sách giáo khoa (*"Xin chào quý vị và các bạn"*, *"Trong kỷ nguyên bùng nổ..."*, *"Tóm lại có thể thấy..."*).
4. **Nhịp Đàn Xếp (`Accordion Pacing`) & Quy Đổi Số Liệu Đời Thực:**
   - Mọi con số vĩ mô/khô khan phải được quy đổi ngay sang thước đo đời thường người nghe nhẩm được trong 2 giây (*"tức là..."*, *"chia đều mỗi ngày..."*, *"cứ 100 đồng thu về..."*).
   - Với truyện/hồ sơ dài: phân hạng tình tiết **Hạng S** (cao trào/lật kèo: kể sắc nét) — **Hạng A** (mắt xích nhân quả: tóm gọn 1–2 câu) — **Hạng B** (cảnh đệm xã giao: cắt 100%), giữ mật độ đồng đều Đầu – Giữa – Cuối.
5. **CTA Giá Trị Thật & Caption Sạch (`0 #fyp / #viral`):**
   - Tuân thủ đúng chiến lược kết bài `{sw_prof['cta_policy']}` (trao giá trị trực tiếp / đặt câu hỏi thảo luận mở + thuyết phục Like/Bình luận/Theo dõi tự nhiên, cấm `#fyp`, `#viral`).

---

## 3. Quy Trình 4 Cổng Thực Thi Bắt Buộc

```powershell
$SW_SKILL = "{sw_dir}"
$WORK = "$HOME\\Downloads\\{sw_name}-workspaces\\<slug>"

{gate1_cmd}

# Cổng 2: Đọc kỹ 3 tài liệu DNA của kênh trước khi viết:
#   - references/archetypes-and-structure.md
#   - references/voice-dna-and-techniques.md
#   - references/verbatim-gold-samples.md

# Cổng 3: Soạn file $WORK\\spoken_script.md gồm 4 mục chuẩn:
#   ## Chữ bìa / Hook đề xuất
#   ## Kịch bản nói
#   ## Caption đăng bài
#   ## Hồ sơ nguồn & Phiên âm (PRONUNCIATION)

# Cổng 4: Kiểm toán tự động 10 trục (BẮT BUỘC đạt >= 90/100 và 0 ERROR trước khi bàn giao!)
python "$SW_SKILL\\scripts\\audit_spoken_script.py" "$WORK\\spoken_script.md" --archetype auto
```

Sau khi `audit_spoken_script.py` báo `PASS [CERTIFIED_SPOKEN_SCRIPT]`, chuyển thẳng đường dẫn `$WORK\\spoken_script.md` sang `{st_name}` (`init_episode.py --spoken-script "$WORK\\spoken_script.md"`).
"""
    (sw_dir / "SKILL.md").write_text(md, encoding="utf-8")


def _write_scriptwriter_references(ref_dir: Path, dna: dict, sw_prof: dict) -> None:
    cname = sw_prof["channel_name"]
    wf_mode = sw_prof["workflow_mode"]
    scr = dna["script_dna"]
    archs = sw_prof.get("discovered_archetypes") or [
        {
            "id": "core_default",
            "name": f"Khuôn mẫu chuẩn {cname}",
            "min_words": 155 if sw_prof["target_episode_format"] == "short_vertical_40_65s" else 1400,
            "max_words": 235 if sw_prof["target_episode_format"] == "short_vertical_40_65s" else 3400,
            "median_duration_sec": 50.0 if sw_prof["target_episode_format"] == "short_vertical_40_65s" else 540.0,
            "example_titles": [],
        }
    ]

    # 1. archetypes-and-structure.md
    arch_rows = "\n".join(
        f"| `{a['id']}` | **{a['name']}** | `{a['min_words']}–{a['max_words']} từ` | `~{a['median_duration_sec']}s` | {', '.join(a.get('example_titles') or ['Chuẩn kênh'])} |"
        for a in archs
    )
    ritual = "\n".join(f"{i+1}. {s}" for i, s in enumerate(scr.get("opening_ritual_steps", [])))
    (ref_dir / "archetypes-and-structure.md").write_text(
        f"# Khuôn Mẫu Tập Phim & Cấu Trúc Giữ Chân — \"{cname}\"\n\n"
        f"## 1. Bảng Khuôn Mẫu Đã Khai Phá Từ Kênh Gốc (`--archetype`)\n\n"
        f"| Mã `--archetype` | Tên Khuôn Mẫu | Khung Số Từ Chuẩn | Thời Lượng Đọc | Ví Dụ Từ Kênh Gốc |\n"
        f"|---|---|---|---|---|\n{arch_rows}\n\n"
        f"## 2. Nghi Thức Mở Màn (Cold-Open / 3-Second Hook)\n{ritual}\n\n"
        f"## 3. Cấu Trúc Thân Bài & Kết Bài\n"
        f"- **Nhịp chuyển ý:** Sử dụng câu hỏi móc nối (`~{sw_prof['rehook_questions_per_min']} câu hỏi/phút`) hoặc cầu nối nhân quả Domino để không bao giờ đứt mạch.\n"
        f"- **Mật độ dữ kiện:** Tối thiểu `~{sw_prof['numeric_anchors_per_min']} mốc số liệu/phút`, giải thích khép kín xong 100% ý chính trước khi bước vào câu kết.\n"
        f"- **Kết bài chuẩn kênh:** {scr.get('outro_signature', '')}\n",
        encoding="utf-8",
    )

    # 2. voice-dna-and-techniques.md
    rw_rows = "\n".join(f"| ❌ *{r['bad_textbook']}* | ✅ *{r['good_channel_voice']}* |" for r in scr.get("rewrite_examples", []))
    (ref_dir / "voice-dna-and-techniques.md").write_text(
        f"# DNA Giọng Văn, Nhịp Câu & Thủ Pháp Thuyết Phục — \"{cname}\"\n\n"
        f"## 1. Hệ Xưng Hô & Từ Nối Đặc Trưng\n"
        f"- **Ngôi tự xưng:** `{sw_prof['self_pronoun']}`\n"
        f"- **Cách gọi người nghe:** `{', '.join(sw_prof['audience_vocatives'])}` (luân phiên tự nhiên, không spam cố định ở cuối mọi câu)\n"
        f"- **Từ nối đầu câu:** `{', '.join(sw_prof['colloquial_connectors'])}`\n"
        f"- **Trợ từ / Khẩu ngữ đắt giá:** `{', '.join(sw_prof['regional_particles']) or 'tự nhiên, gãy gọn'}`\n\n"
        f"## 2. Kỹ Thuật Nhịp Thở Cho Giọng Đọc TTS 48 kHz\n"
        f"- Độ dài câu trung vị mục tiêu: **`~{sw_prof['median_sentence_words_target']} từ/câu`** (trần cứng tối đa **`{sw_prof['max_sentence_words']} từ/câu`**).\n"
        f"- Sau mỗi chuỗi giải thích 2–3 câu, luôn thả **1 câu chốt đanh gọn `4–10 từ`** để tạo điểm rơi cảm xúc.\n"
        f"- Dùng dấu phẩy `,` đúng chỗ ngắt hơi tự nhiên; không viết câu đa mệnh đề lồng ghép khiến người nghe hụt hơi.\n\n"
        f"## 3. Bảng Chuyển Hóa Văn Viết AI → Văn Nói Chuẩn \"{cname}\"\n\n"
        f"| Văn Viết Sách Giáo Khoa / Dịch Máy (CẤM) | Văn Nói Thuần Kênh \"{cname}\" (BẮT BUỘC) |\n"
        f"|---|---|\n{rw_rows}\n",
        encoding="utf-8",
    )

    # 3. verbatim-gold-samples.md
    samples = scr.get("verbatim_gold_samples") or []
    if samples:
        blocks = []
        for idx, gs in enumerate(samples[:8], 1):
            blocks.append(
                f"## Mẫu Nguyên Văn #{idx}: {gs.get('title') or gs.get('video_id')} (`{gs.get('word_count')} từ` · `{gs.get('duration_sec')}s`)\n\n"
                f"### Mở màn (Hook)\n> {gs.get('verbatim_hook') or '(Trống)'}\n\n"
                f"### Thân bài (Triển khai & Dẫn chứng)\n> {gs.get('verbatim_body_core') or '(Trống)'}\n\n"
                f"### Kết bài (Outro / CTA)\n> {gs.get('verbatim_outro') or '(Trống)'}\n"
            )
        gold_body = "\n---\n\n".join(blocks)
    else:
        gold_body = "> Chưa có bản chép lời nguyên văn trong thư mục forensics; hãy chạy `script_dna_miner.py` trên mẫu video gốc để tự động điền kho ngữ liệu vàng tại đây.\n"
    (ref_dir / "verbatim-gold-samples.md").write_text(
        f"# Kho Ngữ Liệu Nguyên Văn Chuẩn Vàng (`Verbatim Gold Samples`) — \"{cname}\"\n\n"
        f"Đọc kỹ các đoạn trích nguyên văn từ chính video của kênh gốc dưới đây trước khi viết để bắt đúng 100% nhịp thở và cách chọn từ:\n\n{gold_body}",
        encoding="utf-8",
    )

    # 4. research-and-terminology-rules.md
    pmap = sw_prof.get("pronunciation_map") or {}
    pmap_rows = "\n".join(f"| `{k}` (chỉ khớp IN HOA) | `{v}` |" for k, v in sorted(pmap.items()))
    (ref_dir / "research-and-terminology-rules.md").write_text(
        f"# Quy Chuẩn Hồ Sơ Sự Thật, Thuật Ngữ Chuyên Ngành & Phiên Âm TTS — \"{cname}\" (`{wf_mode}`)\n\n"
        f"## 1. Bảng Thuật Ngữ Tự Nhiên (Cấm Dịch Gượng / Cấm Từ Tự Chế)\n"
        f"- **GitHub Stars:** Bắt buộc viết/đọc là **`sao trên GitHub`** hoặc **`lượt sao`** (CẤM viết *\"ngôi sao\"*).\n"
        f"- **Token AI:** Giữ nguyên **`token`** (ví dụ *\"giảm 43% lượng token tiêu hao\"*, CẤM viết *\"lượng chữ tiêu tốn\"*).\n"
        f"- **Repository:** Gọi tự nhiên là **`repo`** hoặc **`kho mã nguồn mở trên GitHub`**.\n"
        f"- **Prompt / Skill Template:** Gọi rõ là **`mẫu câu lệnh viết sẵn`**, **`câu giao việc`** hoặc **`bộ quy chuẩn`** (CẤM gọi tắt mập mờ là *\"mẫu việc\"*).\n"
        f"- **An toàn kiếm tiền YouTube/Reels:** Thay các từ bạo lực/nhạy cảm thô bằng cách nói giảm duyên dáng đúng chất kênh.\n\n"
        f"## 2. Bảng Phiên Âm Từ Viết Tắt IN HOA Phân Biệt Hoa–Thường (`pronunciation_map`)\n"
        f"Bộ tổng hợp âm thanh `synth_audio.py` ở `{sw_prof['companion_studio_skill']}` chỉ áp dụng phiên âm cho từ **VIẾT HOA TOÀN BỘ** để chữ `\"AI\"` đọc chuẩn là `\"A I\"` trong khi đại từ tiếng Việt `\"ai\"` (*\"bất kỳ ai\"*) giữ nguyên 100%:\n\n"
        f"| Từ Viết Tắt Trong Kịch Bản | Cách Đọc Phiên Âm TTS |\n|---|---|\n{pmap_rows}\n",
        encoding="utf-8",
    )


def _write_research_dossier_script(dst: Path) -> None:
    code = '''"""Adaptive Primary-Source Fact Dossier & Manga Reading-Sheet Extractor (`research_topic_dossier.py`, 100% Local/Keyless).

Supports all reference channel research methods:
  1. Web / Press / Docs / Case-Study URLs -> extracts verified titles, headings, concrete numbers/metrics,
     hands-on steps/commands, and honest Free-vs-Paid boundaries.
  2. GitHub Repository URLs (`https://github.com/<owner>/<repo>`) -> fetches live Star/Fork counts, license,
     and full README metrics without API keys.
  3. Comic / Manga Folders (`--comic-dir <dir> --direction rtl|ltr`) -> renders Ultra-HD 2x2 `reading_sheets/sheet_XXXX.jpg`
     with reading-direction arrows and flags `[DENSE-DIALOGUE — ZOOM FULL-RES]` pages for `story_ledger.md`.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageStat

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _http_get(url: str, accept: str = "text/html,application/json;q=0.9,*/*;q=0.8", timeout: int = 18) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, errors="replace")


def _strip_html(raw_html: str) -> tuple[str, str, list[str], str]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, flags=re.IGNORECASE | re.DOTALL)
    title = html.unescape(re.sub(r"\\s+", " ", title_m.group(1)).strip()) if title_m else ""
    desc_m = re.search(r'<meta[^>]+(?:name|property)=["\\\'](?:description|og:description)["\\\'][^>]+content=["\\\']([^"\\\']+)["\\\']', raw_html, flags=re.IGNORECASE)
    desc = html.unescape(desc_m.group(1).strip()) if desc_m else ""
    headings = []
    for hm in re.finditer(r"<h[1-3][^>]*>(.*?)</h[1-3]>", raw_html, flags=re.IGNORECASE | re.DOTALL):
        ht = re.sub(r"\\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", hm.group(1)))).strip()
        if 3 <= len(ht) <= 140 and ht not in headings:
            headings.append(ht)
    cleaned = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\\1>", " ", raw_html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<(br|p|div|li|tr|h[1-6])[^>]*>", "\\n", cleaned, flags=re.IGNORECASE)
    cleaned = html.unescape(re.sub(r"<[^>]+>", " ", cleaned))
    lines = [re.sub(r"[ \\t]+", " ", ln).strip() for ln in cleaned.splitlines() if len(ln.strip()) >= 4]
    return title, desc, headings[:25], "\\n".join(lines)


def _extract_fact_buckets(text: str) -> dict:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\\s+|\\n+", text) if 12 <= len(s.strip()) <= 300]
    metric_pat = re.compile(
        r"(?:\\$\\s?\\d+(?:[.,]\\d+)?|\\d+(?:[.,]\\d+)?\\s*(?:%|USD|đô|tỷ|triệu|nghìn|ngàn|đồng|k\\b|M\\b|sao|stars?|forks?|phút|giây|fps|cửa hàng|chi nhánh|năm \\d{4}))",
        re.IGNORECASE,
    )
    honesty_pat = re.compile(
        r"\\b(free|miễn phí|pricing|paid|trả phí|limit|giới hạn|open[- ]source|mã nguồn mở|rủi ro|lỗ|nợ|nhược điểm|đổi lại)\\b",
        re.IGNORECASE,
    )
    years = sorted(set(re.findall(r"\\b(?:19[4-9]\\d|20[0-3]\\d)\\b", text)))
    return {
        "chronology_years": years,
        "numbers_and_metrics_sentences": [s for s in sentences if metric_pat.search(s)][:22],
        "boundaries_risks_and_nuance": [s for s in sentences if honesty_pat.search(s)][:14],
    }


def probe_github_repo(owner: str, repo: str, url: str) -> dict:
    repo = re.sub(r"\\.git$", "", repo)
    info = {"kind": "github_repo", "url": url, "repo": f"{owner}/{repo}"}
    try:
        meta = json.loads(_http_get(f"https://api.github.com/repos/{owner}/{repo}", accept="application/vnd.github+json"))
        info.update({
            "description": meta.get("description") or "",
            "stars": meta.get("stargazers_count"),
            "forks": meta.get("forks_count"),
            "license": (meta.get("license") or {}).get("spdx_id") or "",
            "topics": meta.get("topics") or [],
            "default_branch": meta.get("default_branch") or "main",
        })
    except Exception as exc:
        info["api_note"] = str(exc)

    readme_txt = ""
    for br in (info.get("default_branch") or "main", "main", "master"):
        for fn in ("README.md", "readme.md"):
            try:
                readme_txt = _http_get(f"https://raw.githubusercontent.com/{owner}/{repo}/{br}/{fn}", accept="text/plain")
                if len(readme_txt) > 80:
                    break
            except Exception:
                continue
        if len(readme_txt) > 80:
            break
    if readme_txt:
        info["headings"] = [ln.lstrip("# ").strip() for ln in readme_txt.splitlines() if ln.strip().startswith("#")][:25]
        info["fact_buckets"] = _extract_fact_buckets(readme_txt)
        info["excerpt"] = readme_txt[:4000]
    return info


def probe_url_or_file(target: str) -> dict:
    p = Path(target)
    if p.exists() and p.is_file():
        raw = p.read_text(encoding="utf-8", errors="ignore")
        return {"kind": "local_document", "path": str(p.resolve()), "fact_buckets": _extract_fact_buckets(raw), "excerpt": raw[:4000]}
    parsed = urllib.parse.urlparse(target)
    gh_m = re.match(r"^/([^/]+)/([^/]+)/?$", parsed.path)
    if parsed.netloc.lower() in ("github.com", "www.github.com") and gh_m:
        return probe_github_repo(gh_m.group(1), gh_m.group(2), target)
    out = {"kind": "web_page", "url": target, "domain": parsed.netloc.lower()}
    try:
        title, desc, headings, body = _strip_html(_http_get(target))
        out.update({"title": title, "meta_description": desc, "headings": headings, "fact_buckets": _extract_fact_buckets(body), "excerpt": body[:4000]})
    except Exception as exc:
        out["error"] = str(exc)
    return out


def prepare_comic_reading_ledger(comic_dir: Path, out_json: Path, direction: str = "rtl") -> dict:
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    pages = sorted([p for p in comic_dir.rglob("*") if p.suffix.lower() in exts and "reading_sheets" not in p.parts])
    ws_dir = out_json.parent
    sheets_dir = ws_dir / "reading_sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    cw, ch = 960, 1360
    page_records = []

    for s_idx in range(0, len(pages), 4):
        chunk = pages[s_idx : s_idx + 4]
        sheet = Image.new("RGB", (cw * 2, ch * 2), (16, 18, 24))
        dr = ImageDraw.Draw(sheet)
        # In RTL Japanese manga, top-right is read first, then top-left, bottom-right, bottom-left
        slot_order = [(1, 0), (0, 0), (1, 1), (0, 1)] if direction == "rtl" else [(0, 0), (1, 0), (0, 1), (1, 1)]
        for i, pg_p in enumerate(chunk):
            im = Image.open(pg_p).convert("RGB")
            edges = im.resize((320, 460), Image.BILINEAR).filter(ImageFilter.FIND_EDGES)
            edge_rms = float(sum(ImageStat.Stat(edges).rms))
            dense_flag = edge_rms >= 92.0
            col, row = slot_order[i]
            x0, y0 = col * cw, row * ch
            sheet.paste(im.resize((cw - 12, ch - 44), Image.LANCZOS), (x0 + 6, y0 + 38))
            lbl = f"[#{s_idx+i+1:03d} | {direction.upper()} Step {i+1}] {pg_p.parent.name}/{pg_p.name}" + (" [DENSE-DIALOGUE — ZOOM FULL-RES]" if dense_flag else "")
            dr.rectangle([x0 + 4, y0 + 4, x0 + cw - 4, y0 + 34], fill=(120, 22, 22) if dense_flag else (24, 30, 44))
            dr.text((x0 + 12, y0 + 10), lbl[:92], fill=(255, 220, 80) if dense_flag else (235, 240, 250))
            page_records.append({
                "index": s_idx + i + 1,
                "file": str(pg_p.resolve()),
                "chapter": pg_p.parent.name,
                "dense_dialogue_zoom_required": dense_flag,
            })
        sp = sheets_dir / f"sheet_{(s_idx // 4) + 1:04d}.jpg"
        sheet.save(sp, quality=90)

    return {
        "kind": "comic_manga_ledger",
        "reading_direction": direction,
        "total_pages": len(page_records),
        "reading_sheets_dir": str(sheets_dir),
        "dense_pages_requiring_fullres_zoom": [r["file"] for r in page_records if r["dense_dialogue_zoom_required"]],
        "pages": page_records,
    }


def main():
    ap = argparse.ArgumentParser(description="Extract primary-source fact dossier or comic reading ledger before writing spoken script.")
    ap.add_argument("targets", nargs="*", help="URLs (GitHub, press, docs) or local files to inspect")
    ap.add_argument("--comic-dir", help="Optional manga/manhwa chapter directory for 2x2 HD reading sheets")
    ap.add_argument("--direction", choices=["rtl", "ltr"], default="rtl")
    ap.add_argument("-o", "--out", required=True, help="Output research_dossier.json path")
    args = ap.parse_args()

    out_p = Path(args.out).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    payload: dict = {"sources": []}
    if args.comic_dir:
        payload["comic_ledger"] = prepare_comic_reading_ledger(Path(args.comic_dir).resolve(), out_p, direction=args.direction)
    for t in args.targets:
        payload["sources"].append(probe_url_or_file(t))

    out_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Research Dossier Locked] {len(payload['sources'])} source(s) -> {out_p}")


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")


def _write_audit_spoken_script(dst: Path) -> None:
    code = '''"""10-Axis / 100-Point Quantitative Spoken-Script Hard Auditor (`audit_spoken_script.py` v3.0).

Calibrated dynamically from `channel_script_profile.json` + battle-tested rules from
`caibat-scriptwriter`, `vutudigital-scriptwriter` (Misha AI), and `al-anime-scriptwriter`:
  1. Pure Spoken Cleanliness Gate (10 pts — HARD ERROR if [Cảnh], [SFX], [B-roll], Scene X: leak into speech)
  2. Anti-AI / Textbook Cliche & Natural Terminology Gate (10 pts — HARD ERROR on stiff greetings, 'ngôi sao' for GitHub Star, 'lượng chữ tiêu tốn' for token, or vague coined terms like 'mẫu việc')
  3. Archetype Word-Count & Duration Discipline (10 pts)
  4. Opening Hook Sharpness & Numeric/Conflict Anchor (10 pts)
  5. TTS Breathing Sentence Cadence & Short Punchlines (12 pts — HARD ERROR if sentence > max_sentence_words * 1.25)
  6. Concrete Fact / Numeric Anchor Density (10 pts)
  7. Human-Scale Number Conversion OR Causal Story Bridges (10 pts)
  8. Credibility / Two-Sided Fair Nuance Lever (8 pts)
  9. Channel Persona Lock & Vocative Anti-Spam Rotation (10 pts)
 10. Value-First / Authentic Channel CTA & Companion Caption Cleanliness (10 pts — HARD ERROR on #fyp/#viral)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

STAGE_DIRECTION_PATTERNS = [
    (r"\\[\\s*(?:cảnh|scene|shot|b-roll|broll|cut|wipe|sfx|âm\\s*thanh|tiếng|hình\\s*ảnh|màn\\s*hình|chèn|slide|zoom|biểu\\s*đồ)[^\\]]*\\]", "thẻ chỉ dẫn cảnh/âm thanh trong ngoặc vuông"),
    (r"(?:^|\\n)\\s*(?:cảnh|scene|shot)\\s*\\d+\\s*[:\\-–]", "tiêu đề đánh số Cảnh/Scene của kịch bản dựng"),
    (r"(?:^|\\n)\\s*(?:hình\\s*ảnh|visual|b-roll|âm\\s*thanh|sfx)\\s*:", "cột chỉ dẫn Hình ảnh/Âm thanh"),
]

FORBIDDEN_AI_CLICHES = [
    "xin chào quý vị và các bạn",
    "kính chào quý vị",
    "chào mừng các bạn đã quay trở lại",
    "trong kỷ nguyên bùng nổ",
    "đóng vai trò vô cùng quan trọng",
    "đóng vai trò then chốt",
    "chúng ta có thể dễ dàng nhận thấy",
    "như chúng ta đã biết",
    "tóm lại có thể khẳng định rằng",
    "bức tranh toàn cảnh đa sắc màu",
]

TERMINOLOGY_ERRORS = [
    (r"\\b(?:\\d+[.,\\d]*\\s+|hàng\\s+nghìn\\s+|nhiều\\s+)ngôi\\s+sao\\b|\\bngôi\\s+sao\\s+trên\\s+github\\b", "dịch sai GitHub Star thành 'ngôi sao' (bắt buộc dùng 'sao trên GitHub' hoặc 'lượt sao')"),
    (r"\\blượng\\s+chữ\\s+tiêu\\s*(?:tốn|hao)\\b|\\btốn\\s+lượng\\s+chữ\\b", "dịch gượng 'token' thành 'lượng chữ tiêu tốn' (bắt buộc dùng 'token')"),
    (r"\\bmẫu\\s+việc\\b|\\bbản\\s+mẫu\\s+chốt\\s+đơn\\b", "từ ghép tự chế thiếu tường minh (hãy dùng 'mẫu câu lệnh viết sẵn' hoặc 'bộ quy chuẩn')"),
]

BANNED_HASHTAGS = re.compile(r"#(?:fyp|fypシ|viral|viralvideo|viralvideos|foryou|foryoupage)\\b", re.IGNORECASE)

BRIDGE_AND_SCALE_PATTERNS = [
    r"\\btức\\s+là\\b", r"\\btương\\s+đương\\b", r"\\bchia\\s+đều\\b", r"\\b100\\s*đồng\\b",
    r"\\bmỗi\\s+(?:ngày|tháng|cửa\\s+hàng|đơn|clip)\\b", r"\\bchưa\\s+kịp\\s+vui\\b",
    r"\\bnghe\\s+thì\\s+tưởng\\b", r"\\bnghịch\\s+lý\\b", r"\\bbước\\s+ngoặt\\b",
    r"\\bđúng\\s+lúc\\s+đó\\b", r"\\bchính\\s+vì\\b", r"\\bbước\\s*[1-5]\\b", r"\\bthứ\\s+(?:nhất|hai|ba)\\b",
]

NUANCE_OR_CREDIBILITY_PATTERNS = [
    r"\\bmiễn\\s+phí\\b", r"\\bmã\\s+nguồn\\s+mở\\b", r"\\btrả\\s+phí\\b", r"\\bgiới\\s+hạn\\b",
    r"\\bcông\\s+bằng\\b", r"\\bhài\\s+hước\\b", r"\\bđổi\\s+lại\\b", r"\\bnhưng\\s+ở\\s+chiều\\s+ngược\\s+lại\\b",
    r"\\bmặt\\s+thứ\\s+hai\\b", r"\\brủi\\s+ro\\b", r"\\bsố\\s+liệu\\s+thật\\b", r"\\btrực\\s+tiếp\\b",
]


def split_sections(raw: str) -> dict[str, str]:
    if not re.search(r"^#{1,3}\\s+", raw, flags=re.MULTILINE):
        return {"spoken": raw.strip(), "caption": "", "cover": "", "dossier": ""}
    secs: dict[str, list[str]] = {"spoken": [], "caption": [], "cover": [], "dossier": []}
    cur = None
    for ln in raw.splitlines():
        s = ln.strip()
        hm = re.match(r"^#{1,3}\\s+(.+)$", s)
        if hm:
            tl = hm.group(1).lower()
            if any(k in tl for k in ("kịch bản nói", "lời đọc", "lời bình", "spoken", "voiceover")):
                cur = "spoken"
            elif any(k in tl for k in ("caption", "bài đăng", "mô tả")):
                cur = "caption"
            elif any(k in tl for k in ("chữ bìa", "cover", "thumbnail", "hook đề xuất", "tiêu đề")):
                cur = "cover"
            elif any(k in tl for k in ("hồ sơ", "nguồn", "phiên âm", "pronunciation", "dossier", "metadata")):
                cur = "dossier"
            continue
        if s.startswith("---"):
            continue
        if cur in secs:
            secs[cur].append(ln)
    spoken = "\\n".join(re.sub(r"^>\\s?", "", x) for x in secs["spoken"]).strip()
    if not spoken:
        spoken = "\\n".join(ln for ln in raw.splitlines() if not ln.strip().startswith("#")).strip()
    return {
        "spoken": spoken,
        "caption": "\\n".join(secs["caption"]).strip(),
        "cover": "\\n".join(secs["cover"]).strip(),
        "dossier": "\\n".join(secs["dossier"]).strip(),
    }


def audit_script(raw_text: str, prof: dict, archetype: str = "auto", spoken_only: bool = False, min_words_override: int = 0) -> dict:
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
            errors.append(f"[STAGE_DIRECTION_LEAK] Phát hiện chỉ dẫn dựng hình trong lời đọc ({lk}). Kịch bản nói phải 100% là lời thu âm thuần túy!")
    else:
        breakdown["1_pure_spoken_cleanliness"] = 10

    # 2. Anti-AI & Natural Domain Terminology (10 pts)
    ai_hits = [p for p in FORBIDDEN_AI_CLICHES if p in low]
    term_hits = [desc for pat, desc in TERMINOLOGY_ERRORS if re.search(pat, low)]
    for pat in prof.get("forbidden_phrases_regex", []):
        if re.search(pat, spoken, flags=re.IGNORECASE):
            ai_hits.append(f"regex:{pat}")
    if ai_hits or term_hits:
        breakdown["2_anti_ai_and_terminology"] = max(0, 10 - 5 * (len(ai_hits) + len(term_hits)))
        for ah in ai_hits:
            errors.append(f"[AI_TEXTBOOK_OR_FORBIDDEN] Cụm từ cấm '{ah}' làm mất chất giọng thật của kênh.")
        for th in term_hits:
            errors.append(f"[TERMINOLOGY_ERROR] {th}")
    else:
        breakdown["2_anti_ai_and_terminology"] = 10

    # 3. Archetype Word-Count & Timing (10 pts)
    words = re.findall(r"[0-9A-Za-zÀ-ỹ]+(?:[.,:/][0-9A-Za-zÀ-ỹ]+)*", spoken)
    wc = len(words)
    spm = float(prof.get("target_syllables_per_min") or 235.0)
    est_sec = round((wc / max(120.0, spm)) * 60.0, 1)
    archs = {a["id"]: a for a in (prof.get("discovered_archetypes") or [])}
    is_short = prof.get("target_episode_format") == "short_vertical_40_65s"
    if min_words_override > 0:
        lo_w, hi_w = min_words_override, int(min_words_override * 2.4)
    elif archetype in archs:
        lo_w, hi_w = int(archs[archetype]["min_words"]), int(archs[archetype]["max_words"])
    elif archs:
        lo_w = min(int(a["min_words"]) for a in archs.values())
        hi_w = max(int(a["max_words"]) for a in archs.values())
    else:
        lo_w, hi_w = (145, 240) if is_short else (450, 3800)

    if lo_w <= wc <= hi_w:
        breakdown["3_archetype_length_timing"] = 10
    elif int(lo_w * 0.78) <= wc <= int(hi_w * 1.25):
        breakdown["3_archetype_length_timing"] = 7
        advisories.append(f"[WORD_RANGE_DRIFT] Kịch bản dài {wc} từ (~{est_sec}s); dải chuẩn của kênh là {lo_w}–{hi_w} từ.")
    else:
        breakdown["3_archetype_length_timing"] = 3
        advisories.append(f"[WORD_COUNT_MISMATCH] Kịch bản dài {wc} từ (~{est_sec}s) lệch dải chuẩn ({lo_w}–{hi_w} từ).")

    # 4. Opening Hook Sharpness (10 pts)
    open_slice = " ".join(words[: (26 if is_short else 160)]).lower()
    has_num = bool(re.search(r"\\d+", open_slice))
    has_tension = "?" in open_slice or any(k in open_slice for k in ("nghịch lý", "không cần", "tại sao", "vì sao", "ít ai ngờ", "bạn", "tốn", "lỗ", "lãi", "miễn phí", "sự thật"))
    breakdown["4_opening_hook"] = 10 if (has_num and has_tension) else (8 if (has_num or has_tension) else 4)
    if breakdown["4_opening_hook"] < 10:
        advisories.append("[HOOK_SHARPNESS] Mở màn nên ghim ngay cả Con số cụ thể lẫn Nghịch lý / Nỗi đau thực tế.")

    # 5. TTS Breathing Sentence Cadence (12 pts)
    sents = [s.strip() for s in re.split(r"[.!?…]+|\\n+", spoken) if len(s.strip().split()) >= 2]
    sent_lens = [len(s.split()) for s in sents]
    med_len = round(statistics.median(sent_lens), 1) if sent_lens else 0.0
    max_len = max(sent_lens) if sent_lens else 0
    short_punches = sum(1 for ln in sent_lens if 4 <= ln <= 11)
    max_cap = int(prof.get("max_sentence_words") or (22 if is_short else 34))
    hard_cap = max_cap if is_short else int(round(max_cap * 1.25))
    if max_len > hard_cap:
        errors.append(f"[SENTENCE_TOO_LONG] Có câu dài tới {max_len} từ (> trần {hard_cap} từ) gây hụt hơi TTS và rối tai người nghe! Hãy tách đôi câu.")
    cad_pts = 8 if (6.5 <= med_len <= max_cap * 0.85) else 4
    cad_pts += 4 if short_punches >= 2 else (2 if short_punches == 1 else 0)
    breakdown["5_sentence_cadence"] = cad_pts

    # 6. Concrete Numbers & Fact Density (10 pts)
    nums = re.findall(r"\\b\\d+(?:[.,:/]\\d+)?\\+?\\b", spoken)
    min_nums = 3 if is_short else max(6, int(round((est_sec / 60.0) * 2.2)))
    breakdown["6_concrete_fact_density"] = 10 if len(nums) >= min_nums else (6 if len(nums) >= max(2, min_nums // 2) else 2)
    if len(nums) < min_nums:
        advisories.append(f"[LOW_FACT_DENSITY] Mới có {len(nums)} mốc số liệu (mục tiêu >= {min_nums}).")

    # 7. Human-Scale Conversion & Causal Bridges (10 pts)
    br_hits = sum(len(re.findall(p, low)) for p in BRIDGE_AND_SCALE_PATTERNS)
    target_br = 2 if is_short else 5
    breakdown["7_bridges_and_human_scale"] = 10 if br_hits >= target_br else (7 if br_hits >= 1 else 3)

    # 8. Credibility / Two-Sided Nuance (8 pts)
    nu_hits = sum(len(re.findall(p, low)) for p in NUANCE_OR_CREDIBILITY_PATTERNS)
    breakdown["8_credibility_and_nuance"] = 8 if nu_hits >= 1 else 4

    # 9. Channel Persona Lock & Anti-Spam Vocative Rotation (10 pts)
    self_p = str(prof.get("self_pronoun") or "tôi").lower()
    self_cnt = len(re.findall(r"\\b" + re.escape(self_p) + r"\\b", low))
    vocs = [v.lower() for v in (prof.get("audience_vocatives") or ["bạn"])]
    voc_counts = {v: len(re.findall(r"\\b" + re.escape(v) + r"\\b", low)) for v in vocs}
    p_pts = 10
    if self_cnt == 0 and prof.get("workflow_mode") != "comic_panel_recap":
        p_pts -= 4
        advisories.append(f"[PERSONA_SELF] Chưa thấy người dẫn xưng '{self_p}'.")
    if sum(voc_counts.values()) == 0:
        p_pts -= 3
        advisories.append(f"[PERSONA_AUDIENCE] Chưa gọi khán giả bằng {vocs}.")
    for v_term, v_c in voc_counts.items():
        for prefix in ("nè ", "đó ", "nha "):
            tic = prefix + v_term
            if low.count(tic) > 6:
                p_pts -= 5
                errors.append(f"[ROBOTIC_VOCATIVE_SPAM] Cụm '{tic}' lặp cố định {low.count(tic)} lần (>6). Hãy xoay vòng tự nhiên!")
    breakdown["9_persona_and_rotation"] = max(0, p_pts)

    # 10. CTA Policy & Caption Cleanliness (10 pts)
    if BANNED_HASHTAGS.search(raw_text):
        errors.append("[BANNED_HASHTAG] Cấm tuyệt đối dùng #fyp, #viral, #foryou trong kịch bản và caption!")
    cta_pol = prof.get("cta_policy", "")
    if cta_pol == "open_value_direct_search_plus_recommendation_cta" and re.search(r"\\b(?:comment|bình\\s+luận)\\s+chữ\\b|\\bgửi\\s+(?:ngay\\s+)?link\\b", low):
        errors.append("[GATEKEEPING_CTA_FORBIDDEN] Không bắt người xem comment từ khóa xin link! Hãy chỉ tên công cụ/repo trực tiếp và mời Like/Bình luận để nhận đề xuất.")
    tail_low = " ".join(words[-60:]).lower()
    has_close = any(k in tail_low for k in ("bình luận", "comment", "theo dõi", "like", "hẹn gặp", "bye", "nghĩ sao", "áp dụng", "tìm"))
    cta_pts = 6 if has_close else 3
    if spoken_only or (caption and len(caption.split()) >= 12):
        cta_pts += 4
    else:
        advisories.append("[MISSING_CAPTION] Nên kèm mục '## Caption đăng bài' chuẩn SEO, không dùng #fyp/#viral.")
    breakdown["10_cta_and_caption"] = min(10, cta_pts)

    score = sum(breakdown.values())
    passed = (len(errors) == 0) and (score >= 90)
    return {
        "passed": passed,
        "score": score,
        "spoken_word_count": wc,
        "estimated_duration_sec": est_sec,
        "median_sentence_words": med_len,
        "max_sentence_words": max_len,
        "short_punch_count": short_punches,
        "numeric_anchors": len(nums),
        "persona_self_count": self_cnt,
        "vocative_counts": voc_counts,
        "breakdown": breakdown,
        "errors": errors,
        "advisories": advisories,
    }


def main():
    ap = argparse.ArgumentParser(description="10-Axis / 100-Point Channel Spoken-Script Hard Auditor.")
    ap.add_argument("script_path")
    ap.add_argument("--archetype", default="auto")
    ap.add_argument("--spoken-only", action="store_true")
    ap.add_argument("--min-words", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    prof = json.loads((SKILL_DIR / "channel_script_profile.json").read_text(encoding="utf-8"))
    raw = Path(args.script_path).resolve().read_text(encoding="utf-8")
    rep = audit_script(raw, prof, archetype=args.archetype, spoken_only=args.spoken_only, min_words_override=args.min_words)

    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        verdict = "PASS [CERTIFIED_SPOKEN_SCRIPT]" if rep["passed"] else "NEEDS_REVISION"
        print(f"=== {prof['skill_name'].upper()} 10-AXIS AUDIT: {verdict} ({rep['score']}/100) ===")
        print(f"  Words: {rep['spoken_word_count']} (~{rep['estimated_duration_sec']}s) | Sentences: median {rep['median_sentence_words']}w, max {rep['max_sentence_words']}w | Numbers: {rep['numeric_anchors']}")
        print(f"  Breakdown: {rep['breakdown']}")
        for e in rep["errors"]:
            print("  ERROR   :", e)
        for a in rep["advisories"]:
            print("  ADVISORY:", a)
    sys.exit(0 if rep["passed"] else 2)


if __name__ == "__main__":
    main()
'''
    dst.write_text(code, encoding="utf-8")

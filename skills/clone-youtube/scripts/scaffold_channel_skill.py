"""Phase 5 & 6 (clone-youtube v3.0): Master DNA Merger & Dual-Skill Suite Factory (`<slug>-scriptwriter` + `<slug>-studio`).

v3.0 Architecture:
  Instead of generating one monolithic skill, `clone-youtube` v3.0 deduces HOW the reference creator produces
  both content & visuals and compiles a synchronized **Dual-Skill Suite / Plugin**:
    1. `<slug>-scriptwriter` : Dedicated Primary-Fact Research & 100% Pure Spoken Voiceover Skill
                               (archetype playbooks, domain terminology rules, verbatim gold samples,
                                `research_topic_dossier.py`, and 10-Axis `/100` `audit_spoken_script.py`).
    2. `<slug>-studio`       : Dedicated Flexible Visual Director, Adaptive Source Harvester OR Bespoke Code/Vector Drawer,
                               Live Web/GitHub Retina Capturer, Vision Face-Safe Framer (`vision_sources.py`),
                               Zero-Spoiler Speak-To-Reveal Engine, 48 kHz GPU TTS/Foley & 8-Layer Hard Gate Renderer.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from env_resolver import resolve_toolchain
from scriptwriter_compiler import compile_scriptwriter_skill
from studio_modules_compiler import WORKFLOW_DEFAULT_MODULES, install_studio_source_and_drawing_modules

WORKFLOW_DEFAULT_SCENES = {
    "code_drawn_cards_plus_live_web_capture": [
        "brutalistCard", "liveRepoShowcaseCard", "dataChart", "vsDuel", "timelineChain", "openSearchCtaCard",
    ],
    "pure_code_canvas": [
        "codeCanvasDiagram", "progressiveFlowBoard", "dataChart", "vsDuel", "statementCard",
    ],
    "press_broll_documentary": [
        "coldOpenMontage", "videoBroll", "statementCard", "progressiveFlowBoard",
        "editorialSplit", "newsPressCard", "browserShowcase", "dataChart", "vsDuel", "montageOutro",
    ],
    "comic_panel_recap": [
        "kineticHook", "panelStack", "statementCard", "montageOutro",
    ],
    "film_footage_recap": [
        "kineticHook", "videoBroll", "statementCard", "montageOutro",
    ],
    "aroll_talking_head_hybrid": [
        "arollOverlayStage", "editorialSplit", "statementCard", "dataChart", "videoBroll",
    ],
    "screen_tutorial_workflow": [
        "arollOverlayStage", "liveRepoShowcaseCard", "browserShowcase", "timelineChain",
    ],
    "ai_generative_story": [
        "kineticHook", "videoBroll", "bentoCollage", "statementCard", "montageOutro",
    ],
    "social_thread_commentary": [
        "kineticHook", "socialThreadCard", "statementCard", "editorialSplit",
    ],
}


def _clean_base_slug(raw_slug: str) -> str:
    s = re.sub(r"[^a-z0-9-]+", "-", raw_slug.strip().lower()).strip("-")
    for suf in ("-studio", "-scriptwriter", "-suite", "-plugin"):
        if s.endswith(suf) and len(s) > len(suf):
            s = s[: -len(suf)]
    return s or "cloned-channel"


def cmd_merge(forensics_dir: Path, skill_slug: str | None) -> Path:
    scout_p = forensics_dir / "01_channel_scout.json"
    va_p = forensics_dir / "02_03_visual_audio_forensics.json"
    scr_p = forensics_dir / "04_script_dna.json"

    scout = json.loads(scout_p.read_text(encoding="utf-8")) if scout_p.exists() else {}
    va = json.loads(va_p.read_text(encoding="utf-8")) if va_p.exists() else {}
    scr = json.loads(scr_p.read_text(encoding="utf-8")) if scr_p.exists() else {}

    base_slug = _clean_base_slug(skill_slug or scout.get("slug") or forensics_dir.name)
    scriptwriter_name = f"{base_slug}-scriptwriter"
    studio_name = f"{base_slug}-studio"

    cons = va.get("consensus", {})
    c_fmt = cons.get("consensus_format", {})
    c_pace = cons.get("consensus_pacing", {})
    c_aud = cons.get("consensus_audio", {})
    c_src = cons.get("consensus_source_mix", {})
    c_ocr = cons.get("consensus_onscreen_ocr", {})
    c_rev = cons.get("consensus_reveal_and_cold_open", {})
    diag = cons.get("diagnosed_creator_methodology", {})

    wf_mode = diag.get("primary_workflow_mode") or "press_broll_documentary"
    src_modules = diag.get("recommended_source_modules") or WORKFLOW_DEFAULT_MODULES.get(wf_mode, ["verified_press_hd_photo_and_clean_broll_harvester", "vision_face_safe_framing"])
    orientation = c_fmt.get("orientation") or "landscape_16_9"
    is_vertical = orientation == "vertical_9_16"
    ep_fmt = diag.get("target_episode_format") or ("short_vertical_40_65s" if is_vertical else "midform_3_8m")

    vid_pal = []
    light_paper_share = 0.0
    if va.get("per_video_reports"):
        cs0 = va["per_video_reports"][0].get("visual_forensics", {}).get("color_and_surface", {})
        vid_pal = cs0.get("dominant_palette", [])
        light_paper_share = float(cs0.get("light_paper_frame_share") or 0.0)
    thumb_pal = scout.get("thumbnails_forensics", {}).get("dominant_palette", [])

    def _pick_vibrant_accent(pal_list: list[dict], fallback: str = "#FFD400") -> str:
        best_hex, best_score = fallback, -1.0
        for item in pal_list:
            rgb = item.get("rgb") or [0, 0, 0]
            chroma = max(rgb) - min(rgb)
            luma = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
            if chroma >= 55 and luma >= 105:
                sc = chroma * 1.4 + luma * 0.5
                if sc > best_score:
                    best_score, best_hex = sc, item["hex"]
        return best_hex

    is_light_theme = (wf_mode == "code_drawn_cards_plus_live_web_capture" and light_paper_share >= 0.35) or light_paper_share >= 0.58
    bg_hex = vid_pal[0]["hex"] if vid_pal else ("#F2EDE2" if is_light_theme else "#101218")
    surface_hex = vid_pal[1]["hex"] if len(vid_pal) > 1 else ("#FFFFFF" if is_light_theme else "#1B1F2A")
    accent_hex = _pick_vibrant_accent(thumb_pal + vid_pal, fallback="#FACC15" if is_light_theme else "#FFD400")
    text_main = "#111318" if is_light_theme else "#F5F7FA"
    text_muted = "#4B5563" if is_light_theme else "#9AA4B2"

    raw_border = scout.get("thumbnails_forensics", {}).get("median_border_hex") or ""
    border_hex = accent_hex
    if scout.get("thumbnails_forensics", {}).get("consistent_border_frame_likely") and len(raw_border) == 7:
        br = [int(raw_border[1:3], 16), int(raw_border[3:5], 16), int(raw_border[5:7], 16)]
        if (max(br) - min(br)) >= 55 and (0.299 * br[0] + 0.587 * br[1] + 0.114 * br[2]) >= 105:
            border_hex = raw_border

    broll_share = float(c_src.get("video_broll_share") or 0.0)
    pronouns = scr.get("persona_and_vernacular", {}).get("self_pronouns", [])
    audiences = scr.get("persona_and_vernacular", {}).get("audience_vocatives", [])
    connectors = [x["term"] for x in scr.get("persona_and_vernacular", {}).get("colloquial_connectors", [])[:12]]
    particles = [x["term"] for x in scr.get("persona_and_vernacular", {}).get("regional_particles_and_slang", [])[:12]]
    ret_dna = scr.get("retention_and_structure_dna", {})
    cad_dna = scr.get("sentence_cadence", {})
    term_dna = scr.get("terminology_and_tts_dna", {})
    cta_dna = scr.get("cta_dna", {})
    f0 = c_aud.get("voice_f0_median_hz") or 115.0

    forbidden_regex = [
        r"\bxin\s+chào\s+quý\s+vị\s+và\s+các\s+bạn\b",
        r"\btóm\s+lại\s+chúng\s+ta\s+có\s+thể\s+thấy\b",
    ]
    if wf_mode == "comic_panel_recap":
        forbidden_regex.append(r"\b(tập\s*\d+|chương\s*\d+|chap\s*\d+|kết\s*thúc\s*(tập|chương))\b")

    zero_spoiler = bool(diag.get("zero_spoiler_speak_to_reveal", c_rev.get("zero_spoiler_speak_to_reveal", True)))
    multi_mat_cold = bool(diag.get("cold_open_is_multi_material", c_rev.get("multi_material_cold_open", wf_mode == "press_broll_documentary")))

    # Build content pillars directly from discovered script archetypes when available
    discovered_archs = scr.get("discovered_archetypes") or []
    default_scenes = WORKFLOW_DEFAULT_SCENES.get(wf_mode, WORKFLOW_DEFAULT_SCENES["press_broll_documentary"])
    pillars = [
        {
            "id": a["id"],
            "name": a["name"],
            "when_to_use": f"Khung {a['min_words']}–{a['max_words']} từ (~{a['median_duration_sec']}s)",
            "core_scenes": default_scenes,
        }
        for a in discovered_archs
    ] or [
        {
            "id": "pillar_main",
            "name": f"Dòng nội dung chuẩn ({wf_mode})",
            "when_to_use": "Áp dụng sau khi kiểm tra cold_open_0_60s_sheet & unique_archetypes_sheet",
            "core_scenes": default_scenes,
        }
    ]

    active_spm = scr.get("speaking_rate", {}).get("active_syllables_per_min") or (255.0 if is_vertical else 242.0)
    tts_rate = "+10%" if active_spm >= 260 else ("+5%" if active_spm >= 242 else "+0%")
    default_lufs = -14.0 if is_vertical else -16.0

    dna = {
        "schema_version": "3.0-dual-skill",
        "suite_slug": base_slug,
        "scriptwriter_skill_name": scriptwriter_name,
        "studio_skill_name": studio_name,
        "skill_name": studio_name,
        "channel_name": scout.get("channel_name") or base_slug,
        "channel_urls": scout.get("source_urls") or [],
        "cited_source_domains": scout.get("cited_external_source_domains") or [],
        "description_triggers": [
            f"làm video phong cách kênh {scout.get('channel_name') or base_slug}",
            f"viết kịch bản và dựng clip kiểu {base_slug}",
        ],
        "creator_methodology": {
            "workflow_mode": wf_mode,
            "target_episode_format": ep_fmt,
            "diagnosis_confidence": diag.get("confidence", 0.0),
            "ranked_candidates": diag.get("ranked_candidates", []),
            "scriptwriter_methodology": diag.get("scriptwriter_methodology", ""),
            "how_creator_actually_produces": diag.get("how_creator_actually_produces", ""),
            "visual_drawing_vs_sourcing_split": diag.get("visual_drawing_vs_sourcing_split", ""),
            "cold_open_is_multi_material": multi_mat_cold,
            "zero_spoiler_speak_to_reveal": zero_spoiler,
            "expected_user_input": diag.get("expected_user_input_for_new_skill", ""),
            "source_modules": src_modules,
            "diagnostic_evidence": diag.get("diagnostic_evidence", []),
        },
        "content_pillars": pillars,
        "format": {
            "width": c_fmt.get("width") or (1080 if is_vertical else 1920),
            "height": c_fmt.get("height") or (1920 if is_vertical else 1080),
            "fps": int(round(c_fmt.get("fps") or 30)),
            "crf": 17,
            "orientation": orientation,
            "min_hero_image_width_px": 860 if (wf_mode == "comic_panel_recap" or is_vertical) else 1180,
        },
        "source_strategy_locks": {
            "measured_video_broll_share": broll_share,
            "measured_still_photo_share": float(c_src.get("still_ken_burns_share") or 0.0),
            "measured_code_graphic_share": float(c_src.get("locked_code_graphic_share") or 0.0),
            "measured_flat_drawn_share": float(c_src.get("flat_drawn_frame_share") or 0.0),
            "measured_neobrutal_card_share": float(c_src.get("neobrutal_hard_shadow_card_share") or 0.0),
            "min_video_broll_scene_ratio": (
                0.0
                if wf_mode in ("pure_code_canvas", "code_drawn_cards_plus_live_web_capture", "comic_panel_recap", "social_thread_commentary")
                else (round(max(0.0, broll_share * 0.65), 2) if broll_share >= 0.15 else 0.0)
            ),
            "forbid_external_photos_in_pure_canvas": wf_mode == "pure_code_canvas",
            "require_live_repo_screenshot_when_github_cited": "live_web_or_repo_proof_capture" in src_modules,
            "opening_zero_repeat_scenes": 12 if ep_fmt != "short_vertical_40_65s" else 5,
            "forbid_broll_clip_overrun_or_boomerang": True,
            "max_continuous_film_clip_sec": 5.2 if wf_mode == "film_footage_recap" else 14.0,
            "forbid_burned_subtitles_in_broll": True,
            "require_verified_article_urls": True,
        },
        "pacing_locks": {
            "hook_beat_sec": c_pace.get("hook_0_15s_beat_median_sec") or (2.1 if is_vertical else 2.6),
            "body_beat_sec": c_pace.get("body_visual_beat_median_sec") or (2.6 if is_vertical else 3.2),
            "max_static_hold_sec": round(max(4.0, (c_pace.get("body_visual_beat_median_sec") or 3.0) * 1.75), 2),
            "max_words_per_beat": scr.get("visual_word_density", {}).get("recommended_compiler_max_words_per_beat") or (15 if is_vertical else 18),
            "hard_cut_share": c_pace.get("hard_cut_share") or 0.75,
            "flash_share": c_pace.get("flash_transition_share") or 0.15,
            "wipe_share": c_pace.get("wipe_transition_share") or (0.35 if is_light_theme else 0.05),
            "visual_lead_sec": max(0.08, min(0.24, c_aud.get("visual_lead_sec") or 0.16)),
            "zero_spoiler_speak_to_reveal": zero_spoiler,
        },
        "design_tokens": {
            "theme_surface_style": "neobrutal_dot_notebook" if is_light_theme else "editorial_dark_canvas",
            "bg_primary": bg_hex,
            "bg_surface": surface_hex,
            "accent_primary": accent_hex,
            "accent_secondary": "#EF4444" if is_light_theme else "#FF3B30",
            "text_primary": text_main,
            "text_muted": text_muted,
            "heading_font": "'Segoe UI', 'Be Vietnam Pro', Arial, sans-serif",
            "body_font": "'Segoe UI', Roboto, Arial, sans-serif",
            "hardsub_enabled": bool(c_ocr.get("hardsub_detected", False)),
            "persistent_brand_header": bool(c_ocr.get("persistent_top_brand_header_detected", is_light_theme and is_vertical)),
            "brand_header_title": (scout.get("channel_name") or base_slug).upper()[:20],
            "brand_header_tag": "AI" if "ai" in base_slug else "STUDIO",
            "target_onscreen_words_median": c_ocr.get("median_words_on_screen") or (8.0 if is_vertical else 10.0),
            "watermark_text": "",
            "thumbnail_border_hex": border_hex,
        },
        "audio_locks": {
            "use_aroll_native_voice_when_provided": wf_mode in ("aroll_talking_head_hybrid", "screen_tutorial_workflow"),
            "default_voice": "vieneu:Adam",
            "edge_fallback_voice": "vi-VN-NamMinhNeural" if f0 < 175 else "vi-VN-HoaiMyNeural",
            "tts_rate": tts_rate,
            "target_syllables_per_min": active_spm,
            "voice_f0_benchmark_hz": f0,
            "clause_pause_sec": c_aud.get("clause_pause_sec") or 0.08,
            "sentence_pause_sec": c_aud.get("sentence_pause_sec") or (0.22 if is_vertical else 0.24),
            "scene_pause_sec": c_aud.get("scene_pause_sec") or (0.32 if is_vertical else 0.36),
            "has_bgm": bool(c_aud.get("has_bgm", wf_mode not in ("pure_code_canvas", "code_drawn_cards_plus_live_web_capture"))),
            "bgm_bpm": c_aud.get("bgm_bpm") or 88.0,
            "bgm_key": c_aud.get("bgm_key") or "A minor",
            "bgm_under_voice_db": -23.5 if c_aud.get("has_bgm", True) else -90.0,
            "bgm_bumper_db": -12.5 if c_aud.get("has_bgm", True) else -90.0,
            "sfx_mode": "uniform_paper_whisper_32db" if wf_mode == "comic_panel_recap" else "organic_filtered_foley_48k",
            "sfx_volume_db": -32.0 if wf_mode == "comic_panel_recap" else -27.5,
            "target_lufs": c_aud.get("integrated_lufs") or default_lufs,
        },
        "script_dna": {
            "discovered_archetypes": discovered_archs,
            "self_pronoun": pronouns[0]["term"] if pronouns else ("mình" if is_vertical else "tôi"),
            "audience_vocatives": [a["term"] for a in audiences[:4]] or (["bạn"] if is_vertical else ["các bạn", "anh em"]),
            "colloquial_connectors": connectors or ["nhưng mà", "nên là", "thế là", "thực chất"],
            "regional_particles": particles,
            "max_sentence_words": cad_dna.get("recommended_max_sentence_words") or (22 if is_vertical else 32),
            "median_sentence_words_target": cad_dna.get("median_words_per_sentence") or (12.0 if is_vertical else 15.5),
            "rehook_questions_per_min": ret_dna.get("rehook_questions_per_min") or 0.8,
            "numeric_anchors_per_min": ret_dna.get("numeric_anchors_per_min") or 2.8,
            "data_evidence_sentence_share": ret_dna.get("data_evidence_sentence_share") or 0.25,
            "preserved_domain_terms": term_dna.get("preserved_domain_terms") or ["github", "repo", "sao trên github", "token", "prompt"],
            "cta_policy": cta_dna.get("recommended_agent_cta_policy") or "open_debate_question_plus_signature_signoff",
            "opening_ritual_steps": [
                "Nhịp 1: Vào thẳng con số nghịch lý / nỗi đau thực chiến ngay giây đầu tiên (0 lời chào rườm rà).",
                "Nhịp 2: Đưa bằng chứng trực quan khớp đúng phương pháp sản xuất của kênh gốc.",
                "Nhịp 3: Nêu câu hỏi / cấu trúc dẫn dắt mở thẳng vào mạch giải phẫu chính.",
            ],
            "outro_signature": "Trao giá trị trực tiếp / câu hỏi thảo luận mở + thuyết phục Like/Bình luận/Theo dõi tự nhiên (0 #fyp/#viral).",
            "forbidden_phrases_regex": forbidden_regex,
            "rewrite_examples": [
                {
                    "bad_textbook": "Xin chào quý vị và các bạn, hôm nay chúng ta sẽ cùng tìm hiểu về...",
                    "good_channel_voice": "Ít ai ngờ thứ miễn phí ngay trước mắt này lại xử lý gọn việc tốn cả buổi chỉ trong vài chục giây.",
                },
                {
                    "bad_textbook": "Kho mã này có 18.000 ngôi sao và giúp tiết kiệm lượng chữ tiêu tốn.",
                    "good_channel_voice": "Repo này đã vượt 18.000 sao trên GitHub và cắt giảm tới 43% lượng token tiêu hao.",
                },
            ],
            "pronunciation_map": term_dna.get("case_sensitive_uppercase_pronunciation_map") or {
                "AI": "A I", "UI": "U I", "UX": "U Ích", "CEO": "Xi I Ô", "API": "Ây Pi Ai",
            },
            "verbatim_gold_samples": scr.get("verbatim_gold_samples") or [],
            "ai_character_bible": {} if wf_mode != "ai_generative_story" else {
                "style_prefix": "cinematic 3D animation, warm rim lighting, expressive textures, consistent proportions",
                "characters": {"protagonist": "describe fixed age, hair, outfit, and key prop here"},
            },
        },
        "forensic_evidence_summary": {
            "samples_analyzed": cons.get("samples_analyzed", 0),
            "total_minutes_analyzed": cons.get("total_duration_min", 0),
            "total_words_mined": scr.get("total_words_or_syllables", 0),
        },
    }

    out_p = forensics_dir / "channel_dna.json"
    out_p.write_text(json.dumps(dna, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[Phase 5 MERGED v3.0] Dual-Skill DNA ('{scriptwriter_name}' + '{studio_name}' | Method: '{wf_mode}' | Zero-Spoiler={zero_spoiler}) -> {out_p}",
        flush=True,
    )
    return out_p


def cmd_build(dna_path: Path, out_suite_dir: Path | None, link_global: bool = False) -> tuple[Path, Path, Path]:
    dna = json.loads(dna_path.read_text(encoding="utf-8"))
    tc = resolve_toolchain()
    base_slug = dna.get("suite_slug") or _clean_base_slug(dna["skill_name"])
    sw_name = dna.get("scriptwriter_skill_name") or f"{base_slug}-scriptwriter"
    st_name = dna.get("studio_skill_name") or f"{base_slug}-studio"
    dna["suite_slug"] = base_slug
    dna["scriptwriter_skill_name"] = sw_name
    dna["studio_skill_name"] = st_name

    suite_dir = out_suite_dir or (Path(tc["global_skills_root"]).parent / "plugins" / f"{base_slug}-studio")
    sw_dir = suite_dir / "skills" / sw_name
    st_dir = suite_dir / "skills" / st_name
    suite_dir.mkdir(parents=True, exist_ok=True)

    # 1. Compile Skill 1: Dedicated Research & Pure Spoken Scriptwriter (`<slug>-scriptwriter`)
    compile_scriptwriter_skill(sw_dir, dna)

    # 2. Compile Skill 2: Dedicated Visual Director, Adaptive Source/Drawing & Renderer (`<slug>-studio`)
    for sub in ("references", "runtime", "scripts"):
        (st_dir / sub).mkdir(parents=True, exist_ok=True)
    (st_dir / "channel_profile.json").write_text(json.dumps(dna, indent=2, ensure_ascii=False), encoding="utf-8")

    installed_tools = install_studio_source_and_drawing_modules(st_dir, dna)
    _write_studio_markdown_and_playbooks(st_dir, sw_dir, dna, installed_tools)
    _write_studio_runtime_files(st_dir / "runtime", dna)
    _write_studio_core_scripts(st_dir / "scripts", dna)

    # 3. Write Suite Plugin Manifest & README
    _write_suite_plugin_manifest(suite_dir, dna, installed_tools)

    # 4. Optional Global Skill Junctions so AI Agent discovers both skills immediately
    if link_global:
        g_root = Path(tc["global_skills_root"])
        g_root.mkdir(parents=True, exist_ok=True)
        for s_name, target_d in ((sw_name, sw_dir), (st_name, st_dir)):
            link_p = g_root / s_name
            if not link_p.exists():
                if os.name == "nt":
                    subprocess.run(["cmd", "/c", "mklink", "/J", str(link_p), str(target_d)], check=False, capture_output=True)
                else:
                    link_p.symlink_to(target_d, target_is_directory=True)

    wf = dna.get("creator_methodology", {}).get("workflow_mode", "press_broll_documentary")
    print(
        f"[Phase 6 BUILT v3.0 DUAL-SKILL SUITE] Suite: {suite_dir}\n"
        f"  1. Scriptwriter Skill : {sw_dir}\n"
        f"  2. Studio Edit Skill  : {st_dir} [mode={wf} | tools={installed_tools}]",
        flush=True,
    )
    return suite_dir, sw_dir, st_dir


def _write_suite_plugin_manifest(suite_dir: Path, dna: dict, installed_tools: list[str]) -> None:
    base_slug = dna["suite_slug"]
    sw_name = dna["scriptwriter_skill_name"]
    st_name = dna["studio_skill_name"]
    cname = dna["channel_name"]
    cm = dna.get("creator_methodology", {})
    plugin_json = {
        "name": f"{base_slug}-studio",
        "version": "3.0.0",
        "description": f"Bộ đôi 2 Skill độc lập chuẩn kênh '{cname}': `{sw_name}` (Nghiên cứu & Kịch bản nói thuần túy) + `{st_name}` (Đạo diễn hình ảnh, tìm source / vẽ thẻ & render MP4 theo phương pháp `{cm.get('workflow_mode')}`).",
        "skills": [
            f"skills/{sw_name}",
            f"skills/{st_name}",
        ],
    }
    (suite_dir / "plugin.json").write_text(json.dumps(plugin_json, indent=2, ensure_ascii=False), encoding="utf-8")

    readme = f"""# Bộ Đôi Skill Sản Xuất Video Chuẩn Kênh "{cname}" (`{base_slug}-studio` v3.0)

Được sinh tự động bởi **`clone-youtube` v3.0** sau khi giải phẫu và suy luận phương pháp hậu trường của kênh gốc.

## Phương Pháp Sản Xuất Đã Suy Luận Từ Kênh Gốc (`{cm.get('workflow_mode')}`)
- **Tỷ trọng Vẽ Hình vs Tìm Source:** {cm.get('visual_drawing_vs_sourcing_split', '')}
- **Phương pháp Nghiên cứu & Kịch bản (`{sw_name}`):** {cm.get('scriptwriter_methodology', '')}
- **Phương pháp Dựng, Vẽ & Khai thác Nguồn (`{st_name}`):** {cm.get('how_creator_actually_produces', '')}
- **Công cụ nguồn / vẽ hình được trang bị:** `{', '.join(installed_tools)}`

## Quy Trình Phối Hợp 2 Giai Đoạn Độc Lập (Chuẩn AI Agent)
1. **Giai đoạn 1 — `{sw_name}` (`skills/{sw_name}/SKILL.md`):**
   - Chạy `research_topic_dossier.py` thu thập hồ sơ sự thật cấp 1 -> Viết `spoken_script.md` (100% lời thu âm thuần túy, 0 thẻ cảnh) -> Chạy `audit_spoken_script.py` đạt **`>= 90/100, 0 lỗi`**.
2. **Giai đoạn 2 — `{st_name}` (`skills/{st_name}/SKILL.md`):**
   - Bàn giao nguyên văn 100% `spoken_script.md` qua `init_episode.py --spoken-script` -> Lập `visual_plan.md` -> Chạy bộ công cụ tìm source / chụp live web / vẽ vector + `vision_sources.py` -> Dựng `episode.json` tuân thủ luật **Nói Tới Đâu Bật Tới Đó (`Zero-Spoiler Speak-To-Reveal`)** -> `synth_audio.py` -> `audit_and_validate.py --strict` -> `render.py video`.
"""
    (suite_dir / "README.md").write_text(readme, encoding="utf-8")


def _build_workflow_step2_commands(wf_mode: str, installed_tools: list[str]) -> str:
    lines = []
    if "capture_live_web_proof.py" in installed_tools:
        lines.append(
            '# 2A. Chụp Live Retina trang chủ Web / GitHub Repo (lấy số sao thật + trích ảnh giao diện từ README, sau đó soi mắt *_illust_*.png bằng read_file!):\n'
            'python "$STUDIO\\scripts\\capture_live_web_proof.py" "$PROJ" "<https://github.com/owner/repo_hoac_url>"'
        )
    if "prepare_canvas_assets.py" in installed_tools:
        lines.append(
            '# 2B. Tải Logo SVG thương hiệu chính hãng & Vẽ bộ hình minh họa Vector tùy biến khớp bảng màu kênh:\n'
            'python "$STUDIO\\scripts\\prepare_canvas_assets.py" "$PROJ" --logos github python docker --draw-vectors rocket chartUp terminal shield'
        )
    if "research_videos.py" in installed_tools and "harvest_sources.py" in installed_tools:
        lines.append(
            '# 2C. Trinh sát Video Nguồn 2 Pha (Tier-1 TV/Báo chí/Thương hiệu, chống lặp 12 cảnh đầu) + Tải ảnh báo HD 4:4:4:\n'
            'python "$STUDIO\\scripts\\research_videos.py" "$PROJ" --queries "<Thế giới hình ảnh 1>" "<Thế giới hình ảnh 2>" "<Đối thủ / Hiện trường>"\n'
            '# -> Mở research_preview_sheet.jpg bằng read_file, chọn nguồn sạch vào video_sources.json rồi cắt chuẩn 1080p:\n'
            'python "$STUDIO\\scripts\\harvest_sources.py" "$PROJ" --video-plan "$PROJ\\video_sources.json" --photo-queries "<Thương hiệu / Nhân vật>" --news-queries "<Sự kiện>"'
        )
    if "vision_sources.py" in installed_tools:
        lines.append(
            '# 2D. Khóa tâm khuôn mặt Vision (chống cắt đôi mặt ở mép khung 4:3 / 9:16 & phát hiện wide_split_two_shot) -> Soi qc\\vision_sources_sheet.jpg!\n'
            'python "$STUDIO\\scripts\\vision_sources.py" "$PROJ"'
        )
    if "ingest_comic_panels.py" in installed_tools:
        lines.append(
            '# 2A. Cắt khung XY-Cut theo kịch bản đã duyệt & xóa chữ bóng thoại OCR (bật --strict-balance giữ đều mật độ mọi chương):\n'
            'python "$STUDIO\\scripts\\ingest_comic_panels.py" extract "$PROJ\\panel_plan.json" -o "$PROJ\\assets\\panels" --rtl --strict-balance'
        )
    if "slice_source_footage.py" in installed_tools:
        lines.append(
            '# 2A. Quét danh mục cảnh phim gốc & cắt EDL <= 5.0s an toàn ContentID:\n'
            'python "$STUDIO\\scripts\\slice_source_footage.py" index "<phim_goc.mp4>" -o "$PROJ"\n'
            'python "$STUDIO\\scripts\\slice_source_footage.py" slice "$PROJ\\edl_clips.json" --source "<phim_goc.mp4>" -o "$PROJ\\assets\\clips"'
        )
    if "process_aroll_footage.py" in installed_tools:
        lines.append(
            '# 2A. Cắt Jump-Cut khoảng lặng trên video A-Roll / Quay màn hình thật:\n'
            'python "$STUDIO\\scripts\\process_aroll_footage.py" "<raw_aroll.mp4>" -o "$PROJ"'
        )
    if "build_ai_shot_prompts.py" in installed_tools:
        lines.append(
            '# 2A. Xuất bảng prompt khóa cứng Character & Style Bible cho toàn tập:\n'
            'python "$STUDIO\\scripts\\build_ai_shot_prompts.py" "$PROJ"'
        )
    if "ingest_thread_data.py" in installed_tools:
        lines.append(
            '# 2A. Chuẩn hóa dữ liệu bài đăng/comment & ẩn thông tin nhạy cảm:\n'
            'python "$STUDIO\\scripts\\ingest_thread_data.py" "$PROJ\\raw_thread.json" -o "$PROJ\\assets\\thread_clean.json"'
        )
    return "\n\n".join(lines) or '# Bước 2: Chuẩn bị tài nguyên theo kịch bản đã khóa.'


def _write_studio_markdown_and_playbooks(st_dir: Path, sw_dir: Path, dna: dict, installed_tools: list[str]) -> None:
    st_name = dna["studio_skill_name"]
    sw_name = dna["scriptwriter_skill_name"]
    cname = dna["channel_name"]
    cm = dna.get("creator_methodology", {})
    wf_mode = cm.get("workflow_mode", "press_broll_documentary")
    fmt = dna["format"]
    pace = dna["pacing_locks"]
    aud = dna["audio_locks"]
    tok = dna["design_tokens"]
    step2_cmds = _build_workflow_step2_commands(wf_mode, installed_tools)
    tools_str = ", ".join(f"`scripts/{t}`" for t in installed_tools) or "`scripts/prepare_clips.py`"

    skill_md = f"""---
name: {st_name}
description: >-
  Skill Đạo Diễn Hình Ảnh, Khai Thác Source / Vẽ Thẻ Đồ Họa & Render Video chuẩn 100% phương pháp hậu trường
  của kênh "{cname}" (`{wf_mode}`, {fmt['width']}×{fmt['height']}@{fmt['fps']}fps, Zero-Spoiler Speak-To-Reveal
  Nói tới đâu bật tới đó, khóa tâm mặt Vision, 48 kHz GPU VieNeu-TTS & Cổng chặn cứng 8 lớp).
  Nhận bàn giao kịch bản nói nguyên văn 100% từ `{sw_name}`.
---

# {st_name} — Studio Đạo Diễn, Tạo Nguồn/Vẽ Hình & Dựng Phim Chuẩn "{cname}" (`{wf_mode}`)

> **Phối hợp 2 Skill chuẩn:**
> 1. Nếu chưa có kịch bản nói đã kiểm toán (`>= 90/100`), hãy chạy skill **`{sw_name}`** (`{sw_dir / 'SKILL.md'}`) trước để xuất `spoken_script.md`.
> 2. Khi nhận `spoken_script.md` từ `{sw_name}`, truyền thẳng vào `init_episode.py --spoken-script` — **BẮT BUỘC giữ nguyên văn 100% từng từ lời đọc** (`audit_and_validate.py` sẽ đối chiếu khóa chữ tự động!).

---

## 1. Phương Pháp Hậu Trường Đã Suy Luận Từ Kênh Gốc "{cname}"
- **Mô hình sản xuất (`workflow_mode`):** `{wf_mode}`
- **Tỷ trọng Vẽ Hình vs Khai Thác Source:** **{cm.get('visual_drawing_vs_sourcing_split', '')}**
- **Cách chủ kênh thực sự dựng hình:** {cm.get('how_creator_actually_produces', '')}
- **Bộ công cụ nguồn & vẽ hình chuyên biệt:** {tools_str}

---

## 2. Chín Quy Luật Đạo Diễn & Kỹ Thuật Bất Biến (Đã Đúc Kết Thực Chiến)

1. **Luật Sắt "Nói Tới Đâu Bật Tới Đó — Cấm Lộ Trước" (`Zero-Spoiler Speak-To-Reveal`):**
   - Trong mọi thẻ nhiều ý (`bullets`, `items`, `bars`, `steps`, `columns`, `cards`, `comments`, `nodes`), các mục thứ `2..N` **BẮT BUỘC ẩn hoàn toàn 100% (`visibility: hidden; opacity: 0`)** cho đến đúng từ khóa `"at": "@nX:từ_khóa"` được giọng đọc nhắc tới! Cấm liệt kê sẵn và cấm hiện mờ `opacity: 0.15` trước khi nói (`[PRE_REVEALED_SPOILER]`).
2. **Tư Duy Đạo Diễn Đường Hình Linh Hoạt (`visual-directing-playbook.md`):**
   - Phá bỏ lối dựng rập khuôn *"1 câu nói = 1 source = 1 cảnh"*: câu dài nhiều dữ kiện phải tách `2–4` nhịp hình; đoạn giải thích cơ chế giữ 1 bảng sống (`progressiveFlowBoard` / `codeCanvasDiagram` / `editorialSplit`) xuyên suốt `2–4` câu để các mắt xích bật nối tiếp; câu ẩn dụ/chốt đinh đưa lên **`statementCard`** thay vì ghép ảnh nghĩa đen rời rạc!
3. **Ngữ Pháp Mở Đầu (`Cold-Open`) vs Thân Bài:**
   - Mở đầu tốc độ cao (`~{pace['hook_beat_sec']}s/nhịp`), cấm lặp bất kỳ video/ảnh nào trong `{dna['source_strategy_locks']['opening_zero_repeat_scenes']}` cảnh đầu tiên (`[OPENING_SOURCE_REPEAT]`).
4. **Cấm Boomerang & Cấm Tràn Thời Lượng Clip (`[BROLL_HOLD_OVERFLOW]`):**
   - Mọi cảnh dùng video B-roll không bao giờ giữ lâu hơn thời lượng thật của clip đã cắt và tuyệt đối không tua ngược ping-pong.
5. **Khóa Tâm Khuôn Mặt Bằng Vision (`vision_sources.py`):**
   - Luôn chạy `vision_sources.py` và soi `qc/vision_sources_sheet.jpg` bằng `read_file`; tự động khóa `object-position: focalX% focalY%` và loại bỏ cảnh talkshow 2 người sát mép (`wide_split_two_shot`) khỏi khung hẹp để không cắt đôi mặt nhân vật.
6. **Chuẩn Khung `{fmt['width']}×{fmt['height']} @ {fmt['fps']}fps` & Phụ Đề Đáy (`hardsub_enabled = {tok['hardsub_enabled']}`):**
   - Không tự ý đốt sub đáy khi kênh gốc không dùng hardsub (`{tok['hardsub_enabled']}`), giữ sạch vùng an toàn cho giao diện Reels/Shorts/YouTube.
7. **Phiên Âm Từ Viết Tắt IN HOA Phân Biệt Hoa–Thường & Chống Nuốt Phụ Âm Đầu:**
   - `synth_audio.py` chỉ phiên âm `"AI" -> "A I"` khi viết IN HOA (giữ nguyên chữ `"ai"` tiếng Việt), đệm đầu câu `55ms` ở `-50 dB` và đặt tiếng `whoosh` gọn trong khoảng nghỉ chuyển cảnh.
8. **Cổng Chặn Cứng 8 Lớp (`audit_and_validate.py --strict`):**
   - Quét trực tiếp DOM thật trong Playwright + OCR ảnh nhúng + khóa nguyên văn script + xuất bảng `qc/beat_audit_*.jpg` đúng tỷ lệ khung `{fmt['orientation']}`.
9. **Chuẩn Màu TV-Range `yuv420p` & Cờ `--force` Xóa Cache Cũ:**
   - `render.py video --force` đảm bảo tương thích 100% mọi thiết bị và không bao giờ dính mảnh render cũ.

---

## 3. Quy Trình Thực Thi Chuẩn Dành Cho AI Agent

```powershell
$STUDIO = "{st_dir}"
$PROJ = "$HOME\\Downloads\\{st_name}-projects\\<slug>"

# Bước 1: Khởi tạo dự án & khóa nguyên văn kịch bản nói từ {sw_name}
python "$STUDIO\\scripts\\init_episode.py" <slug> --title "<Tiêu đề>" --spoken-script "<duong_dan_spoken_script.md>"

# Bước 1B: Đọc references/visual-directing-playbook.md và lập $PROJ\\visual_plan.md (chia 6-10 Thế Giới Chất Liệu)

{step2_cmds}

# Bước 3: Biên tập $PROJ\\episode.json (theo references/visual-scene-schema.md, gắn đủ mốc "at": "@nX:từ_khóa" cho mọi mục 2..N!)
python "$STUDIO\\scripts\\prepare_clips.py" "$PROJ"

# Bước 4: Tổng hợp giọng 48 kHz GPU VieNeu-TTS + Foley hữu cơ + Mastering {aud['target_lufs']} LUFS
python "$STUDIO\\scripts\\synth_audio.py" "$PROJ"

# Bước 5: Chạy Cổng Chặn Cứng 8 Lớp & BẮT BUỘC mở xem toàn bộ qc\\beat_audit_*.jpg bằng read_file!
python "$STUDIO\\scripts\\audit_and_validate.py" "$PROJ" --strict
python "$STUDIO\\scripts\\render.py" thumb "$PROJ"

# Bước 6: Xuất bản MP4 chuẩn yuv420p TV-range
python "$STUDIO\\scripts\\render.py" video "$PROJ" --workers 4 --force
```
"""
    (st_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

    (st_dir / "references" / "forensics-benchmark.md").write_text(
        f"# Hồ Sơ Giải Phẫu & Suy Luận Phương Pháp Kênh Gốc — \"{cname}\"\n\n```json\n{json.dumps(dna, indent=2, ensure_ascii=False)}\n```\n",
        encoding="utf-8",
    )

    playbook_md = f"""# Cẩm Nang Đạo Diễn Hình Ảnh, Xử Lý Nguồn & Vẽ Thẻ Linh Hoạt (`visual-directing-playbook.md`)

> **Nguyên tắc tối thượng dành cho AI Agent:**
> Code kiểm định chỉ là lưới bảo hiểm kỹ thuật cuối cùng — bạn phải vào vai **Đạo diễn Hình ảnh thực thụ của kênh "{cname}" (`{wf_mode}`)**.

## 1. Lập Bản Đồ 6–10 "Thế Giới Chất Liệu" (`visual_plan.md`) Trước Khi Chạy Tool
- Đọc trọn vẹn `spoken_script_lock.txt` từ đầu đến cuối và chia thành các lát cắt chất liệu cụ thể (không bao giờ tìm kiếm mù bằng 1 từ khóa tên thương hiệu cho cả tập!).
- Tỷ trọng chuẩn của kênh gốc: **{cm.get('visual_drawing_vs_sourcing_split', '')}**.

## 2. Ba Quy Tắc Phá Bỏ Lối Dựng Máy Móc
1. **Không dựng rập khuôn `"1 Câu Nói = 1 Source = 1 Cảnh"`:**
   - Câu dài chứa 2–3 con số/hành động -> tách thành `2–4` nhịp hình (`beats` hoặc `items` có `at` riêng).
   - Đoạn phân tích quy trình / bàn cân tài chính -> giữ 1 bảng vẽ sống (`progressiveFlowBoard`, `brutalistCard`, `editorialSplit`, `dataChart`) trong `10–25s` để từng dòng bật lên đúng khoảnh khắc từ khóa vang lên.
2. **Không ghép lưới ảnh nghĩa đen ngô nghê cho câu ẩn dụ:**
   - Khi lời đọc tung câu ví von sắc lẹm hoặc kết luận đắt giá, đưa chính câu đó lên **`statementCard`** (dùng `[[hl:cụm chính]]` và `[[oval:2-4 từ]]` không xuống dòng).
3. **Luật Sắt Zero-Spoiler Speak-To-Reveal:**
   - Mọi phần tử thứ `2..N` trên bảng/biểu đồ/danh sách bắt buộc khai báo `"at": "@nX:từ_khóa"` để màn hình hoàn toàn sạch ở phần chưa nói — khán giả nghe tới đâu mới thấy bật ra tới đó.

## 3. Duyệt Mắt (`read_file`) Ở 3 Chốt Chặn Bắt Buộc
1. Sau khi tải/chụp nguồn (`*_candidates_sheet.jpg`, `research_preview_sheet.jpg`, hoặc `assets/github/*_illust_*.png`): loại bỏ ngay ảnh meme, ảnh dính chữ rác quảng cáo, hoặc clip MC ngồi trường quay vô hồn.
2. Sau khi chạy `vision_sources.py`: mở `qc/vision_sources_sheet.jpg` kiểm tra tâm vàng và khung mặt xanh lá.
3. Sau khi `audit_and_validate.py --strict` báo `PASS`: mở toàn bộ `qc/beat_audit_*.jpg` đối chiếu `THOẠI` vs `HÌNH` lần cuối trước khi xuất MP4.
"""
    (st_dir / "references" / "visual-directing-playbook.md").write_text(playbook_md, encoding="utf-8")

    schema_md = """# Đặc Tả 18 Loại Cảnh Đa Phương Pháp (`runtime/scenes.js` v3.0)

> **Lưu ý Zero-Spoiler:** Mọi mảng con (`items`, `bullets`, `bars`, `steps`, `columns`, `cards`, `comments`, `nodes`, `callouts`) đều ẩn 100% (`visibility: hidden; opacity: 0`) cho tới mốc `at` (`"@n2:từ_khóa"`). Phần tử đầu tiên mặc định bật ngay đầu cảnh nếu không ghi `at`, còn phần tử `2..N` **BẮT BUỘC** ghi rõ `at`!

1. **`brutalistCard`** *(Chuyên cho `9:16` & `16:9` Code-Drawn / Neo-Brutalist UI)*:
   `{ type, stepBadge, kicker, title, vector, logo, items: [{ badge, text, metric, tone, at }], footerNote }`
2. **`liveRepoShowcaseCard`** *(Chuyên cho giới thiệu GitHub Repo / Web Tool thật)*:
   `{ type, repoName, url, screenshot, starsText, starAt, illustration, illustCaption, illustAt, bullets: [{ text, at }] }`
3. **`openSearchCtaCard`** *(CTA mở tìm trực tiếp tên Repo/Công cụ + nút Like/Bình luận/Theo dõi nhận đề xuất)*:
   `{ type, kicker, title, repoSearch, actions: ["👍 Thả Like", "💬 Bình luận", "➕ Theo dõi"], subNote }`
4. **`coldOpenMontage`** *(Mở đầu đa chất liệu 6 bề mặt chuẩn phim tài liệu `@cáibát5.0`)*:
   `{ type, beats: [{ surface: "recShot"|"blurComposite"|"darkMetric"|"marketReport"|"ledgerSnap"|"typewriterStamp", photo, video, vector, kicker, headline, metric, stamp, at }] }`
5. **`statementCard`** *(Hiển thị câu luận điểm / ví von đắt giá, hỗ trợ `[[hl:...]]`, `[[oval:2-4 từ]]`, `[[zoom:...]]`)*:
   `{ type, mode: "center"|"portrait", photo, video, kicker, statement, author }`
6. **`progressiveFlowBoard`** *(Bảng giải phẫu / chuỗi Domino bật nối tiếp từng mắt xích & mũi tên xuyên suốt 2–5 câu)*:
   `{ type, bgPhoto, kicker, title, steps: [{ badge, vector, title, sub, metric, at }] }`
7. **`codeCanvasDiagram`** *(Sơ đồ kiến trúc nút & dây Bezier động trên nền Canvas phẳng)*:
   `{ type, title, nodes: [{ id, x, y, logo, vector, character, label, sub, color, at }], wires: [{ from, to, label, at }], codeBlock }`
8. **`editorialSplit`** *(Khung Ảnh/Video khóa mặt Vision + Số liệu lớn & Bullets bật từng dòng)*:
   `{ type, photo, video, secondPhoto, secondAt, photoCaption, kicker, title, metric, metricSub, bullets: [{ label, value, at }] }`
9. **`newsPressCard`** *(Báo in serif `'Times New Roman'` 2 cột + ảnh tư liệu + highlight/oval)*:
   `{ type, outlet, pubDate, excerpt, sub, articlePhoto, video, articleCaption }`
10. **`browserShowcase`** *(Trình duyệt 3D đa slide với URL thật đã khai báo trong `sources[].url`)*:
    `{ type, slides: [{ url, photo, video, caption, at }] }`
11. **`dataChart`** *(Biểu đồ cột dương & âm có trục `0` bật từng cột theo `at`)*:
    `{ type, kicker, title, bars: [{ label, value, display, at }] }`
12. **`vsDuel`** *(2–3 cột đối đầu thương hiệu / phương án Trước–Sau)*:
    `{ type, columns: [{ name, color, photo, video, at, stats: [{ text, at }] }] }`
13. **`bentoCollage`** *(Lưới Bento 3 khung ngang giữ trọn biển hiệu `16:9`, dùng `<= 10%` tổng số cảnh)*:
    `{ type, title, cards: [{ photo, video, badge, title, at }] }`
14. **`panelStack`** *(Đa khung truyện tranh sạch bóng thoại bay lớp Cubic Ease-Out + làm tối lớp cũ `34%`)*:
    `{ type, panels: [{ photo, slot: "left"|"right"|"center", at }] }`
15. **`arollOverlayStage`** *(Phát A-Roll / Screen Capture thật kèm `punchZoom` & thẻ nổi `callouts`)*:
    `{ type, video, punchZoom, lowerThird: { name, role }, callouts: [{ title, value, pos, at }] }`
16. **`socialThreadCard`** *(Bài đăng MXH + bình luận bung từng dòng)*:
    `{ type, author, handle, postText, comments: [{ user, text, likes, at }] }`
17. **`kineticHook` / `videoBroll`** *(B-Roll thực địa kèm nhãn `sourceTag` & lower-third gọn)*:
    `{ type, video, photo, clipStart, clipEnd, keepAmbientDb, rec, sourceTag, kicker, headline, stamp }`
18. **`montageOutro`** *(Chuỗi cắt kết phim mượt mà)*.
"""
    (st_dir / "references" / "visual-scene-schema.md").write_text(schema_md, encoding="utf-8")

    (st_dir / "references" / "lessons.md").write_text(
        f"# Nhật Ký Kỹ Thuật Bất Biến — `{st_name}` (v3.0)\n\n"
        "1. **Zero-Spoiler Speak-To-Reveal:** Không bao giờ hiện trước hoặc hiện mờ ý số 2..N khi giọng đọc mới ở ý số 1.\n"
        "2. **Phân biệt Hoa–Thường cho từ viết tắt TTS:** Khóa IN HOA (`AI`, `UI`, `CEO`) chạy regex phân biệt hoa-thường để không đọc nhầm chữ `ai` tiếng Việt.\n"
        "3. **Khóa tâm mặt Vision (`vision_sources.py`):** Tránh đặt cảnh `wide_split_two_shot` vào thẻ hẹp gây cắt mặt ở mép khung.\n"
        "4. **Chụp Live Web/GitHub qua CDP:** Tránh treo timeout 30s trên trang có ảnh GIF/AVIF lớn và luôn soi mắt ảnh minh họa bằng `read_file`.\n"
        "5. **TV-range `yuv420p` & `--force`:** Giữ chuẩn màu đồng nhất trên mọi thiết bị di động/trình duyệt.\n",
        encoding="utf-8",
    )


def _write_studio_runtime_files(rt_dir: Path, dna: dict) -> None:
    fmt = dna["format"]
    tok = dna["design_tokens"]
    pace = dna["pacing_locks"]
    is_vert = fmt["orientation"] == "vertical_9_16"
    is_nb = tok.get("theme_surface_style") == "neobrutal_dot_notebook"
    hardsub_js = "true" if tok.get("hardsub_enabled") else "false"
    pad_stage = "128px 48px 180px 48px" if (is_vert and tok.get("persistent_brand_header")) else ("96px 48px 160px 48px" if is_vert else "54px 68px")
    card_bg = "#FFFFFF" if is_nb else "rgba(18, 22, 32, 0.93)"
    card_border = "4px solid #111318" if is_nb else "1px solid rgba(255,255,255,0.14)"
    card_shadow = "8px 8px 0px #111318" if is_nb else "0 20px 50px rgba(0,0,0,0.52)"
    grid_css = (
        "radial-gradient(#111318 1.5px, transparent 1.5px); background-size: 26px 26px; opacity: 0.16;"
        if is_nb
        else "linear-gradient(to right, rgba(255,255,255,0.08) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.08) 1px, transparent 1px); background-size: 64px 64px; opacity: 0.13;"
    )

    css = f""":root {{
  --bg-primary: {tok['bg_primary']};
  --bg-surface: {tok['bg_surface']};
  --accent-1: {tok['accent_primary']};
  --accent-2: {tok['accent_secondary']};
  --text-main: {tok['text_primary']};
  --text-muted: {tok['text_muted']};
  --font-head: {tok['heading_font']};
  --font-body: {tok['body_font']};
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {fmt['width']}px; height: {fmt['height']}px;
  overflow: hidden; background: var(--bg-primary);
  color: var(--text-main); font-family: var(--font-body);
}}
#stage {{
  position: relative; width: 100%; height: 100%;
  background: { "var(--bg-primary)" if is_nb else "radial-gradient(circle at 50% 20%, var(--bg-surface) 0%, var(--bg-primary) 82%)" };
}}
.ledger-grid {{ position: absolute; inset: 0; pointer-events: none; background-image: {grid_css} }}
.brand-header {{
  position: absolute; top: 38px; left: 48px; right: 48px; z-index: 82;
  display: flex; align-items: center; justify-content: space-between; pointer-events: none;
}}
.brand-pill {{
  padding: 10px 22px; border-radius: 12px; background: #FFFFFF; color: #111318;
  border: 3.5px solid #111318; box-shadow: 5px 5px 0 #111318;
  font-family: var(--font-head); font-weight: 900; font-size: 24px; letter-spacing: 0.04em;
}}
.brand-tag {{
  padding: 10px 18px; border-radius: 12px; background: var(--accent-1); color: #111318;
  border: 3.5px solid #111318; box-shadow: 5px 5px 0 #111318;
  font-family: var(--font-head); font-weight: 900; font-size: 22px;
}}
.scene-layer {{ position: absolute; inset: 0; display: flex; padding: {pad_stage}; }}
.flash-overlay {{ position: absolute; inset: 0; background: #FFF; pointer-events: none; opacity: 0; z-index: 92; }}
.wipe-curtain {{
  position: absolute; inset: -10%; background: var(--accent-1); border-right: 6px solid #111318;
  pointer-events: none; transform: translateX(-120%) skewX(-8deg); z-index: 91;
}}
.watermark {{
  position: absolute; top: 26px; left: 36px; z-index: 80;
  font-family: var(--font-head); font-weight: 900; font-size: 26px;
  color: rgba(255,255,255,0.92); text-shadow: 0 3px 12px rgba(0,0,0,0.85);
}}
.dynamic-caption {{
  position: absolute; left: 8%; right: 8%; bottom: { "110px" if is_vert else "52px" }; z-index: 85;
  text-align: center; pointer-events: none;
  font-family: var(--font-head); font-weight: 900; font-size: 40px;
  color: #FFFFFF; text-shadow: 0 4px 16px #000; -webkit-text-stroke: 2px #000;
}}
.dynamic-caption .active-word {{ color: var(--accent-1); }}
.card {{
  background: {card_bg}; border: {card_border};
  border-radius: 20px; overflow: hidden; box-shadow: {card_shadow};
}}
.nb-card {{
  background: #FFFFFF; color: #111318; border: 4px solid #111318;
  border-radius: 22px; box-shadow: 8px 8px 0px #111318; overflow: hidden;
}}
.nb-pill {{
  display: inline-block; padding: 8px 18px; border-radius: 10px;
  background: var(--accent-1); color: #111318; border: 3px solid #111318;
  box-shadow: 3px 3px 0 #111318; font-weight: 900; font-size: 21px; text-transform: uppercase;
}}
.kicker {{
  display: inline-block; padding: 6px 15px; border-radius: 8px;
  background: var(--accent-1); color: #0B0D12; font-weight: 900;
  font-size: 19px; letter-spacing: 0.04em; text-transform: uppercase;
}}
.headline {{
  font-family: var(--font-head); font-weight: 900; font-size: { "46px" if is_vert else "50px" }; line-height: 1.16;
  margin-top: 12px; color: var(--text-main);
}}
.metric-big {{
  font-family: var(--font-head); font-weight: 900; font-size: 70px; color: { "#B91C1C" if is_nb else "var(--accent-1)" }; line-height: 1.05;
}}
.bullet-row {{
  margin-top: 16px; padding: 16px 20px; border-radius: 14px;
  background: { "#F8FAFC" if is_nb else "rgba(255,255,255,0.06)" };
  border: { "3px solid #111318" if is_nb else "none" };
  border-left: { "8px solid #111318" if is_nb else "5px solid var(--accent-1)" };
  box-shadow: { "4px 4px 0 #111318" if is_nb else "none" };
  font-size: 25px; line-height: 1.34;
}}
.stamp-badge {{
  display: inline-block; padding: 12px 26px; border: 5px solid var(--accent-2);
  color: var(--accent-2); font-family: var(--font-head); font-weight: 900;
  font-size: 42px; text-transform: uppercase; transform: rotate(-6deg);
  background: rgba(10,10,14,0.90); border-radius: 10px;
}}
.rec-pill {{
  position: absolute; bottom: 66px; right: 44px; padding: 8px 18px; border-radius: 999px;
  background: rgba(0,0,0,0.78); border: 1px solid rgba(255,255,255,0.22);
  font-weight: 900; font-size: 20px; color: #FF453A; display: flex; align-items: center; gap: 10px;
}}
.source-tag {{
  position: absolute; left: 32px; bottom: 24px; padding: 6px 14px; border-radius: 8px;
  background: rgba(0,0,0,0.72); color: #E2E8F0; font-size: 17px; font-weight: 700; z-index: 30;
}}
.rec-dot {{ width: 13px; height: 13px; border-radius: 50%; background: #FF3B30; display: inline-block; }}
.hl-mark {{ background: linear-gradient(transparent 10%, #FACC15 10%, #FACC15 90%, transparent 90%); color: #111; padding: 0 6px; border-radius: 4px; font-weight: 900; }}
.oval-mark {{ border: 4px solid #DC2626; border-radius: 999px; padding: 2px 14px; color: #DC2626; font-weight: 900; white-space: nowrap; display: inline-block; }}
.zoom-mark {{ background: #1E293B; color: #F8FAFC; padding: 3px 12px; border-radius: 8px; font-weight: 800; }}
"""
    (rt_dir / "style.css").write_text(css, encoding="utf-8")

    scenes_js = """(function() {
  function esc(s) { return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function ease3(x) { const c = Math.max(0, Math.min(1, x)); return 1 - Math.pow(1 - c, 3); }

  function renderRichMarkup(raw) {
    let s = esc(raw);
    s = s.replace(/\\[\\[hl:([^\\]]+)\\]\\]/g, '<span class="hl-mark">$1</span>');
    s = s.replace(/\\[\\[oval:([^\\]]+)\\]\\]/g, '<span class="oval-mark">$1</span>');
    s = s.replace(/\\[\\[zoom:([^\\]]+)\\]\\]/g, '<span class="zoom-mark">$1</span>');
    return s;
  }

  function revealStyle(t, cue, scStart, ctx, idx, animAxis) {
    const trig = (idx === 0 && !cue) ? scStart : (ctx.resolveCue(cue, scStart + idx * 0.65) - ctx.visualLead);
    const dt = t - trig;
    if (dt < 0) {
      return { visible: false, e: 0, css: "visibility:hidden;opacity:0;pointer-events:none;" };
    }
    const e = ease3(dt / 0.26);
    const shift = animAxis === "x" ? `translateX(${((1 - e) * 22).toFixed(1)}px)` : `translateY(${((1 - e) * 20).toFixed(1)}px)`;
    return { visible: true, e, css: `visibility:visible;opacity:${e.toFixed(3)};transform:${shift};` };
  }

  function renderMediaTag(obj, localT, styleStr, ctx) {
    const src = ctx.resolveMediaSrc(obj, Math.max(0, localT));
    if (!src) return "";
    const isVid = Boolean(obj && (obj.video || obj.bgVideo || obj.leftVideo || obj.rightVideo));
    const focal = ctx.resolveFocalPos(src);
    const scale = isVid ? (obj.punchZoom ? "1.08" : "1.01") : (1.015 + Math.min(0.10, Math.max(0, localT) * 0.012)).toFixed(4);
    const bw = (obj && obj.bw) ? "grayscale(1) contrast(1.12)" : "none";
    return `<img src="${src}" style="${styleStr};object-position:${focal};transform:scale(${scale});filter:${bw};">`;
  }

  function renderVectorBadge(obj, sizePx) {
    const v = obj && (obj.vector || obj.logo || obj.character);
    if (!v) return "";
    return `<img src="${esc(v)}" style="width:${sizePx}px;height:${sizePx}px;object-fit:contain;flex-shrink:0;">`;
  }

  window.SCENE_RENDERERS = {
    /** 1. Bespoke Neo-Brutalist / Editorial Card with Zero-Spoiler Speak-To-Reveal Items */
    brutalistCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.26);
      const rawItems = sc.items || sc.bullets || [];
      const compact = rawItems.length >= 5;
      const pastelPalette = ["#FEF08A", "#A7F3D0", "#DDD6FE", "#BAE6FD", "#FED7AA"];
      const itemsHtml = rawItems.map((it, idx) => {
        const obj = typeof it === "string" ? { text: it } : it;
        const rv = revealStyle(t, obj.at, sc._start, ctx, idx, "y");
        const bgTone = obj.tone === "good" ? "#A7F3D0" : (obj.tone === "bad" ? "#FECACA" : pastelPalette[idx % pastelPalette.length]);
        return `<div data-reveal-item="${idx}" style="margin-top:${compact ? 12 : 18}px;padding:${compact ? '13px 18px' : '20px 24px'};border-radius:16px;background:${bgTone};border:3.5px solid #111318;box-shadow:5px 5px 0 #111318;display:flex;align-items:center;justify-content:space-between;gap:14px;${rv.css}">
          <div style="display:flex;align-items:center;gap:14px;">
            ${obj.badge ? `<span class="nb-pill" style="font-size:${compact ? 17 : 19}px;padding:5px 12px;">${esc(obj.badge)}</span>` : ""}
            <div style="font-size:${compact ? 24 : 28}px;font-weight:800;color:#111318;line-height:1.28;">${renderRichMarkup(obj.text || obj.value || "")}</div>
          </div>
          ${obj.metric ? `<div style="font-family:var(--font-head);font-weight:900;font-size:${compact ? 28 : 34}px;color:#B91C1C;white-space:nowrap;">${esc(obj.metric)}</div>` : ""}
        </div>`;
      }).join("");

      return `<div class="scene-layer" style="flex-direction:column;justify-content:center;">
        <div class="nb-card" style="width:100%;padding:38px 42px;opacity:${e};transform:translateY(${((1-e)*22).toFixed(1)}px);">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:20px;">
            <div>
              ${(sc.stepBadge || sc.kicker) ? `<span class="nb-pill">${esc(sc.stepBadge || sc.kicker)}</span>` : ""}
              <div style="font-family:var(--font-head);font-weight:900;font-size:44px;color:#111318;line-height:1.16;margin-top:16px;">${renderRichMarkup(sc.title || sc.headline || "")}</div>
            </div>
            ${renderVectorBadge(sc, 112)}
          </div>
          ${sc.metric ? `<div class="metric-big" style="margin-top:18px;">${esc(sc.metric)}</div>` : ""}
          <div style="margin-top:12px;">${itemsHtml}</div>
          ${sc.footerNote ? `<div style="margin-top:22px;padding-top:14px;border-top:3px dashed #CBD5E1;font-size:22px;font-weight:700;color:#475569;">${esc(sc.footerNote)}</div>` : ""}
        </div>
      </div>`;
    },

    /** 2. Live GitHub Repo / Web Tool Retina Proof + Magnifying Star Badge + README UI Illustration Showcase */
    liveRepoShowcaseCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.26);
      const starRv = sc.starAt ? revealStyle(t, sc.starAt, sc._start, ctx, 1, "y") : { visible: true, e: 1, css: "visibility:visible;opacity:1;" };
      const showIllust = sc.illustration && sc.illustAt && (t >= ctx.resolveCue(sc.illustAt, sc._start + 1.5) - ctx.visualLead);
      const activeShot = showIllust ? sc.illustration : (sc.screenshot || sc.photo || "");
      const bulletsHtml = (sc.bullets || []).map((b, idx) => {
        const rv = revealStyle(t, b.at, sc._start, ctx, idx, "x");
        return `<div data-reveal-item="${idx}" style="margin-top:14px;padding:15px 20px;border-radius:14px;background:#F8FAFC;border:3px solid #111318;box-shadow:4px 4px 0 #111318;font-size:26px;font-weight:800;color:#111318;${rv.css}">${renderRichMarkup(b.text || b.value || "")}</div>`;
      }).join("");

      return `<div class="scene-layer" style="flex-direction:column;justify-content:center;gap:20px;">
        <div class="nb-card" style="width:100%;opacity:${e};">
          <div style="background:#111318;color:#FFF;padding:14px 22px;display:flex;align-items:center;justify-content:space-between;">
            <div style="font-family:monospace;font-size:22px;font-weight:800;">${esc(sc.repoName || sc.url || "github.com")}</div>
            ${sc.starsText ? `<div data-reveal-item="star" style="padding:6px 16px;border-radius:999px;background:#FACC15;color:#111318;font-weight:900;font-size:22px;${starRv.css}">★ ${esc(sc.starsText)}</div>` : ""}
          </div>
          <div style="width:100%;max-height:580px;overflow:hidden;background:#FFF;border-bottom:3.5px solid #111318;">
            ${activeShot ? `<img src="${esc(activeShot)}" style="width:100%;height:100%;object-fit:contain;display:block;">` : ""}
          </div>
          <div style="padding:24px 28px;">
            ${sc.title ? `<div style="font-family:var(--font-head);font-weight:900;font-size:36px;color:#111318;">${renderRichMarkup(sc.title)}</div>` : ""}
            ${showIllust && sc.illustCaption ? `<div style="margin-top:8px;font-size:22px;font-weight:800;color:#0284C7;">${esc(sc.illustCaption)}</div>` : ""}
            ${bulletsHtml}
          </div>
        </div>
      </div>`;
    },

    /** 3. Open Value-First Direct Repo/Tool Search CTA + Recommendation Engagement Persuasion */
    openSearchCtaCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.28);
      const acts = sc.actions || ["👍 Thả 1 Like", "💬 Bình luận", "➕ Theo dõi nhận đề xuất"];
      const pills = acts.map((a, idx) => `<div style="padding:14px 20px;border-radius:14px;background:${idx===0?'var(--accent-1)':'#F8FAFC'};border:3.5px solid #111318;box-shadow:4px 4px 0 #111318;font-weight:900;font-size:23px;color:#111318;">${esc(a)}</div>`).join("");
      return `<div class="scene-layer" style="flex-direction:column;justify-content:center;">
        <div class="nb-card" style="width:100%;padding:42px;text-align:center;opacity:${e};transform:scale(${(0.94+0.06*e).toFixed(3)});">
          <span class="nb-pill">${esc(sc.kicker || "TÌM & DÙNG MIỄN PHÍ NGAY")}</span>
          <div style="font-family:var(--font-head);font-weight:900;font-size:42px;color:#111318;margin-top:20px;">${esc(sc.title || "Mở GitHub gõ đúng tên Repo:")}</div>
          <div style="margin-top:22px;padding:22px 26px;border-radius:16px;background:#FEF9C3;border:4px solid #111318;box-shadow:6px 6px 0 #111318;font-family:monospace;font-weight:900;font-size:34px;color:#111318;">🔍 ${esc(sc.repoSearch || sc.repo || "")}</div>
          <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:14px;margin-top:28px;">${pills}</div>
          ${sc.subNote ? `<div style="margin-top:22px;font-size:24px;font-weight:700;color:#334155;line-height:1.36;">${esc(sc.subNote)}</div>` : ""}
        </div>
      </div>`;
    },

    /** 4. 6-Surface Documentary Multi-Material Cold-Open Switcher (`@caibat5.0` v6.7 Grammar) */
    coldOpenMontage(sc, t, ctx) {
      const beats = sc.beats && sc.beats.length ? sc.beats : [sc];
      let active = beats[0];
      for (const b of beats) {
        if (t >= ctx.resolveCue(b.at, sc._start) - ctx.visualLead) active = b;
      }
      const bt = Math.max(0, t - (ctx.resolveCue(active.at, sc._start) - ctx.visualLead));
      const e = ease3(bt / 0.24);
      const surf = active.surface || "recShot";

      if (surf === "typewriterStamp") {
        const fullTxt = String(active.headline || active.title || "");
        const chars = Math.max(1, Math.min(fullTxt.length, Math.floor((bt / 0.85) * fullTxt.length)));
        return `<div class="scene-layer" style="align-items:center;justify-content:center;background:#0B0E14;">
          <div style="text-align:center;">
            ${active.kicker ? `<span class="kicker">${esc(active.kicker)}</span>` : ""}
            <div style="font-family:monospace;font-weight:900;font-size:74px;color:#F8FAFC;margin-top:20px;letter-spacing:0.03em;">${esc(fullTxt.slice(0, chars))}<span style="color:var(--accent-1);">▋</span></div>
          </div>
        </div>`;
      }

      if (surf === "ledgerSnap" || surf === "marketReport") {
        return `<div class="scene-layer" style="align-items:center;justify-content:center;background:#EFECE4;color:#111318;">
          <div class="nb-card" style="width:86%;padding:44px 52px;transform:rotate(-1.2deg) scale(${(0.95+0.05*e).toFixed(3)});">
            <span class="nb-pill">${esc(active.kicker || "HỒ SƠ KIỂM TOÁN")}</span>
            <div style="font-family:'Times New Roman',Georgia,serif;font-weight:700;font-size:46px;line-height:1.26;margin-top:20px;">${renderRichMarkup(active.headline || active.title || "")}</div>
            ${active.metric ? `<div style="margin-top:18px;font-family:var(--font-head);font-weight:900;font-size:68px;color:#B91C1C;">${esc(active.metric)}</div>` : ""}
          </div>
        </div>`;
      }

      if (surf === "darkMetric") {
        return `<div class="scene-layer" style="align-items:center;justify-content:center;background:radial-gradient(circle at 50% 35%, #1E293B 0%, #090D16 80%);">
          <div style="text-align:center;opacity:${e};transform:translateY(${((1-e)*20).toFixed(1)}px);">
            ${active.kicker ? `<span class="kicker">${esc(active.kicker)}</span>` : ""}
            <div style="font-family:var(--font-head);font-weight:900;font-size:116px;color:var(--accent-1);margin-top:16px;">${esc(active.metric || "")}</div>
            <div class="headline" style="color:#F8FAFC;">${renderRichMarkup(active.headline || "")}</div>
          </div>
        </div>`;
      }

      if (surf === "blurComposite") {
        return `<div class="scene-layer" style="padding:0;align-items:center;justify-content:center;">
          ${renderMediaTag(active, bt, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:blur(16px) brightness(0.45)", ctx)}
          <div style="position:relative;display:flex;align-items:center;gap:42px;max-width:86%;opacity:${e};">
            ${renderVectorBadge(active, 190)}
            <div>
              ${active.kicker ? `<span class="kicker">${esc(active.kicker)}</span>` : ""}
              <div class="headline" style="color:#FFFFFF;font-size:54px;">${renderRichMarkup(active.headline || "")}</div>
            </div>
          </div>
        </div>`;
      }

      // Default `recShot`
      return `<div class="scene-layer" style="padding:0;">
        ${renderMediaTag(active, bt, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover", ctx)}
        <div style="position:absolute;inset:0;background:linear-gradient(to top, rgba(8,10,15,0.88) 6%, rgba(8,10,15,0.16) 60%);"></div>
        <div class="rec-pill"><span class="rec-dot"></span>REC</div>
        ${active.sourceTag ? `<div class="source-tag">${esc(active.sourceTag)}</div>` : ""}
        <div style="position:absolute;left:72px;right:72px;bottom:68px;opacity:${e};">
          ${active.metric ? `<div style="display:inline-block;padding:10px 24px;border-radius:999px;background:#DC2626;color:#FFF;font-weight:900;font-size:38px;margin-bottom:14px;">${esc(active.metric)}</div>` : ""}
          ${active.headline ? `<div class="headline" style="color:#FFF;">${renderRichMarkup(active.headline)}</div>` : ""}
        </div>
      </div>`;
    },

    /** 5. Thesis / Metaphor Statement Card (Anti-Literal-Collage Scene) */
    statementCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.28);
      if (sc.mode === "portrait" && (sc.photo || sc.video)) {
        return `<div class="scene-layer" style="gap:40px;align-items:center;">
          <div class="card" style="flex:0.85;height:82%;position:relative;opacity:${e};">
            ${renderMediaTag(sc, dt, "width:100%;height:100%;object-fit:cover", ctx)}
          </div>
          <div style="flex:1.15;opacity:${e};transform:translateX(${((1-e)*22).toFixed(1)}px);">
            ${sc.kicker ? `<span class="kicker">${esc(sc.kicker)}</span>` : ""}
            <div class="headline" style="font-size:48px;line-height:1.26;margin-top:18px;">${renderRichMarkup(sc.statement || sc.text || sc.title || "")}</div>
            ${sc.author ? `<div style="margin-top:20px;font-size:24px;font-weight:800;color:var(--accent-1);">— ${esc(sc.author)}</div>` : ""}
          </div>
        </div>`;
      }
      return `<div class="scene-layer" style="padding:0;align-items:center;justify-content:center;">
        ${renderMediaTag(sc, dt, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.24;filter:blur(8px)", ctx)}
        <div class="card" style="position:relative;max-width:84%;padding:48px 58px;text-align:center;opacity:${e};transform:scale(${(0.95+0.05*e).toFixed(3)});">
          ${sc.kicker ? `<span class="kicker">${esc(sc.kicker)}</span>` : ""}
          <div class="headline" style="font-size:52px;line-height:1.28;margin-top:20px;">${renderRichMarkup(sc.statement || sc.text || sc.title || "")}</div>
          ${sc.author ? `<div style="margin-top:20px;font-size:24px;font-weight:800;color:var(--accent-1);">— ${esc(sc.author)}</div>` : ""}
        </div>
      </div>`;
    },

    /** 6. Living Multi-Sentence Progressive Flow Board (Zero-Spoiler Speak-To-Reveal) */
    progressiveFlowBoard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const steps = (sc.steps || sc.phases || []).map((st, idx) => {
        const rv = revealStyle(t, st.at, sc._start, ctx, idx, "y");
        return `<div data-reveal-item="${idx}" class="card" style="flex:1;padding:28px 24px;border-top:6px solid var(--accent-1);display:flex;flex-direction:column;justify-content:space-between;${rv.css}">
          <div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
              <span class="kicker">${esc(st.badge || ("CHẶNG " + (idx + 1)))}</span>
              ${renderVectorBadge(st, 58)}
            </div>
            <div class="headline" style="font-size:31px;margin-top:16px;">${renderRichMarkup(st.title || "")}</div>
            ${st.sub ? `<div style="margin-top:12px;font-size:22px;color:var(--text-muted);line-height:1.38;">${renderRichMarkup(st.sub)}</div>` : ""}
          </div>
          ${st.metric ? `<div style="margin-top:18px;font-family:var(--font-head);font-weight:900;font-size:36px;color:var(--accent-1);">${esc(st.metric)}</div>` : ""}
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="flex-direction:column;justify-content:center;gap:26px;">
        ${sc.bgPhoto ? renderMediaTag({ photo: sc.bgPhoto }, dt, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.14;filter:blur(12px)", ctx) : ""}
        <div style="position:relative;">
          ${sc.kicker ? `<span class="kicker">${esc(sc.kicker)}</span>` : ""}
          ${sc.title ? `<div class="headline" style="font-size:44px;">${esc(sc.title)}</div>` : ""}
        </div>
        <div style="position:relative;display:flex;gap:22px;align-items:stretch;">${steps}</div>
      </div>`;
    },

    /** 7. Pure Code / Infinite Canvas Diagram (Zero-Spoiler Nodes & Bezier Wires) */
    codeCanvasDiagram(sc, t, ctx) {
      const nodes = sc.nodes || [];
      const nodeMap = {};
      for (const nd of nodes) nodeMap[nd.id] = nd;

      const wiresSvg = (sc.wires || []).map((w, idx) => {
        const rv = revealStyle(t, w.at, sc._start, ctx, idx + 1, "y");
        if (!rv.visible) return "";
        const a = nodeMap[w.from], b = nodeMap[w.to];
        if (!a || !b) return "";
        const ax = Number(a.x ?? 25) * 19.2, ay = Number(a.y ?? 50) * 10.8;
        const bx = Number(b.x ?? 75) * 19.2, by = Number(b.y ?? 50) * 10.8;
        const mx = (ax + bx) * 0.5;
        const dash = 1200;
        return `<g>
          <path d="M ${ax} ${ay} C ${mx} ${ay}, ${mx} ${by}, ${bx} ${by}" fill="none" stroke="${w.color || 'var(--accent-1)'}" stroke-width="4.5" stroke-dasharray="${dash}" stroke-dashoffset="${Math.round(dash*(1-rv.e))}" stroke-linecap="round"/>
          ${w.label && rv.e > 0.55 ? `<text x="${mx}" y="${(ay+by)*0.5 - 14}" fill="var(--accent-1)" font-size="22" font-weight="800" text-anchor="middle">${esc(w.label)}</text>` : ""}
        </g>`;
      }).join("");

      const nodesHtml = nodes.map((nd, idx) => {
        const rv = revealStyle(t, nd.at, sc._start, ctx, idx, "y");
        return `<div data-reveal-item="${idx}" style="position:absolute;left:${nd.x ?? 50}%;top:${nd.y ?? 50}%;transform:translate(-50%,-50%) scale(${(0.86+0.14*rv.e).toFixed(3)});visibility:${rv.visible?'visible':'hidden'};opacity:${rv.e.toFixed(3)};text-align:center;">
          <div class="card" style="display:inline-flex;flex-direction:column;align-items:center;padding:20px 28px;border:2px solid ${nd.color || 'var(--accent-1)'};">
            ${renderVectorBadge(nd, 72)}
            <div style="font-family:var(--font-head);font-weight:900;font-size:28px;margin-top:8px;">${esc(nd.label)}</div>
            ${nd.sub ? `<div style="font-size:20px;color:var(--text-muted);margin-top:4px;font-weight:700;">${esc(nd.sub)}</div>` : ""}
          </div>
        </div>`;
      }).join("");

      const codeHtml = sc.codeBlock
        ? `<div class="card" style="position:absolute;right:68px;bottom:56px;padding:22px 28px;background:#0D1117;font-family:Consolas,monospace;font-size:23px;color:#E6EDF3;border:1px solid #30363D;white-space:pre;">${esc(sc.codeBlock)}</div>`
        : "";

      return `<div class="scene-layer" style="padding:0;">
        ${sc.title ? `<div style="position:absolute;left:68px;top:46px;font-family:var(--font-head);font-weight:900;font-size:40px;">${esc(sc.title)}</div>` : ""}
        <svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;">${wiresSvg}</svg>
        ${nodesHtml}
        ${codeHtml}
      </div>`;
    },

    arollOverlayStage(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const callouts = (sc.callouts || []).map((c, idx) => {
        const rv = revealStyle(t, c.at, sc._start, ctx, idx, "y");
        const pos = c.pos === "left" ? "left:58px;" : "right:58px;";
        return `<div data-reveal-item="${idx}" class="card" style="position:absolute;${pos}top:${90 + idx * 145}px;width:440px;padding:18px 24px;border-left:6px solid var(--accent-1);${rv.css}">
          <div style="font-size:19px;color:var(--text-muted);font-weight:800;text-transform:uppercase;">${esc(c.title || "")}</div>
          <div style="font-family:var(--font-head);font-weight:900;font-size:34px;color:var(--accent-1);margin-top:4px;">${esc(c.value || c.text || "")}</div>
        </div>`;
      }).join("");
      const lt = sc.lowerThird
        ? `<div class="card" style="position:absolute;left:58px;bottom:56px;padding:16px 28px;border-left:6px solid var(--accent-1);">
            <div style="font-family:var(--font-head);font-weight:900;font-size:30px;">${esc(sc.lowerThird.name || sc.lowerThird)}</div>
            ${sc.lowerThird.role ? `<div style="font-size:20px;color:var(--text-muted);">${esc(sc.lowerThird.role)}</div>` : ""}
          </div>`
        : "";
      return `<div class="scene-layer" style="padding:0;">
        ${renderMediaTag(sc, dt, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover", ctx)}
        ${callouts}
        ${lt}
      </div>`;
    },

    socialThreadCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.26);
      const cmts = (sc.comments || []).map((c, idx) => {
        const rv = revealStyle(t, c.at, sc._start, ctx, idx, "x");
        return `<div data-reveal-item="${idx}" class="bullet-row" style="${rv.css}">
          <div style="display:flex;justify-content:space-between;font-size:20px;font-weight:800;color:var(--accent-1);">
            <span>@${esc(c.user || "member")}</span>
            ${c.likes ? `<span style="color:var(--text-muted);">♥ ${esc(c.likes)}</span>` : ""}
          </div>
          <div style="font-size:25px;margin-top:6px;line-height:1.35;">${esc(c.text)}</div>
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="align-items:center;justify-content:center;">
        <div class="card" style="width:86%;padding:40px 46px;opacity:${e};">
          <div style="font-weight:900;font-size:28px;">${esc(sc.author || "Bài đăng cộng đồng")} <span style="color:var(--text-muted);font-size:20px;">${esc(sc.handle || "")}</span></div>
          <div style="font-size:32px;font-weight:700;line-height:1.34;margin-top:18px;">${esc(sc.postText || sc.title || "")}</div>
          <div style="margin-top:18px;">${cmts}</div>
        </div>
      </div>`;
    },

    kineticHook(sc, t, ctx) {
      const beats = sc.beats && sc.beats.length ? sc.beats : [sc];
      let active = beats[0];
      for (const b of beats) {
        if (t >= ctx.resolveCue(b.at, sc._start) - ctx.visualLead) active = b;
      }
      const bt = Math.max(0, t - (ctx.resolveCue(active.at, sc._start) - ctx.visualLead));
      const e = ease3(bt / 0.28);
      return `<div class="scene-layer" style="padding:0;">
        ${renderMediaTag(active, bt, "position:absolute;inset:0;width:100%;height:100%;object-fit:cover", ctx)}
        <div style="position:absolute;inset:0;background:linear-gradient(to top, rgba(8,10,15,0.92) 8%, rgba(8,10,15,0.18) 64%);"></div>
        ${active.rec ? `<div class="rec-pill"><span class="rec-dot"></span>REC</div>` : ""}
        ${active.sourceTag ? `<div class="source-tag">${esc(active.sourceTag)}</div>` : ""}
        ${active.stamp ? `<div style="position:absolute;right:72px;top:82px;opacity:${e};"><span class="stamp-badge">${esc(active.stamp)}</span></div>` : ""}
        <div style="position:absolute;left:72px;bottom:64px;right:72px;opacity:${e};transform:translateY(${((1-e)*24).toFixed(1)}px);">
          ${active.kicker ? `<span class="kicker">${esc(active.kicker)}</span>` : ""}
          ${(active.headline || active.title) ? `<div class="headline" style="color:#FFF;">${renderRichMarkup(active.headline || active.title)}</div>` : ""}
        </div>
      </div>`;
    },

    videoBroll(sc, t, ctx) { return window.SCENE_RENDERERS.kineticHook(sc, t, ctx); },

    editorialSplit(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.28);
      let leftMedia = sc;
      if (sc.secondPhoto && sc.secondAt && t >= ctx.resolveCue(sc.secondAt, sc._start) - ctx.visualLead) {
        leftMedia = { photo: sc.secondPhoto };
      }
      const bullets = (sc.bullets || []).map((b, idx) => {
        const rv = revealStyle(t, b.at, sc._start, ctx, idx, "x");
        return `<div data-reveal-item="${idx}" class="bullet-row" style="${rv.css}">
          ${b.label ? `<div style="font-size:20px;color:var(--text-muted);font-weight:700;">${esc(b.label)}</div>` : ""}
          <div style="font-weight:800;margin-top:3px;">${renderRichMarkup(b.value || b.text || "")}</div>
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="gap:40px;align-items:stretch;">
        <div class="card" style="flex:1.08;position:relative;opacity:${e};">
          ${renderMediaTag(leftMedia, dt, "width:100%;height:100%;object-fit:cover", ctx)}
          ${sc.photoCaption ? `<div style="position:absolute;left:0;right:0;bottom:0;padding:14px 20px;background:rgba(0,0,0,0.78);color:#FFF;font-size:20px;font-weight:700;">${esc(sc.photoCaption)}</div>` : ""}
        </div>
        <div style="flex:0.98;display:flex;flex-direction:column;justify-content:center;">
          ${sc.kicker ? `<div><span class="kicker">${esc(sc.kicker)}</span></div>` : ""}
          ${sc.title ? `<div class="headline" style="font-size:42px;">${renderRichMarkup(sc.title)}</div>` : ""}
          ${sc.metric ? `<div class="metric-big" style="margin-top:14px;">${esc(sc.metric)}</div>` : ""}
          ${sc.metricSub ? `<div style="font-size:22px;color:var(--text-muted);margin-top:4px;">${esc(sc.metricSub)}</div>` : ""}
          <div style="margin-top:10px;">${bullets}</div>
        </div>
      </div>`;
    },

    bentoCollage(sc, t, ctx) {
      const cards = sc.cards || [];
      const drawCard = (c, idx) => {
        if (!c) return `<div style="flex:1;"></div>`;
        const rv = revealStyle(t, c.at, sc._start, ctx, idx, "y");
        return `<div data-reveal-item="${idx}" class="card" style="flex:1;position:relative;${rv.css}">
          ${renderMediaTag(c, Math.max(0, t - sc._start), "width:100%;height:100%;object-fit:cover", ctx)}
          <div style="position:absolute;left:14px;bottom:14px;right:14px;padding:10px 16px;border-radius:10px;background:rgba(8,10,16,0.86);color:#FFF;">
            ${c.badge ? `<span style="color:var(--accent-1);font-weight:800;font-size:19px;">${esc(c.badge)}</span> · ` : ""}
            <span style="font-weight:800;font-size:22px;">${esc(c.title || "")}</span>
          </div>
        </div>`;
      };
      return `<div class="scene-layer" style="flex-direction:column;gap:20px;">
        ${sc.title ? `<div class="headline" style="font-size:42px;margin-top:0;">${esc(sc.title)}</div>` : ""}
        <div style="flex:1;display:flex;gap:24px;min-height:0;">
          <div style="flex:1.34;display:flex;">${drawCard(cards[0], 0)}</div>
          <div style="flex:1;display:flex;flex-direction:column;gap:24px;">${cards.slice(1, 3).map((c, i) => drawCard(c, i + 1)).join("")}</div>
        </div>
      </div>`;
    },

    newsPressCard(sc, t, ctx) {
      const dt = Math.max(0, t - sc._start);
      const e = ease3(dt / 0.28);
      const hasRightMedia = Boolean(sc.articlePhoto || sc.video || sc.photo);
      const mediaObj = { photo: sc.articlePhoto || sc.photo, video: sc.video, clipStart: sc.clipStart, clipEnd: sc.clipEnd };
      return `<div class="scene-layer" style="align-items:center;justify-content:center;">
        <div class="card" style="width:92%;padding:46px 54px;background:#F6F1E7;color:#15171C;display:flex;gap:36px;align-items:center;opacity:${e};">
          <div style="flex:1.25;">
            <div style="display:inline-block;padding:6px 16px;background:#B91C1C;color:#FFF;border-radius:6px;font-weight:900;font-size:20px;text-transform:uppercase;">${esc(sc.outlet || "TƯ LIỆU BÁO CHÍ")}</div>
            ${sc.pubDate ? `<span style="margin-left:14px;color:#6B7280;font-weight:700;font-size:20px;">${esc(sc.pubDate)}</span>` : ""}
            <div style="font-family:'Times New Roman', Georgia, serif;font-weight:700;font-size:40px;line-height:1.28;margin-top:20px;">${renderRichMarkup(sc.excerpt || sc.title || "")}</div>
            ${sc.sub ? `<div style="margin-top:18px;font-size:23px;color:#374151;font-weight:600;">${renderRichMarkup(sc.sub)}</div>` : ""}
          </div>
          ${hasRightMedia ? `<div style="flex:0.85;height:400px;border-radius:14px;overflow:hidden;position:relative;">
            ${renderMediaTag(mediaObj, dt, "width:100%;height:100%;object-fit:cover", ctx)}
          </div>` : ""}
        </div>
      </div>`;
    },

    browserShowcase(sc, t, ctx) {
      const slides = sc.slides && sc.slides.length ? sc.slides : [sc];
      let active = slides[0];
      for (const sl of slides) {
        if (t >= ctx.resolveCue(sl.at, sc._start) - ctx.visualLead) active = sl;
      }
      const st = Math.max(0, t - (ctx.resolveCue(active.at, sc._start) - ctx.visualLead));
      const e = ease3(st / 0.28);
      return `<div class="scene-layer" style="align-items:center;justify-content:center;">
        <div class="card" style="width:90%;height:84%;display:flex;flex-direction:column;opacity:${e};">
          <div style="height:50px;background:#1E2433;display:flex;align-items:center;padding:0 20px;gap:12px;">
            <span style="width:13px;height:13px;border-radius:50%;background:#FF5F56;"></span>
            <span style="width:13px;height:13px;border-radius:50%;background:#FFBD2E;"></span>
            <span style="width:13px;height:13px;border-radius:50%;background:#27C93F;"></span>
            <div style="margin-left:14px;padding:5px 16px;border-radius:8px;background:rgba(0,0,0,0.45);color:#cbd5e1;font-size:19px;font-family:monospace;">${esc(active.url || "")}</div>
          </div>
          <div style="flex:1;position:relative;overflow:hidden;">
            ${renderMediaTag(active, st, "width:100%;height:100%;object-fit:cover", ctx)}
            ${active.caption ? `<div style="position:absolute;left:22px;bottom:22px;right:22px;padding:14px 22px;border-radius:12px;background:rgba(8,10,16,0.88);color:#FFF;font-weight:800;font-size:25px;">${esc(active.caption)}</div>` : ""}
          </div>
        </div>
      </div>`;
    },

    dataChart(sc, t, ctx) {
      const bars = sc.bars || [];
      const vals = bars.map(b => Number(b.value ?? b.val ?? 0));
      const hasNeg = vals.some(v => v < 0);
      const maxAbs = Math.max(1, ...vals.map(v => Math.abs(v)));
      const cols = bars.map((b, idx) => {
        const rv = revealStyle(t, b.at, sc._start, ctx, idx, "y");
        const val = Number(b.value ?? b.val ?? 0);
        const col = val < 0 ? "var(--accent-2)" : "var(--accent-1)";
        const hPct = Math.round((Math.abs(val) / maxAbs) * (hasNeg ? 42 : 72) * rv.e);
        return `<div data-reveal-item="${idx}" style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;${rv.css}">
          <div style="font-weight:900;font-size:27px;margin-bottom:10px;">${esc(b.display ?? val)}</div>
          <div style="width:64%;height:${hPct}%;background:${col};border-radius:12px 12px 0 0;border:3px solid #111318;"></div>
          <div style="margin-top:14px;font-size:22px;font-weight:800;text-align:center;">${esc(b.label)}</div>
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="flex-direction:column;">
        ${sc.kicker ? `<div><span class="kicker">${esc(sc.kicker)}</span></div>` : ""}
        <div class="headline" style="font-size:42px;">${esc(sc.title || "")}</div>
        <div class="card" style="flex:1;margin-top:22px;padding:34px 40px;display:flex;gap:24px;">${cols}</div>
      </div>`;
    },

    vsDuel(sc, t, ctx) {
      const cols = (sc.columns || []).map((c, idx) => {
        const rv = revealStyle(t, c.at, sc._start, ctx, idx, "y");
        const stats = (c.stats || []).map((s, sIdx) => {
          const srv = (typeof s === "object" && s.at) ? revealStyle(t, s.at, sc._start, ctx, sIdx + 1, "x") : { css: "" };
          return `<div class="bullet-row" style="font-size:23px;${srv.css}">${esc(typeof s === "object" ? s.text : s)}</div>`;
        }).join("");
        return `<div data-reveal-item="${idx}" class="card" style="flex:1;display:flex;flex-direction:column;${rv.css}">
          ${(c.photo || c.video) ? `<div style="width:100%;height:240px;overflow:hidden;position:relative;">${renderMediaTag(c, Math.max(0, t - sc._start), "width:100%;height:100%;object-fit:cover", ctx)}</div>` : ""}
          <div style="padding:24px;flex:1;">
            <div style="font-family:var(--font-head);font-weight:900;font-size:34px;color:${c.color || 'var(--accent-2)'};">${esc(c.name)}</div>
            ${stats}
          </div>
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="gap:26px;align-items:stretch;flex-direction:${window.innerHeight > window.innerWidth ? 'column' : 'row'};">${cols}</div>`;
    },

    timelineChain(sc, t, ctx) { return window.SCENE_RENDERERS.progressiveFlowBoard(sc, t, ctx); },
    quoteHighlight(sc, t, ctx) { return window.SCENE_RENDERERS.statementCard(sc, t, ctx); },

    panelStack(sc, t, ctx) {
      const panels = sc.panels || [];
      let activeIdx = 0;
      panels.forEach((p, idx) => { if (t >= ctx.resolveCue(p.at, sc._start) - ctx.visualLead) activeIdx = idx; });
      const layers = panels.map((p, idx) => {
        const rv = revealStyle(t, p.at, sc._start, ctx, idx, "y");
        const dim = idx < activeIdx ? 0.34 : 1.0;
        const slots = { left: "left:5%;top:8%;width:46%;height:84%;", right: "right:5%;top:8%;width:46%;height:84%;", center: "left:18%;top:7%;width:64%;height:86%;" };
        const pos = slots[p.slot || (idx % 2 === 0 ? "left" : "right")] || slots.center;
        return `<div data-reveal-item="${idx}" style="position:absolute;${pos};filter:brightness(${dim});box-shadow:0 20px 48px rgba(0,0,0,0.65);${rv.css}">
          ${renderMediaTag(p, Math.max(0, t - sc._start), "width:100%;height:100%;object-fit:contain;background:#0D0F14", ctx)}
        </div>`;
      }).join("");
      return `<div class="scene-layer" style="padding:0;">${layers}</div>`;
    },

    montageOutro(sc, t, ctx) { return window.SCENE_RENDERERS.kineticHook(sc, t, ctx); }
  };
})();
"""
    (rt_dir / "scenes.js").write_text(scenes_js, encoding="utf-8")

    engine_js = f"""(function() {{
  const VISUAL_LEAD = {pace['visual_lead_sec']};
  const HARDSUB_ENABLED = {hardsub_js};
  const spec = window.EPISODE_SPEC || {{ scenes: [] }};
  const timing = window.TIMING_DATA || {{ duration: 15, sentences: [], words: [] }};
  const clipManifest = window.CLIP_MANIFEST || {{}};
  const visionManifest = window.VISION_MANIFEST || {{}};

  const clipLookup = {{}};
  for (const k of Object.keys(clipManifest)) {{
    const m = clipManifest[k];
    const sig = `${{m.video}}|${{Number(m.clipStart||0).toFixed(2)}}|${{Number(m.clipEnd||0).toFixed(2)}}`;
    clipLookup[sig] = m;
  }}

  function resolveFocalPos(src) {{
    if (!src) return "50% 44%";
    const clean = String(src).split("?")[0];
    const base = clean.split("/").pop();
    const m = visionManifest[clean] || visionManifest[base];
    if (m && m.focalX !== undefined && m.focalY !== undefined) {{
      return `${{m.focalX}}% ${{m.focalY}}%`;
    }}
    return "50% 44%";
  }}

  function resolveMediaSrc(obj, localT) {{
    if (!obj) return "";
    const vid = obj.video || obj.bgVideo || obj.leftVideo || obj.rightVideo;
    if (vid) {{
      const sig = `${{vid}}|${{Number(obj.clipStart||0).toFixed(2)}}|${{Number(obj.clipEnd||0).toFixed(2)}}`;
      const m = clipLookup[sig];
      if (m && m.count > 0) {{
        // Non-boomerang strict clamp
        const fi = Math.max(1, Math.min(m.count, Math.floor(Math.max(0, localT) * (m.fps || 30)) + 1));
        return `${{m.dir}}/f_${{String(fi).padStart(5, "0")}}.jpg`;
      }}
    }}
    return obj.photo || obj.bgPhoto || obj.screenshot || "";
  }}

  const sentMap = {{}};
  for (const s of (timing.sentences || [])) sentMap[s.id] = s;
  const wordsBySid = {{}};
  for (const w of (timing.words || [])) {{
    if (!wordsBySid[w.sid]) wordsBySid[w.sid] = [];
    wordsBySid[w.sid].push(w);
  }}

  function norm(str) {{
    return String(str || "").toLowerCase().replace(/[.,!?;:"'()\\[\\]…–—]/g, "").trim();
  }}

  function resolveCue(cue, fallback) {{
    if (cue === undefined || cue === null || cue === "") return fallback || 0;
    if (typeof cue === "number") return cue;
    let s = String(cue).trim().replace(/^@/, "");
    let offset = 0;
    const mOff = s.match(/([+-]\\d+(?:\\.\\d+)?)$/);
    if (mOff) {{
      offset = parseFloat(mOff[1]);
      s = s.slice(0, -mOff[1].length).trim();
    }}
    if (/^\\d+(?:\\.\\d+)?$/.test(s)) return parseFloat(s) + offset;
    const parts = s.split(":");
    const sid = parts[0].trim();
    const sent = sentMap[sid];
    if (!sent) return fallback || 0;
    if (parts.length === 1 || parts[1].trim() === "start") return sent.start + offset;
    const tail = parts[1].trim();
    if (tail === "end") return sent.end + offset;
    if (tail === "mid") return (sent.start + sent.end) * 0.5 + offset;
    const toks = tail.split(/\\s+/).map(norm).filter(Boolean);
    const sw = wordsBySid[sid] || [];
    for (let i = 0; i <= sw.length - toks.length; i++) {{
      let ok = true;
      for (let k = 0; k < toks.length; k++) {{
        const wn = norm(sw[i + k].text);
        if (wn !== toks[k] && !wn.includes(toks[k])) {{ ok = false; break; }}
      }}
      if (ok) return sw[i].start + offset;
    }}
    return sent.start + offset;
  }}

  const scenes = spec.scenes || [];
  let cursor = 0;
  for (let i = 0; i < scenes.length; i++) {{
    const sc = scenes[i];
    const nList = sc.narration || [];
    if (sc.start !== undefined) sc._start = resolveCue(sc.start, cursor);
    else if (nList.length && sentMap[nList[0].id]) sc._start = Math.max(0, sentMap[nList[0].id].start - 0.08);
    else sc._start = cursor;

    if (sc.end !== undefined) sc._end = resolveCue(sc.end, sc._start + 4);
    else if (nList.length && sentMap[nList[nList.length - 1].id]) sc._end = sentMap[nList[nList.length - 1].id].end + 0.18;
    else sc._end = sc._start + (sc.duration || 4.0);
    cursor = sc._end;
  }}
  for (let i = 0; i < scenes.length - 1; i++) scenes[i]._end = scenes[i + 1]._start;
  const totalDur = Math.max(timing.duration || 0, scenes.length ? scenes[scenes.length - 1]._end : 5.0);
  if (scenes.length) scenes[scenes.length - 1]._end = totalDur;

  const stageEl = document.getElementById("scene-root");
  const flashEl = document.getElementById("flash-overlay");
  const wipeEl = document.getElementById("wipe-curtain");
  const capEl = document.getElementById("caption-layer");
  const ctx = {{ resolveCue, resolveMediaSrc, resolveFocalPos, visualLead: VISUAL_LEAD }};

  function renderCaptionAt(t) {{
    if (!HARDSUB_ENABLED || !capEl) return;
    const allWords = timing.words || [];
    let activeIdx = -1;
    for (let i = 0; i < allWords.length; i++) {{
      if (t >= allWords[i].start && t <= allWords[i].end + 0.14) activeIdx = i;
    }}
    if (activeIdx < 0) {{ capEl.innerHTML = ""; return; }}
    const groupStart = Math.floor(activeIdx / 6) * 6;
    const chunk = allWords.slice(groupStart, groupStart + 6);
    capEl.innerHTML = chunk.map((w, idx) => `<span ${{groupStart + idx === activeIdx ? 'class="active-word"' : ''}}>${{w.text}}</span>`).join(" ");
  }}

  window.setTime = function(t) {{
    let active = scenes[0];
    for (const sc of scenes) {{ if (t >= sc._start) active = sc; }}
    if (!active) return;
    const renderer = window.SCENE_RENDERERS[active.type] || window.SCENE_RENDERERS.kineticHook;
    stageEl.innerHTML = renderer(active, t, ctx);
    renderCaptionAt(t);

    const dt = t - active._start;
    if (active.transition === "flash" && dt >= 0 && dt < 0.20) {{
      flashEl.style.opacity = String((1 - dt / 0.20) * 0.85);
    }} else {{
      flashEl.style.opacity = "0";
    }}
    if (wipeEl) {{
      if (active.transition === "wipe" && dt >= 0 && dt < 0.34) {{
        const p = dt / 0.34;
        wipeEl.style.transform = `translateX(${{(-110 + p * 230).toFixed(1)}}%) skewX(-8deg)`;
      }} else {{
        wipeEl.style.transform = "translateX(-130%) skewX(-8deg)";
      }}
    }}
  }};

  window.__duration = totalDur;
  window.__scenes = scenes;
  window.__resolveCue = resolveCue;
  window.setTime(0.05);
  window.__ready = true;
}})();
"""
    (rt_dir / "engine.js").write_text(engine_js, encoding="utf-8")

    hdr_html = (
        f'<div class="brand-header"><span class="brand-pill">{tok.get("brand_header_title", "")}</span><span class="brand-tag">{tok.get("brand_header_tag", "AI")}</span></div>'
        if tok.get("persistent_brand_header")
        else ""
    )
    wm_html = f'<div class="watermark">{tok["watermark_text"]}</div>' if tok.get("watermark_text") else ""
    index_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <link rel="stylesheet" href="runtime/style.css">
</head>
<body>
  <div id="stage">
    <div class="ledger-grid"></div>
    {hdr_html}
    {wm_html}
    <div id="scene-root"></div>
    <div id="caption-layer" class="dynamic-caption"></div>
    <div id="wipe-curtain" class="wipe-curtain"></div>
    <div id="flash-overlay" class="flash-overlay"></div>
  </div>
  <script src="episode_data.js"></script>
  <script src="timing_data.js"></script>
  <script src="clip_manifest.js"></script>
  <script src="vision_manifest.js"></script>
  <script src="runtime/scenes.js"></script>
  <script src="runtime/engine.js"></script>
</body>
</html>
"""
    (rt_dir / "index.html").write_text(index_html, encoding="utf-8")

    th_w = 1080 if is_vert else 1280
    th_h = 1920 if is_vert else 720
    thumb_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: {th_w}px; height: {th_h}px; overflow: hidden;
      font-family: {tok['heading_font']}; background: {tok['bg_primary']};
      border: 14px solid {tok['thumbnail_border_hex']}; position: relative;
    }}
    #bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: brightness(0.62) contrast(1.12); }}
    .shade {{ position: absolute; inset: 0; background: linear-gradient(to top, rgba(0,0,0,0.94) 12%, rgba(0,0,0,0.18) 68%); }}
    .tag {{
      position: absolute; top: 38px; left: 46px; padding: 10px 22px; border-radius: 10px;
      background: {tok['accent_secondary']}; color: #FFF; font-weight: 900; font-size: 28px;
    }}
    .stamp {{
      position: absolute; top: 48px; right: 52px; padding: 12px 26px;
      border: 6px solid {tok['thumbnail_border_hex']}; color: {tok['thumbnail_border_hex']};
      background: rgba(0,0,0,0.82); font-weight: 900; font-size: 40px; transform: rotate(5deg);
    }}
    .titles {{ position: absolute; left: 48px; right: 48px; bottom: { "140px" if is_vert else "42px" }; }}
    .l1 {{ color: #FFFFFF; font-weight: 900; font-size: 66px; line-height: 1.08; text-shadow: 0 6px 18px #000; -webkit-text-stroke: 3px #000; }}
    .l2 {{ color: {tok['thumbnail_border_hex']}; font-weight: 900; font-size: 74px; line-height: 1.08; margin-top: 8px; text-shadow: 0 6px 18px #000; -webkit-text-stroke: 3px #000; }}
  </style>
</head>
<body>
  <img id="bg" src="">
  <div class="shade"></div>
  <div id="tag" class="tag"></div>
  <div id="stamp" class="stamp"></div>
  <div class="titles">
    <div id="l1" class="l1"></div>
    <div id="l2" class="l2"></div>
  </div>
  <script src="episode_data.js"></script>
  <script>
    const th = (window.EPISODE_SPEC && window.EPISODE_SPEC.thumbnail) || {{}};
    if (th.bgPhoto) document.getElementById("bg").src = th.bgPhoto;
    else document.getElementById("bg").style.display = "none";
    document.getElementById("tag").textContent = th.topTag || "";
    document.getElementById("stamp").textContent = th.stampText || "";
    if (!th.stampText) document.getElementById("stamp").style.display = "none";
    document.getElementById("l1").textContent = th.line1 || "";
    document.getElementById("l2").textContent = th.line2 || "";
    window.__thumbReady = true;
  </script>
</body>
</html>
"""
    (rt_dir / "thumb.html").write_text(thumb_html, encoding="utf-8")


def _write_studio_core_scripts(sc_dir: Path, dna: dict) -> None:
    st_name = dna["studio_skill_name"]

    init_py = f'''"""Initialize a standalone episode workspace & lock 100% verbatim spoken script from `<slug>-scriptwriter`."""
import argparse
import json
import re
import shutil
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def _extract_spoken_section(raw_md: str) -> str:
    if not re.search(r"^#{{1,3}}\\s+", raw_md, flags=re.MULTILINE):
        return raw_md.strip()
    lines, cur = [], None
    for ln in raw_md.splitlines():
        hm = re.match(r"^#{{1,3}}\\s+(.+)$", ln.strip())
        if hm:
            tl = hm.group(1).lower()
            if any(k in tl for k in ("kịch bản nói", "lời đọc", "lời bình", "spoken", "voiceover")):
                cur = "spoken"
            else:
                cur = "other"
            continue
        if ln.strip().startswith("---"):
            continue
        if cur == "spoken":
            lines.append(re.sub(r"^>\\s?", "", ln))
    out = "\\n".join(lines).strip()
    return out if out else "\\n".join(x for x in raw_md.splitlines() if not x.strip().startswith("#")).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--title", default="Tập mới")
    ap.add_argument("--spoken-script", help="Path to certified spoken_script.md from companion *-scriptwriter skill")
    ap.add_argument("--projects-root", default=str(Path.home() / "Downloads" / "{st_name}-projects"))
    args = ap.parse_args()

    proj = Path(args.projects_root) / args.slug
    for sub in ("assets/logos", "assets/vectors", "assets/characters", "assets/github", "assets/web", "assets/panels", "assets/clips", "assets/harvest", "assets/clip_frames", "qc", "out", "runtime"):
        (proj / sub).mkdir(parents=True, exist_ok=True)

    for fn in ("style.css", "scenes.js", "engine.js"):
        shutil.copy2(SKILL_DIR / "runtime" / fn, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        shutil.copy2(SKILL_DIR / "runtime" / fn, proj / fn)

    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    default_scene_type = (profile.get("content_pillars") or [{{}}])[0].get("core_scenes", ["kineticHook"])[0]

    seeded_scenes = []
    if args.spoken_script and Path(args.spoken_script).exists():
        raw_s = Path(args.spoken_script).read_text(encoding="utf-8")
        spoken_clean = _extract_spoken_section(raw_s)
        (proj / "spoken_script_lock.txt").write_text(spoken_clean + "\\n", encoding="utf-8")
        sents = [s.strip() for s in re.split(r"(?<=[.!?…])\\s+|\\n+", spoken_clean) if s.strip()]
        for idx, st in enumerate(sents, 1):
            seeded_scenes.append({{
                "id": f"sc{{idx:02d}}",
                "type": default_scene_type,
                "transition": "cut",
                "title": st[:56],
                "narration": [{{"id": f"n{{idx}}", "text": st}}],
            }})

    ep_path = proj / "episode.json"
    if not ep_path.exists():
        sample = {{
            "meta": {{
                "title": args.title,
                "voice": profile["audio_locks"]["default_voice"],
                "rate": profile["audio_locks"]["tts_rate"],
            }},
            "sources": [],
            "thumbnail": {{
                "bgPhoto": "",
                "topTag": args.title.upper()[:24],
                "line1": args.title.upper()[:28],
                "line2": "BÓC TÁCH SỰ THẬT",
                "stampText": "",
            }},
            "scenes": seeded_scenes,
        }}
        ep_path.write_text(json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "timing_data.js").write_text("window.TIMING_DATA = {{duration: 5, sentences: [], words: []}};\\n", encoding="utf-8")
    (proj / "clip_manifest.js").write_text("window.CLIP_MANIFEST = {{}};\\n", encoding="utf-8")
    (proj / "vision_manifest.js").write_text("window.VISION_MANIFEST = {{}};\\n", encoding="utf-8")
    print(f"Initialized project -> {{proj}}" + (f" (locked {{len(seeded_scenes)}} spoken sentences verbatim!)" if seeded_scenes else ""))


if __name__ == "__main__":
    main()
'''
    (sc_dir / "init_episode.py").write_text(init_py, encoding="utf-8")

    vieneu_worker_py = '''"""GPU 48 kHz VieNeu-TTS v3 Turbo Tone-Locked fp32 Batch Worker."""
import argparse
import json
import os

import numpy as np
import soundfile as sf

SR = 48000


def _wav_invalid(wav, text):
    if wav is None or len(wav) < int(0.18 * SR):
        return True
    if np.isnan(wav).any() or np.isinf(wav).any():
        return True
    max_dur = max(4.5, len(str(text).split()) * 0.62 + 3.5)
    return (len(wav) / float(SR)) > max_dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()

    manifest = json.loads(open(args.manifest, encoding="utf-8").read())
    items = manifest.get("items", [])
    if not items:
        return

    from vieneu import Vieneu

    batch_size = max(1, int(manifest.get("batch_size", 8)))
    temp = float(manifest.get("temperature", 0.45))
    tts = Vieneu(mode="v3turbo", max_batch_size=batch_size)

    vname = str(manifest.get("voice") or "Adam").strip()
    ref_audio = manifest.get("ref_audio")
    if ref_audio and os.path.exists(ref_audio):
        voice_arg, ref_arg = None, ref_audio
    else:
        resolved = tts.resolve_voice_name(vname)
        if resolved is None:
            presets = tts.list_preset_voices()
            resolved = tts.resolve_voice_name(presets[0][1]) if presets else None
        voice_arg, ref_arg = resolved, None

    texts = [it["text"] for it in items]
    wavs = tts.infer_batch(texts, ref_audio=ref_arg, voice=voice_arg, temperature=temp, batch_size=batch_size, apply_watermark=False)

    for it, wav in zip(items, wavs):
        if _wav_invalid(wav, it["text"]):
            for _ in range(2):
                wav = tts.infer(it["text"], ref_audio=ref_arg, voice=voice_arg, temperature=0.42, apply_watermark=False)
                if not _wav_invalid(wav, it["text"]):
                    break
        os.makedirs(os.path.dirname(os.path.abspath(it["out_wav"])), exist_ok=True)
        sf.write(it["out_wav"], np.clip(np.asarray(wav, dtype=np.float32), -0.98, 0.98), SR, subtype="PCM_16")


if __name__ == "__main__":
    main()
'''
    (sc_dir / "vieneu_worker.py").write_text(vieneu_worker_py, encoding="utf-8")

    synth_py = '''"""48 kHz GPU VieNeu-TTS v3 Turbo + Case-Sensitive Acronym G2P + 55ms Head-Pad + Organic Foley + EBU R128 Mastering."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_VIENEU_PY = Path.home() / ".gemini" / "tools" / "rea-video" / ".venv" / "Scripts" / "python.exe"


def apply_pronunciation_map(text: str, pmap: dict) -> str:
    """Case-sensitive match for ALL-CAPS keys (so 'AI' -> 'A I', while Vietnamese 'ai' stays 'ai'!)."""
    out = text
    for k, v in (pmap or {}).items():
        if not k or not v:
            continue
        flags = 0 if (k.isupper() and len(k) >= 2) else re.IGNORECASE
        out = re.sub(r"(?<!\\w)" + re.escape(k) + r"(?!\\w)", v, out, flags=flags)
    return out


def trim_silence(samples, sr=SR, thresh_db=-50.0, pad_head=0.055, pad_tail=0.045):
    hop = int(sr * 0.01)
    n = len(samples) // hop
    if n < 3:
        return samples, 0.0
    rms = np.sqrt(np.mean(samples[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    active = np.where(20 * np.log10(rms + 1e-12) > thresh_db)[0]
    if len(active) == 0:
        return samples, 0.0
    i0 = max(0, int(active[0] * hop - pad_head * sr))
    i1 = min(len(samples), int((active[-1] + 1) * hop + pad_tail * sr))
    seg = samples[i0:i1].copy()
    fade = min(int(0.014 * sr), len(seg) // 4)
    if fade > 4:
        ramp = 0.5 * (1 - np.cos(np.linspace(0, np.pi, fade, dtype=np.float32)))
        seg[:fade] *= ramp
        seg[-fade:] *= ramp[::-1]
    return seg, i0 / float(sr)


def estimate_punctuation_weighted_words(text: str, dur_sec: float) -> list[dict]:
    toks = [t for t in text.strip().split() if t]
    if not toks:
        return []
    weights = []
    for tk in toks:
        w = max(0.7, min(2.2, len(re.sub(r"[^\\wÀ-ỹ]", "", tk)) * 0.24 + 0.45))
        if tk.endswith((",", ";", ":")):
            w += 0.55
        elif tk.endswith((".", "!", "?", "…")):
            w += 0.75
        weights.append(w)
    tot = sum(weights) or 1.0
    out, cur = [], 0.0
    for tk, w in zip(toks, weights):
        d = dur_sec * (w / tot)
        out.append({"text": tk, "start": round(cur, 3), "end": round(cur + d, 3)})
        cur += d
    return out


def load_wav_f32(path):
    with wave.open(str(path), "rb") as w:
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() > 1:
            raw = raw.reshape(-1, w.getnchannels()).mean(axis=1)
        return raw


def save_wav_f32(path, arr, sr=SR):
    clean = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)
    pcm = (np.clip(clean, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def make_organic_foley(kind: str, sr=SR) -> np.ndarray:
    rng = np.random.default_rng(42 if kind == "paper" else 99)
    dur = 0.13 if kind == "paper" else 0.20
    n = int(dur * sr)
    noise = rng.standard_normal(n).astype(np.float32)
    nyq = 0.5 * sr
    lo, hi = (900 / nyq, 5200 / nyq) if kind == "paper" else (240 / nyq, 2300 / nyq)
    b, a = butter(2, [lo, hi], btype="band")
    shaped = lfilter(b, a, noise).astype(np.float32)
    t = np.linspace(0, 1, n, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * (t ** 0.65))) ** 1.8
    out = shaped * env
    return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)


def make_subtle_ambient_bgm(duration_sec, bpm=88.0, sr=SR):
    n = int(duration_sec * sr)
    t = np.arange(n, dtype=np.float32) / float(sr)
    beat_hz = max(0.8, float(bpm) / 60.0)
    pulse = 0.65 + 0.35 * np.sin(2 * np.pi * beat_hz * t)
    pad = (0.55 * np.sin(2 * np.pi * 55.0 * t) + 0.30 * np.sin(2 * np.pi * 82.41 * t) + 0.15 * np.sin(2 * np.pi * 110.0 * t)) * pulse
    return (pad * 0.18).astype(np.float32)


def rate_to_speed(rate_str: str) -> float:
    m = re.match(r"^([+-]?\\d+(?:\\.\\d+)?)%$", str(rate_str or "+0%").strip())
    return max(0.75, min(1.35, 1.0 + float(m.group(1)) / 100.0)) if m else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--bgm", help="Optional custom BGM wav/mp3 file")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    aud_cfg = profile["audio_locks"]
    pmap = profile.get("script_dna", {}).get("pronunciation_map", {})
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))
    ep_pmap = dict(pmap)
    ep_pmap.update(spec.get("meta", {}).get("pronunciation_map") or {})

    voice = spec.get("meta", {}).get("voice") or aud_cfg["default_voice"]
    rate = spec.get("meta", {}).get("rate") or aud_cfg["tts_rate"]
    speed = float(spec.get("meta", {}).get("speed") or rate_to_speed(rate))

    cache_dir = proj / "audio_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    vieneu_py = Path(os.environ.get("VIENEU_PYTHON", str(DEFAULT_VIENEU_PY)))
    worker_py = Path(__file__).resolve().parent / "vieneu_worker.py"

    lines = []
    for sc in spec.get("scenes", []):
        n_list = sc.get("narration", [])
        for idx, line in enumerate(n_list):
            raw_say = (line.get("say") or line.get("text") or "").strip()
            say_txt = apply_pronunciation_map(raw_say, ep_pmap)
            if say_txt:
                lines.append((sc.get("id"), sc.get("transition", "cut"), idx == 0, line["id"], line.get("text", raw_say), say_txt, idx == len(n_list) - 1, line.get("pause")))

    vname = voice.split(":", 1)[1].strip() if ":" in voice else "Adam"
    ref_audio = vname if (voice.startswith("vieneu_clone:") and os.path.exists(vname)) else None
    missing = []
    for _, _, _, nid, _, say_txt, _, _ in lines:
        key = hashlib.md5(f"vieneu_v3|{vname}|{speed:.2f}|{say_txt}".encode("utf-8")).hexdigest()[:16]
        wav_p, raw_p = cache_dir / f"{key}.wav", cache_dir / f"{key}_raw.wav"
        if not wav_p.exists():
            missing.append({"sid": nid, "text": say_txt, "out_wav": str(raw_p), "final_wav": str(wav_p)})
    if missing:
        man_p = cache_dir / "_vieneu_manifest.json"
        man_p.write_text(json.dumps({"voice": "Adam" if ref_audio else vname, "ref_audio": ref_audio, "temperature": 0.45, "batch_size": 8, "items": missing}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  [VieNeu-TTS v3 Turbo GPU] Synthesizing {len(missing)} line(s) @ 48 kHz...", flush=True)
        subprocess.run([str(vieneu_py), str(worker_py), "--manifest", str(man_p)], check=True)
        for m in missing:
            af = [f"atempo={speed:.4f}"] if abs(speed - 1.0) > 0.01 else []
            af.append("highpass=f=80,equalizer=f=3200:t=q:w=1.3:g=1.8")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", m["out_wav"], "-af", ",".join(af), "-ar", str(SR), "-ac", "1", m["final_wav"]], check=True)

    timeline_audio, speech_envelope_segments, sentences_out, words_out, foley_cues = [], [], [], [], []
    cursor = 0.22
    for sc_id, sc_trans, is_first_in_sc, nid, disp_txt, say_txt, is_last_in_sc, custom_pause in lines:
        key = hashlib.md5(f"vieneu_v3|{vname}|{speed:.2f}|{say_txt}".encode("utf-8")).hexdigest()[:16]
        samples, _ = trim_silence(load_wav_f32(cache_dir / f"{key}.wav"))
        dur = len(samples) / float(SR)
        s_start, s_end = cursor, cursor + dur
        sentences_out.append({"id": nid, "start": round(s_start, 3), "end": round(s_end, 3), "text": disp_txt})
        for w in estimate_punctuation_weighted_words(disp_txt, dur):
            words_out.append({"sid": nid, "text": w["text"], "start": round(s_start + w["start"], 3), "end": round(s_start + w["end"], 3)})
        if is_first_in_sc:
            foley_cues.append((max(0.0, s_start - 0.16), "whoosh" if sc_trans in ("flash", "wipe") else "paper"))
        pad_n = max(0, int(round(s_start * SR)) - sum(len(x) for x in timeline_audio))
        if pad_n > 0:
            timeline_audio.append(np.zeros(pad_n, dtype=np.float32))
        timeline_audio.append(samples)
        speech_envelope_segments.append((s_start, s_end))
        pause = float(custom_pause if custom_pause is not None else (aud_cfg["scene_pause_sec"] if is_last_in_sc else aud_cfg["sentence_pause_sec"]))
        cursor = s_end + pause

    timeline_audio.append(np.zeros(int(0.45 * SR), dtype=np.float32))
    voice_track = np.concatenate(timeline_audio) if timeline_audio else np.zeros(SR * 2, dtype=np.float32)
    total_dur = len(voice_track) / float(SR)
    mix = voice_track.copy()

    sfx_gain = 10 ** (float(aud_cfg.get("sfx_volume_db", -27.5)) / 20.0)
    fx_paper = make_organic_foley("paper") * sfx_gain
    fx_whoosh = make_organic_foley("whoosh") * (sfx_gain * 1.15)
    for t_fx, kind in foley_cues:
        arr_fx = fx_whoosh if kind == "whoosh" else fx_paper
        i0 = int(round(t_fx * SR))
        i1 = min(len(mix), i0 + len(arr_fx))
        if i1 > i0:
            mix[i0:i1] += arr_fx[: i1 - i0]

    sent_by_id = {s["id"]: s for s in sentences_out}
    for sc in spec.get("scenes", []):
        amb_db, v_rel = sc.get("keepAmbientDb"), sc.get("video")
        if amb_db is not None and v_rel and (proj / v_rel).exists():
            n_list = sc.get("narration") or []
            if n_list and n_list[0]["id"] in sent_by_id:
                t0, t1 = sent_by_id[n_list[0]["id"]]["start"], sent_by_id[n_list[-1]["id"]]["end"]
                amb_wav = cache_dir / f"_amb_{sc['id']}.wav"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{float(sc.get('clipStart') or 0):.2f}", "-t", f"{max(0.5, t1-t0):.2f}", "-i", str(proj / v_rel), "-ar", str(SR), "-ac", "1", str(amb_wav)], check=False)
                if amb_wav.exists():
                    amb = load_wav_f32(amb_wav) * (10 ** (float(amb_db) / 20.0))
                    i0 = int(round(t0 * SR))
                    i1 = min(len(mix), i0 + len(amb))
                    if i1 > i0:
                        mix[i0:i1] += amb[: i1 - i0]

    if aud_cfg.get("has_bgm", True):
        if args.bgm and os.path.exists(args.bgm):
            tmp_bgm = cache_dir / "_custom_bgm.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", args.bgm, "-t", str(total_dur), "-ar", str(SR), "-ac", "1", str(tmp_bgm)], check=True)
            bgm = load_wav_f32(tmp_bgm)[: len(mix)]
        else:
            bgm = make_subtle_ambient_bgm(total_dur, bpm=aud_cfg.get("bgm_bpm", 88.0))[: len(mix)]
        duck_gain = 10 ** (float(aud_cfg.get("bgm_under_voice_db", -23.5)) / 20.0)
        solo_gain = 10 ** (float(aud_cfg.get("bgm_bumper_db", -12.5)) / 20.0)
        env = np.full(len(mix), solo_gain, dtype=np.float32)
        for s0, s1 in speech_envelope_segments:
            env[max(0, int((s0 - 0.08) * SR)) : min(len(mix), int((s1 + 0.12) * SR))] = duck_gain
        win = int(0.12 * SR)
        if win > 1:
            env = np.convolve(env, np.ones(win, dtype=np.float32) / win, mode="same")
        mix = mix + bgm * env

    raw_mix_p, final_wav_p = proj / "audio_raw.wav", proj / "master_audio.wav"
    save_wav_f32(raw_mix_p, mix, SR)
    target_lufs = float(aud_cfg.get("target_lufs", -16.0))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_mix_p), "-af", f"highpass=f=80,loudnorm=I={target_lufs}:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", str(final_wav_p)], check=True)

    timing_payload = {"duration": round(total_dur, 3), "sentences": sentences_out, "words": words_out}
    (proj / "timing.json").write_text(json.dumps(timing_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    (proj / "timing_data.js").write_text("window.TIMING_DATA = " + json.dumps(timing_payload, ensure_ascii=False) + ";\\n", encoding="utf-8")
    print(f"Synthesized {len(sentences_out)} lines ({total_dur:.2f}s @ {target_lufs} LUFS) -> {final_wav_p}")


if __name__ == "__main__":
    main()
'''
    (sc_dir / "synth_audio.py").write_text(synth_py, encoding="utf-8")

    audit_py = '''"""8-Layer Workflow-Aware & Zero-Spoiler Speak-To-Reveal Hard Gate (`audit_and_validate.py` v3.0).

Enforces all hard-earned v3.0 invariants:
  1. Verbatim Script Handoff Lock (`spoken_script_lock.txt` == `episode.json` narration) + Natural Terminology Gate.
  2. Exact `@sid:keyword` Word-Anchor Resolution + `[MISSING_SPEAK_TO_REVEAL_CUES]` check on multi-item scenes.
  3. Kinetic Sub-Beat Pacing, Opening Zero-Repeat Gate (`[OPENING_SOURCE_REPEAT]`), & Non-Boomerang Clip-Hold Overflow (`[BROLL_HOLD_OVERFLOW]`).
  4. Vision Face-Safe Framing (`wide_split_two_shot` warning on narrow cards) + Embedded Image `winocr` Hygiene.
  5. Live Playwright DOM **Zero-Spoiler Speak-To-Reveal Gate (`[PRE_REVEALED_SPOILER]`)**.
  6. DOM Template Pollution, Verified `sources[].url` Gate, Live GitHub Repo Screenshot Gate, & Number Grounding.
  7. Workflow Purity Gate (blocks external photos in `pure_code_canvas`, enforces `<=5.2s` in `film_footage_recap`).
  8. True Native-Aspect (`16:9` or `9:16`) Beat Proof Sheets (`qc/beat_audit_*.jpg`) + `qc/audit_status.json`.
"""
import argparse
import asyncio
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

try:
    import winocr
    HAS_WINOCR = True
except Exception:
    HAS_WINOCR = False

SKILL_DIR = Path(__file__).resolve().parent.parent


def _load_unicode_font(size: int, bold: bool = False):
    cands = (
        [r"C:\\Windows\\Fonts\\arialbd.ttf", r"C:\\Windows\\Fonts\\segoeuib.ttf"]
        if bold
        else [r"C:\\Windows\\Fonts\\arial.ttf", r"C:\\Windows\\Fonts\\segoeui.ttf"]
    )
    for fp in cands:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def launch_browser(p):
    for exe in [
        r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        r"C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(executable_path=exe, headless=True, args=["--allow-file-access-from-files", "--hide-scrollbars"])
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def _norm(s: str) -> str:
    return re.sub(r'[.,!?;:"\\\'()\\[\\]…–—]', "", str(s or "").lower()).strip()


def sync_runtime(proj: Path):
    (proj / "runtime").mkdir(parents=True, exist_ok=True)
    for fn in ("style.css", "scenes.js", "engine.js"):
        if (SKILL_DIR / "runtime" / fn).exists():
            shutil.copy2(SKILL_DIR / "runtime" / fn, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        if (SKILL_DIR / "runtime" / fn).exists():
            shutil.copy2(SKILL_DIR / "runtime" / fn, proj / fn)
    if not (proj / "vision_manifest.js").exists():
        (proj / "vision_manifest.js").write_text("window.VISION_MANIFEST = {};\\n", encoding="utf-8")


def collect_media_refs(obj, photos=None, videos=None, svgs_or_chars=None, cues=None, browser_urls=None, clip_spans=None):
    if photos is None: photos = set()
    if videos is None: videos = set()
    if svgs_or_chars is None: svgs_or_chars = set()
    if cues is None: cues = []
    if browser_urls is None: browser_urls = []
    if clip_spans is None: clip_spans = []
    if isinstance(obj, dict):
        if obj.get("video"):
            cs, ce = float(obj.get("clipStart") or 0.0), float(obj.get("clipEnd") or 0.0)
            if ce > cs:
                clip_spans.append((obj["video"], ce - cs))
        for k, v in obj.items():
            if k in ("photo", "bgPhoto", "insetPhoto", "rightPhoto", "leftPhoto", "secondPhoto", "articlePhoto", "screenshot", "illustration") and isinstance(v, str) and v.strip():
                photos.add(v.strip())
            elif k in ("video", "leftVideo", "rightVideo", "bgVideo") and isinstance(v, str) and v.strip():
                videos.add(v.strip())
            elif k in ("logo", "vector", "character") and isinstance(v, str) and v.strip():
                svgs_or_chars.add(v.strip())
            elif k in ("at", "secondAt", "starAt", "illustAt", "start", "end") and isinstance(v, str) and v.strip():
                cues.append(v.strip())
            elif k == "url" and isinstance(v, str) and v.strip():
                browser_urls.append(v.strip())
            else:
                collect_media_refs(v, photos, videos, svgs_or_chars, cues, browser_urls, clip_spans)
    elif isinstance(obj, list):
        for el in obj:
            collect_media_refs(el, photos, videos, svgs_or_chars, cues, browser_urls, clip_spans)
    return photos, videos, svgs_or_chars, cues, browser_urls, clip_spans


def _get_progressive_items(sc: dict) -> list[dict]:
    for k in ("items", "bullets", "bars", "steps", "phases", "columns", "cards", "comments", "nodes", "callouts"):
        arr = sc.get(k)
        if isinstance(arr, list) and len(arr) >= 2:
            return [x if isinstance(x, dict) else {"text": str(x)} for x in arr]
    return []


def _ocr_word_count(img_path: Path) -> int:
    if not HAS_WINOCR or img_path.suffix.lower() == ".svg":
        return 0
    im = Image.open(img_path).convert("RGB")
    async def _go():
        for lang in ("vi", "en"):
            try:
                return await winocr.recognize_pil(im, lang=lang)
            except Exception:
                continue
        return None
    try:
        res = asyncio.run(_go())
        return sum(len((getattr(ln, "text", "") or "").split()) for ln in (getattr(res, "lines", None) or []))
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    sync_runtime(proj)
    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    wf_mode = profile.get("creator_methodology", {}).get("workflow_mode", "press_broll_documentary")
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))

    photos, videos, svgs_or_chars, cues, browser_urls, clip_spans = collect_media_refs(spec)
    if videos:
        subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "prepare_clips.py"), str(proj)], check=True)
    if (photos or videos) and (SKILL_DIR / "scripts" / "vision_sources.py").exists() and not (proj / "vision_manifest.json").exists():
        subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "vision_sources.py"), str(proj)], check=False)

    timing_p = proj / "timing.json"
    timing = json.loads(timing_p.read_text(encoding="utf-8")) if timing_p.exists() else {"duration": 0, "sentences": [], "words": []}
    clip_man = json.loads((proj / "clip_manifest.json").read_text(encoding="utf-8")) if (proj / "clip_manifest.json").exists() else {}
    vision_man = json.loads((proj / "vision_manifest.json").read_text(encoding="utf-8")) if (proj / "vision_manifest.json").exists() else {}
    (proj / "episode_data.js").write_text("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\\n", encoding="utf-8")

    errors, warnings = [], []
    pace = profile["pacing_locks"]
    fmt = profile["format"]
    scr = profile["script_dna"]
    src_locks = profile.get("source_strategy_locks", {})
    zero_spoiler = bool(pace.get("zero_spoiler_speak_to_reveal", True))

    scenes = spec.get("scenes", [])
    if not scenes:
        errors.append("[EMPTY_EPISODE] episode.json contains 0 scenes.")

    # Layer 1A: 100% Verbatim Script Handoff Lock (when handed off from *-scriptwriter)
    all_spoken = []
    for sc in scenes:
        all_spoken.extend((x.get("text") or "").strip() for x in sc.get("narration", []) if (x.get("text") or "").strip())
    lock_p = proj / "spoken_script_lock.txt"
    if lock_p.exists():
        lock_words = _norm(lock_p.read_text(encoding="utf-8")).split()
        ep_words = _norm(" ".join(all_spoken)).split()
        if lock_words and lock_words != ep_words:
            errors.append(f"[VERBATIM_HANDOFF_DRIFT] Narration in episode.json ({len(ep_words)}w) modified certified spoken_script_lock.txt ({len(lock_words)}w)! Preserve 100% verbatim text.")

    # Layer 1B: Terminology & Workflow Purity Gate
    full_spoken_lower = " ".join(all_spoken).lower()
    if re.search(r"\\b\\d+[.,\\d]*\\s+ngôi\\s+sao\\b|\\bngôi\\s+sao\\s+trên\\s+github\\b|\\blượng\\s+chữ\\s+tiêu\\s*(?:tốn|hao)\\b|\\bmẫu\\s+việc\\b", full_spoken_lower):
        errors.append("[WRONG_TERMINOLOGY] Narration uses over-translated/vague terms ('ngôi sao', 'lượng chữ tiêu tốn', 'mẫu việc'). Use 'sao trên GitHub', 'token', 'mẫu câu lệnh viết sẵn'!")

    scene_photos = set()
    for sc in scenes:
        sp, _, _, _, _, _ = collect_media_refs(sc)
        scene_photos.update(sp)
    if src_locks.get("forbid_external_photos_in_pure_canvas") and (scene_photos or videos):
        errors.append(f"[WORKFLOW_VIOLATION:{wf_mode}] Pure Code Canvas channels NEVER use external photos/B-roll ({sorted(scene_photos | videos)})!")

    # Layer 2: Word-Anchor Resolution & Mandatory Speak-To-Reveal Cues
    s_ids = {s["id"] for s in timing.get("sentences", [])}
    words_by_sid = {}
    for w in timing.get("words", []):
        words_by_sid.setdefault(w["sid"], []).append(_norm(w["text"]))

    for cue in cues:
        expr = re.sub(r"[+-]\\d+(?:\\.\\d+)?$", "", cue.lstrip("@")).strip()
        if not expr or re.match(r"^\\d+(?:\\.\\d+)?$", expr):
            continue
        parts = expr.split(":", 1)
        sid = parts[0].strip()
        if s_ids and sid not in s_ids:
            errors.append(f"[ANCHOR_MISS] Cue '{cue}' references unknown narration id '{sid}'.")
        elif len(parts) == 2 and parts[1].strip() not in ("", "start", "end", "mid") and s_ids:
            toks = [_norm(t) for t in parts[1].split() if _norm(t)]
            sw = words_by_sid.get(sid, [])
            if not any(all(toks[k] in sw[i + k] for k in range(len(toks))) for i in range(max(0, len(sw) - len(toks) + 1))):
                errors.append(f"[ANCHOR_MISS] Phrase '{parts[1]}' in cue '{cue}' not found in sentence '{sid}'.")

    # Layer 3: Pacing, Opening Zero-Repeat & Vision Two-Shot Safety
    open_limit = int(src_locks.get("opening_zero_repeat_scenes") or 8)
    seen_open_assets = set()
    video_scenes_cnt = 0
    for idx_sc, sc in enumerate(scenes):
        sid = sc.get("id", f"sc{idx_sc}")
        sc_p, sc_v, _, _, _, _ = collect_media_refs(sc)
        if sc_v:
            video_scenes_cnt += 1
        if idx_sc < open_limit:
            for asset_k in (sc_p | sc_v):
                if asset_k in seen_open_assets:
                    errors.append(f"[OPENING_SOURCE_REPEAT] Scene '{sid}' repeats source '{asset_k}' within the opening {open_limit} scenes!")
                seen_open_assets.add(asset_k)

        if sc.get("type") in ("editorialSplit", "statementCard"):
            for asset_k in (sc_p | sc_v):
                vm = vision_man.get(asset_k) or vision_man.get(Path(asset_k).name) or {}
                if vm.get("splitTwoShot"):
                    warnings.append(f"[WIDE_SPLIT_TWO_SHOT_RISK] Scene '{sid}' places wide 2-person shot '{asset_k}' into a narrow split card.")

        prog_items = _get_progressive_items(sc)
        if zero_spoiler and len(prog_items) >= 2:
            missing_at = [i + 1 for i, it in enumerate(prog_items[1:], 1) if not it.get("at")]
            if missing_at:
                errors.append(f"[MISSING_SPEAK_TO_REVEAL_CUES] Scene '{sid}' has {len(prog_items)} progressive items, but item(s) {missing_at} lack explicit 'at' cues (`@nX:keyword`)!")

        sc_text = " ".join((x.get("text") or "") for x in sc.get("narration", []))
        for pat in scr.get("forbidden_phrases_regex", []):
            if re.search(pat, sc_text, re.IGNORECASE):
                errors.append(f"[FORBIDDEN_PHRASE] Scene '{sid}' matched banned pattern '{pat}'.")
        sub_beats = max(1, len(prog_items) or len(sc.get("beats") or sc.get("slides") or sc.get("panels") or [1]))
        if sc.get("type") == "openSearchCtaCard":
            sub_beats = max(sub_beats, 4)
        elif sc.get("type") == "liveRepoShowcaseCard":
            sub_beats = max(sub_beats, 1 + int(bool(sc.get("starAt"))) + int(bool(sc.get("illustAt"))) + len(sc.get("bullets") or []))
        wc = len(sc_text.split())
        if (wc / float(sub_beats)) > pace["max_words_per_beat"] * 1.35:
            errors.append(f"[MAX_WORDS_EXCEEDED] Scene '{sid}' has {wc} words / {sub_beats} beat(s) (> {pace['max_words_per_beat']} w/beat). Split into more visual beats!")

    # Layer 4: Asset Existence, Resolution, Burned-Sub & GitHub Live Proof Gate
    for rel_asset in sorted(svgs_or_chars | photos | videos):
        if not (proj / rel_asset).exists():
            errors.append(f"[MISSING_ASSET] '{rel_asset}' not found inside project.")

    min_w = int(fmt.get("min_hero_image_width_px", 1000))
    for rel_img in sorted(photos):
        img_p = proj / rel_img
        if img_p.exists() and img_p.suffix.lower() != ".svg":
            with Image.open(img_p) as im:
                w, h = im.size
                if w < int(min_w * 0.70) and wf_mode != "comic_panel_recap" and "github/" not in rel_img and "web/" not in rel_img:
                    errors.append(f"[LOW_RES_HERO] '{rel_img}' is {w}x{h}px (< {int(min_w*0.70)}px).")

    verified_urls = {str(s.get("url") or "").strip() for s in spec.get("sources", []) if s.get("url")}
    for bu in browser_urls:
        if bu and bu not in verified_urls:
            errors.append(f"[FAKE_OR_UNVERIFIED_URL] URL '{bu}' not declared in episode.json -> sources[].url!")

    if src_locks.get("require_live_repo_screenshot_when_github_cited"):
        gh_urls = [u for u in verified_urls if re.search(r"github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", u)]
        if gh_urls and not any("github/" in p.replace("\\\\", "/") for p in photos):
            errors.append(f"[MISSING_GITHUB_SCREENSHOT] Episode cites GitHub repo {gh_urls[0]}, but no live captured screenshot (`assets/github/*_live.png`) is shown! Run `capture_live_web_proof.py`.")

    # Layer 5, 6 & 8: Live Playwright DOM Zero-Spoiler Audit, Clip-Hold Overflow & Native-Aspect Proof Sheets
    sources_blob = json.dumps(spec, ensure_ascii=False).lower()
    clip_dur_by_vid = {}
    for cm in clip_man.values():
        clip_dur_by_vid[cm["video"]] = min(clip_dur_by_vid.get(cm["video"], 999.0), float(cm.get("duration") or 999.0))

    qd = proj / "qc"
    qd.mkdir(parents=True, exist_ok=True)
    proof_cards = []
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=15000)
        rt_scenes = pg.evaluate("window.__scenes")

        for idx_r, sc_rt in enumerate(rt_scenes):
            sid = sc_rt.get("id", f"sc{idx_r}")
            s0, s1 = float(sc_rt["_start"]), float(sc_rt["_end"])
            span = max(0.3, s1 - s0)

            # Check non-boomerang B-roll clip hold overflow
            if src_locks.get("forbid_broll_clip_overrun_or_boomerang") and sc_rt.get("video") and not sc_rt.get("beats"):
                cdur = clip_dur_by_vid.get(sc_rt["video"])
                if cdur and span > cdur + 0.85 and wf_mode != "aroll_talking_head_hybrid":
                    errors.append(f"[BROLL_HOLD_OVERFLOW] Scene '{sid}' holds video '{sc_rt['video']}' for {span:.1f}s, exceeding true clip length ({cdur:.1f}s)!")

            # Zero-Spoiler Speak-To-Reveal Live DOM Check
            prog_items = _get_progressive_items(scenes[idx_r]) if idx_r < len(scenes) else []
            if zero_spoiler and len(prog_items) >= 2 and span >= 2.2:
                item_ts = []
                for i_it, it_obj in enumerate(prog_items):
                    fb = s0 + i_it * 0.65
                    ct = float(pg.evaluate("([c, f]) => window.__resolveCue(c, f)", [it_obj.get("at"), fb])) if it_obj.get("at") else (s0 if i_it == 0 else fb)
                    item_ts.append(ct - float(pace.get("visual_lead_sec") or 0.16))
                t_probe = min(s1 - 0.35, max(s0 + 0.12, item_ts[0] + 0.15))
                future_idxs = [k for k, tk in enumerate(item_ts) if tk > t_probe + 0.45]
                if future_idxs:
                    pg.evaluate("t => window.setTime(t)", round(t_probe, 3))
                    leaked = pg.evaluate("""(fIdxs) => {
                        const bad = [];
                        for (const idx of fIdxs) {
                            const el = document.querySelector(`[data-reveal-item="${idx}"]`);
                            if (!el) continue;
                            const cs = getComputedStyle(el);
                            const op = parseFloat(cs.opacity || '1');
                            if (cs.display !== 'none' && cs.visibility !== 'hidden' && op > 0.02) {
                                bad.push({ idx, op, txt: (el.innerText || '').trim().slice(0, 55) });
                            }
                        }
                        return bad;
                    }""", future_idxs)
                    for lk in leaked:
                        errors.append(f"[PRE_REVEALED_SPOILER] Scene '{sid}' pre-displays unspoken item #{lk['idx']+1} ('{lk['txt']}', opacity={lk['op']}) at t={t_probe:.2f}s before its spoken cue!")

            sample_points = [
                (min(s1 - 0.06, s0 + min(0.45, span * 0.25)), f"{sid}#start"),
                (min(s1 - 0.05, s0 + span * 0.82), f"{sid}#peak"),
            ]
            spoken_now = " ".join((x.get("text") or "") for x in (sc_rt.get("narration") or []))
            for ts, label in sample_points:
                pg.evaluate("t => window.setTime(t)", round(ts, 2))
                dom_txt = (pg.evaluate("document.getElementById('scene-root').innerText") or "").strip()
                if re.search(r"\\b(undefined|NaN)\\b|\\[object Object\\]|lorem ipsum", dom_txt, re.IGNORECASE):
                    errors.append(f"[TEMPLATE_POLLUTION] '{label}' rendered placeholder text.")
                for num in re.findall(r"\\b\\d{3,}\\b", dom_txt):
                    if num not in full_spoken_lower and num not in sources_blob:
                        warnings.append(f"[UNGROUNDED_NUMBER] '{label}' shows '{num}' not in narration/spec.")
                jpg = pg.screenshot(type="jpeg", quality=85)
                proof_cards.append((ts, label, Image.open(io.BytesIO(jpg)).convert("RGB"), spoken_now, dom_txt.replace("\\n", " | ")))
        b.close()

    is_vert = fmt["height"] > fmt["width"]
    cols = 3 if is_vert else 2
    cw, ch, strip_h = (360, 640, 86) if is_vert else (640, 360, 78)
    f_badge, f_line = _load_unicode_font(15, bold=True), _load_unicode_font(14, bold=False)
    for fn in qd.glob("beat_audit_*.jpg"):
        fn.unlink()
    for s_idx in range(0, len(proof_cards), 6):
        chunk = proof_cards[s_idx : s_idx + 6]
        sheet = Image.new("RGB", (cw * cols, max(1, math.ceil(len(chunk) / float(cols))) * (ch + strip_h)), (14, 15, 20))
        draw = ImageDraw.Draw(sheet)
        for i, (ts, lbl, im, spk, scr_t) in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * (ch + strip_h)
            sheet.paste(im.resize((cw - 4, ch - 4), Image.LANCZOS), (x + 2, y + 2))
            draw.rectangle([x + 6, y + 6, x + 235, y + 32], fill=(0, 0, 0))
            draw.text((x + 10, y + 8), f"{ts:.1f}s | {lbl[:20]}", fill=(255, 214, 10), font=f_badge)
            max_c = 42 if is_vert else 72
            draw.text((x + 6, y + ch + 8), f"THOẠI: {spk[:max_c]}", fill=(180, 245, 190), font=f_line)
            draw.text((x + 6, y + ch + 34), f"HÌNH : {scr_t[:max_c]}", fill=(160, 215, 255), font=f_line)
        sheet.save(qd / f"beat_audit_{(s_idx // 6) + 1:02d}.jpg", quality=90)

    passed = (len(errors) == 0) and (not args.strict or len(warnings) == 0)
    (qd / "audit_status.json").write_text(json.dumps({"passed": passed, "workflow_mode": wf_mode, "error_count": len(errors), "warning_count": len(warnings), "errors": errors, "warnings": warnings}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"=== 8-LAYER STUDIO HARD GATE [{wf_mode}]: {'PASS' if passed else 'BLOCKED'} (Errors: {len(errors)}, Warnings: {len(warnings)}) ===")
    for e in errors: print("  ERROR:", e)
    for w in warnings: print("  WARN :", w)
    if not passed:
        sys.exit(2)


if __name__ == "__main__":
    main()
'''
    (sc_dir / "audit_and_validate.py").write_text(audit_py, encoding="utf-8")

    render_py = '''"""High-Speed CDP Deterministic Renderer (`render.py` v3.0: TV-Range `yuv420p` + `--force` Cache Purge)."""
import argparse
import base64
import io
import json
import math
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent


def launch_browser(p):
    for exe in [
        r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        r"C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    ]:
        if os.path.exists(exe):
            return p.chromium.launch(
                executable_path=exe,
                headless=True,
                args=["--no-sandbox", "--allow-file-access-from-files", "--force-color-profile=srgb", "--hide-scrollbars"],
            )
    return p.chromium.launch(headless=True, args=["--allow-file-access-from-files"])


def sync_data_and_clips(proj: Path, force: bool = False):
    (proj / "runtime").mkdir(parents=True, exist_ok=True)
    for fn in ("style.css", "scenes.js", "engine.js"):
        if (SKILL_DIR / "runtime" / fn).exists():
            shutil.copy2(SKILL_DIR / "runtime" / fn, proj / "runtime" / fn)
    for fn in ("index.html", "thumb.html"):
        if (SKILL_DIR / "runtime" / fn).exists():
            shutil.copy2(SKILL_DIR / "runtime" / fn, proj / fn)
    if not (proj / "vision_manifest.js").exists():
        (proj / "vision_manifest.js").write_text("window.VISION_MANIFEST = {};\\n", encoding="utf-8")
    spec = json.loads((proj / "episode.json").read_text(encoding="utf-8"))
    (proj / "episode_data.js").write_text("window.EPISODE_SPEC = " + json.dumps(spec, ensure_ascii=False, indent=2) + ";\\n", encoding="utf-8")
    cmd = [sys.executable, str(SKILL_DIR / "scripts" / "prepare_clips.py"), str(proj)]
    if force:
        cmd.append("--force")
    subprocess.run(cmd, check=True)


def _is_valid_mp4(p: Path) -> bool:
    if not p.exists() or p.stat().st_size < 4096:
        return False
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)], capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def cmd_thumb(proj: Path, fmt: dict):
    sync_data_and_clips(proj, force=False)
    (proj / "out").mkdir(parents=True, exist_ok=True)
    out_p = proj / "out" / f"{proj.name}_thumb.jpg"
    is_vert = fmt["height"] > fmt["width"]
    tw, th = (1080, 1920) if is_vert else (1280, 720)
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": tw, "height": th}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "thumb.html").as_posix())
        pg.wait_for_function("window.__thumbReady === true", timeout=10000)
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(out_p), type="jpeg", quality=95)
        b.close()
    print(out_p)


def _render_segment_worker(args_tuple):
    proj_str, seg_idx, f_start, f_end, fps, w, h, crf, seg_mp4_str, ref_mtime, force = args_tuple
    seg_mp4 = Path(seg_mp4_str)
    if (not force) and _is_valid_mp4(seg_mp4) and seg_mp4.stat().st_mtime >= ref_mtime:
        return seg_idx, seg_mp4_str, True

    tmp_mp4 = seg_mp4.with_suffix(".tmp.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-threads", "1",
        "-pix_fmt", "yuv420p", "-color_range", "tv", "-movflags", "+faststart",
        str(tmp_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto("file:///" + (Path(proj_str) / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=20000)
        cdp = pg.context.new_cdp_session(pg)
        for f in range(f_start, f_end):
            pg.evaluate("t => window.setTime(t)", f / float(fps))
            res = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 92, "optimizeForSpeed": True})
            proc.stdin.write(base64.b64decode(res["data"]))
        b.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Segment {seg_idx} ffmpeg exited with {rc}")
    os.replace(tmp_mp4, seg_mp4)
    return seg_idx, seg_mp4_str, False


def cmd_video(proj: Path, workers: int, fmt: dict, force: bool):
    audit_p = proj / "qc" / "audit_status.json"
    if not audit_p.exists():
        sys.exit("HARD GATE BLOCKED: Run `audit_and_validate.py` first before rendering video!")
    audit = json.loads(audit_p.read_text(encoding="utf-8"))
    if not audit.get("passed"):
        sys.exit(f"HARD GATE BLOCKED: audit_status.json has {audit.get('error_count')} error(s). Fix them first!")

    sync_data_and_clips(proj, force=force)
    mtimes = [
        (proj / "episode.json").stat().st_mtime,
        (proj / "timing.json").stat().st_mtime if (proj / "timing.json").exists() else 0.0,
        (proj / "runtime" / "scenes.js").stat().st_mtime,
        (proj / "runtime" / "style.css").stat().st_mtime,
    ]
    ref_mtime = max(mtimes)

    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": fmt["width"], "height": fmt["height"]}, device_scale_factor=1)
        pg.goto("file:///" + (proj / "index.html").as_posix())
        pg.wait_for_function("window.__ready === true", timeout=15000)
        dur = float(pg.evaluate("window.__duration"))
        b.close()

    fps = int(fmt["fps"])
    total_frames = max(1, int(math.ceil(dur * fps)))
    seg_dir = proj / "render_parts"
    if force and seg_dir.exists():
        shutil.rmtree(seg_dir, ignore_errors=True)
    seg_dir.mkdir(parents=True, exist_ok=True)
    n_segs = max(1, min(max(workers * 2, 4), math.ceil(total_frames / (fps * 8))))
    chunk_sz = math.ceil(total_frames / n_segs)

    jobs = []
    for i in range(n_segs):
        f0, f1 = i * chunk_sz, min(total_frames, (i + 1) * chunk_sz)
        if f0 < f1:
            jobs.append((str(proj), i, f0, f1, fps, fmt["width"], fmt["height"], fmt.get("crf", 17), str(seg_dir / f"part_{i:03d}.mp4"), ref_mtime, force))

    done_segs = {}
    with ProcessPoolExecutor(max_workers=max(1, min(workers, len(jobs)))) as ex:
        futs = [ex.submit(_render_segment_worker, j) for j in jobs]
        for fut in as_completed(futs):
            idx, mp4_s, was_cached = fut.result()
            done_segs[idx] = mp4_s
            print(f"  [Part {len(done_segs)}/{len(jobs)}] {'cached' if was_cached else 'rendered'}", flush=True)

    concat_txt = seg_dir / "concat.txt"
    concat_txt.write_text("\\n".join(f"file '{Path(done_segs[k]).as_posix()}'" for k in sorted(done_segs)) + "\\n", encoding="utf-8")

    (proj / "out").mkdir(parents=True, exist_ok=True)
    out_mp4 = proj / "out" / f"{proj.name}.mp4"
    audio_p = proj / "master_audio.wav"
    if audio_p.exists():
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-i", str(audio_p), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out_mp4)]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:v", "copy", "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd, check=True)
    print(f"Rendered final video -> {out_mp4}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["thumb", "video"])
    ap.add_argument("project_dir")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="Purge segment cache & re-render all frames fresh")
    args = ap.parse_args()

    proj = Path(args.project_dir).resolve()
    profile = json.loads((SKILL_DIR / "channel_profile.json").read_text(encoding="utf-8"))
    fmt = profile["format"]
    if args.mode == "thumb":
        cmd_thumb(proj, fmt)
    elif args.mode == "video":
        cmd_video(proj, args.workers, fmt, args.force)


if __name__ == "__main__":
    main()
'''
    (sc_dir / "render.py").write_text(render_py, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Phase 5 & 6 (clone-youtube v3.0): Master DNA Merger & Dual-Skill Suite Factory (*-scriptwriter + *-studio).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_m = sub.add_parser("merge", help="Merge Phase 1-4 forensic outputs & deduced reference methodology into channel_dna.json v3.0")
    p_m.add_argument("forensics_dir")
    p_m.add_argument("--skill-slug")

    p_b = sub.add_parser("build", help="Compile channel_dna.json into a Dual-Skill Suite (<slug>-scriptwriter + <slug>-studio)")
    p_b.add_argument("dna_json")
    p_b.add_argument("--out-suite-dir", help="Output suite/plugin folder containing skills/<slug>-scriptwriter and skills/<slug>-studio")
    p_b.add_argument("--out-skill-dir", help="Alias for --out-suite-dir")
    p_b.add_argument("--link-global", action="store_true", help="Create global skill junctions in ~/.gemini/config/skills for instant discovery")

    args = ap.parse_args()
    if args.cmd == "merge":
        cmd_merge(Path(args.forensics_dir).resolve(), args.skill_slug)
    elif args.cmd == "build":
        raw_out = args.out_suite_dir or args.out_skill_dir
        out_d = Path(raw_out).resolve() if raw_out else None
        cmd_build(Path(args.dna_json).resolve(), out_d, link_global=args.link_global)


if __name__ == "__main__":
    main()

"""v6.0 Script Dramaturgy, 2026 @caibat5.0 Voice DNA & Video B-Roll Density Auditor.

Calibrated directly against 19,370 words of the 6 newest @cáibát5.0 scripts:
  - Y4HSdGsWi20 (Shark Phú & Sunhouse, 14m25s, 3,677 words)
  - d1xw-fiMq1w (Viễn Thông A, 11m21s, 2,736 words)
  - uZCXKerw_EQ (Tiki, 13m19s, 3,132 words)
  - lyaSmk5zVFk (Bách Hóa Xanh 2026, 13m28s, 3,214 words)
  - zC8LbmAbhNE (Siêu thị Metro, 13m22s, 3,332 words)
  - pmE0C7bCeCU (30Shine, 12m05s, 3,279 words)

Evaluates 7 dimensions:
  1. Episode Depth & Length (>=330s / >=38 sentences / >=1,500 syllables unless --allow-short)
  2. Cold-Open 5-Beat Paradox Cascade (0:00-0:65: >=3 concrete numbers/quotes + investigative question + launch cue)
  3. Chronological Milestone & Human Origin Density (>=4 distinct historical years + named founder/leader grounding)
  4. Domino Cliffhanger Bridges & Chapter Signposts (causal pivots + spoken act markers)
  5. 2026 Audience Address Rotation & Anti-Robotic/Anti-Textbook Gate (natural mix of các sếp / các bro / anh em, zero stiff AI essay phrases, zero robotic suffix spam)
  6. Forensic Unit-Economics / Deal Math & Fair Two-Sided Nuance
  7. Real Moving Video B-Roll Integration Ratio (prevents static "photo + chart only" slideshows!)

Usage:
  python audit_script.py <project_dir> [--allow-short] [--allow-no-video]
"""
import argparse
import json
import os
import re
import sys

FORBIDDEN_STIFF_PHRASES = (
    "quý vị và các bạn",
    "chúng ta có thể thấy rằng",
    "như đã trình bày ở trên",
    "kính thưa",
    "xin trân trọng",
    "tóm lại có thể khẳng định",
    "đóng vai trò vô cùng quan trọng",
    "trong bối cảnh hội nhập hiện nay",
)

DOMINO_PIVOT_MARKERS = (
    "chưa kịp vui",
    "niềm vui chưa",
    "chưa hết",
    "bước ngoặt",
    "đảo chiều",
    "ngã ba đường",
    "trớ trêu",
    "nghịch lý",
    "cái bẫy",
    "cú tát",
    "canh bạc",
    "nghe thì tưởng",
    "thoạt nhìn",
    "bề ngoài",
    "đằng sau",
    "cục tạ",
    "đống lửa",
    "bỏ cũng chết",
    "cố đấm ăn xôi",
    "đứng mũi chịu sào",
    "thắt lưng buộc bụng",
)

CHAPTER_SIGNPOST_MARKERS = (
    "chặng đầu tiên",
    "chặng thứ",
    "giai đoạn",
    "cú tát thứ",
    "thứ nhất",
    "thứ hai",
    "mặt thứ nhất",
    "mặt thứ hai",
    "bất quá tam",
    "quay ngược",
    "bước sang",
    "nhìn rộng ra",
)

UNIT_MATH_MARKERS = (
    "mỗi cửa hàng",
    "mỗi tiệm",
    "mỗi điểm",
    "mỗi ngày",
    "một tháng",
    "100 đồng",
    "một trăm đồng",
    "một đồng",
    "giá vốn",
    "biên lợi nhuận",
    "biên lãi",
    "chi phí cố định",
    "khấu hao",
    "cổ phần",
    "điểm hòa vốn",
    "lỗ lũy kế",
    "mặt bằng",
)

HUMAN_ORIGIN_MARKERS = (
    "sáng lập",
    "ông ",
    "bà ",
    "chủ tịch",
    "tổng giám đốc",
    "ceo",
    "khởi nghiệp",
    "thành lập",
    "sinh năm",
    "vốn điều lệ",
    "gọi vốn",
    "cổ đông",
)


def count_video_broll_usage(spec):
    """Count total visual scenes, video-backed scenes, per-scene video/photo appearances for anti-repetition gates."""
    scenes = spec.get("scenes", [])
    total_scenes = len(scenes)
    video_scenes = 0
    video_slots = 0
    distinct_videos = set()
    scene_videos = []  # list of (idx, sid, stype, set_of_videos)
    scene_fg_photos = []  # list of (idx, sid, stype, set_of_foreground_photos)

    def is_vid(v):
        return bool(v and isinstance(v, str) and v.lower().endswith((".mp4", ".webm", ".mov", ".mkv")))

    def is_img(p):
        return bool(p and isinstance(p, str) and p.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) and not p.lower().endswith("_map.jpg"))

    for idx, sc in enumerate(scenes):
        sid = sc.get("id", f"s{idx}")
        st = sc.get("type", "")
        vset = set()
        pset = set()

        for k in ("video", "heroVideo", "insetVideo", "secondVideo", "subVideo", "leftVideo", "rightVideo", "bgVideo"):
            v = sc.get(k)
            if is_vid(v):
                video_slots += 1
                distinct_videos.add(v)
                vset.add(v)

        # Foreground static photos (only counted when NOT overridden by a video on the same slot)
        if not sc.get("video"):
            if is_img(sc.get("photo")):
                pset.add(sc.get("photo"))
        if not sc.get("secondVideo") and not sc.get("subVideo"):
            for pk in ("secondPhoto", "subPhoto"):
                if is_img(sc.get(pk)):
                    pset.add(sc.get(pk))
        if st == "chapterBumper" and not sc.get("heroVideo") and is_img(sc.get("heroPhoto")):
            pset.add(sc.get("heroPhoto"))
        if st == "pinMap" and not sc.get("insetVideo") and is_img(sc.get("insetPhoto")):
            pset.add(sc.get("insetPhoto"))
        if st == "newsCard" and is_img(sc.get("articlePhoto")):
            pset.add(sc.get("articlePhoto"))
        if st == "photoCompare":
            if not sc.get("leftVideo") and is_img(sc.get("leftPhoto")):
                pset.add(sc.get("leftPhoto"))
            if not sc.get("rightVideo") and is_img(sc.get("rightPhoto")):
                pset.add(sc.get("rightPhoto"))
        if st == "statementCard" and sc.get("mode") != "portrait" and not sc.get("bgVideo") and not sc.get("video"):
            if is_img(sc.get("bgPhoto")):
                pset.add(sc.get("bgPhoto"))

        for lst_k in ("beats", "shots", "stages", "phases", "cards", "slides", "columns"):
            for el in sc.get(lst_k, []) or []:
                if isinstance(el, dict):
                    el_has_v = False
                    for vk in ("video", "leftVideo", "rightVideo", "bgVideo"):
                        v = el.get(vk)
                        if is_vid(v):
                            video_slots += 1
                            distinct_videos.add(v)
                            vset.add(v)
                            el_has_v = True
                    for col in el.get("cols", []) or []:
                        if isinstance(col, dict):
                            if is_vid(col.get("video")):
                                video_slots += 1
                                distinct_videos.add(col.get("video"))
                                vset.add(col.get("video"))
                            elif is_img(col.get("photo")):
                                pset.add(col.get("photo"))
                    if not el_has_v and not el.get("mug"):
                        for pk in ("photo", "leftPhoto", "rightPhoto", "bgPhoto"):
                            if is_img(el.get(pk)):
                                pset.add(el.get(pk))

        if vset:
            video_scenes += 1
        scene_videos.append((idx, sid, st, vset))
        scene_fg_photos.append((idx, sid, st, pset))

    distinct_fg_photos = sorted({p for _, _, _, ps in scene_fg_photos for p in ps})
    return {
        "total_scenes": total_scenes,
        "video_scenes": video_scenes,
        "video_scene_ratio": round(video_scenes / max(1, total_scenes), 3),
        "video_slots": video_slots,
        "distinct_videos": sorted(distinct_videos),
        "distinct_fg_photos": distinct_fg_photos,
        "scene_videos": scene_videos,
        "scene_fg_photos": scene_fg_photos,
    }


def evaluate_script(spec, dur=0.0, timing=None, allow_short=False, allow_no_video=False, proj=None):
    warns = []
    all_narr = [n for sc in spec.get("scenes", []) for n in sc.get("narration", [])]
    if not all_narr:
        return warns, {}

    sents_txt = [(n.get("text") or n.get("say") or "").strip() for n in all_narr if (n.get("text") or n.get("say"))]
    full_txt = " ".join(sents_txt)
    low_txt = full_txt.lower()
    syl_count = sum(len((n.get("say") or n.get("text") or "").split()) for n in all_narr)
    if dur <= 0 and timing:
        dur = float(timing.get("duration", 0.0))

    # 1. Episode Length & Forensic Depth
    if not allow_short and (dur < 330 or len(all_narr) < 38 or syl_count < 1500):
        warns.append(
            f"[SHORT_EPISODE] Full @caibat5.0 v6.0 target is >=330s (ideal 9-14m) / >=38 sentences / >=1500 syllables "
            f"(got {dur:.1f}s, {len(all_narr)} sentences, {syl_count} syl; pass --allow-short for short demos)."
        )

    # 2. Anti-Textbook / Anti-AI-Slop Gate
    for bad in FORBIDDEN_STIFF_PHRASES:
        if bad in low_txt:
            warns.append(f"[STIFF_TONE] Formal textbook phrase '{bad}' found; rewrite in authentic '@caibat5.0' spoken voice.")

    # 3. Cold-Open 5-Beat Paradox Cascade (0:00 - 0:65)
    t_sents = timing.get("sentences", []) if timing else []
    if t_sents:
        open_txt = " ".join(s.get("text", "") for s in t_sents if float(s.get("start", 999)) <= 65.0)
    else:
        open_txt = " ".join(sents_txt[:7])
    open_low = open_txt.lower()
    open_nums = set(re.findall(r"\d+(?:[.,]\d+)?", open_low))
    if len(open_nums) < 3 and not allow_short:
        warns.append(
            f"[WEAK_COLD_OPEN] Opening 60s has only {len(open_nums)} numeric anchors; latest @caibat5.0 cold-opens stack >=3-4 hard numbers/shocks right at 0:00."
        )
    if not any(q in open_low for q in ("?", "vì sao", "tại sao", "bằng cách nào", "chuyện gì")):
        warns.append("[MISSING_HOOK_QUESTION] Opening 60s lacks a sharp central investigative question ('Chuyện gì đã thực sự xảy ra...?', 'Bằng cách nào mà...?').")
    if "bắt đầu cùng tôi" not in open_low and "bóc tách" not in open_low:
        warns.append("[CAIBAT_OPENING] Opening 60s lacks signature '@caibat5.0' launch cue ('Rồi, bắt đầu cùng tôi luôn các sếp / các bro ơi!').")

    # 4. Chronological History & Human Founder/Leader Grounding
    years = sorted(set(re.findall(r"\b(?:19[6-9]\d|20[0-2]\d)\b", full_txt)))
    if not allow_short and len(years) < 4:
        warns.append(
            f"[THIN_CHRONOLOGY] Only {len(years)} distinct historical years ({years}) found; latest @caibat5.0 scripts trace >=5 dated milestones from origin to 2024-2026."
        )
    human_hits = sum(1 for m in HUMAN_ORIGIN_MARKERS if m in low_txt)
    if not allow_short and human_hits < 3:
        warns.append(
            "[MISSING_HUMAN_ORIGIN] Script lacks flesh-and-blood founder/leader/shareholder grounding (tell who built it, early capital, or boardroom decisions)."
        )

    # 5. Domino Cliffhanger Bridges & Chapter Signposts
    pivot_hits = sum(low_txt.count(m) for m in DOMINO_PIVOT_MARKERS)
    signpost_hits = sum(low_txt.count(m) for m in CHAPTER_SIGNPOST_MARKERS)
    if not allow_short and pivot_hits < 5:
        warns.append(
            f"[FLAT_DRAMATURGY] Only {pivot_hits} domino cliffhanger pivots found (target >=5, e.g. 'nhưng chưa kịp vui đâu', 'bước ngoặt đảo chiều', 'cú tát', 'cục tạ')."
        )
    if not allow_short and signpost_hits < 3:
        warns.append(
            f"[WEAK_CHAPTER_SIGNPOSTS] Only {signpost_hits} spoken act signposts found (target >=3, e.g. 'Chặng đầu tiên...', 'Bước sang giai đoạn...', 'Thứ nhất...')."
        )

    # 6. Audience Address Rotation & Anti-Robotic Repetition
    addr_counts = {
        "các sếp": low_txt.count("các sếp"),
        "các bro": low_txt.count("các bro"),
        "anh em": low_txt.count("anh em"),
        "các ông": low_txt.count("các ông"),
        "các bạn": low_txt.count("các bạn"),
    }
    total_addr = sum(addr_counts.values())
    if not allow_short and total_addr < 8:
        warns.append(f"[LOW_AUDIENCE_CALLS] Audience address count is thin ({total_addr}; target 10-22 mixing 'các sếp', 'các bro', 'anh em').")
    for tic in ("nè các sếp", "đó các sếp", "nha các sếp"):
        c_tic = low_txt.count(tic)
        if c_tic > 7:
            warns.append(f"[ROBOTIC_TIC] Phrase '{tic}' is repeated {c_tic} times; rotate naturally with 'các bro', 'anh em', 'các ông' like 2026 @caibat5.0 scripts.")

    # 7. Unit-Economics Math & Signature Outro
    unit_hits = sum(low_txt.count(m) for m in UNIT_MATH_MARKERS)
    if not allow_short and unit_hits < 5:
        warns.append(f"[THIN_UNIT_MATH] Unit-economics & P&L math markers are thin ({unit_hits}; break macro numbers down to per-store/per-day/per-100đ formulas).")

    tail_txt = " ".join(sents_txt[-2:]).lower()
    if not any(k in tail_txt for k in ("bình luận", "hẹn gặp lại", "bye bye")):
        warns.append("[CAIBAT_OUTRO] Final 2 sentences lack '@caibat5.0' comment question & sign-off ('...Để lại ý kiến dưới phần bình luận nha... hẹn gặp lại...').")

    # 8. Real Video B-Roll Integration Density
    broll_stats = count_video_broll_usage(spec)
    if not allow_no_video:
        min_v_scenes = 2 if allow_short else 6
        if broll_stats["video_scenes"] < min_v_scenes or broll_stats["video_scene_ratio"] < 0.20:
            warns.append(
                f"[LOW_VIDEO_BROLL] Only {broll_stats['video_scenes']}/{broll_stats['total_scenes']} scenes ({broll_stats['video_scene_ratio']*100:.0f}%) "
                f"use real moving video B-roll ({len(broll_stats['distinct_videos'])} distinct .mp4 clips). "
                f"Run research_videos.py -> curate video_sources.json -> harvest_broll.py --plan and weave moving footage across >=25-40% of scenes!"
            )
        elif proj:
            has_plan = (
                os.path.exists(os.path.join(proj, "video_sources.json"))
                or bool(spec.get("videoSources"))
                or os.path.exists(os.path.join(proj, "assets", "broll", "research_catalog.json"))
            )
            man_p = os.path.join(proj, "assets", "broll", "broll_manifest.json")
            if os.path.exists(man_p):
                try:
                    bman = json.load(open(man_p, encoding="utf-8"))
                    if any(x.get("curated") for x in bman):
                        has_plan = True
                    bad_kw = ("eating challenge", "thử thách ăn", "mukbang", "cách làm ", "bí quyết làm ", "ngay tại nhà", "bếp nhà ")
                    for x in bman:
                        if x.get("file") in broll_stats["distinct_videos"]:
                            meta_low = ((x.get("title") or "") + " " + (x.get("channel") or "")).lower()
                            if any(k in meta_low for k in bad_kw):
                                warns.append(
                                    f"[NOISY_BROLL_SOURCE] Active B-roll '{x.get('file')}' comes from vlog/recipe source '{x.get('channel')} - {x.get('title')}'. "
                                    f"Replace via research_videos.py + video_sources.json with official brand, TV news (VTV/VTC/CafeF), or field documentary footage."
                                )
                except Exception:
                    pass
            if not has_plan and not allow_short:
                warns.append(
                    "[UNRESEARCHED_VIDEO_SOURCES] B-roll clips lack a researched web source dossier (video_sources.json / research_catalog.json). "
                    "Always run Phase 2A (search_web + research_videos.py) to discover & verify real source videos before cutting B-roll."
                )

    # 9. Smooth Visual Continuity & Anti-Literal-Collage Gate (v6.2)
    scenes_list = spec.get("scenes", [])
    collage_ids = [sc.get("id", "?") for sc in scenes_list if sc.get("type") == "photoCollage"]
    max_collages = max(2, int(round(len(scenes_list) * 0.10)))
    if len(collage_ids) > max_collages:
        warns.append(
            f"[COLLAGE_OVERUSE] {len(collage_ids)}/{len(scenes_list)} scenes use 'photoCollage' ({collage_ids[:5]}..., limit <= {max_collages}). "
            f"Do NOT list unrelated mentioned nouns as multi-box picture collages; use full-bleed B-roll (recFootage), key thesis overlays (statementCard / typewriterBeat), or single-focus editorialSplit."
        )
    for idx_s in range(1, len(scenes_list)):
        if scenes_list[idx_s - 1].get("type") == "photoCollage" and scenes_list[idx_s].get("type") == "photoCollage":
            warns.append(
                f"[CONSECUTIVE_COLLAGE] Back-to-back photoCollage scenes '{scenes_list[idx_s-1].get('id')}' -> '{scenes_list[idx_s].get('id')}' fragment visual continuity."
            )

    # 10. Source Breadth & Anti-Repetition Gate (v6.3 — Zero Repetitive Loops, Especially in Opening!)
    if not allow_no_video and not allow_short:
        total_sc = broll_stats["total_scenes"]
        n_uniq_v = len(broll_stats["distinct_videos"])
        min_uniq_v = max(14, int(round(total_sc * 0.34)))
        if n_uniq_v < min_uniq_v:
            warns.append(
                f"[THIN_BROLL_POOL] Only {n_uniq_v} distinct B-roll .mp4 clips for {total_sc} scenes (target >= {min_uniq_v} unique clips). "
                f"Harvest more diverse source videos/windows so clips do not loop repeatedly!"
            )

        # Outlet diversity check from videoSources[]
        v_sources = spec.get("videoSources") or []
        if v_sources:
            outlets = {
                (vs.get("sourceTag") or vs.get("channel") or vs.get("outlet") or "").strip().lower()
                for vs in v_sources
                if (vs.get("file") or (vs.get("id", "") + ".mp4")) in broll_stats["distinct_videos"]
            }
            outlets.discard("")
            if len(outlets) < 5:
                warns.append(
                    f"[MONOTONE_BROLL_OUTLETS] Active B-roll clips come from only {len(outlets)} distinct sourceTag/outlets ({sorted(outlets)}). "
                    f"Mix >= 5 diverse outlets (TV news VTV/HTV, press CafeF/Vietcetera, historical/factory footage, brand & competitor channels)."
                )

        # Opening 12-scene (~0:00 - 3:00) zero-repeat gate + global cooldown (>= 6 scenes apart) + max 2 uses per clip
        open_window = min(12, total_sc)
        seen_open_v = {}
        last_v_idx = {}
        v_total_uses = {}
        v_body_uses = {}
        for idx, sid, st, vset in broll_stats["scene_videos"]:
            is_outro = (st == "montageOutro") or (idx == total_sc - 1)
            for vf in sorted(vset):
                v_total_uses[vf] = v_total_uses.get(vf, 0) + 1
                if not is_outro:
                    v_body_uses[vf] = v_body_uses.get(vf, 0) + 1
                if idx < open_window:
                    if vf in seen_open_v:
                        warns.append(
                            f"[OPENING_SOURCE_REPEAT] B-roll '{vf}' repeats in opening segment: scene '{seen_open_v[vf]}' -> scene '{sid}' (first {open_window} scenes must use 100% distinct B-roll clips!)."
                        )
                    else:
                        seen_open_v[vf] = sid
                if vf in last_v_idx and not is_outro:
                    prev_i, prev_sid = last_v_idx[vf]
                    if (idx - prev_i) < 6:
                        warns.append(
                            f"[BROLL_COOLDOWN_VIOLATION] B-roll '{vf}' reused too soon ({idx - prev_i} scenes apart, minimum >= 6): '{prev_sid}' -> '{sid}'."
                        )
                if not is_outro:
                    last_v_idx[vf] = (idx, sid)

        for vf, cnt in sorted(v_total_uses.items()):
            body_cnt = v_body_uses.get(vf, 0)
            if body_cnt > 2 or cnt > 3:
                warns.append(
                    f"[BROLL_OVERUSE] B-roll '{vf}' is used {cnt} times ({body_cnt}x in body scenes; max <= 2x in body, <= 3x including outro). Replace repeats with fresh clips or HD archival photos!"
                )

        # Foreground photo anti-repetition gate (opening zero-repeat + >= 5-scene cooldown + max 2 body uses)
        seen_open_p = {}
        last_p_idx = {}
        p_body_uses = {}
        for idx, sid, st, pset in broll_stats["scene_fg_photos"]:
            is_outro = (st == "montageOutro") or (idx == total_sc - 1)
            if is_outro:
                continue
            for pf in sorted(pset):
                p_body_uses[pf] = p_body_uses.get(pf, 0) + 1
                if idx < open_window:
                    if pf in seen_open_p:
                        warns.append(
                            f"[OPENING_PHOTO_REPEAT] Photo '{pf}' repeats in opening segment: '{seen_open_p[pf]}' -> '{sid}'."
                        )
                    else:
                        seen_open_p[pf] = sid
                if pf in last_p_idx:
                    prev_i, prev_sid = last_p_idx[pf]
                    if (idx - prev_i) < 5:
                        warns.append(
                            f"[PHOTO_COOLDOWN_VIOLATION] Foreground photo '{pf}' reused too soon ({idx - prev_i} scenes apart, min >= 5): '{prev_sid}' -> '{sid}'."
                        )
                last_p_idx[pf] = (idx, sid)

        for pf, cnt in sorted(p_body_uses.items()):
            if cnt > 2:
                warns.append(
                    f"[PHOTO_OVERUSE] Foreground photo '{pf}' is used {cnt} times across body scenes (max <= 2). Harvest more distinct press/archival photos!"
                )

        # 11. v6.6 Authentic @caibat5.0 Multi-Texture Cold-Open, Zero-Loop B-Roll & Anti-Monotony Gate
        if scenes_list:
            sc0 = scenes_list[0]
            st0 = sc0.get("type", "")
            if st0 == "storyCanvas" and sc0.get("theme", "warmPaper") == "warmPaper":
                warns.append(
                    f"[BLAND_VECTOR_OPENING] Opening scene '{sc0.get('id')}' uses plain-white 'storyCanvas' (warmPaper), which feels flat/bland over 40-60s! "
                    f"Use 'caibatColdOpen' (interleaving full-bleed ● REC real brand/archival shots, center metric pop pills, soft-blurred photo composites, dark 3D financial stage, market-share donut report, and ledger/press snaps at 2.5-4.2s/beat)!"
                )
            elif st0 == "caibatColdOpen":
                co_beats = sc0.get("beats") or []
                co_modes = {b.get("mode", "recShot") for b in co_beats if isinstance(b, dict)}
                if len(co_beats) < 8 or len(co_modes) < 4:
                    warns.append(
                        f"[THIN_COLD_OPEN_VARIETY] 'caibatColdOpen' has {len(co_beats)} beats across {len(co_modes)} textures ({sorted(co_modes)}); "
                        f"authentic @caibat5.0 openings cut >= 10-14 beats across >= 4 textures (recShot, blurComposite, darkMetric, marketReport, ledgerSnap, typewriterStamp)."
                    )
                consec_vec = 0
                for bi_c, bt_c in enumerate(co_beats):
                    is_vec_only = (
                        bt_c.get("mode") == "blurComposite"
                        and not bt_c.get("leftPhoto")
                        and not bt_c.get("rightPhoto")
                        and not bt_c.get("photo")
                    )
                    consec_vec = consec_vec + 1 if is_vec_only else 0
                    if consec_vec > 2:
                        warns.append(
                            f"[COLD_OPEN_VECTOR_RUN] >2 consecutive vector-only beats in 'caibatColdOpen' around beat #{bi_c+1}; interleave full-bleed real photography/footage, dark financial stage, or press/audit snaps!"
                        )
                        break

            # Prevent back-to-back chapterBumper scenes and >=3 consecutive storyCanvas box scenes
            consec_canvas = 0
            for idx_c, sc_c in enumerate(scenes_list):
                st_c = sc_c.get("type", "")
                if idx_c > 0 and st_c == "chapterBumper" and scenes_list[idx_c - 1].get("type") == "chapterBumper":
                    warns.append(
                        f"[CONSECUTIVE_BUMPER] Back-to-back chapterBumper scenes '{scenes_list[idx_c-1].get('id')}' -> '{sc_c.get('id')}'. "
                        f"Follow the main title bumper with a crisp 2-3s founder ● REC launch shot ('Rồi, bắt đầu cùng tôi luôn!') and a blurred-photo origin stage!"
                    )
                consec_canvas = consec_canvas + 1 if st_c == "storyCanvas" else 0
                if consec_canvas >= 3:
                    warns.append(
                        f"[CONSECUTIVE_STORY_CANVAS] >=3 consecutive 'storyCanvas' box scenes ending at '{sc_c.get('id')}'. "
                        f"Interleave full-bleed documentary footage (recFootage/rapidMontage), pinMap, diagramFlow, or darkChart so visuals never feel boxy!"
                    )

                # v6.7 Zero-Spoiler Speak-To-Reveal Cue Audit: multi-item boards/charts/tables/splits must bind items 1..N to spoken 'at' cues
                for lk_c in ("phases", "callouts", "bars", "rows", "slices", "bullets", "pins"):
                    arr_c = sc_c.get(lk_c)
                    if isinstance(arr_c, list) and len(arr_c) >= 2 and st_c not in ("caibatColdOpen", "kineticHook"):
                        missing_at = [j for j in range(1, len(arr_c)) if isinstance(arr_c[j], dict) and not arr_c[j].get("at")]
                        if missing_at and (len(sc_c.get("narration") or []) >= 2 or lk_c in ("phases", "callouts", "bars", "rows", "slices")):
                            warns.append(
                                f"[MISSING_SPEAK_TO_REVEAL_CUES] Scene '{sc_c.get('id')}' ({st_c}.{lk_c}) omits spoken 'at' cues on items {[m+1 for m in missing_at]}! "
                                f"Bind every item to the exact spoken word/sentence ('at': 'sXX.Y:word') so items appear ONLY as spoken (zero pre-listed spoilers)."
                            )

        if timing and proj:
            vman_p = os.path.join(proj, "vision_manifest.json")
            bman_p = os.path.join(proj, "assets", "broll", "broll_manifest.json")
            clip_durs = {}
            if os.path.exists(bman_p):
                try:
                    for x in json.load(open(bman_p, encoding="utf-8")):
                        if x.get("file") and x.get("duration"):
                            clip_durs[x["file"]] = float(x["duration"])
                except Exception:
                    pass
            if os.path.exists(vman_p):
                try:
                    for k, v in json.load(open(vman_p, encoding="utf-8")).items():
                        if v.get("duration"):
                            clip_durs[k] = float(v["duration"])
                except Exception:
                    pass
            sec_map = {s["id"]: s for s in timing.get("sections", []) if s.get("id")}
            for sc in scenes_list:
                sid = sc.get("id", "")
                st = sc.get("type", "")
                if st in ("montageOutro", "chapterBumper", "pinMap"):
                    continue
                sec = sec_map.get(sid)
                if not sec:
                    continue
                sc_dur = float(sec.get("end", 0)) - float(sec.get("start", 0))
                top_v = sc.get("video") or sc.get("bgVideo")
                if top_v and top_v in clip_durs:
                    cs = float(sc.get("clipStart") or 0.0)
                    ce = sc.get("clipEnd")
                    avail = (float(ce) - cs) if ce is not None else max(1.0, clip_durs[top_v] - cs)
                    if sc_dur > avail + 1.2:
                        warns.append(
                            f"[BROLL_HOLD_OVERFLOW] Scene '{sid}' ({st}) holds video '{top_v}' for {sc_dur:.1f}s, exceeding clip length {avail:.1f}s! "
                            f"Never loop/hold 1 video across a long scene — break into multi-beat storyCanvas/rapidMontage or use shorter B-roll cutaways."
                        )

        multi_sent_canvases = sum(
            1 for sc in scenes_list
            if len(sc.get("narration") or []) >= 3 or sc.get("type") in ("storyCanvas", "diagramFlow")
        )
        multi_beat_scenes = sum(
            1 for sc in scenes_list
            if sc.get("type") in ("storyCanvas", "diagramFlow", "rapidMontage")
            and len(sc.get("stages") or sc.get("phases") or sc.get("items") or sc.get("shots") or []) >= 3
        )
        if len(scenes_list) >= 20 and (multi_sent_canvases < 4 or multi_beat_scenes < 3):
            warns.append(
                f"[RIGID_SCENE_CADENCE] Episode cadence looks rigid ('1 sentence = 1 source = 1 scene'): only {multi_sent_canvases} multi-sentence canvases and {multi_beat_scenes} >=3-beat scenes. "
                f"Weave progressive multi-sentence storyCanvas/diagramFlow boards (3-5 sentences building on one canvas) and multi-beat intra-sentence cuts!"
            )

    broll_public = {k: v for k, v in broll_stats.items() if k not in ("scene_videos", "scene_fg_photos")}
    metrics = {
        "sentences": len(all_narr),
        "syllables": syl_count,
        "duration_sec": round(dur, 1),
        "opening_numeric_anchors": len(open_nums),
        "distinct_years": years,
        "domino_pivots": pivot_hits,
        "chapter_signposts": signpost_hits,
        "unit_math_markers": unit_hits,
        "address_counts": addr_counts,
        "collage_scenes": len(collage_ids),
        "broll": broll_public,
    }
    return warns, metrics


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--allow-short", action="store_true")
    ap.add_argument("--allow-no-video", action="store_true")
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    spec = json.load(open(os.path.join(proj, "episode.json"), encoding="utf-8"))
    tm_p = os.path.join(proj, "timing.json")
    timing = json.load(open(tm_p, encoding="utf-8")) if os.path.exists(tm_p) else None
    dur = float(timing.get("duration", 0.0)) if timing else 0.0

    warns, metrics = evaluate_script(
        spec, dur=dur, timing=timing, allow_short=a.allow_short, allow_no_video=a.allow_no_video, proj=proj
    )
    print(f"=== SCRIPT & B-ROLL DNA AUDIT ({'CLEAN' if not warns else f'{len(warns)} ADVISORIES'}) ===")
    print(
        f"  Sentences: {metrics.get('sentences',0)} | Syllables: {metrics.get('syllables',0)} | "
        f"Years: {len(metrics.get('distinct_years',[]))} | Pivots: {metrics.get('domino_pivots',0)} | "
        f"Unit-Math: {metrics.get('unit_math_markers',0)} | Video B-Roll: "
        f"{metrics.get('broll',{}).get('video_scenes',0)}/{metrics.get('broll',{}).get('total_scenes',0)} scenes "
        f"({len(metrics.get('broll',{}).get('distinct_videos',[]))} clips)"
    )
    for w in warns:
        print("  WARN:", w)
    sys.exit(0)


if __name__ == "__main__":
    main()

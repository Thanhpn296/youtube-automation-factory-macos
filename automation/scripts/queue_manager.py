"""
Misha Tóm Tắt — Daily Manga Recap Automation Queue & Checkpoint Manager
-----------------------------------------------------------------------
Manages queue.json, state.json (per-chunk checkpoints for safe resume on long
full-series manga like 162-chapter Monster), and publish_history.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import re
import shutil
import sys
from zoneinfo import ZoneInfo

AUTO_ROOT = pathlib.Path(__file__).resolve().parent.parent
QUEUE_FILE = AUTO_ROOT / "queue.json"
STATE_FILE = AUTO_ROOT / "state.json"
HISTORY_FILE = AUTO_ROOT / "publish_history.json"
READY_DIR = AUTO_ROOT / "ready_to_publish"
LOGS_DIR = AUTO_ROOT / "logs"

TZ_VN = dt.timezone(dt.timedelta(hours=7))


def now_iso() -> str:
    return dt.datetime.now(TZ_VN).isoformat(timespec="seconds")


def load_json(path: pathlib.Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: pathlib.Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def find_job(queue: dict, job_id: str) -> dict:
    for j in queue.get("jobs", []):
        if j["id"] == job_id:
            return j
    raise SystemExit(f"[ERROR] Job '{job_id}' not found in {QUEUE_FILE}")


def get_publish_times(queue: dict | None = None) -> list[str]:
    """Return sorted list of daily VN publish slots (e.g. ['11:30', '19:30'])."""
    if queue is None:
        queue = load_json(QUEUE_FILE, {})
    sched = queue.get("schedule", {})
    times = sched.get("publish_times_local")
    if isinstance(times, list) and times:
        cleaned = [str(t).strip() for t in times if re.match(r"^\d{1,2}:\d{2}$", str(t).strip())]
        if cleaned:
            return sorted(
                [f"{int(t.split(':')[0]):02d}:{int(t.split(':')[1]):02d}" for t in cleaned]
            )
    single = str(sched.get("publish_time_local", "11:30")).strip()
    hh, mm = [int(x) for x in single.split(":")]
    return [f"{hh:02d}:{mm:02d}"]


def next_publish_slot(
    publish_time_local: str | list[str] | None = None,
    state: dict | None = None,
    exclude_job_id: str = "",
) -> tuple[str, str]:
    """Return (YYYY-MM-DD, HH:MM) for the next unbooked VN slot (supports 2+ slots/day)."""
    if isinstance(publish_time_local, list) and publish_time_local:
        slots = sorted(
            [f"{int(t.split(':')[0]):02d}:{int(t.split(':')[1]):02d}" for t in publish_time_local]
        )
    elif isinstance(publish_time_local, str) and publish_time_local.strip():
        hh, mm = [int(x) for x in publish_time_local.strip().split(":")]
        slots = [f"{hh:02d}:{mm:02d}"]
    else:
        slots = get_publish_times()

    now = dt.datetime.now(TZ_VN)
    min_dt = now + dt.timedelta(minutes=30)

    if state is None:
        state = load_json(STATE_FILE, {"jobs": {}})
    booked_slots: set[tuple[str, str]] = set()
    for jid, st in state.get("jobs", {}).items():
        if jid == exclude_job_id:
            continue
        if st.get("publish_status") in ("published", "scheduled", "ready_to_publish"):
            tp = str(st.get("target_publish") or "")
            m = re.match(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})", tp)
            if m:
                booked_slots.add((m.group(1), m.group(2)))

    base_date = now.date()
    for day_offset in range(0, 365):
        d = base_date + dt.timedelta(days=day_offset)
        d_str = d.strftime("%Y-%m-%d")
        for hm in slots:
            hh, mm = [int(x) for x in hm.split(":")]
            cand = dt.datetime(d.year, d.month, d.day, hh, mm, 0, tzinfo=TZ_VN)
            if cand < min_dt:
                continue
            if (d_str, hm) in booked_slots:
                continue
            return d_str, hm

    fallback = (base_date + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    return fallback, slots[0]


def cmd_status(_args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    history = load_json(HISTORY_FILE, [])

    summary = {
        "now": now_iso(),
        "channel": queue.get("channel", {}).get("name"),
        "active_job_id": state.get("active_job_id"),
        "published_count": len(history),
        "jobs": [],
    }
    for j in queue.get("jobs", []):
        st = state.get("jobs", {}).get(j["id"], {})
        chunks = st.get("chunks", [])
        done_chunks = sum(1 for c in chunks if c.get("status") == "done")
        summary["jobs"].append({
            "id": j["id"],
            "title": j["title"],
            "status": j["status"],
            "total_chapters": j.get("total_chapters"),
            "chunks_done": f"{done_chunks}/{len(chunks)}" if chunks else "not_initialized",
            "publish_status": st.get("publish_status", "not_ready"),
            "target_publish": st.get("target_publish"),
        })
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def _is_batch_locked(state: dict) -> bool:
    bl = state.get("batch_lock") or {}
    if not bl.get("enabled"):
        return False
    hb = bl.get("heartbeat_at")
    if not hb:
        return False
    try:
        hb_dt = dt.datetime.fromisoformat(hb)
        return (dt.datetime.now(TZ_VN) - hb_dt).total_seconds() < 5400  # 90-min heartbeat TTL
    except Exception:
        return False


def cmd_next(args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})

    if not getattr(args, "batch_owner", False) and _is_batch_locked(state):
        print(json.dumps({
            "ok": False,
            "locked_by_batch": True,
            "message": "Batch marathon producer is actively running; skipping duplicate 17:30 trigger.",
        }, ensure_ascii=False, indent=2))
        return

    # Resume in_progress first, otherwise highest-priority pending
    candidates = [j for j in queue.get("jobs", []) if j.get("status") == "in_progress"]
    if not candidates:
        candidates = sorted(
            [j for j in queue.get("jobs", []) if j.get("status") == "pending"],
            key=lambda x: x.get("priority", 999),
        )
    if not candidates:
        print(json.dumps({"ok": False, "message": "Queue has no pending or in_progress jobs."}, ensure_ascii=False, indent=2))
        return

    job = candidates[0]
    if getattr(args, "batch_owner", False) and state.get("batch_lock", {}).get("enabled"):
        state["batch_lock"]["heartbeat_at"] = now_iso()
    if args.claim and job["status"] == "pending":
        job["status"] = "in_progress"
        state["active_job_id"] = job["id"]
        state["updated_at"] = now_iso()
        st = state.setdefault("jobs", {}).setdefault(job["id"], {})
        st.setdefault("started_at", now_iso())
        st["status"] = "in_progress"
        save_json(QUEUE_FILE, queue)
        save_json(STATE_FILE, state)
    elif getattr(args, "batch_owner", False):
        save_json(STATE_FILE, state)

    st = state.get("jobs", {}).get(job["id"], {})
    pending_chunks = [c for c in st.get("chunks", []) if c.get("status") != "done"]
    done_chunks = [c for c in st.get("chunks", []) if c.get("status") == "done"]
    target_date, target_time = next_publish_slot(
        get_publish_times(queue),
        state=state,
        exclude_job_id=job["id"],
    )

    out = {
        "ok": True,
        "defaults": queue.get("defaults", {}),
        "channel": queue.get("channel", {}),
        "job": job,
        "target_publish_date": target_date,
        "target_publish_time": target_time,
        "progress": {
            "total_chunks": len(st.get("chunks", [])),
            "done_chunks": len(done_chunks),
            "remaining_chunks": len(pending_chunks),
            "next_chunk": pending_chunks[0] if pending_chunks else None,
            "last_summary": done_chunks[-1].get("summary", "") if done_chunks else "",
        },
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_add(args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    slug = args.id or re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")
    if any(j["id"] == slug for j in queue.get("jobs", [])):
        raise SystemExit(f"[ERROR] Job id '{slug}' already exists.")

    proj_root = queue.get("defaults", {}).get("projects_root", "E:/Manga Recap Projects").rstrip("/")
    next_prio = max((j.get("priority", 0) for j in queue.get("jobs", [])), default=0) + 1
    new_job = {
        "id": slug,
        "priority": next_prio,
        "status": "pending",
        "title": args.title,
        "vietnamese_name": args.vn_name or args.title,
        "seed_url": args.seed_url,
        "reading_order": "ltr" if args.ltr else "rtl",
        "mode": "full_series",
        "total_chapters": args.total_chapters,
        "chunk_size": args.chunk_size,
        "project_dir": f"{proj_root}/{slug}",
        "chapters_dir": f"{proj_root}/{slug}/chapters",
        "work_dir": f"{proj_root}/{slug}/full_misha",
        "cover_image": f"{proj_root}/{slug}/cover.jpg",
        "pronounce_base": args.pronounce or "",
        "youtube": {
            "title": args.yt_title or f"Tóm Tắt FULL {args.title.upper()}",
            "thumb_headline": args.thumb_headline or args.title.upper()[:22],
            "thumb_subline": "TÓM TẮT FULL TRỌN BỘ",
            "hook_summary": args.hook_summary or f"Tóm tắt trọn bộ truyện tranh {args.title} đầy đủ từ đầu đến cuối theo phong cách Misha Tóm Tắt.",
            "tags": ["tóm tắt truyện tranh", "tóm tắt manga", "misha tóm tắt", args.title.lower()],
        },
    }
    queue.setdefault("jobs", []).append(new_job)
    save_json(QUEUE_FILE, queue)
    print(json.dumps({"ok": True, "added": new_job["id"], "priority": next_prio}, ensure_ascii=False, indent=2))


def cmd_init_chunks(args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    job = find_job(queue, args.job_id)

    total = args.total_chapters or job.get("total_chapters")
    if not total:
        raise SystemExit("[ERROR] Provide --total-chapters or set total_chapters in queue.json")
    csize = args.chunk_size or job.get("chunk_size", 5)

    st = state.setdefault("jobs", {}).setdefault(job["id"], {})
    existing_map = {c["chunk_id"]: c for c in st.get("chunks", [])}

    chunks = []
    n_chunks = math.ceil(total / csize)
    for idx in range(1, n_chunks + 1):
        cid = f"chunk_{idx:02d}"
        ch_start = (idx - 1) * csize + 1
        ch_end = min(idx * csize, total)
        if cid in existing_map:
            item = existing_map[cid]
            item["chapter_start"] = ch_start
            item["chapter_end"] = ch_end
            item["is_first"] = (idx == 1)
            item["is_last"] = (idx == n_chunks)
        else:
            item = {
                "chunk_id": cid,
                "index": idx,
                "chapter_start": ch_start,
                "chapter_end": ch_end,
                "is_first": (idx == 1),
                "is_last": (idx == n_chunks),
                "status": "pending",
                "mp4": None,
                "duration_sec": 0.0,
                "summary": "",
            }
        chunks.append(item)

    job["total_chapters"] = total
    st["total_chapters"] = total
    st["chunk_size"] = csize
    st["chunks"] = chunks
    st.setdefault("started_at", now_iso())
    state["updated_at"] = now_iso()

    save_json(QUEUE_FILE, queue)
    save_json(STATE_FILE, state)
    print(json.dumps({
        "ok": True,
        "job_id": job["id"],
        "total_chapters": total,
        "total_chunks": len(chunks),
        "first": chunks[0]["chunk_id"],
        "last": chunks[-1]["chunk_id"],
    }, ensure_ascii=False, indent=2))


def _upgrade_script_md(raw: str, job: dict, defaults: dict, strip_outro: bool = False) -> str:
    """Upgrade a reused v5.3 script.md to watermark Misha + multi-sample voice profile + tone-locked sampling."""
    replacements = {
        "watermark": defaults.get("watermark", "Misha"),
        "tts_precision": defaults.get("tts_precision", "fp32"),
        "tts_temperature": str(defaults.get("tts_temperature", 0.45)),
        "tts_top_k": str(defaults.get("tts_top_k", 10)),
        "tts_top_p": str(defaults.get("tts_top_p", 0.82)),
        "tts_repetition_penalty": str(defaults.get("tts_repetition_penalty", 1.15)),
        "ref_audio": defaults.get("ref_audio", "E:/Manga Recap/manga-recap/assets/voices/my_voice_profile.json"),
    }
    lines = raw.splitlines()
    out_lines: list[str] = []
    seen_keys: set[str] = set()

    for ln in lines:
        matched = False
        for k, v in replacements.items():
            if re.match(rf"^{re.escape(k)}\s*:", ln):
                out_lines.append(f"{k}: {v}")
                seen_keys.add(k)
                matched = True
                break
        if matched:
            continue
        out_lines.append(ln)

    # Inject tts_repetition_penalty right after tts_top_p if missing
    if "tts_repetition_penalty" not in seen_keys:
        final_lines: list[str] = []
        inserted = False
        for ln in out_lines:
            final_lines.append(ln)
            if not inserted and ln.startswith("tts_top_p:"):
                final_lines.append(f"tts_repetition_penalty: {replacements['tts_repetition_penalty']}")
                inserted = True
        out_lines = final_lines

    text = "\n".join(out_lines) + "\n"

    # For chunk_04 when continuing into chunk_05 (full 162-ch video), convert OUTRO to a regular closing panel beat
    if strip_outro:
        outro_pat = re.compile(
            r"###\s+\[OUTRO\]\s+([^\s|]+)\s*\|\s*outro_scroll[^\n]*\n(.+?)(?:\n\s*\n|\Z)",
            re.DOTALL,
        )
        m = outro_pat.search(text)
        if m:
            img_path = m.group(1).strip()
            narration = " ".join(x.strip() for x in m.group(2).splitlines() if x.strip())
            # Trim cliffhanger teaser phrase if any & ensure <= 18 words per panel
            narration = re.sub(r",?\s*mở ra chặng đường nghẹt thở phía trước\.?", ".", narration).strip()
            narration = narration.replace("thành một Johan thứ hai", "thành Johan thứ hai")
            replacement = f"- `{img_path}` [center | pop_zoom]: {narration}\n"
            text = text[: m.start()] + replacement + text[m.end() :]

    return text


def cmd_prepare_reuse_ch01_20(args: argparse.Namespace) -> None:
    """Copy verified Ch. 1-20 scripts & cleaned panels into full_162_misha with Misha watermark & new voice profile."""
    queue = load_json(QUEUE_FILE, {"jobs": []})
    job = find_job(queue, args.job_id)
    defaults = queue.get("defaults", {})

    src_root = pathlib.Path(job.get("reuse_ch01_20_source", ""))
    if not src_root.exists():
        raise SystemExit(f"[ERROR] reuse_ch01_20_source not found: {src_root}")

    work_dir = pathlib.Path(job["work_dir"])
    work_dir.mkdir(parents=True, exist_ok=True)
    (work_dir / "output").mkdir(parents=True, exist_ok=True)

    # Copy cover.jpg
    src_cover = src_root / "cover.jpg"
    if src_cover.exists():
        shutil.copy2(src_cover, work_dir / "cover.jpg")

    prepared = []
    for idx in range(1, 5):
        cid = f"chunk_{idx:02d}"
        s_chunk = src_root / cid
        d_chunk = work_dir / cid
        d_chunk.mkdir(parents=True, exist_ok=True)

        # Copy cleaned selected_panels
        s_panels = s_chunk / "selected_panels"
        d_panels = d_chunk / "selected_panels"
        if s_panels.exists():
            shutil.copytree(s_panels, d_panels, dirs_exist_ok=True)

        # Upgrade script.md (watermark=Misha, my_voice_profile.json, temp=0.45, strip premature OUTRO on chunk_04)
        s_script = s_chunk / "script.md"
        if s_script.exists():
            upgraded = _upgrade_script_md(
                s_script.read_text(encoding="utf-8"),
                job=job,
                defaults=defaults,
                strip_outro=(idx == 4),
            )
            (d_chunk / "script.md").write_text(upgraded, encoding="utf-8")
            prepared.append(str(d_chunk / "script.md"))

    print(json.dumps({
        "ok": True,
        "work_dir": str(work_dir),
        "prepared_scripts": prepared,
        "watermark": defaults.get("watermark", "Misha"),
        "ref_audio": defaults.get("ref_audio"),
    }, ensure_ascii=False, indent=2))


def cmd_chunk_done(args: argparse.Namespace) -> None:
    state = load_json(STATE_FILE, {"jobs": {}})
    st = state.get("jobs", {}).get(args.job_id)
    if not st:
        raise SystemExit(f"[ERROR] Job '{args.job_id}' not initialized in state.json. Run init-chunks first.")
    found = False
    for c in st.get("chunks", []):
        if c["chunk_id"] == args.chunk_id:
            c["status"] = "done"
            c["mp4"] = args.mp4
            c["duration_sec"] = round(float(args.duration), 2)
            c["summary"] = args.summary.strip()
            c["completed_at"] = now_iso()
            found = True
            break
    if not found:
        raise SystemExit(f"[ERROR] Chunk '{args.chunk_id}' not found for job '{args.job_id}'")

    done_n = sum(1 for c in st["chunks"] if c.get("status") == "done")
    if state.get("batch_lock", {}).get("enabled"):
        state["batch_lock"]["heartbeat_at"] = now_iso()
    state["updated_at"] = now_iso()
    save_json(STATE_FILE, state)
    print(json.dumps({
        "ok": True,
        "job_id": args.job_id,
        "chunk_id": args.chunk_id,
        "done": f"{done_n}/{len(st['chunks'])}",
    }, ensure_ascii=False, indent=2))


def cmd_mark_ready(args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    job = find_job(queue, args.job_id)

    target_date, target_time = next_publish_slot(
        args.target_time if args.target_time else get_publish_times(queue),
        state=state,
        exclude_job_id=job["id"],
    )
    if args.target_date:
        target_date = args.target_date

    job["status"] = "ready_to_publish"
    st = state.setdefault("jobs", {}).setdefault(job["id"], {})
    st["status"] = "ready_to_publish"
    st["publish_status"] = "ready_to_publish"
    st["target_publish"] = f"{target_date}T{target_time}:00+07:00"
    st["artifacts"] = {
        "video": args.video,
        "thumbnail": args.thumb,
        "metadata": args.metadata,
        "qc_sheet": args.qc,
    }
    st["ready_at"] = now_iso()
    state["updated_at"] = now_iso()

    save_json(QUEUE_FILE, queue)
    save_json(STATE_FILE, state)
    print(json.dumps({
        "ok": True,
        "job_id": job["id"],
        "publish_status": "ready_to_publish",
        "target_publish": st["target_publish"],
    }, ensure_ascii=False, indent=2))


def cmd_mark_scheduled(args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    job = find_job(queue, args.job_id)

    job["status"] = "scheduled"
    st = state.setdefault("jobs", {}).setdefault(job["id"], {})
    st["status"] = "scheduled"
    st["publish_status"] = "scheduled"
    st["youtube_video_id"] = args.video_id
    st["studio_url"] = args.studio_url
    if args.publish_at:
        st["target_publish"] = args.publish_at
    st["scheduled_at"] = now_iso()
    state["updated_at"] = now_iso()

    save_json(QUEUE_FILE, queue)
    save_json(STATE_FILE, state)
    print(json.dumps({
        "ok": True,
        "job_id": job["id"],
        "publish_status": "scheduled",
        "studio_url": args.studio_url,
    }, ensure_ascii=False, indent=2))


def cmd_mark_published(args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    history = load_json(HISTORY_FILE, [])
    job = find_job(queue, args.job_id)

    job["status"] = "published"
    st = state.setdefault("jobs", {}).setdefault(job["id"], {})
    st["status"] = "published"
    st["publish_status"] = "published"
    st["youtube_url"] = args.youtube_url
    st["checks_status"] = args.checks_status
    st["published_at"] = now_iso()
    if state.get("active_job_id") == job["id"]:
        state["active_job_id"] = None
    state["updated_at"] = now_iso()

    history.append({
        "job_id": job["id"],
        "title": job["title"],
        "youtube_url": args.youtube_url,
        "checks_status": args.checks_status,
        "published_at": st["published_at"],
        "artifacts": st.get("artifacts", {}),
    })

    save_json(QUEUE_FILE, queue)
    save_json(STATE_FILE, state)
    save_json(HISTORY_FILE, history)
    print(json.dumps({"ok": True, "published": job["id"], "youtube_url": args.youtube_url}, ensure_ascii=False, indent=2))


def cmd_ready(_args: argparse.Namespace) -> None:
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    now = dt.datetime.now(TZ_VN)
    today_ymd = now.strftime("%Y-%m-%d")
    due_cutoff = now + dt.timedelta(minutes=15)
    due_items = []
    future_items = []
    for j in queue.get("jobs", []):
        if j.get("status") in ("ready_to_publish", "scheduled"):
            st = state.get("jobs", {}).get(j["id"], {})
            tp = str(st.get("target_publish") or "")
            entry = {
                "job_id": j["id"],
                "title": j["title"],
                "status": j["status"],
                "target_publish": tp,
                "youtube_video_id": st.get("youtube_video_id"),
                "studio_url": st.get("studio_url"),
                "artifacts": st.get("artifacts", {}),
            }
            is_due = True
            if tp:
                try:
                    tp_dt = dt.datetime.fromisoformat(tp)
                    if tp_dt.tzinfo is None:
                        tp_dt = tp_dt.replace(tzinfo=TZ_VN)
                    is_due = tp_dt <= due_cutoff
                except Exception:
                    tp_date = tp[:10] if len(tp) >= 10 else ""
                    is_due = (not tp_date) or (tp_date <= today_ymd)
            if is_due:
                due_items.append(entry)
            else:
                future_items.append(entry)
    print(json.dumps({
        "now": now_iso(),
        "today": today_ymd,
        "channel": queue.get("channel", {}),
        "ready_items": due_items,
        "future_scheduled_items": future_items,
    }, ensure_ascii=False, indent=2))


def cmd_batch_lock(args: argparse.Namespace) -> None:
    state = load_json(STATE_FILE, {"jobs": {}})
    if args.disable:
        state["batch_lock"] = {"enabled": False, "heartbeat_at": now_iso()}
    else:
        state["batch_lock"] = {"enabled": True, "heartbeat_at": now_iso()}
    save_json(STATE_FILE, state)
    print(json.dumps({"ok": True, "batch_lock": state["batch_lock"]}, ensure_ascii=False, indent=2))


def cmd_cleanup_intermediates(args: argparse.Namespace) -> None:
    """Safely reclaim intermediate chapters/PNGs/WAVs/chunk MP4s AFTER final full MP4 is verified."""
    queue = load_json(QUEUE_FILE, {"jobs": []})
    state = load_json(STATE_FILE, {"jobs": {}})
    job = find_job(queue, args.job_id)
    st = state.get("jobs", {}).get(job["id"], {})

    work_dir = pathlib.Path(job["work_dir"])
    chapters_dir = pathlib.Path(job["chapters_dir"])
    final_video = pathlib.Path(st.get("artifacts", {}).get("video") or "")
    if not final_video.is_file():
        cands = list((work_dir / "output").glob("*full*.mp4")) if (work_dir / "output").exists() else []
        if cands:
            final_video = cands[0]

    if not final_video.is_file() or final_video.stat().st_size < 20 * 1024 * 1024:
        raise SystemExit(f"[SAFETY ABORT] Final full video missing or <20MB for '{job['id']}': {final_video}")
    if not args.allow_unscheduled and job.get("status") not in ("scheduled", "published"):
        raise SystemExit(f"[SAFETY ABORT] Job '{job['id']}' status is '{job.get('status')}' (must be scheduled/published or pass --allow-unscheduled).")

    freed_bytes = 0

    def _rm_tree(p: pathlib.Path) -> None:
        nonlocal freed_bytes
        if p.exists() and p.is_dir():
            for f in p.rglob("*"):
                if f.is_file():
                    freed_bytes += f.stat().st_size
            shutil.rmtree(p, ignore_errors=True)

    def _rm_file(p: pathlib.Path) -> None:
        nonlocal freed_bytes
        if p.exists() and p.is_file() and p.resolve() != final_video.resolve():
            freed_bytes += p.stat().st_size
            p.unlink(missing_ok=True)

    # 1. Raw downloaded chapter pages & reading sheets
    if chapters_dir.exists():
        for ch_sub in chapters_dir.glob("ch_*"):
            _rm_tree(ch_sub / "pages")
            _rm_tree(ch_sub / "reading_sheets")

    # 2. Per-chunk intermediate TTS WAVs, cut PNGs, and chunk MP4s (keep script.md, panel_plan.json, storyboard.json, full MP4, qc_master!)
    if work_dir.exists():
        for ck in work_dir.glob("chunk_*"):
            _rm_tree(ck / "_tts")
            _rm_tree(ck / "selected_panels")
            for tmp_d in ck.glob("_temp*"):
                _rm_tree(tmp_d)
        out_d = work_dir / "output"
        if out_d.exists():
            for cmp4 in out_d.glob("chunk_*.mp4"):
                _rm_file(cmp4)
            for tmp_d in out_d.glob("_temp*"):
                _rm_tree(tmp_d)

    # 3. Legacy Monster Ch.1-20 demo directory if cleaning monster-deluxe-edition
    if job["id"] == "monster-deluxe-edition":
        legacy = pathlib.Path(job["project_dir"]) / "ch01_20_v53"
        if legacy.exists():
            # Preserve cover.jpg if referenced
            cov = legacy / "cover.jpg"
            dst_cov = pathlib.Path(job["project_dir"]) / "cover.jpg"
            if cov.exists() and not dst_cov.exists():
                shutil.copy2(cov, dst_cov)
            _rm_tree(legacy)

    print(json.dumps({
        "ok": True,
        "job_id": job["id"],
        "preserved_final_video": str(final_video),
        "freed_gb": round(freed_bytes / (1024 ** 3), 2),
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Misha Tóm Tắt Auto Queue & Checkpoint Manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status").set_defaults(func=cmd_status)

    p_next = sub.add_parser("next")
    p_next.add_argument("--claim", action="store_true", help="Mark pending job as in_progress")
    p_next.add_argument("--batch-owner", action="store_true", help="Bypass batch_lock as the active batch marathon owner")
    p_next.set_defaults(func=cmd_next)

    p_bl = sub.add_parser("batch-lock")
    p_bl.add_argument("--enable", action="store_true")
    p_bl.add_argument("--disable", action="store_true")
    p_bl.set_defaults(func=cmd_batch_lock)

    p_clean = sub.add_parser("cleanup-intermediates")
    p_clean.add_argument("job_id")
    p_clean.add_argument("--allow-unscheduled", action="store_true")
    p_clean.set_defaults(func=cmd_cleanup_intermediates)

    p_add = sub.add_parser("add")
    p_add.add_argument("seed_url")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--id", default="")
    p_add.add_argument("--vn-name", default="")
    p_add.add_argument("--total-chapters", type=int, default=0)
    p_add.add_argument("--chunk-size", type=int, default=5)
    p_add.add_argument("--ltr", action="store_true")
    p_add.add_argument("--pronounce", default="")
    p_add.add_argument("--yt-title", default="")
    p_add.add_argument("--thumb-headline", default="")
    p_add.add_argument("--hook-summary", default="")
    p_add.set_defaults(func=cmd_add)

    p_init = sub.add_parser("init-chunks")
    p_init.add_argument("job_id")
    p_init.add_argument("--total-chapters", type=int, default=0)
    p_init.add_argument("--chunk-size", type=int, default=5)
    p_init.set_defaults(func=cmd_init_chunks)

    p_reuse = sub.add_parser("prepare-reuse-ch01-20")
    p_reuse.add_argument("job_id")
    p_reuse.set_defaults(func=cmd_prepare_reuse_ch01_20)

    p_cd = sub.add_parser("chunk-done")
    p_cd.add_argument("job_id")
    p_cd.add_argument("chunk_id")
    p_cd.add_argument("--mp4", required=True)
    p_cd.add_argument("--duration", type=float, required=True)
    p_cd.add_argument("--summary", default="")
    p_cd.set_defaults(func=cmd_chunk_done)

    p_mr = sub.add_parser("mark-ready")
    p_mr.add_argument("job_id")
    p_mr.add_argument("--video", required=True)
    p_mr.add_argument("--thumb", required=True)
    p_mr.add_argument("--metadata", required=True)
    p_mr.add_argument("--qc", required=True)
    p_mr.add_argument("--target-date", default="")
    p_mr.add_argument("--target-time", default="")
    p_mr.set_defaults(func=cmd_mark_ready)

    p_ms = sub.add_parser("mark-scheduled")
    p_ms.add_argument("job_id")
    p_ms.add_argument("--studio-url", required=True)
    p_ms.add_argument("--video-id", default="")
    p_ms.add_argument("--publish-at", default="")
    p_ms.set_defaults(func=cmd_mark_scheduled)

    p_mp = sub.add_parser("mark-published")
    p_mp.add_argument("job_id")
    p_mp.add_argument("--youtube-url", required=True)
    p_mp.add_argument("--checks-status", default="clean")
    p_mp.set_defaults(func=cmd_mark_published)

    sub.add_parser("ready").set_defaults(func=cmd_ready)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

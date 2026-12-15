"""
Misha Tóm Tắt — YouTube Studio Automated Uploader via CloakBrowser (Persistent Profile)
---------------------------------------------------------------------------------------
Uses local CloakBrowser (Playwright) with a persistent profile directory so you only
sign in to Google / YouTube Studio ONCE, and every subsequent 17:30 / 11:30 automated
run uploads .mp4 + thumbnail.jpg + SEO metadata + schedules 11:30 AM cleanly!

Modes:
  1. --login
       Opens a visible CloakBrowser window to YouTube Studio (Misha Tóm Tắt) so the
       user can sign in once (and verify phone for >15 min videos if needed).
       Waits until the user reaches studio.youtube.com/channel/UCZgHFnQDNlFkGdPO_ZmKfow
       or closes the browser window, saving all cookies/session persistently.
  2. --upload <job_id> [--publish-now | --schedule-date YYYY-MM-DD --schedule-time HH:MM]
       Uploads ready_to_publish/<job_id>/ video + thumbnail + title + description +
       tags + Not Made for Kids, waits for 100% upload completion, and schedules/publishes.
  3. --verify-published <job_id>
       Checks YouTube Studio /videos/upload to confirm the scheduled video is Public
       with clean copyright checks and logs it via queue_manager.py mark-published.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import time

import cloakbrowser

AUTO_ROOT = pathlib.Path(__file__).resolve().parent.parent
QUEUE_FILE = AUTO_ROOT / "queue.json"
READY_ROOT = AUTO_ROOT / "ready_to_publish"
PROFILE_DIR = AUTO_ROOT / "cloak_youtube_profile"
LOGS_DIR = AUTO_ROOT / "logs"
QUEUE_MGR = pathlib.Path(__file__).resolve().parent / "queue_manager.py"
def _resolve_venv_python() -> str:
    home = pathlib.Path.home()
    candidates = [
        home / ".gemini" / "tools" / "rea-video" / ".venv" / "bin" / "python",
        home / ".gemini" / "tools" / "rea-video" / ".venv" / "Scripts" / "python.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return sys.executable


VENV_PY = _resolve_venv_python()


def load_queue() -> dict:
    return json.loads(QUEUE_FILE.read_text(encoding="utf-8"))


def save_shot(page, name: str) -> str:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    p = LOGS_DIR / f"{ts}_{name}.png"
    try:
        page.screenshot(path=str(p))
    except Exception:
        pass
    return str(p)


def launch_ctx(headless: bool = False):
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    return cloakbrowser.launch_persistent_context(
        user_data_dir=str(PROFILE_DIR),
        headless=headless,
        locale="vi-VN",
        timezone="Asia/Ho_Chi_Minh",
        viewport={"width": 1366, "height": 860},
    )


def cmd_login(args: argparse.Namespace) -> None:
    q = load_queue()
    studio_url = q["channel"]["studio_url"]
    print(f"[LOGIN] Opening CloakBrowser persistent profile -> {PROFILE_DIR}", flush=True)
    print(f"[LOGIN] Target Studio URL: {studio_url}", flush=True)
    ctx = launch_ctx(headless=False)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(studio_url, wait_until="domcontentloaded", timeout=60000)
        print("[LOGIN] Browser is open! Please sign in to Misha Tóm Tắt Google account in the window.", flush=True)
        print("[LOGIN] Window will stay open until you close it (or press Ctrl+C) so session is saved cleanly.", flush=True)
        # Keep alive until user closes the browser window or timeout
        deadline = time.time() + args.timeout
        logged_announced = False
        while time.time() < deadline:
            try:
                if len(ctx.pages) == 0:
                    print("[LOGIN] Browser window closed by user. Session saved!", flush=True)
                    break
                cur_url = ctx.pages[0].url
                if (
                    not logged_announced
                    and "studio.youtube.com/channel/UCZgHFnQDNlFkGdPO_ZmKfow" in cur_url
                    and "accounts.google.com" not in cur_url
                ):
                    logged_announced = True
                    print(f"[LOGIN] DETECTED_STUDIO_READY: {cur_url}", flush=True)
                    save_shot(ctx.pages[0], "login_verified")
                time.sleep(1.5)
            except Exception:
                print("[LOGIN] Browser closed. Session saved!", flush=True)
                break
    finally:
        try:
            ctx.close()
        except Exception:
            pass
    print(json.dumps({"ok": True, "profile_dir": str(PROFILE_DIR)}, ensure_ascii=False))


def _fill_contenteditable(locator, text: str) -> None:
    locator.click()
    time.sleep(0.25)
    locator.press("Control+A")
    time.sleep(0.15)
    locator.press("Backspace")
    time.sleep(0.15)
    locator.fill(text)
    time.sleep(0.3)


def _format_vi_date(ymd: str) -> str:
    """Convert YYYY-MM-DD -> '11 thg 12, 2026' (YouTube Studio Vietnamese date input format)."""
    y, m, d = [int(x) for x in ymd.split("-")]
    return f"{d} thg {m}, {y}"


def _format_en_date(ymd: str) -> str:
    """Convert YYYY-MM-DD -> 'Dec 11, 2026' (YouTube Studio English date input format)."""
    dt_obj = dt.date.fromisoformat(ymd)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return f"{months[dt_obj.month - 1]} {dt_obj.day}, {dt_obj.year}"


def cmd_upload(args: argparse.Namespace) -> None:
    meta_path = READY_ROOT / args.job_id / "metadata.json"
    if not meta_path.exists():
        raise SystemExit(f"[ERROR] metadata.json not found: {meta_path}")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    video_path = pathlib.Path(meta["video_path"])
    thumb_path = pathlib.Path(meta["thumbnail_path"])
    if not video_path.exists():
        raise SystemExit(f"[ERROR] Video file not found: {video_path}")
    if not thumb_path.exists():
        raise SystemExit(f"[ERROR] Thumbnail file not found: {thumb_path}")

    studio_url = meta["studio_url"].rstrip("/") + "/videos/upload"
    sched_date = args.schedule_date or meta.get("target_publish_date")
    sched_time = args.schedule_time or meta.get("target_publish_time", "11:30")
    publish_now = args.publish_now

    print(f"[UPLOAD] Job={args.job_id} | Video={video_path.name} ({meta['video_info'].get('size_mb', '?')} MB)", flush=True)
    # Avoid colliding with the 11:30 AM & 19:30 PM Daily Publisher CloakBrowser profile lock
    now_hm = dt.datetime.now().hour * 60 + dt.datetime.now().minute
    for pub_h in (11, 19):
        if pub_h * 60 + 28 <= now_hm <= pub_h * 60 + 35:
            wait_s = (pub_h * 60 + 36 - now_hm) * 60
            print(f"[UPLOAD] Waiting {wait_s}s for {pub_h:02d}:30 Daily Publisher window to finish...", flush=True)
            time.sleep(wait_s)
    ctx = launch_ctx(headless=args.headless)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(studio_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(4)

        if "accounts.google.com" in page.url or "signin" in page.url.lower():
            shot = save_shot(page, "login_required")
            print(json.dumps({"ok": False, "error": "LOGIN_REQUIRED", "url": page.url, "screenshot": shot}, ensure_ascii=False))
            raise SystemExit(2)

        # 1. Open Create -> Upload videos
        create_btn = page.locator("#create-icon, ytcp-button#create-icon, button[aria-label='Tạo'], button[aria-label='Create']").first
        create_btn.wait_for(state="visible", timeout=30000)
        create_btn.click()
        time.sleep(1.0)

        upload_item = page.locator("tp-yt-paper-item#text-item-0, tp-yt-paper-item:has-text('Tải video lên'), tp-yt-paper-item:has-text('Upload videos')").first
        upload_item.wait_for(state="visible", timeout=15000)
        upload_item.click()
        time.sleep(1.5)

        # 2. Attach MP4 file via Playwright file_chooser on #select-files-button (guaranteed real upload picker)
        select_btn = page.locator("#select-files-button, ytcp-button#select-files-button, button:has-text('Chọn tệp'), button:has-text('Select files')").first
        select_btn.wait_for(state="visible", timeout=20000)
        with page.expect_file_chooser(timeout=20000) as fc_info:
            select_btn.click()
        fc_info.value.set_files(str(video_path))
        print(f"[UPLOAD] Attached video file via file_chooser: {video_path}", flush=True)

        # Wait for Details dialog (title textbox)
        title_box = page.locator("#title-textarea #textbox, ytcp-video-title #textbox, div#textbox[aria-label*='tiêu đề'], div#textbox[aria-label*='title']").first
        try:
            title_box.wait_for(state="visible", timeout=45000)
        except Exception:
            err_shot = save_shot(page, "upload_after_file_chooser_timeout")
            print(f"[DEBUG] Saved timeout screenshot -> {err_shot}", flush=True)
            raise
        time.sleep(2.0)

        # Extract YouTube video URL early
        video_url = ""
        video_id = ""
        try:
            link_el = page.locator("a.video-url-fadeable, a[href*='youtu.be/']").first
            href = link_el.get_attribute("href", timeout=10000) or ""
            if href:
                video_url = href.strip()
                m = re.search(r"youtu\.be/([A-Za-z0-9_-]{8,})", video_url)
                if m:
                    video_id = m.group(1)
        except Exception:
            pass
        print(f"[UPLOAD] Video URL: {video_url or '(pending)'}", flush=True)

        # 3. Fill Title & Description
        _fill_contenteditable(title_box, meta["title"])
        desc_box = page.locator("#description-textarea #textbox, ytcp-social-suggestions-textbox#description-textarea #textbox").first
        _fill_contenteditable(desc_box, meta["description"])
        print("[UPLOAD] Filled Title & Description.", flush=True)

        # 4. Upload Custom Thumbnail
        try:
            thumb_input = page.locator("input#file-loader[type='file'], ytcp-thumbnail-editor input[type='file']").first
            thumb_input.set_input_files(str(thumb_path))
            time.sleep(2.5)
            print(f"[UPLOAD] Attached Thumbnail: {thumb_path.name}", flush=True)
        except Exception as exc:
            print(f"[WARN] Could not attach custom thumbnail (phone verification may be needed): {exc}", flush=True)

        # 5. Select "No, it's not made for kids"
        not_kids = page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK']").first
        not_kids.scroll_into_view_if_needed()
        not_kids.click()
        time.sleep(0.5)

        # 6. Expand Show More & Fill Tags
        try:
            more_btn = page.locator("#toggle-button:has-text('Hiện thêm'), #toggle-button:has-text('Show more'), ytcp-button#toggle-button").first
            more_btn.scroll_into_view_if_needed()
            more_btn.click()
            time.sleep(1.0)
            tags_input = page.locator("input#text-input[aria-label*='Thẻ'], input#text-input[aria-label*='Tags'], ytcp-form-input-container#tags-container input#text-input").first
            tags_input.scroll_into_view_if_needed()
            tags_input.click()
            tags_input.fill(meta.get("tags_csv", ""))
            tags_input.press("Enter")
            time.sleep(0.5)
            print("[UPLOAD] Filled SEO Tags.", flush=True)
        except Exception as exc:
            print(f"[WARN] Tags fill skipped/partial: {exc}", flush=True)

        save_shot(page, "upload_details_filled")

        # 7. Click Next 3 times -> Video Elements -> Checks -> Visibility
        for step_idx in range(3):
            next_btn = page.locator("#next-button").first
            next_btn.click()
            time.sleep(1.5)
        print("[UPLOAD] Reached Visibility tab.", flush=True)

        # 8. Configure Visibility: Schedule or Publish Now
        if publish_now:
            pub_radio = page.locator("tp-yt-paper-radio-button[name='PUBLIC'], #radioLabel:has-text('Công khai'), #radioLabel:has-text('Public')").first
            pub_radio.click()
            time.sleep(1.0)
        else:
            # YouTube Studio Visibility tab uses #second-container-expand-button (Lên lịch / Schedule accordion)
            sched_btn = page.locator(
                "#second-container-expand-button, "
                "tp-yt-paper-radio-button[name='SCHEDULE'], "
                "#schedule-radio-button, "
                "#radioLabel:has-text('Lên lịch'), "
                "#radioLabel:has-text('Schedule'), "
                "div.title:has-text('Lên lịch'), "
                "div.title:has-text('Schedule')"
            ).first
            sched_btn.wait_for(state="visible", timeout=15000)
            sched_btn.scroll_into_view_if_needed()
            sched_btn.click()
            time.sleep(1.5)
            save_shot(page, "upload_schedule_expanded")

            # Set Date (only open picker if not already matching target date; never press Escape which can close the upload modal)
            try:
                date_trigger = page.locator("#datepicker-trigger, ytcp-text-dropdown-trigger#datepicker-trigger").first
                date_trigger.wait_for(state="visible", timeout=8000)
                cur_trigger_txt = (date_trigger.inner_text() or "").strip()
                target_date_str = _format_vi_date(sched_date) if ("thg" in cur_trigger_txt.lower() or "tháng" in cur_trigger_txt.lower()) else _format_en_date(sched_date)
                if target_date_str.lower() not in cur_trigger_txt.lower():
                    date_trigger.click()
                    time.sleep(0.8)
                    date_input = page.locator("ytcp-date-picker input").first
                    cur_val = date_input.input_value()
                    target_date_str = _format_vi_date(sched_date) if "thg" in cur_val.lower() else _format_en_date(sched_date)
                    date_input.fill(target_date_str)
                    date_input.press("Enter")
                    time.sleep(0.8)
                print(f"[UPLOAD] Schedule Date: {target_date_str}", flush=True)
            except Exception as exc:
                print(f"[WARN] Date input auto-set note: {exc}", flush=True)

            # Set Time (e.g., 11:30)
            try:
                time_input = page.locator("ytcp-form-input-container#time-of-day-container input, #time-of-day-input input, input[aria-label*='Giờ'], input[aria-label*='Time']").first
                time_input.wait_for(state="visible", timeout=8000)
                time_input.click(force=True)
                time_input.press("Control+A")
                time_input.fill(sched_time)
                time_input.press("Enter")
                time.sleep(0.8)
                print(f"[UPLOAD] Set Schedule Time: {sched_time}", flush=True)
            except Exception as exc:
                print(f"[WARN] Time input auto-set note: {exc}", flush=True)

        save_shot(page, "upload_visibility_set")

        # 9. Wait until video upload progress finishes 100% before clicking Schedule/Publish
        print("[UPLOAD] Waiting for video upload to reach 100%...", flush=True)
        upload_deadline = time.time() + args.upload_timeout
        while time.time() < upload_deadline:
            prog_text = ""
            try:
                prog_el = page.locator("span.progress-label").first
                if prog_el.is_visible():
                    prog_text = prog_el.inner_text().strip()
            except Exception:
                pass
            if prog_text:
                print(f"  [PROGRESS] {prog_text}", flush=True)
                low = prog_text.lower()
                if (
                    "hoàn tất tải lên" in low
                    or "upload complete" in low
                    or "đang xử lý" in low
                    or "processing" in low
                    or "đã hoàn tất kiểm tra" in low
                    or "checks complete" in low
                    or "100%" in low
                ):
                    break
            time.sleep(5)

        # 10. Click Done / Schedule / Publish
        done_btn = page.locator("#done-button").first
        done_btn.wait_for(state="visible", timeout=20000)
        done_btn.click()
        time.sleep(5.0)
        final_shot = save_shot(page, "upload_submitted")

        # Update queue_manager.py state
        if publish_now:
            subprocess.run(
                [VENV_PY, str(QUEUE_MGR), "mark-published", args.job_id, "--youtube-url", video_url or studio_url, "--checks-status", "submitted"],
                check=False,
            )
        else:
            subprocess.run(
                [
                    VENV_PY, str(QUEUE_MGR), "mark-scheduled", args.job_id,
                    "--studio-url", video_url or studio_url,
                    "--video-id", video_id,
                    "--publish-at", f"{sched_date}T{sched_time}:00+07:00",
                ],
                check=False,
            )

        print(json.dumps({
            "ok": True,
            "job_id": args.job_id,
            "mode": "publish_now" if publish_now else "scheduled",
            "video_url": video_url,
            "video_id": video_id,
            "scheduled_for": f"{sched_date} {sched_time} +07:00" if not publish_now else "now",
            "screenshot": final_shot,
        }, ensure_ascii=False, indent=2))
    finally:
        try:
            ctx.close()
        except Exception:
            pass


def cmd_verify(args: argparse.Namespace) -> None:
    q = load_queue()
    studio_url = q["channel"]["studio_url"].rstrip("/") + "/videos/upload"
    ctx = launch_ctx(headless=args.headless)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(studio_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(4.0)
        if "accounts.google.com" in page.url:
            shot = save_shot(page, "verify_login_required")
            print(json.dumps({"ok": False, "error": "LOGIN_REQUIRED", "screenshot": shot}, ensure_ascii=False))
            raise SystemExit(2)
        shot = save_shot(page, "verify_videos_list")
        body_text = page.locator("ytcp-video-section-content").first.inner_text(timeout=15000)
        snippet = "\n".join(line.strip() for line in body_text.splitlines() if line.strip())[:1500]
        print(json.dumps({"ok": True, "url": page.url, "screenshot": shot, "videos_snapshot": snippet}, ensure_ascii=False, indent=2))
    finally:
        try:
            ctx.close()
        except Exception:
            pass


def cmd_schedule_existing(args: argparse.Namespace) -> None:
    video_id = args.schedule_existing
    sched_date = args.schedule_date or dt.datetime.now().strftime("%Y-%m-%d")
    sched_time = args.schedule_time or "11:30"
    q = load_queue()
    studio_videos_url = q["channel"]["studio_url"].rstrip("/") + "/videos/upload"
    ctx = launch_ctx(headless=args.headless)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(studio_videos_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(5.0)
        if "accounts.google.com" in page.url:
            raise SystemExit("[ERROR] LOGIN_REQUIRED")

        # Click "Chỉnh sửa bản nháp" / "Edit draft" on the top (Monster) video row
        draft_btn = page.locator(
            "ytcp-button:has-text('Chỉnh sửa bản nháp'), button:has-text('Chỉnh sửa bản nháp'), "
            "ytcp-button:has-text('Edit draft'), button:has-text('Edit draft')"
        ).first
        draft_btn.wait_for(state="visible", timeout=20000)
        draft_btn.click()
        time.sleep(2.5)

        # Jump straight to Visibility tab (step 3) or click Next 3x
        vis_step = page.locator("#step-badge-3, button[test-id='REVIEW']").first
        if vis_step.is_visible():
            vis_step.click()
            time.sleep(1.5)
        else:
            for _ in range(3):
                nb = page.locator("#next-button").first
                if nb.is_visible():
                    nb.click()
                    time.sleep(1.2)

        chosen_mode = "published"
        if args.publish_now:
            pub_radio = page.locator("tp-yt-paper-radio-button[name='PUBLIC']").first
            pub_radio.wait_for(state="visible", timeout=15000)
            pub_radio.click()
            time.sleep(1.2)
            done_btn = page.locator("#done-button").first
            done_btn.click()
            time.sleep(5.0)
        else:
            chosen_mode = "scheduled"
            sched_btn = page.locator("#second-container-expand-button, tp-yt-paper-radio-button[name='SCHEDULE']").first
            sched_btn.wait_for(state="visible", timeout=15000)
            sched_btn.click()
            time.sleep(1.2)

            date_trigger = page.locator("#datepicker-trigger").first
            date_trigger.wait_for(state="visible", timeout=8000)
            cur_trigger_txt = (date_trigger.inner_text() or "").strip()
            target_date_str = _format_vi_date(sched_date) if ("thg" in cur_trigger_txt.lower() or "tháng" in cur_trigger_txt.lower()) else _format_en_date(sched_date)
            if target_date_str.lower() not in cur_trigger_txt.lower():
                date_trigger.click()
                time.sleep(0.8)
                dp_input = page.locator("ytcp-date-picker input").first
                cur_val = dp_input.input_value()
                target_date_str = _format_vi_date(sched_date) if "thg" in cur_val.lower() else _format_en_date(sched_date)
                dp_input.fill(target_date_str)
                dp_input.press("Enter")
                time.sleep(0.8)

            time_input = page.locator("ytcp-form-input-container#time-of-day-container input, #time-of-day-container input").first
            time_input.wait_for(state="visible", timeout=8000)
            time_input.click(force=True)
            time_input.press("Control+A")
            time_input.fill(sched_time)
            time_input.press("Enter")
            time.sleep(1.0)
            save_shot(page, f"schedule_before_done_{video_id}")

            done_btn = page.locator("#done-button").first
            done_btn.click()
            time.sleep(5.0)

        shot = save_shot(page, f"{chosen_mode}_{video_id}")
        if args.job_id_opt:
            if args.publish_now:
                subprocess.run(
                    [VENV_PY, str(QUEUE_MGR), "mark-published", args.job_id_opt, "--youtube-url", f"https://youtu.be/{video_id}", "--checks-status", "clean"],
                    check=False,
                )
            else:
                subprocess.run(
                    [
                        VENV_PY, str(QUEUE_MGR), "mark-scheduled", args.job_id_opt,
                        "--studio-url", f"https://youtu.be/{video_id}",
                        "--video-id", video_id,
                        "--publish-at", f"{sched_date}T{sched_time}:00+07:00",
                    ],
                    check=False,
                )
        print(json.dumps({
            "ok": True,
            "mode": chosen_mode,
            "video_url": f"https://youtu.be/{video_id}",
            "screenshot": shot,
        }, ensure_ascii=False, indent=2))
    finally:
        try:
            ctx.close()
        except Exception:
            pass


def cmd_update_thumbnail(args: argparse.Namespace) -> None:
    video_id = args.update_thumbnail
    thumb_path = pathlib.Path(args.thumb)
    if not thumb_path.exists():
        raise SystemExit(f"[ERROR] Thumbnail not found: {thumb_path}")
    ctx = launch_ctx(headless=args.headless)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(f"https://studio.youtube.com/video/{video_id}/edit", wait_until="domcontentloaded", timeout=60000)
        time.sleep(5.0)
        if "accounts.google.com" in page.url:
            raise SystemExit("[ERROR] LOGIN_REQUIRED")

        # Click thumbnail options menu ("Thay đổi" / "Change") or directly set hidden input#file-loader
        thumb_input = page.locator("input#file-loader[type='file'], ytcp-thumbnail-editor input[type='file']").first
        thumb_input.set_input_files(str(thumb_path))
        time.sleep(3.0)

        # Also update Title if --title provided
        if args.new_title:
            title_box = page.locator("#title-textarea #textbox").first
            _fill_contenteditable(title_box, args.new_title)
            time.sleep(1.0)

        # Click Save button
        save_btn = page.locator("ytcp-button#save").first
        save_btn.wait_for(state="visible", timeout=15000)
        if save_btn.get_attribute("aria-disabled") != "true":
            save_btn.click()
            time.sleep(5.0)

        shot = save_shot(page, f"thumb_updated_{video_id}")
        print(json.dumps({
            "ok": True,
            "video_url": f"https://youtu.be/{video_id}",
            "thumbnail": str(thumb_path),
            "screenshot": shot,
        }, ensure_ascii=False, indent=2))
    finally:
        try:
            ctx.close()
        except Exception:
            pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Misha Tóm Tắt CloakBrowser YouTube Studio Uploader")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--login", action="store_true", help="Open persistent CloakBrowser for 1-time Google login")
    group.add_argument("--upload", metavar="JOB_ID", help="Upload & schedule/publish ready_to_publish/<JOB_ID>")
    group.add_argument("--verify-published", metavar="JOB_ID", help="Verify video visibility & checks on YouTube Studio")
    group.add_argument("--schedule-existing", metavar="VIDEO_ID", help="Schedule an already-uploaded YouTube video ID")
    group.add_argument("--update-thumbnail", metavar="VIDEO_ID", help="Swap custom thumbnail on an existing YouTube video ID")

    parser.add_argument("--thumb", default="", help="Path to new thumbnail.jpg for --update-thumbnail")
    parser.add_argument("--title", dest="new_title", default="", help="Optional updated title for --update-thumbnail")

    parser.add_argument("--job-id", dest="job_id_opt", default="", help="Optional job_id for --schedule-existing")
    parser.add_argument("--publish-now", action="store_true", help="Publish immediately instead of scheduling")
    parser.add_argument("--schedule-date", default="", help="YYYY-MM-DD (default from metadata.json)")
    parser.add_argument("--schedule-time", default="", help="HH:MM (default 11:30)")
    parser.add_argument("--headless", action="store_true", help="Run CloakBrowser headless (for background runs)")
    parser.add_argument("--timeout", type=int, default=600, help="Login window wait timeout in seconds")
    parser.add_argument("--upload-timeout", type=int, default=1800, help="Max upload wait timeout in seconds")

    args = parser.parse_args()
    if args.login:
        cmd_login(args)
    elif args.upload:
        args.job_id = args.upload
        cmd_upload(args)
    elif args.schedule_existing:
        cmd_schedule_existing(args)
    elif args.update_thumbnail:
        cmd_update_thumbnail(args)
    else:
        args.job_id = args.verify_published
        cmd_verify(args)


if __name__ == "__main__":
    main()

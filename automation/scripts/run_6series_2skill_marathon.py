"""
Autonomous 6-Series Production Workflow — Combined 2-Skill Pipeline
(`al-anime-scriptwriter` Stage 1 -> `manga-recap` Stage 2 -> Bespoke AI Thumbnail -> CloakBrowser Schedule)
-----------------------------------------------------------------------------------------------------------
Executed via Antigravity `run_workflow`. Processes all remaining series in `queue.json`
sequentially (`shounen-no-abyss` -> `chiko-tan-kowareru` -> `fool-night` -> `nezumi-no-hatsukoi`
-> `dead-mount-death-play` -> `usogui`), spawning one fresh focused agent per 5-chapter chunk
so context never overflows while preserving seamless causal story bridges across chunks.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

VENV_PY = r"C:\Users\quyen\.gemini\tools\rea-video\.venv\Scripts\python.exe"
SYS_PY = r"C:\Users\quyen\AppData\Local\Programs\Python\Python311\python.exe"

AL_SKILL_DIR = r"E:\Manga Recap\al-anime-scriptwriter"
MR_SKILL_DIR = r"E:\Manga Recap\manga-recap"
AUTO_DIR = pathlib.Path(r"E:\Manga Recap Projects\_automation")
QUEUE_MGR = str(AUTO_DIR / "scripts" / "queue_manager.py")
STATE_PATH = AUTO_DIR / "state.json"
QUEUE_PATH = AUTO_DIR / "queue.json"

UTF8_ENV = {
    **os.environ,
    "PYTHONUTF8": "1",
    "PYTHONIOENCODING": "utf-8",
    "PYTHONDONTWRITEBYTECODE": "1",
}

CHUNK_SCHEMA = {
    "type": "object",
    "properties": {
        "chunk_id": {"type": "string"},
        "mp4_path": {"type": "string"},
        "duration_sec": {"type": "number"},
        "panels_count": {"type": "integer"},
        "summary_2_sentences": {"type": "string"},
    },
    "required": ["chunk_id", "mp4_path", "duration_sec", "summary_2_sentences"],
}

PUBLISH_SCHEMA = {
    "type": "object",
    "properties": {
        "job_id": {"type": "string"},
        "status": {"type": "string"},
        "youtube_url_or_id": {"type": "string"},
        "scheduled_slot": {"type": "string"},
        "thumbnail_path": {"type": "string"},
    },
    "required": ["job_id", "status", "thumbnail_path"],
}


def run_local(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=UTF8_ENV,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed (exit {proc.returncode}): {' '.join(cmd)}\nSTDOUT:\n{proc.stdout[-2000:]}\nSTDERR:\n{proc.stderr[-2000:]}"
        )
    return proc


def set_batch_lock(enable: bool) -> None:
    flag = "--enable" if enable else "--disable"
    run_local([VENV_PY, QUEUE_MGR, "batch-lock", flag], check=False)


def load_json_utf8(p: pathlib.Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def count_downloaded_chapters(chapters_dir: pathlib.Path) -> int:
    if not chapters_dir.exists():
        return 0
    cnt = 0
    for d in sorted(chapters_dir.glob("ch_*")):
        pg_dir = d / "pages"
        if pg_dir.is_dir() and any(pg_dir.iterdir()):
            cnt += 1
    return cnt


def ensure_cover_image(chapters_dir: pathlib.Path, cover_path: pathlib.Path) -> None:
    if cover_path.is_file() and cover_path.stat().st_size > 5000:
        return
    cover_path.parent.mkdir(parents=True, exist_ok=True)
    for ch_name in ("ch_001", "ch_002"):
        pg_dir = chapters_dir / ch_name / "pages"
        if pg_dir.is_dir():
            imgs = sorted([p for p in pg_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}])
            if imgs:
                shutil.copy2(imgs[0], cover_path)
                return


def cleanup_chunk_heavy_temps(chunk_dir: pathlib.Path) -> None:
    """Keep light markdown/json audit trail (`al_script.md`, `story_ledger.md`, `script.md`, `storyboard.json`) while freeing GBs of temp PNGs/WAVs."""
    for rel in ("stage1_al/reading_sheets", "selected_panels", "_tts"):
        target = chunk_dir / rel
        if target.exists() and target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
    for tmp_d in chunk_dir.glob("_temp*"):
        if tmp_d.is_dir():
            shutil.rmtree(tmp_d, ignore_errors=True)


def build_chunk_prompt(job: dict, chunk: dict, total_chunks: int, prev_summary: str) -> str:
    job_id = job["id"]
    title = job["title"]
    vn_name = job.get("vietnamese_name") or title
    direction = job.get("reading_order", "rtl")
    chapters_dir = job["chapters_dir"]
    work_dir = job["work_dir"]
    cover_img = job["cover_image"]
    pron_base = job.get("pronounce_base") or ""

    cid = chunk["chunk_id"]
    ch_s = chunk["chapter_start"]
    ch_e = chunk["chapter_end"]
    n_ch = ch_e - ch_s + 1
    is_first = bool(chunk.get("is_first"))
    is_last = bool(chunk.get("is_last"))

    chunk_dir = f"{work_dir}/{cid}"
    out_mp4 = f"{work_dir}/output/{cid}.mp4"
    out_qc = f"{work_dir}/output/qc_{cid}.jpg"
    dir_flag = "--ltr" if direction == "ltr" else "--rtl"

    # Adaptive viewer-UX target per 5-ch chunk (keep full series bingeable ~45-100m without rigid lock)
    total_series_ch = int(job.get("total_chapters") or 70)
    if total_series_ch >= 140:
        ux_guide = (
            f"Đây là bộ dài ({total_series_ch} chương): áp dụng Nhịp Đàn Xếp cô đọng sắc lẹm "
            f"(tham khảo ~150-220 âm tiết/chương -> cả chunk {n_ch} chương khoảng {n_ch*155}..{n_ch*225} âm tiết, "
            f"~{n_ch*10}..{n_ch*14} khung tranh tinh tuyển, thời lượng ~2.5 - 3.6 phút/chunk)."
        )
    else:
        ux_guide = (
            f"Đây là bộ vừa ({total_series_ch} chương): áp dụng Nhịp Đàn Xếp cuốn hút "
            f"(tham khảo ~190-270 âm tiết/chương -> cả chunk {n_ch} chương khoảng {n_ch*190}..{n_ch*270} âm tiết, "
            f"~{n_ch*11}..{n_ch*16} khung tranh tinh tuyển, thời lượng ~3.0 - 4.2 phút/chunk)."
        )

    hook_rule = (
        f"- Đây là CHUNK MỞ ĐẦU (`chunk_01`): Ở `al_script.md` có đoạn mở đầu cuốn hút kiểu @alanimeofficial; "
        f"khi sang Stage 2 `script.md`, đặt `### [HOOK] {cover_img} | hook_kenburns | bgm=E:/Manga Recap/manga-recap/assets/bgm/dark_aminor_suspense.wav | bgm_vol=-16.5` (1-2 câu sắc lẹm <= 32 từ). KHÔNG đặt `[OUTRO]`."
        if is_first
        else (
            "- Đây là CHUNK CUỐI CÙNG KẾT BỘ TRUYỆN: KHÔNG đặt `[HOOK]`; nối mượt trực tiếp từ tóm tắt chunk trước. "
            "Cuối Stage 2 `script.md` BẮT BUỘC đặt `### [OUTRO] selected_panels/<khung_ket_dep>.png | outro_scroll` tổng kết số phận nhân vật + dư âm kiểu @alanimeofficial."
            if is_last
            else "- Đây là CHUNK GIỮA TRUYỆN: TUYỆT ĐỐI KHÔNG đặt `[HOOK]` và KHÔNG đặt `[OUTRO]`! Câu đầu tiên phải bắc cầu nhân quả nối tiếp mượt mà trực tiếp từ diễn biến cuối chunk trước."
        )
    )

    bridge_ctx = (
        f"Tóm tắt diễn biến ngay trước chunk này (`prev_summary`): \"{prev_summary}\""
        if prev_summary
        else "Đây là chunk mở màn đầu tiên của bộ truyện."
    )

    expected_covers = ", ".join(f"`<!-- COVER: ch_{c:03d} -->`" for c in range(ch_s, ch_e + 1))

    return f"""[SẢN XUẤT {title.upper()} ({vn_name}) — {cid.upper()}/{total_chunks:02d} (CHƯƠNG {ch_s} ĐẾN {ch_e})]
Thực hiện nghiêm túc quy trình TÁCH BIỆT 2 GIAI ĐOẠN bằng 2 skill trong `E:/Manga Recap` (Windows PowerShell 5.1: nối lệnh bằng `;`, KHÔNG dùng `&&`/`||`; TUYỆT ĐỐI KHÔNG dùng Gemini API key):
- Đọc nhanh `{AL_SKILL_DIR}/SKILL.md` và `{MR_SKILL_DIR}/SKILL.md` nếu cần tra cứu.
- Python venv bắt buộc: `{VENV_PY}`
- {bridge_ctx}
- Định hướng tối ưu trải nghiệm người xem (Accordion Pacing): {ux_guide}
- **Tận dụng tiến độ dở dang (nếu có):** Nếu trong `{chunk_dir}` đã có sẵn `stage1_al/al_script.md` (chạy `audit_al_script.py` đạt `PASSED 100%`) và/hoặc `script.md` + `selected_panels` từ lần gián đoạn trước, hãy kiểm tra nhanh và chạy tiếp ngay từ bước còn thiếu (ví dụ `script_to_storyboard.py` -> `render_recap.py`) để không tốn thời gian làm lại.
{hook_rule}

=== GIAI ĐOẠN 1: LÀM KỊCH BẢN RIÊNG BẰNG SKILL `al-anime-scriptwriter` ===
1. Chuẩn hoá trang ảnh chương {ch_s}..{ch_e} thành tờ đọc 2x2 Ultra-HD:
   `& "{VENV_PY}" "{AL_SKILL_DIR}/scripts/prepare_manga_pages.py" "{chapters_dir}" --chapters "{ch_s}-{ch_e}" -o "{chunk_dir}/stage1_al" --direction {direction}`
2. Dùng `read_file` xem ĐẦY ĐỦ các tờ `sheet_*.jpg` trong `{chunk_dir}/stage1_al/reading_sheets/` để nắm chính xác cốt truyện, lời thoại, luật/manh mối trên trang ảnh.
3. Viết `{chunk_dir}/stage1_al/story_ledger.md` phân hạng cảnh S (cao trào/lật kèo/luật đấu trí) / A (mắt xích nhân quả Must-Keep Details) / B (cảnh đệm cắt bỏ 100%) + biệt danh cà khịa nhân vật.
4. Viết kịch bản kể chuyện độc lập `{chunk_dir}/stage1_al/al_script.md` đúng văn phong hài hước, tỉnh bơ, liền mạch không chia tập/chương của `@alanimeofficial`:
   - Đặt đủ các thẻ ẩn đánh dấu chương trên dòng riêng: {expected_covers}
   - Câu ngắn gọn dễ thở (trung bình 17-25 từ/câu, không có câu nào quá 44 từ), giàu từ nối khẩu ngữ (`nên là`, `nhưng mà`, `thế là`, `hóa ra`, `ai ngờ đâu`, `tính ra`...), nói giảm YouTube-safe (`siro đỏ`, `đo đất`, `đăng xuất`...).
5. Chạy kiểm toán cứng (BẮT BUỘC đạt `PASSED 100%` / exit code 0 mới được qua Giai đoạn 2; nếu báo lỗi phải sửa `al_script.md` và chạy lại ngay):
   `& "{VENV_PY}" "{AL_SKILL_DIR}/scripts/audit_al_script.py" "{chunk_dir}/stage1_al/al_script.md" --ledger "{chunk_dir}/stage1_al/manga_ledger.json" --story-ledger "{chunk_dir}/stage1_al/story_ledger.md"`

=== GIAI ĐOẠN 2: ĐƯA KỊCH BẢN SANG SKILL EDIT `manga-recap` CẮT KHUNG & RENDER GPU ===
6. Chuyển kịch bản `al_script.md` đã duyệt sang `{chunk_dir}/panel_plan.json` và `{chunk_dir}/script.md`:
   - Khai báo header chuẩn ở đầu `script.md`:
     `project_name: {job_id}_{cid}`
     `watermark: Misha`
     `watermark_logo: E:/Manga Recap Projects/misha_branding/misha_tom_tat_logo.png`
     `thematic_backdrop: horror_fog`
     `tts_engine: vieneu`
     `tts_precision: fp32`
     `tts_temperature: 0.45`
     `tts_top_k: 10`
     `tts_top_p: 0.82`
     `tts_repetition_penalty: 1.15`
     `ref_audio: E:/Manga Recap/manga-recap/assets/voices/my_voice_profile.json`
     `tts_rate: -3%`
     `sentence_pause_sec: 0.28`
     `clause_pause_sec: 0.09`
     `pronounce: {pron_base}` (bổ sung thêm tên riêng mới xuất hiện trong chunk nếu có)
   - Nhớ gắn BGM cho cảnh đầu tiên (`### [SCENE 1] board_reset | bgm=E:/Manga Recap/manga-recap/assets/bgm/dark_aminor_suspense.wav | bgm_vol=-16.5`) và có thể đổi sang `eerie_ambient_pad.wav` ở cao trào.
   - Mỗi câu tách thành 2-3 khung liên tiếp bằng `>>` và `//`, MỖI VẾ `//` TUYỆT ĐỐI `<= 18 từ`, chọn đúng `(page, panel_index)` theo sát thứ tự trang truyện từ `ch_{ch_s:03d}` tới `ch_{ch_e:03d}` (nên quét nhanh số lượng panel trên trang bằng `extract_panels_from_page` để chọn `panel_index` chuẩn 100%).
7. Cắt khung & xóa chữ bóng thoại RapidOCR, sau đó dùng `read_file` soi mắt các tờ `_preview_sheet_*.jpg` xác nhận chuẩn khung & sạch chữ:
   `& "{VENV_PY}" "{MR_SKILL_DIR}/scripts/extract_selected_panels.py" "{chunk_dir}/panel_plan.json" -o "{chunk_dir}/selected_panels" {dir_flag}`
8. Biên dịch storyboard khóa cứng `<= 18 từ/khung` & 0 lỗi chia tập:
   `& "{VENV_PY}" "{MR_SKILL_DIR}/scripts/script_to_storyboard.py" "{chunk_dir}/script.md" -o "{chunk_dir}/storyboard.json" --strict --max-words 18`
9. Render video 1080p bằng GPU RTX 4060 CUDA (`VieNeu-TTS` + `h264_nvenc`) và dùng `read_file` kiểm tra `{out_qc}`:
   `& "{VENV_PY}" "{MR_SKILL_DIR}/scripts/render_recap.py" "{chunk_dir}/storyboard.json" -o "{out_mp4}" --qc-sheet "{out_qc}"`
10. Ghi checkpoint hoàn tất chunk vào `state.json` (lấy `duration_sec` thật của `{out_mp4}` và tóm tắt 2 câu cô đọng diễn biến cuối chunk để bắc cầu cho chunk kế tiếp):
    `& "{VENV_PY}" "{QUEUE_MGR}" chunk-done {job_id} {cid} --mp4 "{out_mp4}" --duration <SO_GIAY> --summary "<TOM_TAT_2_CAU_CUOI_CHUNK>"`
11. Gọi công cụ `finish` trả về JSON khớp schema yêu cầu."""


def build_publish_prompt(job: dict, full_mp4: str, qc_master: str) -> str:
    job_id = job["id"]
    title = job["title"]
    vn_name = job.get("vietnamese_name") or title
    ready_dir = f"E:/Manga Recap Projects/_automation/ready_to_publish/{job_id}"

    return f"""[ĐÓNG GÓI THUMBNAIL ĐỘC BẢN AI & UPLOAD HẸN LỊCH YOUTUBE (11:30 / 19:30) — {title.upper()} ({vn_name})]
Video full trọn bộ đã ghép xong tại: `{full_mp4}` (bảng QC: `{qc_master}`).
Thực hiện tuần tự các bước sau (PowerShell 5.1 dùng `;`, TUYỆT ĐỐI KHÔNG dùng Gemini API key):
1. Dùng `read_file` kiểm tra `{qc_master}` và đọc các tóm tắt cốt truyện của `{job_id}` trong `E:/Manga Recap Projects/_automation/state.json`.
2. Đóng vai Đạo diễn Hình ảnh YouTube: dựa trên nút thắt/biểu tượng gay cấn nhất của `{title}`, thiết kế 1 ý tưởng thumbnail 16:9 độc bản hút click (nhân vật trung tâm nổi bật có viền sáng nhẹ, tương phản cảm xúc mạnh với thế lực/bí ẩn cốt lõi của truyện, tràn viền 16:9, tối dần 30% đáy để đặt chữ, TUYỆT ĐỐI KHÔNG có chữ bên trong ảnh vẽ) và chốt 2 dòng chữ tiêu đề cực cuốn (`--line1`, `--line2`).
3. Gọi subagent `image-generator` vẽ bức ảnh `16:9` đó, copy file ảnh kết quả về `{ready_dir}/thumb_art_base.jpg`.
4. Đóng gói thumbnail chuẩn kênh Misha Tóm Tắt (gắn huy hiệu gấu Misha + nhãn `TÓM TẮT FULL XX PHÚT`) và sinh `metadata.json`:
   `& "{VENV_PY}" "E:/Manga Recap Projects/_automation/scripts/build_youtube_pack.py" {job_id} --video "{full_mp4}" --viral-base "{ready_dir}/thumb_art_base.jpg" --line1 "<DONG_1>" --line2 "<DONG_2>"`
5. Dùng `read_file` soi mắt `{ready_dir}/thumbnail.jpg` kiểm tra độ nét, bố cục và chữ không che mặt chính (nếu chưa ưng ý hãy chỉnh brief vẽ lại 1 lần).
6. Đánh dấu sẵn sàng xuất bản:
   `& "{VENV_PY}" "{QUEUE_MGR}" mark-ready {job_id} --video "{full_mp4}" --thumb "{ready_dir}/thumbnail.jpg" --metadata "{ready_dir}/metadata.json" --qc "{qc_master}"`
7. Upload và hẹn lịch tự động vào khung trống tiếp theo (`11:30` hoặc `19:30` — 2 clip/ngày) trên YouTube Studio qua CloakBrowser (dùng Python hệ thống `{SYS_PY}`):
   `& "{SYS_PY}" "E:/Manga Recap Projects/_automation/scripts/youtube_cloak_uploader.py" --upload {job_id}`
   Mở ảnh chụp màn hình mới nhất trong `E:/Manga Recap Projects/_automation/logs/` bằng `read_file` để xác nhận đã hẹn lịch thành công.
8. Sau khi đã hẹn lịch thành công trên YouTube (`status == scheduled`), giải phóng dữ liệu tạm trên ổ E (giữ lại video full MP4 và kịch bản):
   `& "{VENV_PY}" "{QUEUE_MGR}" cleanup-intermediates {job_id}`
9. Gọi công cụ `finish` trả về JSON kết quả theo schema."""


set_batch_lock(True)
completed_series = []

try:
    while True:
        set_batch_lock(True)
        nxt_proc = run_local([VENV_PY, QUEUE_MGR, "next", "--claim", "--batch-owner"])
        nxt = json.loads(nxt_proc.stdout)
        if not nxt.get("ok"):
            log(f"Hàng đợi đã hoàn tất toàn bộ: {nxt.get('message')}")
            break

        job = nxt["job"]
        job_id = job["id"]
        title = job["title"]
        chapters_dir = pathlib.Path(job["chapters_dir"])
        work_dir = pathlib.Path(job["work_dir"])
        cover_path = pathlib.Path(job["cover_image"])
        (work_dir / "output").mkdir(parents=True, exist_ok=True)

        phase(f"Bộ truyện: {title} ({job_id})")
        log(f"Bắt đầu xử lý bộ truyện: {title} ({job_id})")

        # Step A: Download chapters if not already cached
        cached_cnt = count_downloaded_chapters(chapters_dir)
        expected_total = int(job.get("total_chapters") or 0)
        if cached_cnt < max(1, expected_total):
            log(f"Đang tải các chương truyện {job_id} (hiện có {cached_cnt}/{expected_total})...")
            run_local([
                VENV_PY,
                f"{MR_SKILL_DIR}/scripts/fetch_series_chapters.py",
                job["seed_url"],
                "-o",
                str(chapters_dir),
                "--chapters",
                "all",
                "--delay",
                "1.1",
                "--img-workers",
                "6",
                "--no-sheets",
            ])

        actual_chapters = count_downloaded_chapters(chapters_dir)
        if actual_chapters <= 0:
            raise RuntimeError(f"Không tìm thấy chương truyện nào trong {chapters_dir} cho {job_id}!")
        ensure_cover_image(chapters_dir, cover_path)

        # Step B: Initialize chunks in state.json
        run_local([
            VENV_PY,
            QUEUE_MGR,
            "init-chunks",
            job_id,
            "--total-chapters",
            str(actual_chapters),
            "--chunk-size",
            str(job.get("chunk_size") or 5),
        ])

        state = load_json_utf8(STATE_PATH)
        chunks = state["jobs"][job_id]["chunks"]
        total_chunks = len(chunks)
        log(f"{job_id}: {actual_chapters} chương -> {total_chunks} chunks.")

        # Step C: Sequential chunk-by-chunk 2-skill production (maintains causal prev_summary + 0 GPU collision)
        prev_summary = ""
        for ck in chunks:
            cid = ck["chunk_id"]
            ck_mp4 = work_dir / "output" / f"{cid}.mp4"
            if ck.get("status") == "done" and ck_mp4.is_file() and ck_mp4.stat().st_size > 500_000:
                prev_summary = ck.get("summary") or prev_summary
                log(f"  [SKIP DONE] {job_id} {cid} ({ck.get('duration_sec')}s)")
                continue

            set_batch_lock(True)
            prompt = build_chunk_prompt(job, ck, total_chunks, prev_summary)
            role_title = f"{title} {cid} (Ch.{ck['chapter_start']}-{ck['chapter_end']})"

            last_err = None
            for attempt in range(1, 3):
                try:
                    res = await agent(
                        prompt=prompt,
                        schema=CHUNK_SCHEMA,
                        role=role_title if attempt == 1 else f"{role_title} [Retry]",
                        type_name="self",
                        workspace="inherit",
                    )
                    if not ck_mp4.is_file() or ck_mp4.stat().st_size < 400_000:
                        raise RuntimeError(f"Agent finished but {ck_mp4} missing or too small!")

                    # Ensure state.json has chunk marked done even if agent forgot CLI step
                    st_now = load_json_utf8(STATE_PATH)
                    ck_now = next((x for x in st_now["jobs"][job_id]["chunks"] if x["chunk_id"] == cid), {})
                    summ = (res.get("summary_2_sentences") or ck_now.get("summary") or "").strip()
                    dur = float(res.get("duration_sec") or ck_now.get("duration_sec") or 180.0)
                    if ck_now.get("status") != "done":
                        run_local([
                            VENV_PY, QUEUE_MGR, "chunk-done", job_id, cid,
                            "--mp4", str(ck_mp4), "--duration", str(dur), "--summary", summ,
                        ])

                    prev_summary = summ or prev_summary
                    cleanup_chunk_heavy_temps(work_dir / cid)
                    log(f"  [DONE] {job_id} {cid}: {dur:.1f}s | {prev_summary[:90]}...")
                    last_err = None
                    break
                except Exception as exc:
                    last_err = exc
                    log(f"  [WARN] {job_id} {cid} attempt {attempt} error: {exc}")

            if last_err is not None:
                raise RuntimeError(f"Chunk {job_id}/{cid} failed after 2 attempts: {last_err}")

        # Step D: Concatenate full-series MP4
        set_batch_lock(True)
        state = load_json_utf8(STATE_PATH)
        chunk_mp4s = [str(work_dir / "output" / f"{c['chunk_id']}.mp4") for c in state["jobs"][job_id]["chunks"]]
        full_mp4 = str(work_dir / "output" / f"{job_id}_full_misha.mp4")
        qc_master = str(work_dir / "output" / "qc_master.jpg")

        log(f"Đang nối liền mạch {len(chunk_mp4s)} chunk thành {full_mp4}...")
        run_local([
            VENV_PY,
            f"{MR_SKILL_DIR}/scripts/concat_arcs.py",
            *chunk_mp4s,
            "-o",
            full_mp4,
            "--qc-sheet",
            qc_master,
            "--max-third-drift",
            "0.35",
        ])

        # Step E: Bespoke AI Thumbnail + CloakBrowser YouTube Upload & Schedule + Intermediate Cleanup
        set_batch_lock(True)
        pub_prompt = build_publish_prompt(job, full_mp4, qc_master)
        pub_res = await agent(
            prompt=pub_prompt,
            schema=PUBLISH_SCHEMA,
            role=f"Publish & Thumbnail: {title}",
            type_name="self",
            workspace="inherit",
        )
        completed_series.append(pub_res)
        log(f"[SERIES COMPLETE] {title}: {json.dumps(pub_res, ensure_ascii=False)}")

finally:
    set_batch_lock(False)

print(json.dumps({"completed_series": completed_series}, ensure_ascii=False, indent=2))

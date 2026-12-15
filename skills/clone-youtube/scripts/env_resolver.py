"""Local environment & toolchain resolver for clone-youtube (v2.0).

Strictly 100% LOCAL & OFFLINE-CAPABLE:
  - Auto-discovers FFmpeg/FFprobe (with NVIDIA h264_nvenc check), yt-dlp, system Python,
    local Windows OCR (winocr), and the local rea-video CUDA virtual environment
    (VieNeu-TTS v3 Turbo, UVR MDX-Net 3-stem separator, RapidOCR).
  - Never uses external cloud VLM flags (--vlm or --env-file). Visual inspection is performed
    directly by the Agent via native Vision (read_file) on full-coverage contact sheets.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def clean_local_env() -> dict[str, str]:
    """Return a clean UTF-8 environment for local deterministic subprocesses."""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def find_executable(name: str, extra_paths: list[str] | None = None) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    for p in (extra_paths or []):
        if p and os.path.exists(p):
            return p
    return None


def resolve_toolchain() -> dict:
    home = Path.home()
    rea_venv_scripts = home / ".gemini" / "tools" / "rea-video" / ".venv" / "Scripts"
    manga_venv_scripts = Path(r"E:\Manga Recap\.venv\Scripts")

    sys_py = sys.executable
    rea_py = find_executable(
        "rea-venv-python",
        [str(rea_venv_scripts / "python.exe"), str(manga_venv_scripts / "python.exe")],
    )
    rea_cli = find_executable(
        "rea-video",
        [str(rea_venv_scripts / "rea-video.exe")],
    )
    yt_dlp = find_executable(
        "yt-dlp",
        [
            str(Path(sys_py).parent / "Scripts" / "yt-dlp.exe"),
            str(rea_venv_scripts / "yt-dlp.exe"),
        ],
    )
    ffmpeg = find_executable("ffmpeg", [r"C:\ffmpeg\bin\ffmpeg.exe"])
    ffprobe = find_executable("ffprobe", [r"C:\ffmpeg\bin\ffprobe.exe"])
    chrome = find_executable(
        "chrome",
        [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        ],
    )

    has_nvenc = False
    if ffmpeg:
        try:
            r = subprocess.run(
                [ffmpeg, "-hide_banner", "-encoders"],
                capture_output=True,
                text=True,
                timeout=8,
                env=clean_local_env(),
            )
            has_nvenc = "h264_nvenc" in (r.stdout or "")
        except Exception:
            has_nvenc = False

    def _probe_mods(py_exe: str | None, mods: list[str]) -> dict[str, bool]:
        if not py_exe or not os.path.exists(py_exe):
            return {m: False for m in mods}
        code = (
            "import json\n"
            f"mods = {mods!r}\n"
            "out = {}\n"
            "for m in mods:\n"
            "    try:\n"
            "        __import__(m)\n"
            "        out[m] = True\n"
            "    except Exception:\n"
            "        out[m] = False\n"
            "print(json.dumps(out))\n"
        )
        try:
            r = subprocess.run(
                [py_exe, "-c", code],
                capture_output=True,
                text=True,
                timeout=25,
                env=clean_local_env(),
            )
            if r.returncode == 0 and r.stdout.strip():
                return json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            pass
        return {m: False for m in mods}

    sys_mods = _probe_mods(
        sys_py,
        ["cv2", "PIL", "numpy", "scipy", "librosa", "faster_whisper", "playwright", "edge_tts", "winocr", "soundfile"],
    )
    rea_mods = _probe_mods(
        rea_py,
        ["rea_video", "torch", "vieneu", "rapidocr_onnxruntime", "sherpa_onnx"],
    )

    return {
        "system_python": sys_py,
        "rea_venv_python": rea_py,
        "rea_video_cli": rea_cli,
        "yt_dlp": yt_dlp,
        "ffmpeg": ffmpeg,
        "ffprobe": ffprobe,
        "browser_executable": chrome,
        "has_h264_nvenc": has_nvenc,
        "system_modules": sys_mods,
        "rea_venv_modules": rea_mods,
        "default_forensics_root": str(home / "Downloads" / "clone-youtube-forensics"),
        "global_skills_root": str(home / ".gemini" / "config" / "skills"),
    }


def assert_local_only_args(cmd_args: list[str]) -> None:
    """Block any attempt to pass external cloud VLM flags (--vlm or --env-file) to rea-video."""
    banned = {"--vlm", "--env-file"}
    for arg in cmd_args:
        for b in banned:
            if arg == b or arg.startswith(b + "="):
                raise PermissionError(
                    f"LOCAL-ONLY POLICY: Flag '{arg}' is prohibited. "
                    "Run rea-video in 100% local deterministic mode and use Agent Vision (read_file) for frame review."
                )


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspect local toolchain for clone-youtube.")
    ap.add_argument("--json", action="store_true", help="Print raw JSON output")
    args = ap.parse_args()
    info = resolve_toolchain()
    if args.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
        return
    print("=== clone-youtube v2.0 Local Toolchain ===")
    for k in ("system_python", "rea_venv_python", "rea_video_cli", "yt_dlp", "ffmpeg", "ffprobe", "browser_executable", "has_h264_nvenc"):
        print(f"  {k:20s}: {info[k]}")
    print("  system_modules      :", ", ".join(m for m, ok in info["system_modules"].items() if ok))
    print("  rea_venv_modules    :", ", ".join(m for m, ok in info["rea_venv_modules"].items() if ok))


if __name__ == "__main__":
    main()

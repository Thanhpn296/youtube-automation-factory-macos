#!/usr/bin/env python3
"""
Safely registers and enables all YouTube Automation Factory plugins & 24/7 cron sidecars
into ~/.gemini/config/config.json so they are immediately active when Antigravity starts.
Preserves all existing userSettings, other plugins, and other sidecars.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import urllib.parse


def to_file_uri(path_str: str) -> str:
    p = pathlib.Path(path_str).expanduser().resolve()
    return "file://" + urllib.parse.quote(str(p))


def main() -> None:
    home = pathlib.Path.home()
    factory_dir = pathlib.Path(os.environ.get("FACTORY_DIR", str(home / "YouTubeFactory"))).expanduser()
    misha_root = factory_dir / "misha-tom-tat"
    auto_dir = misha_root / "_automation"
    skills_dir = home / ".gemini" / "config" / "skills"
    venv_core_py = str(home / ".gemini" / "tools" / "rea-video" / ".venv" / "bin" / "python")
    venv_browser_py = str(home / ".gemini" / "tools" / "youtube-browser" / ".venv" / "bin" / "python")

    cfg_path = home / ".gemini" / "config" / "config.json"
    cfg_path.parent.mkdir(parents=True, exist_ok=True)

    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:
            backup = cfg_path.with_suffix(".json.bak")
            backup.write_text(cfg_path.read_text(encoding="utf-8", errors="ignore"), encoding="utf-8")
            data = {}
    else:
        data = {}

    plugins = data.setdefault("plugins", {})
    for pname in ("caibat-studio", "volamlanloc-studio", "vutudigital-studio"):
        entry = plugins.setdefault(pname, {})
        entry["enabled"] = True

    sidecars = data.setdefault("sidecars", {})

    sidecars["misha-daily-manga-producer"] = {
        "argumentValues": None,
        "enabled": True,
        "resolvedPermissions": {
            "accessGrants": [
                f"command({venv_core_py})",
                f"command({venv_browser_py})",
                "command(ffmpeg)",
                "command(ffprobe)",
                f"read_file({skills_dir})",
                f"read_file({misha_root})",
                f"write_file({misha_root})",
            ],
            "workspaceUris": [
                to_file_uri(str(misha_root)),
                to_file_uri(str(skills_dir)),
            ],
        },
        "schemaVersion": 1,
    }

    sidecars["misha-daily-youtube-publisher"] = {
        "argumentValues": None,
        "enabled": True,
        "resolvedPermissions": {
            "accessGrants": [
                f"command({venv_core_py})",
                f"command({venv_browser_py})",
                f"read_file({auto_dir})",
                f"write_file({auto_dir})",
            ],
            "workspaceUris": [
                to_file_uri(str(misha_root)),
            ],
        },
        "schemaVersion": 1,
    }

    sidecars["mac-agent-daily-healthcheck"] = {
        "argumentValues": None,
        "enabled": True,
        "resolvedPermissions": {
            "accessGrants": [
                f"command({venv_core_py})",
                "command(df)",
                f"read_file({auto_dir})",
            ],
            "workspaceUris": [
                to_file_uri(str(misha_root)),
            ],
        },
        "schemaVersion": 1,
    }

    tmp = cfg_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(cfg_path)
    print(f"[OK] Registered 3 plugins & 3 cron sidecars in {cfg_path}")


if __name__ == "__main__":
    main()

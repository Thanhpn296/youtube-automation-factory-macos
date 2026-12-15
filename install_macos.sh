#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# YouTube Multi-Channel Automation Factory Ã¢â‚¬â€ macOS Apple Silicon (M1..M6) Setup
# ==============================================================================
# Installs all 5 channel suites, shared video skills, Python virtualenvs
# (Apple Silicon MPS + CloakBrowser/Playwright), FFmpeg VideoToolbox, and
# Antigravity 24/7 sidecars on macOS.
#
# Usage:
#   chmod +x install_macos.sh
#   ./install_macos.sh
#   # Optional custom data root:
#   FACTORY_DIR="$HOME/YouTubeFactory" ./install_macos.sh
# ==============================================================================

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOME_DIR="$HOME"
GEMINI_CFG="$HOME_DIR/.gemini/config"
TOOLS_DIR="$HOME_DIR/.gemini/tools"
FACTORY_DIR="${FACTORY_DIR:-$HOME_DIR/YouTubeFactory}"
MISHA_ROOT="$FACTORY_DIR/misha-tom-tat"
AUTO_DIR="$MISHA_ROOT/_automation"

echo "================================================================"
echo "  YouTube Automation Factory Ã¢â‚¬â€ macOS Apple Silicon Installer"
echo "================================================================"
echo "  Repo dir    : $REPO_DIR"
echo "  Gemini cfg  : $GEMINI_CFG"
echo "  Factory dir : $FACTORY_DIR"
echo "  Arch        : $(uname -s) $(uname -m)"
echo "================================================================"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "[WARN] This installer is tuned for macOS (Darwin). Continuing anyway..."
fi

# 1. Check / install Homebrew dependencies
if ! command -v brew >/dev/null 2>&1; then
  echo "[ERROR] Homebrew is not installed. Install it first from https://brew.sh"
  exit 1
fi

echo "[1/7] Installing system packages via Homebrew (ffmpeg, python@3.11, node, tesseract)..."
brew install ffmpeg python@3.11 node tesseract || true

PY311="$(brew --prefix python@3.11)/bin/python3.11"
if [[ ! -x "$PY311" ]]; then
  PY311="$(command -v python3)"
fi
echo "      Using Python: $PY311 ($("$PY311" --version))"

# 2. Verify Apple Silicon VideoToolbox H.264 encoder
echo "[2/7] Verifying Apple Silicon FFmpeg h264_videotoolbox..."
if ffmpeg -y -loglevel error -f lavfi -i color=c=black:s=256x144:d=0.2 -c:v h264_videotoolbox -f null - 2>/dev/null; then
  echo "      OK: h264_videotoolbox hardware encoder is available!"
else
  echo "      WARN: h264_videotoolbox check failed; pipeline will fall back to libx264."
fi

# 3. Create core AI/Media virtualenv (~/.gemini/tools/rea-video/.venv)
echo "[3/7] Creating core AI/Media venv at $TOOLS_DIR/rea-video/.venv ..."
mkdir -p "$TOOLS_DIR/rea-video"
if [[ ! -d "$TOOLS_DIR/rea-video/.venv" ]]; then
  "$PY311" -m venv "$TOOLS_DIR/rea-video/.venv"
fi
"$TOOLS_DIR/rea-video/.venv/bin/pip" install --upgrade pip wheel setuptools
"$TOOLS_DIR/rea-video/.venv/bin/pip" install -r "$REPO_DIR/requirements-macos-core.txt"
"$TOOLS_DIR/rea-video/.venv/bin/python" -m playwright install chromium || true

# 4. Create browser/uploader virtualenv (~/.gemini/tools/youtube-browser/.venv)
echo "[4/7] Creating YouTube browser venv at $TOOLS_DIR/youtube-browser/.venv ..."
mkdir -p "$TOOLS_DIR/youtube-browser"
if [[ ! -d "$TOOLS_DIR/youtube-browser/.venv" ]]; then
  "$PY311" -m venv "$TOOLS_DIR/youtube-browser/.venv"
fi
"$TOOLS_DIR/youtube-browser/.venv/bin/pip" install --upgrade pip wheel setuptools
"$TOOLS_DIR/youtube-browser/.venv/bin/pip" install -r "$REPO_DIR/requirements-macos-browser.txt"
"$TOOLS_DIR/youtube-browser/.venv/bin/python" -m playwright install chromium || true

# 5. Install plugins & skills into ~/.gemini/config/
echo "[5/7] Installing plugins and skills into $GEMINI_CFG ..."
mkdir -p "$GEMINI_CFG/plugins" "$GEMINI_CFG/skills" "$GEMINI_CFG/sidecars"

for plugin_dir in "$REPO_DIR"/plugins/*; do
  [[ -d "$plugin_dir" ]] || continue
  name="$(basename "$plugin_dir")"
  echo "      + Plugin: $name"
  rm -rf "$GEMINI_CFG/plugins/$name"
  cp -R "$plugin_dir" "$GEMINI_CFG/plugins/$name"
done

for skill_dir in "$REPO_DIR"/skills/*; do
  [[ -d "$skill_dir" ]] || continue
  name="$(basename "$skill_dir")"
  echo "      + Skill : $name"
  rm -rf "$GEMINI_CFG/skills/$name"
  cp -R "$skill_dir" "$GEMINI_CFG/skills/$name"
done

# 6. Install Misha TÃƒÂ³m TÃ¡ÂºÂ¯t automation runtime folder
echo "[6/7] Setting up automation workspace at $MISHA_ROOT ..."
mkdir -p "$AUTO_DIR/scripts" "$AUTO_DIR/logs" "$AUTO_DIR/ready_to_publish" "$MISHA_ROOT/misha_branding"
cp -R "$REPO_DIR/automation/scripts/." "$AUTO_DIR/scripts/"
cp -R "$REPO_DIR/automation/branding/." "$MISHA_ROOT/misha_branding/"
cp "$REPO_DIR/automation/YOUTUBE_STUDIO_RUNBOOK.md" "$AUTO_DIR/YOUTUBE_STUDIO_RUNBOOK.md"

render_template() {
  local src="$1"
  local dst="$2"
  sed \
    -e "s|{{HOME}}|$HOME_DIR|g" \
    -e "s|{{FACTORY_DIR}}|$FACTORY_DIR|g" \
    "$src" > "$dst"
}

if [[ ! -f "$AUTO_DIR/queue.json" ]]; then
  render_template "$REPO_DIR/automation/queue.template.json" "$AUTO_DIR/queue.json"
  echo "      + Created $AUTO_DIR/queue.json"
else
  echo "      = Preserved existing $AUTO_DIR/queue.json"
fi

if [[ ! -f "$AUTO_DIR/state.json" ]]; then
  cp "$REPO_DIR/automation/state.template.json" "$AUTO_DIR/state.json"
  echo "      + Created $AUTO_DIR/state.json"
else
  echo "      = Preserved existing $AUTO_DIR/state.json"
fi

# 7. Install 24/7 Antigravity Sidecars (macOS templates rendered with real paths)
echo "[7/9] Installing Antigravity 24/7 sidecars into $GEMINI_CFG/sidecars ..."
for sc in misha-daily-manga-producer misha-daily-youtube-publisher mac-agent-daily-healthcheck; do
  mkdir -p "$GEMINI_CFG/sidecars/$sc"
  render_template \
    "$REPO_DIR/sidecars/$sc/sidecar.macos.template.json" \
    "$GEMINI_CFG/sidecars/$sc/sidecar.json"
  echo "      + Sidecar: $sc"
done

# 8. Auto-register & enable plugins + cron sidecars in ~/.gemini/config/config.json
echo "[8/9] Auto-enabling plugins and 24/7 cron sidecars in $GEMINI_CFG/config.json ..."
FACTORY_DIR="$FACTORY_DIR" "$PY311" "$REPO_DIR/tools/register_antigravity_config.py"

# 9. Apply Mac mini 24/7 Agent optimizations (LaunchAgent autostart, App Nap off, Spotlight exclude)
echo "[9/9] Applying Mac mini 24/7 autostart & optimization..."
chmod +x "$REPO_DIR/optimize_mac_agent_247.sh"
FACTORY_DIR="$FACTORY_DIR" "$REPO_DIR/optimize_mac_agent_247.sh"

echo ""
echo "================================================================"
echo "  INSTALLATION COMPLETE!"
echo "================================================================"
echo "Next steps (one-time manual setup on Mac mini M6):"
echo "  1. Enable 24/7 no-sleep & auto-restart after power loss (sudo):"
echo "     sudo pmset -a sleep 0 disksleep 0 displaysleep 10 womp 1 autorestart 1"
echo "  2. Sign in to YouTube Studio once via CloakBrowser:"
echo "     \"$TOOLS_DIR/youtube-browser/.venv/bin/python\" \"$AUTO_DIR/scripts/youtube_cloak_uploader.py\" --login"
echo "  3. Restart Antigravity â€” all 3 plugins, 8 skills, and 3 cron sidecars"
echo "     (08:00 healthcheck, 11:30 & 19:30 publisher, 17:30 producer) will be active immediately!"
echo "================================================================"

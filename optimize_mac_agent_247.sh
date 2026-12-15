#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Mac mini Apple Silicon (M1..M6) â€” 24/7 AI Agent Always-On Optimizer
# ==============================================================================
# 1. Disables App Nap so Antigravity & Python render/cron tasks never throttle.
# 2. Excludes ~/YouTubeFactory & ~/.gemini/tools from Spotlight indexing.
# 3. Installs a macOS LaunchAgent to auto-launch Antigravity on login/reboot.
# 4. Optionally configures macOS pmset always-on power policy (pass --apply-pmset).
# ==============================================================================

FACTORY_DIR="${FACTORY_DIR:-$HOME/YouTubeFactory}"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
PLIST_PATH="$LAUNCH_AGENTS_DIR/com.antigravity.autostart.plist"

echo "================================================================"
echo "  Mac mini 24/7 AI Agent Optimizer"
echo "================================================================"

# 1. Disable App Nap globally for background agent stability
echo "[1/4] Disabling macOS App Nap..."
defaults write NSGlobalDomain NSAppSleepDisabled -bool YES || true

# 2. Prevent Spotlight from indexing heavy render/cache folders
echo "[2/4] Excluding $FACTORY_DIR and $HOME/.gemini/tools from Spotlight..."
mkdir -p "$FACTORY_DIR" "$HOME/.gemini/tools"
touch "$FACTORY_DIR/.metadata_never_index" "$HOME/.gemini/tools/.metadata_never_index"

# 3. Install LaunchAgent so Antigravity auto-opens on Mac startup/login
echo "[3/4] Installing LaunchAgent to auto-open Antigravity on login..."
mkdir -p "$LAUNCH_AGENTS_DIR"
cat > "$PLIST_PATH" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.antigravity.autostart</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/open</string>
        <string>-a</string>
        <string>Antigravity</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
EOF

launchctl unload "$PLIST_PATH" 2>/dev/null || true
launchctl load "$PLIST_PATH" 2>/dev/null || true
echo "      + Installed $PLIST_PATH"

# 4. Power management (24/7 no sleep + auto-restart on power loss)
if [[ "${1:-}" == "--apply-pmset" ]]; then
  echo "[4/4] Applying 24/7 pmset power policy (requires sudo)..."
  sudo pmset -a sleep 0 disksleep 0 displaysleep 10 womp 1 autorestart 1
  echo "      + pmset 24/7 policy applied!"
else
  echo "[4/4] Skipping sudo pmset (run with --apply-pmset or execute manually):"
  echo "      sudo pmset -a sleep 0 disksleep 0 displaysleep 10 womp 1 autorestart 1"
fi

echo "================================================================"
echo "  DONE: Antigravity will auto-start on boot with all cron"
echo "  sidecars pre-enabled and App Nap / Spotlight overhead disabled."
echo "================================================================"

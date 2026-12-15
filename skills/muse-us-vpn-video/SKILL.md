---
name: muse-us-vpn-video
description: >-
  Automate opening a verified US VPN (SSH SOCKS5 tunnel or VeePN Chrome Extension with WebRTC leak
  protection), logging into Muse.ai (with persistent CloakBrowser stealth profiles, automatic 6-digit
  OTP retrieval, and multi-account failover), and controlling Muse.ai to generate, verify, and download
  real 3D AI motion videos (9:16, 16:9, or 4:5 MP4). Use whenever the user asks to connect US VPN,
  log into Muse.ai, control Muse to create AI videos, or run batch Muse video production ($0 API cost).
---

# Muse.ai US VPN Login & Real 3D Video Controller

This skill provides an end-to-end, `$0`-API-cost browser automation pipeline to route traffic through a verified **United States IP**, authenticate on **`https://muse.ai/`** without triggering bot/geo locks, and drive **Muse AI** to render & download genuine 3D motion `.mp4` videos.

## Quick Start Commands

Run the standalone controller [muse_vpn_video_cli.py](./scripts/muse_vpn_video_cli.py) directly:

### 1. Check US VPN + Verify Muse Login Only (Dry-Run)
```powershell
$env:PYTHONIOENCODING='utf-8'
python ".agents/skills/muse-us-vpn-video/scripts/muse_vpn_video_cli.py" `
  --vpn-mode auto `
  --ssh-host 162.243.170.113 `
  --ssh-key "path/to/us_vps_ssh_key" `
  --email "account@domain.com" `
  --login-only
```

### 2. Generate a Single Real 3D Video (9:16 Vertical `1080×1920`)
```powershell
$env:PYTHONIOENCODING='utf-8'
python ".agents/skills/muse-us-vpn-video/scripts/muse_vpn_video_cli.py" `
  --vpn-mode auto `
  --ssh-host 162.243.170.113 `
  --ssh-key "path/to/us_vps_ssh_key" `
  --email "account@domain.com" `
  --aspect "9:16" `
  --prompt "Create a 10-second vertical 9:16 luxury beauty commercial 3D video..." `
  --out "./output_videos/clip_0001.mp4"
```

### 3. Batch Production Mode (Prompt Queue + Multi-Account Pool + Auto-Cooldown)
```powershell
$env:PYTHONIOENCODING='utf-8'
python ".agents/skills/muse-us-vpn-video/scripts/muse_vpn_video_cli.py" `
  --vpn-mode auto `
  --pool-file "./accounts_pool.json" `
  --prompts-file ".agents/skills/muse-us-vpn-video/examples/prompts_batch_sample.json" `
  --out-dir "./output_videos" `
  --aspect "9:16"
```

---

## Standard Operating Procedure (5 Mandatory Rules)

Whenever you customize or invoke this workflow, enforce all 5 production rules:

1. **Verify `country == "US"` Before Touching `muse.ai`:**
   - Never navigate a Muse profile to `https://muse.ai/` before verifying `https://ipinfo.io/json` returns `"country": "US"` inside the browser context.
   - When using `--vpn-mode socks5` or `--proxy`, always write `Default/Preferences` WebRTC lock (`disable_non_proxied_udp`) and pass `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1` so DNS/WebRTC never leak the local non-US IP.
   - When no SOCKS5/SSH tunnel is provided, `--vpn-mode veepn` (or `auto`) loads the unpacked VeePN Chrome Extension (`majdfhpaihoncoakbjgbdhglocklcgno`), selects **United States (Oregon / Virginia)**, clicks Connect, and confirms `country == "US"`.

2. **One Persistent Stealth Profile Per Account:**
   - Store each account's Chromium user data in `profiles/<email_slug>` with a deterministic CloakBrowser hardware fingerprint seed (`.cloakbrowser-seed`, `10000..99999`).
   - Once logged in (`Connected`), reuse cookies across runs so OTP is only needed on first login.
   - If `body` contains `"Muse is disconnected"`, immediately mark the account `locked_disconnected` in `accounts_pool.json` and fail over to the next `active` account.

3. **Always Open a Fresh `Side chat` via Exact Y-Band Click:**
   - Long `Main chat` histories cause Muse to refuse similar prompts (`"Still blocked — no video created on this repeat"`) and bloat DOM memory.
   - Before starting a session (and every **10 videos**), click the `+` icon aligned in the same horizontal Y-band (`|cy - ny| < 16`) to the right of the leaf `'Side chats'` label (`br.left > nr.right + 35`).

4. **Filter Out Muse's Avatar `<video>` When Extracting Clips:**
   - Muse renders its animated character using `<video data-hatch-avatar-layer="true">` (`480×480`).
   - Always scan only `[data-hatch-video-wrapper="true"]` / `[data-testid="hatch-chat-attachment-presentation-video"]` where `!video.hasAttribute('data-hatch-avatar-layer')` and `duration >= 5.0`.
   - Download `blob:` video URLs inside the page via chunked `fetch(url) -> arrayBuffer() -> base64` so session cookies/blobs are preserved.

5. **Real Motion QC + FFmpeg Mastering + 24h Quota Handling:**
   - Verify decoded frames are neither static (`max_pair_diff >= 3.6`, `median_step >= 0.65`) nor abrupt jump-cuts, then master via `imageio-ffmpeg` to `H.264 High (yuv420p) 24fps + AAC 48kHz Stereo`.
   - Each Muse 31B account has a rolling cap of **~170–175 videos per 24h**. When Muse replies with `"24-hour video limit"`, sleep 15 minutes (or rotate to the next pool account) and open a fresh `Side chat` on retry.

---

## Bundled Resources

- **Executable CLI & Library:** [scripts/muse_vpn_video_cli.py](./scripts/muse_vpn_video_cli.py)
- **Sample Batch Prompts:** [examples/prompts_batch_sample.json](./examples/prompts_batch_sample.json)
- **Sample Account Pool:** [examples/accounts_pool_sample.json](./examples/accounts_pool_sample.json)
- **Deep Technical Reference & Troubleshooting:** [references/troubleshooting-and-architecture.md](./references/troubleshooting-and-architecture.md)

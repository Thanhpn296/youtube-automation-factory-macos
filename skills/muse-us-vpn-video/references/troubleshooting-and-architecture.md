# Architecture, DOM Quirks & Troubleshooting Reference

## 1. Python Dependencies

Install required packages once in your Python environment:

```powershell
pip install playwright cloakbrowser imageio-ffmpeg pillow numpy requests
playwright install chromium
```

- **`cloakbrowser`** *(recommended)*: Provides a C++-patched stealth Chromium binary (`--fingerprint=<seed>`, `--fingerprint-timezone`, `--fingerprint-locale`, humanized input). If `cloakbrowser` is not installed, `muse_vpn_video_cli.py` automatically falls back to standard Playwright Chromium.
- **`imageio-ffmpeg`**: Bundles a self-contained `ffmpeg` binary used for motion verification and `1080×1920` / `1920×1080` mastering without requiring system PATH setup.

---

## 2. US VPN Modes Explained

| Mode | Flag | How It Works | Best For |
| :--- | :--- | :--- | :--- |
| **SSH SOCKS5 Tunnel** | `--vpn-mode socks5 --ssh-host <IP> --ssh-key <KEY>` | Spawns `ssh -D 127.0.0.1:1091 -N` to your US VPS and routes Chromium through `socks5://127.0.0.1:1091` with strict DNS & WebRTC leak blocking. | Highest stability, 24/7 unattended batch rendering (`175+` clips/day/account). |
| **External Proxy** | `--vpn-mode proxy --proxy socks5://127.0.0.1:1080` | Uses any existing US SOCKS5 or HTTP proxy (e.g., WARP US proxy, residential US proxy). | Custom proxy managers or multi-IP setups. |
| **VeePN Extension** | `--vpn-mode veepn` | Loads unpacked Chrome Extension `majdfhpaihoncoakbjgbdhglocklcgno`, dismisses onboarding popups, selects **United States (Oregon / Virginia)**, and connects. | Zero-VPS local desktop setups. |
| **Auto** *(default)* | `--vpn-mode auto` | Uses `--proxy` if given, else SSH SOCKS5 if `--ssh-host` + `--ssh-key` exist, else falls back to VeePN Extension. | General plug-and-play usage. |

> **Why Oregon / NJ Instead of Certain Restricted States?**
> Some US state geo-buckets or non-US IPs restrict generative video on `muse.ai` / `meta.ai`. Routing via New Jersey (`162.243.170.113`) or VeePN **Oregon / Virginia** unlocks native `9:16` video generation reliably.

---

## 3. Supported Automatic 6-Digit OTP Providers

`muse_vpn_video_cli.py` automatically polls new emails (`id > last_msg_id` every 3 seconds for up to 60s) from:

1. **`tempmail.id.vn`**: Pass `email|https://tempmail.id.vn/guest/inbox/<uuid>` or set `"mailbox_url"` in `accounts_pool.json`. Reads guest inbox + `srcdoc` iframe body.
2. **`fastboy.ai` / `thanhmkt.cloud`**: Queries `https://fastboy.ai/api/muse-mcp/fastboy-inbox?email=<email>`.
3. **`tuan89.site`**: Queries `https://tuan89.site/api/temp-mail/inbox?email=<email>`.
4. **`tinyhost.shop`** *(any custom domain hosted on tinyhost)*: Queries `https://tinyhost.shop/api/email/<domain>/<user>/?page=1&limit=10`.
5. **Interactive / Manual Fallback**: If the domain is Gmail/Outlook or custom without an API, pass `--manual-otp` (or enter the 6-digit code in the browser/terminal within 90s) — once logged in, the persistent profile saves the session permanently.

---

## 4. Critical Muse.ai DOM Mechanics

### 4.1 Why Narrow Sidebar Selectors Miss the `Side chats` `+` Button
In Muse's web UI, the left chat-list column is ~`145px` wide. Walking up the DOM looking for a container `>= 150px` jumps to the outer wrapper and clicks the `...` button next to `Search` instead of `+` next to `Side chats`.
**Solution implemented in `_muse_open_fresh_side_chat(page)`:**
1. Find the leaf element whose trimmed text is `'Side chats'` (`nr = lbl.getBoundingClientRect()`).
2. Filter clickable elements (`button, [role="button"], a, svg`) within the **exact horizontal Y-band** (`Math.abs(centerY - labelCenterY) < 16` and `br.left > nr.right + 35`).
3. Click the rightmost match via `page.mouse.click(x, y)`.

### 4.2 Side Chat Input Box Placeholder
- In `Main chat`, placeholder text is `"Message Muse"`.
- In `Side chats`, placeholder text is `"Message"`.
`find_chat_box(page)` matches `'textarea[placeholder*="Message" i]'`, `'input[placeholder*="Message" i]'`, `'[contenteditable="true"]'`, and `'[role="textbox"]'` so both work seamlessly.

### 4.3 Fast Prompt Injection
Long cinematic video prompts (600–1,200 chars) are slow and error-prone with character-by-character `type()`. Use `page.keyboard.insert_text(prompt)` (or `page._original.keyboard_insert_text` under CloakBrowser humanizer) followed by `Enter`.

### 4.4 Distinguishing Generated Videos from Muse's Avatar
- **Ignore:** `<video data-hatch-avatar-layer="true">` (Muse's 480×480 animated avatar).
- **Capture:** `<video>` inside `[data-hatch-video-wrapper="true"]` or `[data-testid="hatch-chat-attachment-presentation-video"]` where `duration >= 5.0` and `src` was not in `seen_srcs` prior to sending the prompt.

---

## 5. Common Failure Modes & Fixes

| Symptom | Root Cause | Built-In Fix |
| :--- | :--- | :--- |
| `"Video generation isn't available in your country"` | Browser opened `muse.ai` before VPN connected, or WebRTC leaked local IP. | Enforce `ipinfo.io/json` (`country == "US"`) + WebRTC `disable_non_proxied_udp` before navigating to `muse.ai`. |
| `"Still blocked — no video created on this repeat"` | Prompt was re-sent inside a polluted `Main chat` thread after hitting a cap. | Open a brand-new `Side chat` before retrying; sort blocked item after the next fresh item. |
| `"24-hour video limit"` | Account hit ~170–175 videos in rolling 24h window. | Rotate to next `active` account in `accounts_pool.json` or sleep 15m until rolling window / `00:00 PST` (`15:00` UTC+7) resets. |
| `"Muse is disconnected"` | Account locked by platform abuse filter. | Auto-marked `locked_disconnected` in pool; never retried. Keep a 2s natural pause between clips. |
| Downloaded MP4 has abrupt scene cut | Model stitched two shots instead of one continuous camera move. | Motion QC (`spike_ratio` check) automatically rejects jump-cuts and re-prompts with a fresh camera variation salt. |

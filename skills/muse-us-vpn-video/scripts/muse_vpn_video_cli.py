#!/usr/bin/env python3
"""
MUSE.AI US VPN LOGIN & REAL 3D VIDEO CONTROLLER (`muse_vpn_video_cli.py`)
=========================================================================
Standalone automation engine & CLI for:
  1. Opening & verifying a United States VPN route:
     - SSH SOCKS5 Tunnel (`ssh -D 127.0.0.1:<port> -N root@<us_vps>`) + WebRTC leak shield
     - External US SOCKS5/HTTP Proxy (`--proxy socks5://127.0.0.1:1080`)
     - VeePN Chrome Extension (`majdfhpaihoncoakbjgbdhglocklcgno` -> US Oregon / Virginia)
  2. Launching persistent per-account CloakBrowser C++ stealth profiles (or Playwright Chromium).
  3. Authenticating on `https://muse.ai/` with automatic 6-digit OTP retrieval
     (`tempmail.id.vn`, `fastboy.ai`, `thanhmkt.cloud`, `tuan89.site`, `tinyhost.shop`, or manual OTP).
  4. Opening clean `Side chats` (exact Y-band `+` click), pasting video prompts, handling confirmations
     and 24h quota cooldowns, extracting real 3D `<video>` attachments (excluding Muse's avatar),
     verifying smooth single-shot motion, and mastering `9:16` / `16:9` / `4:5` H.264 MP4s via FFmpeg.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import http.cookiejar
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)


def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


# ==============================================================================
# 1. US VPN / SSH SOCKS5 TUNNEL & VEEPN EXTENSION CONTROLLERS
# ==============================================================================
class USVpnTunnelManager:
    """Manages local SSH SOCKS5 dynamic port-forwarding tunnels to a US VPS."""

    def __init__(self, ssh_host: str, ssh_key: str, ssh_user: str = "root", ports: list[int] | None = None) -> None:
        self.ssh_host = ssh_host.strip()
        self.ssh_key = ssh_key.strip()
        self.ssh_user = ssh_user.strip() or "root"
        self.ports = ports or [1091]
        self._procs: dict[int, subprocess.Popen] = {}

    @staticmethod
    def is_port_open(port: int) -> bool:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.5):
                return True
        except OSError:
            return False

    def ensure_active(self, force_restart: bool = False) -> int:
        if force_restart:
            self.close()
            time.sleep(0.8)

        for p in self.ports:
            if not self.is_port_open(p):
                log(f"[US VPN] Opening SSH SOCKS5 tunnel ({self.ssh_host} -> 127.0.0.1:{p})...")
                cmd = [
                    "ssh",
                    "-D", f"127.0.0.1:{p}",
                    "-N",
                    "-o", "ExitOnForwardFailure=yes",
                    "-o", "StrictHostKeyChecking=no",
                    "-o", "ServerAliveInterval=20",
                    "-o", "ServerAliveCountMax=3",
                ]
                if self.ssh_key:
                    cmd.extend(["-i", self.ssh_key])
                cmd.append(f"{self.ssh_user}@{self.ssh_host}")
                self._procs[p] = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        for p in self.ports:
            for _ in range(25):
                if self.is_port_open(p):
                    break
                time.sleep(0.35)
            if not self.is_port_open(p):
                raise RuntimeError(f"Failed to bind local SSH SOCKS5 port 127.0.0.1:{p}")

        return self.ports[0]

    def close(self) -> None:
        for pr in self._procs.values():
            try:
                pr.terminate()
            except Exception:
                pass
        self._procs.clear()


def resolve_veepn_extension_path(custom_path: str = "") -> Path | None:
    if custom_path:
        cp = Path(custom_path)
        if (cp / "manifest.json").exists():
            return cp
        if cp.exists():
            sub = sorted([d for d in cp.iterdir() if d.is_dir() and (d / "manifest.json").exists()])
            if sub:
                return sub[-1]

    local_app = Path(os.environ.get("LOCALAPPDATA", ""))
    chrome_ud = local_app / "Google/Chrome/User Data"
    if chrome_ud.exists():
        for prof in sorted(chrome_ud.glob("*")):
            ext_root = prof / "Extensions/majdfhpaihoncoakbjgbdhglocklcgno"
            if ext_root.exists():
                vers = sorted([d for d in ext_root.iterdir() if d.is_dir() and (d / "manifest.json").exists()])
                if vers:
                    return vers[-1]
    return None


def ensure_veepn_us_connected(ctx) -> tuple[bool, dict]:
    """Connects unpacked VeePN Chrome Extension to United States (Oregon / Virginia) and verifies US IP."""
    vpn_page = ctx.new_page()
    try:
        for attempt in range(3):
            vpn_page.goto(
                "chrome-extension://majdfhpaihoncoakbjgbdhglocklcgno/src/popup/popup.html",
                wait_until="domcontentloaded",
                timeout=15000,
            )
            try:
                vpn_page.locator("button").first.wait_for(state="visible", timeout=10000)
            except Exception:
                vpn_page.reload(wait_until="domcontentloaded")

            for _ in range(8):
                vpn_page.wait_for_timeout(700)
                if (
                    vpn_page.locator("button.connect-button").count() > 0
                    and vpn_page.locator("button.premium-banner-2-session__skip").count() == 0
                    and vpn_page.locator("button.trial-modal__close").count() == 0
                ):
                    break
                for sel in [
                    "button.trial-modal__close",
                    "button.premium-banner-2-session__skip",
                    "button.pricing-step__action--free",
                    "button.premium-step__btn",
                    "button.free-step__btn",
                    'button:text-is("Start")',
                    'button:text-is("Continue")',
                    'button:has-text("Continue without")',
                    'button:has-text("continue limited")',
                ]:
                    loc = vpn_page.locator(sel)
                    if loc.count() > 0 and loc.first.is_visible():
                        try:
                            loc.first.evaluate("e => e.click()")
                            vpn_page.wait_for_timeout(1000)
                            break
                        except Exception:
                            pass

            loc_btn = vpn_page.locator("button.connect-region__location")
            if loc_btn.count() > 0:
                cur_loc_txt = loc_btn.first.inner_text()
                if "Oregon" not in cur_loc_txt and "Virginia" not in cur_loc_txt:
                    loc_btn.first.evaluate("e => e.click()")
                    vpn_page.wait_for_timeout(1200)
                    us_el = vpn_page.get_by_text("United States", exact=False)
                    if us_el.count() > 0:
                        us_el.first.evaluate("e => e.click()")
                        vpn_page.wait_for_timeout(900)
                        for sub_name in ["Oregon", "Virginia"]:
                            sub = vpn_page.get_by_text(sub_name, exact=False)
                            if sub.count() > 0:
                                sub.first.evaluate("e => e.click()")
                                vpn_page.wait_for_timeout(1200)
                                break

            conn_btn = vpn_page.locator("button.connect-button")
            if conn_btn.count() > 0:
                cls = conn_btn.first.get_attribute("class") or ""
                if "disconnected" in cls:
                    log(f"[VEEPN US] Connecting to United States... (attempt {attempt + 1})")
                    conn_btn.first.evaluate("e => e.click()")
                    vpn_page.wait_for_timeout(7000)
                elif attempt > 0:
                    conn_btn.first.evaluate("e => e.click()")
                    vpn_page.wait_for_timeout(2000)
                    conn_btn.first.evaluate("e => e.click()")
                    vpn_page.wait_for_timeout(7000)

            ok_us, info = verify_browser_us_ip(ctx)
            if ok_us:
                vpn_page.close()
                return True, info
        vpn_page.close()
        return False, {}
    except Exception as e:
        log(f"[VEEPN ERROR] {e}")
        try:
            vpn_page.close()
        except Exception:
            pass
        return False, {}


def verify_browser_us_ip(ctx) -> tuple[bool, dict]:
    """Verifies inside the Playwright browser context that outbound IP resolves to `country == 'US'`."""
    chk_pg = ctx.new_page()
    try:
        chk_pg.goto("https://ipinfo.io/json", wait_until="domcontentloaded", timeout=20000)
        chk_pg.wait_for_timeout(800)
        info = json.loads(chk_pg.locator("body").inner_text())
        ok = info.get("country") == "US"
        log(f"[IP CHECK] IP={info.get('ip')} | {info.get('city')}, {info.get('region')}, {info.get('country')} -> US={ok}")
        return ok, info
    except Exception as e:
        log(f"[IP CHECK WARN] {e}")
        return False, {}
    finally:
        try:
            chk_pg.close()
        except Exception:
            pass


# ==============================================================================
# 2. STEALTH BROWSER CONTEXT + WEBRTC SHIELD
# ==============================================================================
def write_webrtc_safe_preferences(prof_dir: Path) -> None:
    pref_path = prof_dir / "Default" / "Preferences"
    pref_path.parent.mkdir(parents=True, exist_ok=True)
    prefs = {}
    if pref_path.exists():
        try:
            prefs = json.loads(pref_path.read_text(encoding="utf-8"))
        except Exception:
            prefs = {}
    prefs["webrtc"] = {
        "ip_handling_policy": "disable_non_proxied_udp",
        "multiple_routes_enabled": False,
        "nonproxied_udp_enabled": False,
    }
    prefs.setdefault("intl", {})["accept_languages"] = "en-US,en"
    prefs.setdefault("profile", {}).setdefault("default_content_setting_values", {})["popups"] = 1
    pref_path.write_text(json.dumps(prefs, ensure_ascii=False), encoding="utf-8")


def get_or_create_profile_seed(prof_dir: Path) -> int:
    prof_dir.mkdir(parents=True, exist_ok=True)
    seed_file = prof_dir / ".cloakbrowser-seed"
    if seed_file.exists():
        try:
            txt = seed_file.read_text(encoding="ascii").strip()
            if txt.isdigit() and 10000 <= int(txt) <= 99999:
                return int(txt)
        except Exception:
            pass
    digest = int(hashlib.sha256(prof_dir.name.encode("utf-8")).hexdigest()[:8], 16)
    seed = 10000 + (digest % 90000)
    seed_file.write_text(f"{seed}\n", encoding="ascii")
    return seed


def launch_stealth_browser(
    p,
    profile_dir: Path,
    proxy_server: str = "",
    veepn_ext_dir: Path | None = None,
    headless: bool = False,
    timezone_id: str = "America/New_York",
):
    """Launches CloakBrowser C++ stealth persistent context (or standard Chromium if unavailable)."""
    write_webrtc_safe_preferences(profile_dir)
    seed = get_or_create_profile_seed(profile_dir)

    extra_args = [
        "--disable-blink-features=AutomationControlled",
        "--lang=en-US",
        "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
        "--enforce-webrtc-ip-permission-check",
    ]
    if proxy_server:
        extra_args.append("--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1")
    elif veepn_ext_dir and veepn_ext_dir.exists():
        ext_s = str(veepn_ext_dir)
        extra_args.extend([
            f"--disable-extensions-except={ext_s}",
            f"--load-extension={ext_s}",
        ])

    kwargs: dict = {
        "headless": headless,
        "viewport": {"width": 1366, "height": 900},
    }
    if proxy_server:
        kwargs["proxy"] = {"server": proxy_server}

    cloak_bin = None
    try:
        from cloakbrowser import build_args, ensure_binary
        from cloakbrowser.config import IGNORE_DEFAULT_ARGS

        cloak_bin = ensure_binary()
        if cloak_bin and Path(cloak_bin).exists():
            kwargs["executable_path"] = str(cloak_bin)
            kwargs["args"] = build_args(
                stealth_args=True,
                extra_args=[f"--fingerprint={seed}"] + extra_args,
                timezone=timezone_id,
                locale="en-US",
                headless=headless,
                start_maximized=False,
            )
            kwargs["ignore_default_args"] = IGNORE_DEFAULT_ARGS
    except Exception:
        cloak_bin = None

    if not cloak_bin:
        kwargs["args"] = extra_args
        kwargs["locale"] = "en-US"
        kwargs["timezone_id"] = timezone_id

    ctx = p.chromium.launch_persistent_context(user_data_dir=str(profile_dir), **kwargs)

    if cloak_bin:
        try:
            from cloakbrowser.human import patch_context
            from cloakbrowser.human.config import resolve_config

            patch_context(ctx, resolve_config("default", None))
        except Exception:
            pass

    return ctx


# ==============================================================================
# 3. AUTOMATIC 6-DIGIT OTP RETRIEVAL & MUSE.AI LOGIN
# ==============================================================================
def _extract_otp_from_text(subject: str = "", body: str = "", html_body: str = "") -> str | None:
    combined = f"{subject}\n{body}"
    m1 = re.search(r"(?:code|mã|otp|コード)[^\d]{0,25}(?<![#\d])(\d{6})(?!\d)", combined, re.I)
    if m1:
        return m1.group(1)
    m2 = re.search(r"(?<![#\d])(\d{6})(?!\d)", str(subject))
    if m2:
        return m2.group(1)
    plain_html = re.sub(r"<style[\s\S]*?</style>|<script[\s\S]*?</script>", " ", str(html_body), flags=re.I)
    plain_html = html.unescape(re.sub(r"<[^>]+>", " ", plain_html))
    m3 = re.search(
        r"(?:Login code|confirmation code|verification code|code is|Use code|mã xác nhận)[^\d]{0,30}(?<![#\d])(\d{6})(?!\d)",
        plain_html,
        re.I,
    )
    if m3:
        return m3.group(1)
    m4 = re.search(r"(?<![#\d\-/])(\d{6})(?![\d\-/])", plain_html)
    return m4.group(1) if m4 else None


def _read_tempmail_id_vn(mailbox_url: str) -> list[dict]:
    try:
        cj = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        opener.addheaders = [("User-Agent", "Mozilla/5.0"), ("Referer", mailbox_url)]
        raw = opener.open(mailbox_url, timeout=15).read().decode("utf-8", errors="replace")
        out: list[dict] = []
        seen: set[str] = set()
        for tr in re.findall(r"<tr[\s\S]*?</tr>", raw):
            m_id = re.search(r"/guest/message/([0-9a-f\-]{20,})", tr, re.I)
            if not m_id or m_id.group(1) in seen:
                continue
            uuid_s = m_id.group(1)
            seen.add(uuid_s)
            hex_clean = re.sub(r"[^0-9a-f]", "", uuid_s.lower())
            num_id = int(hex_clean[:12], 16) if len(hex_clean) >= 12 else len(out) + 1
            plain_tr = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tr))).strip()
            otp_val = _extract_otp_from_text(subject=plain_tr)
            if not otp_val and len(out) < 2:
                try:
                    mraw = opener.open(f"https://tempmail.id.vn/guest/message/{uuid_s}", timeout=12).read().decode("utf-8", errors="replace")
                    m_src = re.search(r'srcdoc="([\s\S]*?)"\s*(?:sandbox|class|style|>)', mraw)
                    inner = html.unescape(m_src.group(1)) if m_src else mraw
                    otp_val = _extract_otp_from_text(subject=plain_tr, html_body=inner)
                except Exception:
                    pass
            out.append({"id": num_id, "otp_code": otp_val})
        return out
    except Exception:
        return []


def fetch_otp_inbox(email: str, mailbox_url: str = "") -> list[dict]:
    clean = email.strip().lower()
    if "|" in clean:
        clean, mailbox_url = [p.strip() for p in clean.split("|", 1)]
    if "tempmail.id.vn/guest/inbox/" in mailbox_url:
        return _read_tempmail_id_vn(mailbox_url)
    if "@" not in clean:
        return []
    user, domain = clean.split("@", 1)

    if domain in ("fastboy.ai", "thanhmkt.cloud") or domain.endswith(".fastboy.ai") or domain.endswith(".thanhmkt.cloud"):
        try:
            url = f"https://fastboy.ai/api/muse-mcp/fastboy-inbox?email={urllib.parse.quote(clean)}"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=12) as r:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
                return data.get("messages", []) if data.get("success") else []
        except Exception:
            return []

    if domain.endswith("tuan89.site") or domain.endswith("shoptoolgiare.com"):
        try:
            url = f"https://tuan89.site/api/temp-mail/inbox?email={urllib.parse.quote(clean)}"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=12) as r:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
                return data.get("messages", []) if data.get("success") else []
        except Exception:
            return []

    try:
        tiny_url = f"https://tinyhost.shop/api/email/{urllib.parse.quote(domain)}/{urllib.parse.quote(user)}/?page=1&limit=10&include_total=true"
        with urllib.request.urlopen(urllib.request.Request(tiny_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="replace"))
            return [
                {
                    "id": int(e.get("id") or 0),
                    "otp_code": _extract_otp_from_text(e.get("subject", ""), e.get("body", ""), e.get("html_body", "")),
                }
                for e in (data.get("emails") or [])
            ]
    except Exception:
        return []


def wait_for_otp(email: str, mailbox_url: str = "", min_id: int = 0, timeout_sec: int = 60) -> str | None:
    deadline = time.time() + timeout_sec
    fallback = None
    while time.time() < deadline:
        for m in fetch_otp_inbox(email, mailbox_url=mailbox_url):
            otp = m.get("otp_code")
            mid = int(m.get("id") or 0)
            if otp:
                if fallback is None:
                    fallback = str(otp)
                if mid > min_id:
                    log(f"[OTP RECEIVED] {email} -> {otp}")
                    return str(otp)
        time.sleep(3.0)
    return fallback if min_id == 0 else None


def find_chat_box(page):
    for sel in [
        'textarea[placeholder*="Message" i]',
        'textarea[placeholder*="Nhắn tin" i]',
        'input[placeholder*="Message" i]',
        '[contenteditable="true"]',
        '[role="textbox"]',
        "textarea",
    ]:
        loc = page.locator(sel)
        if loc.count() > 0 and loc.last.is_visible():
            return loc.last
    return None


def login_muse_account(
    page,
    email: str,
    mailbox_url: str = "",
    manual_otp: str = "",
) -> tuple[bool, str]:
    """Logs into `https://muse.ai/` and returns `(ok, status_reason)`."""
    clean_email = email.split("|", 1)[0].strip().lower()
    page.goto("https://muse.ai/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(5000)

    body_txt = page.locator("body").inner_text()
    if "Muse is disconnected" in body_txt or "disconnected Muse to protect" in body_txt:
        return False, "locked_disconnected"
    if find_chat_box(page) is not None or ("Connected" in body_txt and "Log in" not in body_txt):
        return True, "already_logged_in"

    last_msg_id = max([int(m.get("id") or 0) for m in fetch_otp_inbox(clean_email, mailbox_url)], default=0)

    login_btn = page.locator('button:has-text("Log in"), a:has-text("Log in"), [role="button"]:has-text("Log in")')
    for k in range(login_btn.count()):
        if login_btn.nth(k).is_visible():
            try:
                login_btn.nth(k).click(timeout=5000)
                page.wait_for_timeout(4500)
                break
            except Exception:
                pass

    ctx = page.context
    target_pg = page
    for p_cand in [px for px in ctx.pages if "chrome-extension://" not in px.url]:
        if "auth.meta.com" in p_cand.url or "meta.com" in p_cand.url:
            target_pg = p_cand
            break

    saved_acc = target_pg.locator('text="Meta Account"')
    if saved_acc.count() > 0 and saved_acc.first.is_visible():
        saved_acc.first.click()
        target_pg.wait_for_timeout(5000)
        body_txt = page.locator("body").inner_text()
        if "Muse is disconnected" in body_txt:
            return False, "locked_disconnected"
        if find_chat_box(page) is not None or ("Connected" in body_txt and "Log in" not in body_txt):
            return True, "logged_in_saved_session"

    for opt_lbl in ["Continue with email", "Use mobile number or email", "Log in with email"]:
        opt_loc = target_pg.get_by_text(opt_lbl, exact=False)
        for j in range(opt_loc.count()):
            if opt_loc.nth(j).is_visible():
                try:
                    opt_loc.nth(j).click(timeout=3500)
                    target_pg.wait_for_timeout(2500)
                    break
                except Exception:
                    pass

    email_inp = target_pg.locator(
        'input[type="email"], input[name="email"], input[placeholder*="email" i], '
        'input:not([type="checkbox"]):not([type="radio"]):not([type="hidden"])'
    )
    vis_emails = [email_inp.nth(i) for i in range(email_inp.count()) if email_inp.nth(i).is_visible()]
    if vis_emails:
        last_msg_id = max([int(m.get("id") or 0) for m in fetch_otp_inbox(clean_email, mailbox_url)], default=last_msg_id)
        vis_emails[0].click()
        target_pg.keyboard.press("Control+A")
        target_pg.keyboard.press("Backspace")
        vis_emails[0].fill(clean_email)
        target_pg.wait_for_timeout(450)
        btn = target_pg.locator(
            'button:has-text("Continue"):not([disabled]), button:has-text("Next"):not([disabled]), '
            '[role="button"]:has-text("Continue"), button[type="submit"]'
        )
        if btn.count() > 0 and btn.first.is_visible():
            try:
                btn.first.click(timeout=4000)
            except Exception:
                target_pg.keyboard.press("Enter")
        else:
            target_pg.keyboard.press("Enter")
        target_pg.wait_for_timeout(5500)

    if "checkpoint" in target_pg.url.lower():
        return False, "checkpoint_required"

    body_txt = target_pg.locator("body").inner_text()
    if any(k in body_txt.lower() for k in ["code", "mã", "confirm", "otp", "6-digit", "email"]) and find_chat_box(page) is None:
        otp_code = manual_otp.strip() or wait_for_otp(clean_email, mailbox_url=mailbox_url, min_id=last_msg_id, timeout_sec=60)
        if not otp_code:
            log("[OTP] Waiting up to 45s for manual OTP entry in browser window...")
            for _ in range(15):
                page.wait_for_timeout(3000)
                if find_chat_box(page) is not None:
                    return True, "logged_in_manual_browser_otp"
            return False, "otp_timeout"

        inps_all = target_pg.locator('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"])')
        vis_otp = [inps_all.nth(k) for k in range(inps_all.count()) if inps_all.nth(k).is_visible()]
        if len(vis_otp) >= 6:
            for idx_d, ch in enumerate(otp_code[:6]):
                vis_otp[idx_d].fill(ch)
        elif vis_otp:
            vis_otp[0].click()
            vis_otp[0].fill(otp_code)
        elif inps_all.count() > 0:
            inps_all.first.fill(otp_code, force=True)
        target_pg.wait_for_timeout(1200)

        for b_lbl in ["Confirm", "Next", "Continue"]:
            next_btn = target_pg.locator(f'button:has-text("{b_lbl}"):not([disabled]), [role="button"]:has-text("{b_lbl}")')
            if next_btn.count() > 0 and next_btn.first.is_visible():
                try:
                    next_btn.first.click(force=True, timeout=3500)
                    break
                except Exception:
                    pass
        else:
            target_pg.keyboard.press("Enter")
        target_pg.wait_for_timeout(7500)

    for _ in range(3):
        for px in [p_it for p_it in ctx.pages if "chrome-extension://" not in p_it.url]:
            for c_lbl in ["Continue as", "Allow", "Continue", "Skip", "Got it"]:
                c_loc = px.locator(f'button:has-text("{c_lbl}"), [role="button"]:has-text("{c_lbl}")')
                for j in range(c_loc.count()):
                    if c_loc.nth(j).is_visible():
                        txt_b = (c_loc.nth(j).inner_text() or "").strip()
                        if any(sw in txt_b for sw in ["Facebook", "Instagram", "without", "Join waitlist"]):
                            continue
                        try:
                            c_loc.nth(j).click(timeout=3000)
                            px.wait_for_timeout(3000)
                            break
                        except Exception:
                            pass

    if "muse.ai" not in page.url:
        page.goto("https://muse.ai/", wait_until="domcontentloaded", timeout=45000)
        page.wait_for_timeout(4500)

    body_txt = page.locator("body").inner_text()
    if "Muse is disconnected" in body_txt or "disconnected Muse to protect" in body_txt:
        return False, "locked_disconnected"
    if find_chat_box(page) is not None or ("Connected" in body_txt and "Log in" not in body_txt):
        return True, "logged_in_via_otp"
    return False, f"login_incomplete: {body_txt[:100]}"


# ==============================================================================
# 4. MUSE.AI SIDE-CHAT CONTROLLER, VIDEO EXTRACTION & FFMPEG MASTERING
# ==============================================================================
def open_fresh_side_chat(page) -> bool:
    """Clicks the exact `+` button aligned with `'Side chats'` in the Y-band (`|cy - ny| < 16`)."""
    try:
        has_side_label = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('*')).some(
                el => el.children.length === 0 && (el.textContent || '').trim() === 'Side chats'
            );
        }""")
        if not has_side_label:
            chats_btn = page.locator('button:has-text("Chats"), [aria-label*="Chats" i]')
            if chats_btn.count() > 0 and chats_btn.first.is_visible():
                chats_btn.first.click(timeout=3500)
                page.wait_for_timeout(1200)

        plus_coords = page.evaluate("""() => {
            const leaves = Array.from(document.querySelectorAll('*')).filter(
                el => el.children.length === 0 && (el.textContent || '').trim() === 'Side chats'
            );
            for (const lbl of leaves) {
                const nr = lbl.getBoundingClientRect();
                if (nr.width <= 0 || nr.height <= 0) continue;
                const ny = nr.top + nr.height / 2;
                const cands = Array.from(document.querySelectorAll('button, [role="button"], a, svg'))
                    .map(el => el.getBoundingClientRect())
                    .filter(br => br.width > 0 && br.height > 0
                        && Math.abs((br.top + br.height / 2) - ny) < 16
                        && br.left > nr.right + 35
                        && br.left < nr.left + 260)
                    .sort((a, b) => b.left - a.left);
                if (cands.length > 0) {
                    const b = cands[0];
                    return {x: b.left + b.width / 2, y: b.top + b.height / 2};
                }
            }
            return null;
        }""")
        if plus_coords:
            page.mouse.click(plus_coords["x"], plus_coords["y"])
            page.wait_for_timeout(2200)
            return True
    except Exception:
        pass
    return False


def fast_paste_and_send(page, box, prompt_text: str) -> None:
    box.click()
    page.wait_for_timeout(160)
    orig = getattr(page, "_original", None)
    kb_press = orig.keyboard_press if orig is not None else page.keyboard.press
    kb_insert = orig.keyboard_insert_text if orig is not None else page.keyboard.insert_text
    kb_press("Control+A")
    page.wait_for_timeout(50)
    kb_press("Backspace")
    page.wait_for_timeout(70)
    kb_insert(prompt_text)
    page.wait_for_timeout(220)
    kb_press("Enter")


def scan_muse_chat_videos(page) -> list[dict]:
    """Scrolls chat pane and extracts real video attachments, excluding `data-hatch-avatar-layer`."""
    try:
        return page.evaluate("""() => {
            document.querySelectorAll('*').forEach(el => {
                const r = el.getBoundingClientRect();
                if (el.scrollHeight > el.clientHeight + 40 && el.clientWidth > 260 && r.x < 920) {
                    el.scrollTop = el.scrollHeight;
                }
            });
            const wrappers = Array.from(document.querySelectorAll(
                '[data-hatch-video-wrapper="true"], [data-testid="hatch-chat-attachment-presentation-video"]'
            ));
            const out = [];
            const seenKeys = new Set();
            for (const w of wrappers) {
                const btn = w.matches('[data-hatch-video-wrapper="true"]') ? w : w.querySelector('[data-hatch-video-wrapper="true"]');
                const label = (btn && btn.getAttribute('aria-label')) || '';
                const v = w.querySelector('video');
                if (!v || v.hasAttribute('data-hatch-avatar-layer')) continue;
                const src = v.currentSrc || v.src || '';
                const vw = v.videoWidth || 0;
                const vh = v.videoHeight || 0;
                const dur = v.duration || 0;
                const key = label || src;
                if (!src || !key || seenKeys.has(key)) continue;
                seenKeys.add(key);
                out.push({key, label, src, w: vw, h: vh, dur});
            }
            return out;
        }""")
    except Exception:
        return []


def download_video_bytes(page, video_url: str) -> bytes:
    if not video_url.startswith("blob:"):
        try:
            req = urllib.request.Request(video_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                if len(data) > 200_000:
                    return data
        except Exception:
            pass
    try:
        b64 = page.evaluate("""async (u) => {
            const r = await fetch(u);
            const b = await r.arrayBuffer();
            const bytes = new Uint8Array(b);
            let bin = '';
            for (let i = 0; i < bytes.length; i += 0x8000) {
                bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
            }
            return btoa(bin);
        }""", video_url)
        if b64:
            return base64.b64decode(b64)
    except Exception:
        pass
    return b""


def verify_and_master_video(
    raw_bytes: bytes,
    out_mp4: Path,
    aspect: str = "9:16",
    check_motion: bool = True,
) -> tuple[bool, str, dict]:
    """Verifies non-static real motion and masters MP4 to `1080x1920` (9:16), `1920x1080` (16:9), `1080x1350` (4:5), or `raw`."""
    if len(raw_bytes) < 150_000:
        return False, f"raw_too_small_{len(raw_bytes)}", {}

    if aspect == "raw":
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        out_mp4.write_bytes(raw_bytes)
        return True, "ok_raw", {"size_mb": round(len(raw_bytes) / (1024 * 1024), 2)}

    import imageio_ffmpeg
    import numpy as np
    from PIL import Image

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    tmp_root = Path(tempfile.mkdtemp(prefix="muse_qc_"))
    raw_tmp = tmp_root / "raw.mp4"
    norm_tmp = tmp_root / "norm.mp4"
    frames_dir = tmp_root / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    try:
        raw_tmp.write_bytes(raw_bytes)
        pr = subprocess.run([ffmpeg_exe, "-i", str(raw_tmp), "-f", "null", "-"], capture_output=True, text=True, errors="replace")
        m_dur = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", pr.stderr)
        dur = (int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))) if m_dur else 0.0
        if dur < 4.5:
            return False, f"duration_too_short_{dur:.2f}s", {}

        if check_motion:
            subprocess.run(
                [ffmpeg_exe, "-y", "-i", str(raw_tmp), "-vf", "fps=2,scale=180:320", "-q:v", "5", str(frames_dir / "f_%03d.jpg")],
                capture_output=True,
            )
            fpaths = sorted(frames_dir.glob("f_*.jpg"))
            if len(fpaths) >= 8:
                grays = [np.asarray(Image.open(fp).convert("L"), dtype=np.float32) for fp in fpaths]
                step_diffs = [float(np.mean(np.abs(grays[i + 1] - grays[i]))) for i in range(len(grays) - 1)]
                median_step = float(np.median(step_diffs))
                max_step = float(np.max(step_diffs))
                spike_ratio = max_step / max(0.15, median_step)
                max_pair = max(
                    float(np.mean(np.abs(grays[-1] - grays[0]))),
                    float(np.mean(np.abs(grays[len(grays) // 2] - grays[0]))),
                    max_step,
                )
                if max_pair < 3.2 or median_step < 0.55:
                    return False, f"static_frozen_rejected_max_{max_pair:.2f}", {}
                if (max_step >= 18.0 and spike_ratio >= 3.6) or (max_step >= 25.0 and spike_ratio >= 3.1):
                    return False, f"jump_cut_rejected_max_{max_step:.1f}_spike_{spike_ratio:.1f}", {}

        res_map = {"9:16": (1080, 1920), "16:9": (1920, 1080), "4:5": (1080, 1350)}
        tw, th = res_map.get(aspect, (1080, 1920))
        vf_chain = (
            f"scale={tw}:{th}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={tw}:{th},unsharp=3:3:0.25:3:3:0.0,fps=24,setsar=1,format=yuv420p"
        )
        has_audio = "Audio:" in pr.stderr
        cmd = [ffmpeg_exe, "-y", "-i", str(raw_tmp)]
        if not has_audio:
            cmd.extend(["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-shortest"])
        cmd.extend([
            "-vf", vf_chain,
            "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
            "-preset", "fast", "-crf", "19",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
            "-movflags", "+faststart",
            str(norm_tmp),
        ])
        subprocess.run(cmd, capture_output=True)
        if not norm_tmp.exists() or norm_tmp.stat().st_size < 180_000:
            return False, "ffmpeg_master_failed", {}

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(norm_tmp), str(out_mp4))
        return True, "ok", {
            "width": tw,
            "height": th,
            "duration": round(dur, 2),
            "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        }
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


def generate_muse_video(
    page,
    prompt_text: str,
    out_mp4: Path,
    aspect: str = "9:16",
    timeout_sec: int = 180,
    check_motion: bool = True,
) -> tuple[bool, str, dict]:
    """Sends a video prompt inside the active Muse chat, waits for `<video>`, downloads, and masters it."""
    box = find_chat_box(page)
    if box is None:
        return False, "chat_box_missing", {}

    before_vids = scan_muse_chat_videos(page)
    seen_keys = {v["key"] for v in before_vids}
    seen_srcs = {v["src"] for v in before_vids}

    fast_paste_and_send(page, box, prompt_text)
    t0 = time.time()
    confirmed_once = False
    polls = max(12, int(timeout_sec / 2.5))

    for _ in range(polls):
        page.wait_for_timeout(2500)
        elapsed = time.time() - t0
        try:
            full_body = page.locator("body").inner_text()
        except Exception:
            full_body = ""
        tail_low = full_body[-1200:].lower()

        if "muse is disconnected" in tail_low or "disconnected muse to protect" in tail_low:
            return False, "locked_disconnected", {}
        if "video generation isn't available in your country" in tail_low or "lasting restriction" in tail_low:
            return False, "country_restricted", {}

        is_working = any(w in full_body for w in ["Creating video", "is working", "Building 3D", "Generating"])
        if not is_working and elapsed >= 10.0:
            if any(
                q in tail_low
                for q in [
                    "24-hour video limit",
                    "video limit hasn't reset",
                    "24 hour video limit",
                    "daily video limit",
                    "no video was created",
                    "no video created",
                    "still blocked",
                    "limit is still in effect",
                ]
            ):
                return False, "muse_24h_video_limit", {}
            if elapsed >= 14.0 and any(
                q in tail_low for q in ["reached your limit", "weekly limit reached", "quota exhausted", "too many requests"]
            ):
                return False, "muse_quota_wait", {}

            if not confirmed_once and elapsed >= 12.0 and any(
                w in tail_low for w in ["would you like", "shall i", "want me to", "confirm before creating"]
            ):
                confirmed_once = True
                c_box = find_chat_box(page)
                if c_box is not None:
                    fast_paste_and_send(page, c_box, f"Yes, generate the {aspect} video clip right now (not a still image).")
                    t0 = time.time()
                    continue

        cur_vids = scan_muse_chat_videos(page)
        new_v = [
            v for v in cur_vids
            if (v["key"] not in seen_keys and v["src"] not in seen_srcs) and v["dur"] >= 4.5
        ]
        if new_v and elapsed >= 8.0:
            page.wait_for_timeout(1200)
            cur_vids = scan_muse_chat_videos(page)
            cand = [
                v for v in cur_vids
                if (v["key"] not in seen_keys and v["src"] not in seen_srcs) and v["dur"] >= 4.5
            ]
            chosen = cand[-1] if cand else new_v[-1]
            raw_bytes = download_video_bytes(page, chosen["src"])
            return verify_and_master_video(raw_bytes, out_mp4, aspect=aspect, check_motion=check_motion)

    return False, "muse_timeout", {}


# ==============================================================================
# 5. CLI ENTRYPOINT (SINGLE CLIP, LOGIN CHECK, OR BATCH PRODUCTION)
# ==============================================================================
def load_pool(pool_path: Path | None, single_email: str = "") -> list[dict]:
    if pool_path and pool_path.exists():
        data = json.loads(pool_path.read_text(encoding="utf-8"))
        accs = [a for a in data.get("accounts", []) if a.get("status", "active") in ("active", "daily_quota_done")]
        if single_email:
            accs = [a for a in accs if a.get("email", "").lower() == single_email.lower()]
        if accs:
            return accs
    if single_email:
        clean_e, mb = (single_email.split("|", 1) + [""])[:2]
        slug = re.sub(r"[^a-z0-9_.-]", "_", clean_e.split("@")[0].lower())
        return [{"email": clean_e.strip(), "mailbox_url": mb.strip(), "profile_dir": f"profiles/{slug}", "status": "active"}]
    raise ValueError("Provide either `--email <email>` or `--pool-file <accounts_pool.json>`.")


def save_pool_status(pool_path: Path | None, email: str, status: str, note: str = "", inc_video: int = 0) -> None:
    if not pool_path or not pool_path.exists():
        return
    try:
        data = json.loads(pool_path.read_text(encoding="utf-8"))
        for a in data.get("accounts", []):
            if a.get("email", "").lower() == email.lower():
                a["status"] = status
                if note:
                    a["note"] = note
                a["total_videos"] = int(a.get("total_videos", 0)) + inc_video
                a["last_used_at"] = datetime.now().isoformat()
                break
        data["updated_at"] = datetime.now().isoformat()
        pool_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def load_jobs(args) -> list[dict]:
    if args.prompt:
        out_p = Path(args.out) if args.out else Path(args.out_dir) / "muse_video_0001.mp4"
        return [{"id": "0001", "prompt": args.prompt, "out": out_p}]
    if args.prompts_file:
        pf = Path(args.prompts_file)
        raw = json.loads(pf.read_text(encoding="utf-8"))
        jobs = []
        for idx, item in enumerate(raw, start=1):
            if isinstance(item, str):
                jobs.append({"id": f"{idx:04d}", "prompt": item, "out": Path(args.out_dir) / f"muse_video_{idx:04d}.mp4"})
            else:
                jid = str(item.get("id") or f"{idx:04d}")
                fn = item.get("filename") or f"muse_video_{jid}.mp4"
                jobs.append({"id": jid, "prompt": item["prompt"], "out": Path(args.out_dir) / fn})
        return jobs
    return []


def main() -> int:
    ap = argparse.ArgumentParser(description="Muse.ai US VPN Login & Real 3D Video Controller")
    ap.add_argument("--vpn-mode", choices=["auto", "socks5", "proxy", "veepn"], default="auto")
    ap.add_argument("--ssh-host", default="", help="US VPS IP/hostname for SSH SOCKS5 tunnel")
    ap.add_argument("--ssh-user", default="root", help="SSH username for US VPS (default: root)")
    ap.add_argument("--ssh-key", default="", help="Path to SSH private key for US VPS")
    ap.add_argument("--socks-port", type=int, default=1091, help="Local SOCKS5 port for SSH tunnel")
    ap.add_argument("--proxy", default="", help="Explicit US proxy URL, e.g. socks5://127.0.0.1:1080")
    ap.add_argument("--veepn-path", default="", help="Optional path to unpacked VeePN extension directory")

    ap.add_argument("--email", default="", help="Muse account email (or email|mailbox_url)")
    ap.add_argument("--pool-file", default="", help="Path to accounts_pool.json for multi-account failover")
    ap.add_argument("--profiles-dir", default="./muse_profiles", help="Base directory for persistent browser profiles")
    ap.add_argument("--manual-otp", default="", help="Optional 6-digit OTP code if already received")
    ap.add_argument("--login-only", action="store_true", help="Verify US VPN + Muse login and exit")

    ap.add_argument("--prompt", default="", help="Single video generation prompt")
    ap.add_argument("--prompts-file", default="", help="JSON list of prompts/jobs for batch mode")
    ap.add_argument("--out", default="", help="Output MP4 file path for single prompt mode")
    ap.add_argument("--out-dir", default="./output_videos", help="Output directory for batch mode")
    ap.add_argument("--aspect", choices=["9:16", "16:9", "4:5", "raw"], default="9:16")
    ap.add_argument("--no-motion-qc", action="store_true", help="Skip motion/jump-cut verification")
    ap.add_argument("--headless", action="store_true", help="Run browser headless (headed false recommended)")
    args = ap.parse_args()

    pool_path = Path(args.pool_file) if args.pool_file else None
    base_profiles = Path(args.profiles_dir).resolve()
    base_profiles.mkdir(parents=True, exist_ok=True)
    accounts = load_pool(pool_path, single_email=args.email)
    jobs = [] if args.login_only else load_jobs(args)
    if not args.login_only and not jobs:
        ap.error("Specify `--login-only`, `--prompt '...'`, or `--prompts-file <path.json>`.")

    tunnel_mgr: USVpnTunnelManager | None = None
    proxy_server = ""
    use_veepn = False

    if args.vpn_mode == "proxy" or (args.vpn_mode == "auto" and args.proxy):
        proxy_server = args.proxy.strip()
    elif args.vpn_mode == "socks5" or (args.vpn_mode == "auto" and args.ssh_host):
        tunnel_mgr = USVpnTunnelManager(args.ssh_host, args.ssh_key, args.ssh_user, ports=[args.socks_port])
        port = tunnel_mgr.ensure_active()
        proxy_server = f"socks5://127.0.0.1:{port}"
    else:
        use_veepn = True

    veepn_dir = resolve_veepn_extension_path(args.veepn_path) if use_veepn else None
    if use_veepn and not veepn_dir:
        raise RuntimeError("VeePN extension not found locally; pass `--ssh-host`, `--proxy`, or `--veepn-path`.")

    cooldown_until: dict[str, float] = {}
    retry_counts: dict[str, int] = {}

    try:
        while True:
            pending_jobs = [j for j in jobs if not j["out"].exists() or j["out"].stat().st_size < 180_000]
            if not args.login_only and not pending_jobs:
                log("🎉 ALL REQUESTED MUSE VIDEOS COMPLETED!")
                return 0

            now = time.time()
            ready_accs = [a for a in accounts if a.get("status") != "locked_disconnected" and cooldown_until.get(a["email"], 0) <= now]
            if not ready_accs:
                wake_in = max(15.0, min(cooldown_until.values(), default=now + 900) - now)
                log(f"[COOLDOWN STANDBY] Waiting {wake_in / 60:.1f} min for Muse 24h video quota reset...")
                time.sleep(min(wake_in, 60.0))
                continue

            for acc in ready_accs:
                email = acc["email"]
                rel_prof = acc.get("profile_dir") or f"profiles/{email.split('@')[0]}"
                prof_dir = (pool_path.parent / rel_prof) if (pool_path and (pool_path.parent / rel_prof).exists()) else (base_profiles / Path(rel_prof).name)

                if tunnel_mgr:
                    tunnel_mgr.ensure_active()

                with sync_playwright() as p:
                    ctx = launch_stealth_browser(
                        p,
                        profile_dir=prof_dir,
                        proxy_server=proxy_server,
                        veepn_ext_dir=veepn_dir,
                        headless=args.headless,
                    )
                    try:
                        if use_veepn:
                            ok_us, _ = ensure_veepn_us_connected(ctx)
                        else:
                            ok_us, _ = verify_browser_us_ip(ctx)

                        if not ok_us:
                            log(f"[ABORT SAFETY] US IP verification failed for {email} — refusing to open muse.ai without US IP!")
                            if tunnel_mgr:
                                tunnel_mgr.ensure_active(force_restart=True)
                            continue

                        page = ctx.pages[0] if ctx.pages else ctx.new_page()
                        ok_login, reason = login_muse_account(
                            page,
                            email=email,
                            mailbox_url=acc.get("mailbox_url", ""),
                            manual_otp=args.manual_otp,
                        )
                        log(f"[MUSE LOGIN] {email} -> ok={ok_login} ({reason})")
                        if reason == "locked_disconnected":
                            acc["status"] = "locked_disconnected"
                            save_pool_status(pool_path, email, "locked_disconnected", note="Muse is disconnected")
                            continue
                        if not ok_login:
                            cooldown_until[email] = time.time() + 300
                            continue

                        open_fresh_side_chat(page)
                        if args.login_only:
                            log("✅ US VPN + Muse.ai Login + Fresh Side Chat verified successfully!")
                            return 0

                        session_created = 0
                        while True:
                            pending_jobs = [j for j in jobs if not j["out"].exists() or j["out"].stat().st_size < 180_000]
                            if not pending_jobs:
                                return 0
                            if session_created > 0 and session_created % 10 == 0:
                                open_fresh_side_chat(page)

                            job = pending_jobs[0]
                            salt = retry_counts.get(job["id"], 0)
                            prompt_use = job["prompt"] if salt == 0 else f"{job['prompt']} (Take variation #{salt + 1}, single continuous 3D camera movement.)"
                            log(f"🚀 [MUSE SEND #{job['id']}] ({email}) -> {job['out'].name}")

                            ok_v, v_reason, meta = generate_muse_video(
                                page,
                                prompt_text=prompt_use,
                                out_mp4=job["out"],
                                aspect=args.aspect,
                                check_motion=(not args.no_motion_qc),
                            )
                            if ok_v:
                                session_created += 1
                                save_pool_status(pool_path, email, "active", note="OK (Muse Video)", inc_video=1)
                                log(f"  ✅ [DONE #{job['id']}] {job['out']} ({meta})")
                                page.wait_for_timeout(2000)
                                continue

                            if v_reason == "locked_disconnected":
                                acc["status"] = "locked_disconnected"
                                save_pool_status(pool_path, email, "locked_disconnected", note="Muse is disconnected")
                                break
                            if v_reason == "muse_24h_video_limit":
                                log(f"⏳ [24H CAP] {email} reached ~175 videos/24h -> cooling down 15m / rotating account...")
                                cooldown_until[email] = time.time() + 900
                                break
                            if v_reason in ("muse_quota_wait", "country_restricted"):
                                cooldown_until[email] = time.time() + 600
                                break

                            retry_counts[job["id"]] = salt + 1
                            log(f"  ♻️ [RETRY #{job['id']}] Reason: {v_reason} -> opening fresh Side chat...")
                            open_fresh_side_chat(page)
                            if retry_counts[job["id"]] >= 4:
                                log(f"  ⚠️ Skipping #{job['id']} after 4 retries ({v_reason}).")
                                jobs = [j for j in jobs if j["id"] != job["id"]]
                                break
                    finally:
                        try:
                            ctx.close()
                        except Exception:
                            pass
    finally:
        if tunnel_mgr:
            tunnel_mgr.close()


if __name__ == "__main__":
    raise SystemExit(main())

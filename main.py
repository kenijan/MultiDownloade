#!/usr/bin/env python3

# ╔══════════════════════════════════════════════════════════╗
#  Universal Downloader  v3.3  —  main.py                  ║
#  youtube · instagram · telegram · tiktok                 ║
#  twitter/x · facebook · 1000+ sites                      ║
#  pycolorx by kenijan — github.com/kenijan                ║
# ╚══════════════════════════════════════════════════════════╝

import os
import re
import asyncio
import platform
import json
from datetime import datetime
from pycolorx import Color
from dotenv import load_dotenv

try:
    from telethon import TelegramClient
    TELETHON_AVAILABLE = True
except ImportError:
    TELETHON_AVAILABLE = False

load_dotenv()

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS    = os.path.join(BASE_DIR, "downloads")
HISTORY_FILE = os.path.join(DOWNLOADS, "history.log")
os.makedirs(DOWNLOADS, exist_ok=True)

API_ID   = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")


# ══════════════════════════════════════════════════════════
#  OS DETECTION
# ══════════════════════════════════════════════════════════

def detect_os() -> str:
    if os.path.exists("/data/data/com.termux") or \
       "com.termux" in os.environ.get("PREFIX", ""):
        return "termux"
    s = platform.system().lower()
    if s == "windows": return "windows"
    if s == "darwin":  return "macos"
    try:
        with open("/etc/os-release") as f:
            c = f.read().lower()
        if "alpine" in c: return "alpine"
        if "kali"   in c: return "kali"
        if "ubuntu" in c: return "ubuntu"
        if "debian" in c: return "debian"
        if "arch"   in c: return "arch"
    except FileNotFoundError:
        pass
    return "linux"

CURRENT_OS = detect_os()

OS_LABELS = {
    "termux": "Termux",  "alpine": "Alpine (Acode)",
    "kali":   "Kali",    "ubuntu": "Ubuntu",
    "debian": "Debian",  "arch":   "Arch Linux",
    "macos":  "macOS",   "windows":"Windows",
    "linux":  "Linux",
}

def has_cmd(cmd: str) -> bool:
    return os.system(f"command -v {cmd} > /dev/null 2>&1") == 0


# ══════════════════════════════════════════════════════════
#  UI HELPERS
# ══════════════════════════════════════════════════════════

def banner():
    print(Color.gradient("  ╔══════════════════════════════════════════════╗",(0,200,255),(100,0,255)))
    print(Color.gradient("  ║     UNIVERSAL MEDIA DOWNLOADER  v3.3        ║",(0,200,255),(100,0,255)))
    print(Color.gradient("  ║  YouTube · Instagram · Telegram · TikTok   ║",(0,200,255),(100,0,255)))
    print(Color.gradient("  ║  Twitter · Facebook · 1000+ via yt-dlp     ║",(0,200,255),(100,0,255)))
    print(Color.gradient("  ╚══════════════════════════════════════════════╝",(0,200,255),(100,0,255)))
    print()
    print(Color.info(f"  OS: {Color.bold(OS_LABELS.get(CURRENT_OS, CURRENT_OS))}"))
    print()

def ok(msg):      print(Color.success(f"  [✔] {msg}"))
def warn(msg):    print(Color.yellow(f"  [!] {msg}"))
def err(msg):     print(Color.error(f"  [✘] {msg}"))
def info(msg):    print(Color.info(f"  [→] {msg}"))
def divider():    print(Color.cyan("  " + "─" * 50))

def section(title: str):
    pad = "─" * max(0, 46 - len(title))
    print()
    print(Color.gradient(f"  ┌─ {title} {pad}", (255,50,200),(80,0,255)))
    print()

def prompt(msg: str, default: str = None) -> str:
    hint  = f" [{default}]" if default else ""
    label = Color.yellow(f"  {msg}{hint} : ")
    val   = input(label).strip()
    return val if val else (default or "")

def confirm(msg: str) -> bool:
    return (prompt(f"{msg} [y/N]", "n") or "n").lower() == "y"


# ══════════════════════════════════════════════════════════
#  URL PLATFORM DETECTOR
# ══════════════════════════════════════════════════════════

PLATFORM_PATTERNS = {
    "youtube":    [r"youtube\.com", r"youtu\.be"],
    "instagram":  [r"instagram\.com"],
    "telegram":   [r"t\.me", r"telegram\.me"],
    "tiktok":     [r"tiktok\.com", r"vm\.tiktok\.com"],
    "twitter":    [r"twitter\.com", r"x\.com"],
    "facebook":   [r"facebook\.com", r"fb\.com", r"fb\.watch"],
    "reddit":     [r"reddit\.com", r"redd\.it"],
    "vimeo":      [r"vimeo\.com"],
    "soundcloud": [r"soundcloud\.com"],
}

PLATFORM_LABELS = {
    "youtube":    "YouTube",     "instagram": "Instagram",
    "telegram":   "Telegram",    "tiktok":    "TikTok",
    "twitter":    "Twitter/X",   "facebook":  "Facebook",
    "reddit":     "Reddit",      "vimeo":     "Vimeo",
    "soundcloud": "SoundCloud",  "generic":   "Site",
}

def detect_platform(url: str) -> str:
    low = url.lower()
    for plat, pats in PLATFORM_PATTERNS.items():
        for p in pats:
            if re.search(p, low):
                return plat
    return "generic"

def clean_url(url: str) -> str:
    """Remove tracking params from URL."""
    return re.split(r"\?utm_|&utm_|&igsh=", url)[0]


# ══════════════════════════════════════════════════════════
#  DOWNLOAD HISTORY
# ══════════════════════════════════════════════════════════

def log_history(url: str, platform_name: str, status: str, fmt: str = ""):
    entry = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "platform": platform_name, "url": url,
        "format": fmt, "status": status,
    }
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def show_history():
    section("Download History")
    if not os.path.exists(HISTORY_FILE):
        warn("No history yet."); return
    lines = open(HISTORY_FILE, encoding="utf-8").readlines()
    if not lines:
        warn("History is empty."); return

    recent = lines[-20:]
    print(Color.bold(f"  Last {len(recent)} downloads:\n"))
    divider()
    for line in recent:
        try:
            e = json.loads(line.strip())
            icon  = Color.success("✔") if e["status"] == "ok" else Color.error("✘")
            label = PLATFORM_LABELS.get(e["platform"], "Site")
            print(f"  {icon}  {Color.cyan(e['time'])}  {Color.bold(label)}")
            disp = e["url"][:65] + ("..." if len(e["url"]) > 65 else "")
            print(f"      {disp}")
            if e.get("format"):
                print(f"      {Color.yellow('Format:')} {e['format']}")
            print()
        except Exception:
            pass
    divider()
    ok(f"Total logged: {len(lines)}")


# ══════════════════════════════════════════════════════════
#  YOUTUBE
#  Uses --js-runtimes node for best compatibility
# ══════════════════════════════════════════════════════════

def _run_yt(url: str, mode: str) -> str:
    """mode: 'audio' | 'video'. Returns 'ok' | 'fail'"""
    if mode == "audio":
        cmd = (
            f'yt-dlp --js-runtimes node '
            f'--extract-audio --audio-format mp3 '
            f'-o "{DOWNLOADS}/%(title)s.%(ext)s" '
            f'"{url}"'
        )
        fmt_label = "MP3 Audio"
    else:
        cmd = (
            f'yt-dlp --js-runtimes node '
            f'-f "bv*+ba/best" --merge-output-format mp4 '
            f'-o "{DOWNLOADS}/%(title)s.%(ext)s" '
            f'"{url}"'
        )
        fmt_label = "MP4 Video"

    info(f"Format : {Color.bold(fmt_label)}")
    info(f"URL    : {url[:65]}")
    ret    = os.system(cmd)
    status = "ok" if ret == 0 else "fail"
    log_history(url, "youtube", status, fmt_label)
    ok("Saved successfully") if status == "ok" else err("Download failed")
    return status

def _ask_yt_format(label: str = "Format") -> str:
    """Returns 'audio' or 'video'"""
    print()
    print(Color.bold(f"  {label}:"))
    print(Color.cyan("    1)") + "  Audio — MP3")
    print(Color.cyan("    2)") + "  Video — MP4")
    print()
    return "audio" if prompt("Choice", "1") != "2" else "video"

def youtube_batch(links: list):
    section("YouTube Downloader")

    print(Color.bold(f"  {len(links)} YouTube link(s):\n"))
    for i, url in enumerate(links, 1):
        print(f"  {Color.cyan(str(i)+'.')}  {url[:65]}")

    print()
    divider()
    print()
    print(Color.bold("  Download mode:"))
    print(Color.cyan("    1)") + "  " + Color.bold("All same") +
          "  — choose Audio/Video once for all links")
    print(Color.cyan("    2)") + "  " + Color.bold("Ask each") +
          " — ask Audio/Video for every link individually")
    print()
    mode_choice = prompt("Mode", "1")

    results = {"ok": 0, "fail": 0}

    if mode_choice != "2":
        # ── All same ──
        fmt = _ask_yt_format("Format for ALL links")
        print()
        divider()
        for i, url in enumerate(links, 1):
            print()
            print(Color.gradient(f"  [{i}/{len(links)}] Downloading...", (255,200,0),(255,100,0)))
            status = _run_yt(url, fmt)
            results["ok" if status == "ok" else "fail"] += 1
    else:
        # ── Ask each ──
        info("Asking format for each link individually.")
        divider()
        for i, url in enumerate(links, 1):
            print()
            print(Color.gradient(f"  [{i}/{len(links)}]", (255,200,0),(255,100,0)))
            print(f"  {Color.cyan('URL:')} {url[:65]}")
            fmt    = _ask_yt_format("Format for this link")
            status = _run_yt(url, fmt)
            results["ok" if status == "ok" else "fail"] += 1

    print()
    divider()
    print(Color.gradient(
        f"  YouTube done!  ✔ {results['ok']}  ✘ {results['fail']}  Total: {len(links)}",
        (0,255,100),(0,200,255)
    ))


# ══════════════════════════════════════════════════════════
#  INSTAGRAM
#
#  Strategy:
#    1. Try yt-dlp (works for videos, reels, stories)
#    2. If yt-dlp returns "no video" error → fallback to gallery-dl
#       gallery-dl handles image posts / carousels correctly
# ══════════════════════════════════════════════════════════

def _insta_download(url: str) -> str:
    # Clean tracking params
    url = clean_url(url)

    url_path = url.split("?")[0].rstrip("/")
    if "/reel/" in url_path or "/tv/" in url_path:
        content_type = "Reel/Video"
    elif "/stories/" in url_path:
        content_type = "Story"
    elif "/p/" in url_path:
        content_type = "Post (image or video)"
    else:
        content_type = "Auto"

    info(f"Instagram — {Color.bold(content_type)}")

    # ── Attempt 1: yt-dlp ────────────────────────────────
    info("Trying yt-dlp...")
    yt_cmd = (
        f'yt-dlp '
        f'-o "{DOWNLOADS}/%(uploader)s_%(upload_date)s_%(id)s.%(ext)s" '
        f'--no-warnings "{url}" 2>&1'
    )

    output = os.popen(yt_cmd).read()

    if "There is no video in this post" in output or \
       "No video formats found" in output or \
       "Unable to extract" in output:

        warn("yt-dlp: no video — this is an image post")
        info("Falling back to gallery-dl for image download...")
        return _insta_gallery_dl(url, content_type)

    # Check if yt-dlp succeeded
    ret    = 0 if "[download]" in output or "has already been downloaded" in output \
             or "Destination" in output else 1
    status = "ok" if ret == 0 else "fail"

    if status == "fail":
        warn("yt-dlp failed — trying gallery-dl fallback...")
        return _insta_gallery_dl(url, content_type)

    log_history(url, "instagram", status, content_type)
    ok("Saved") if status == "ok" else err("Failed")
    return status

def _insta_gallery_dl(url: str, content_type: str = "Image") -> str:
    """Use gallery-dl for Instagram image posts."""
    # Check if gallery-dl is available
    if os.system("command -v gallery-dl > /dev/null 2>&1") != 0:
        err("gallery-dl not installed — cannot download Instagram images")
        info("Fix: pip install gallery-dl")
        log_history(url, "instagram", "fail", "Image (no gallery-dl)")
        return "fail"

    info("Downloading with gallery-dl...")
    cmd = f'gallery-dl -d "{DOWNLOADS}" "{url}"'
    ret = os.system(cmd)

    status = "ok" if ret == 0 else "fail"
    log_history(url, "instagram", status, content_type + " (gallery-dl)")
    ok("Image(s) saved via gallery-dl") if status == "ok" else err("gallery-dl failed")
    return status


# ══════════════════════════════════════════════════════════
#  TIKTOK
# ══════════════════════════════════════════════════════════

def _tiktok_download(url: str) -> str:
    info(f"TikTok — {Color.bold('Video (no-watermark attempt)')}")
    cmd = (
        f'yt-dlp -f "bestvideo+bestaudio/best" --merge-output-format mp4 '
        f'-o "{DOWNLOADS}/tiktok_%(uploader)s_%(id)s.%(ext)s" "{url}"'
    )
    ret    = os.system(cmd)
    status = "ok" if ret == 0 else "fail"
    log_history(url, "tiktok", status, "MP4")
    ok("Saved") if status == "ok" else err("Failed")
    return status


# ══════════════════════════════════════════════════════════
#  TWITTER / X
# ══════════════════════════════════════════════════════════

def _twitter_download(url: str) -> str:
    info(f"Twitter/X — {Color.bold('Auto image or video')}")
    cmd = (
        f'yt-dlp -f "bestvideo+bestaudio/best" --merge-output-format mp4 '
        f'--write-thumbnail '
        f'-o "{DOWNLOADS}/twitter_%(uploader)s_%(id)s.%(ext)s" "{url}"'
    )
    ret    = os.system(cmd)
    status = "ok" if ret == 0 else "fail"
    log_history(url, "twitter", status, "Auto")
    ok("Saved") if status == "ok" else err("Failed")
    return status


# ══════════════════════════════════════════════════════════
#  GENERIC (Facebook, Reddit, Vimeo, SoundCloud, etc.)
# ══════════════════════════════════════════════════════════

def _generic_download(url: str, platform_name: str = "generic") -> str:
    label = PLATFORM_LABELS.get(platform_name, "Site")
    print()
    print(Color.bold(f"  {label}"))
    print(Color.cyan(f"  {url[:65]}"))
    print()
    print(Color.bold("  Format:"))
    print(Color.cyan("    1)") + "  Best video + audio")
    print(Color.cyan("    2)") + "  Audio only (MP3)")
    print()
    choice = prompt("Format", "1")

    if choice == "2":
        flags, fmt, fmt_label = "--extract-audio --audio-format mp3", "bestaudio/best", "MP3"
    else:
        flags, fmt, fmt_label = "--merge-output-format mp4", "bestvideo+bestaudio/best", "MP4"

    ret    = os.system(f'yt-dlp -f "{fmt}" {flags} -o "{DOWNLOADS}/%(title)s.%(ext)s" "{url}"')
    status = "ok" if ret == 0 else "fail"
    log_history(url, platform_name, status, fmt_label)
    ok("Saved") if status == "ok" else err("Failed")
    return status


# ══════════════════════════════════════════════════════════
#  TELEGRAM
# ══════════════════════════════════════════════════════════

async def _telegram_session(links: list):
    if not TELETHON_AVAILABLE:
        err("Telethon not installed.")
        info("Fix: pip install telethon  (activate venv first if on Kali/Debian)")
        return

    api_id   = int(API_ID)   if API_ID   else int(prompt("API ID"))
    api_hash = API_HASH       if API_HASH else prompt("API HASH")

    client = TelegramClient("tg_session", api_id, api_hash)
    info("Connecting to Telegram...")
    await client.start()
    ok("Connected!")
    divider()

    for link in links:
        link = link.strip()
        print()
        print(Color.bold(f"  {link[:65]}"))

        # Range: /100-110
        range_match = re.search(r"/(\d+)-(\d+)$", link)
        if range_match:
            start = int(range_match.group(1))
            end   = int(range_match.group(2))
            base  = link[:range_match.start()]
            chat  = re.sub(r"https?://t\.me/", "", base)
            info(f"Range {start}→{end}  @{chat}")
            saved = 0
            for msg_id in range(start, end + 1):
                try:
                    msg = await client.get_messages(chat, ids=msg_id)
                    if msg and msg.media:
                        await msg.download_media(file=DOWNLOADS)
                        ok(f"  msg {msg_id}")
                        saved += 1
                        log_history(link, "telegram", "ok", f"msg {msg_id}")
                    else:
                        warn(f"  msg {msg_id}: no media")
                except Exception as e:
                    err(f"  msg {msg_id}: {e}")
                    log_history(link, "telegram", "fail", f"msg {msg_id}")
            print(Color.gradient(
                f"  Range done — {saved}/{end-start+1} saved",
                (0,255,100),(0,200,255)
            ))
            continue

        # Single message
        try:
            msg_id = int(re.findall(r"/(\d+)$", link)[0])
            chat   = re.sub(r"https?://t\.me/", "", link)
            chat   = re.sub(rf"/{msg_id}$", "", chat)
            msg    = await client.get_messages(chat, ids=msg_id)
            if msg and msg.media:
                await msg.download_media(file=DOWNLOADS)
                ok(f"@{chat}  msg {msg_id}")
                log_history(link, "telegram", "ok")
            else:
                warn(f"No media in msg {msg_id}")
        except Exception as e:
            err(f"Failed: {e}")
            log_history(link, "telegram", "fail")

    await client.disconnect()
    ok("Telegram session closed.")


# ══════════════════════════════════════════════════════════
#  SMART BATCH DOWNLOADER
# ══════════════════════════════════════════════════════════

def smart_downloader():
    section("Smart Downloader")

    print(Color.info("  Paste any URLs — platform auto-detected."))
    print(Color.info("  Type 'end' when done. Type 'file' to load from .txt"))
    print()

    links = []
    entry = prompt("URL or 'file'")

    if entry.lower() == "file":
        fp = prompt("Path to .txt file")
        if fp and os.path.exists(fp):
            with open(fp, encoding="utf-8") as f:
                links = [l.strip() for l in f if l.strip() and not l.startswith("#")]
            ok(f"Loaded {len(links)} URLs")
        else:
            err("File not found"); return
    elif entry and entry.lower() != "end":
        links.append(entry)
        while True:
            url = prompt("URL")
            if not url or url.lower() == "end": break
            links.append(url)
            ok(f"  {url[:60]}")

    if not links:
        warn("No URLs provided."); return

    # ── Classify ─────────────────────────────────────────
    print()
    divider()
    print(Color.bold(f"\n  {len(links)} URL(s) detected:\n"))

    yt_links = []
    tg_links = []
    other    = []

    for url in links:
        plat  = detect_platform(url)
        label = PLATFORM_LABELS.get(plat, "Site")
        print(f"  {Color.cyan('•')}  {Color.bold(f'{label:15}')}  {url[:55]}")
        if plat == "youtube":
            yt_links.append(url)
        elif plat == "telegram":
            tg_links.append(url)
        else:
            other.append((url, plat))

    print()
    divider()

    if not confirm("Start downloading all?"):
        warn("Cancelled."); return

    results = {"ok": 0, "fail": 0}

    # YouTube — batch with mode selection
    if yt_links:
        youtube_batch(yt_links)

    # Other platforms
    for url, plat in other:
        print()
        print(Color.gradient(
            f"  ── {PLATFORM_LABELS.get(plat,'Site')} ──",
            (255,200,0),(255,100,0)
        ))
        if plat == "instagram":
            status = _insta_download(url)
        elif plat == "tiktok":
            status = _tiktok_download(url)
        elif plat == "twitter":
            status = _twitter_download(url)
        else:
            status = _generic_download(url, plat)
        results["ok" if status == "ok" else "fail"] += 1

    # Telegram
    if tg_links:
        section("Telegram Downloads")
        asyncio.run(_telegram_session(tg_links))

    # Summary
    non_yt = results["ok"] + results["fail"]
    if non_yt > 0:
        print()
        divider()
        print(Color.gradient(
            f"  Done!  ✔ {results['ok']}  ✘ {results['fail']}  Total: {non_yt}",
            (0,255,100),(0,200,255)
        ))
    print(Color.info(f"  Files → {DOWNLOADS}"))


# ══════════════════════════════════════════════════════════
#  PREFLIGHT CHECKS
# ══════════════════════════════════════════════════════════

def preflight():
    section("Preflight Checks")

    tools = {
        "Python":      "python --version",
        "pip":         "pip --version",
        "yt-dlp":      "yt-dlp --version",
        "ffmpeg":      "ffmpeg -version 2>&1 | head -n 1"
                       if CURRENT_OS != "windows" else "ffmpeg -version",
        "node":        "node --version",
        "gallery-dl":  "gallery-dl --version",
    }

    for name, cmd in tools.items():
        print(Color.bold(f"  Checking {name}..."))
        ret = os.system(cmd)
        ok(f"{name} ready") if ret == 0 else warn(f"{name} not found")
        print()

    print(Color.bold("  Checking Telethon..."))
    if TELETHON_AVAILABLE:
        ok("Telethon installed")
    else:
        warn("Telethon missing — Telegram disabled")
        info("Fix: pip install telethon")
    print()

    print(Color.bold("  Checking .env..."))
    if API_ID and API_HASH:
        ok("API_ID + API_HASH loaded")
    else:
        warn("Telegram keys not set — will prompt when needed")

    print()
    divider()
    info(f"OS       : {Color.bold(OS_LABELS.get(CURRENT_OS, CURRENT_OS))}")
    info(f"Base dir : {Color.bold(BASE_DIR)}")
    info(f"Downloads: {Color.bold(DOWNLOADS)}")
    ok("Preflight complete.")


# ══════════════════════════════════════════════════════════
#  MAIN MENU
# ══════════════════════════════════════════════════════════

def main():
    banner()
    print(Color.rainbow("  Paste any link — platform auto-detected!"))
    print()

    MENU = [
        ("1", "Smart Download     (auto-detect any URL)",  "cyan"),
        ("2", "Telegram Download  (messages / channels)",  "blue"),
        ("3", "View History",                              "magenta"),
        ("4", "Preflight Checks",                          "yellow"),
        ("5", "Exit",                                      "red"),
    ]

    while True:
        print()
        print(Color.bold(Color.underline("  MAIN MENU")))
        print()
        for key, label, color in MENU:
            print(f"{getattr(Color, color)(f'  [{key}]')}  {Color.bold(label)}")
        print()

        choice = prompt("Option")

        if choice == "1":
            smart_downloader()
        elif choice == "2":
            section("Telegram Downloader")
            print(Color.info("  Paste links. Type 'end' when done."))
            print(Color.info("  Range: https://t.me/channel/100-110"))
            print()
            links = []
            while True:
                url = prompt("TG Link")
                if not url or url.lower() == "end": break
                links.append(url)
                ok(f"  {url[:60]}")
            if links:
                asyncio.run(_telegram_session(links))
            else:
                warn("No links entered.")
        elif choice == "3":
            show_history()
        elif choice == "4":
            preflight()
        elif choice == "5":
            print()
            print(Color.gradient("  Goodbye! 👋", (255,100,0),(255,0,150)))
            print()
            break
        else:
            err("Invalid option — choose 1 to 5")


if __name__ == "__main__":
    main()

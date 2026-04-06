# 📥 Universal Media Downloader

<p align="center">
  <img src="https://img.shields.io/badge/version-3.2-blueviolet?style=for-the-badge" />
  <img src="https://img.shields.io/badge/python-3.8+-yellow?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/yt--dlp-latest-red?style=for-the-badge" />
  <img src="https://img.shields.io/badge/pycolorx-0.1.2-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/made%20by-kenijan-9cf?style=for-the-badge" />
</p>

<p align="center">
  A powerful CLI media downloader for <strong>YouTube, Instagram, Telegram, TikTok, Twitter/X</strong> and 1000+ sites.<br/>
  Auto-detects your OS and platform — paste any link and go.
</p>

---

## ✨ Features

- 🔍 **Auto URL Detection** — paste any link, platform detected automatically
- ▶️ **YouTube** — batch download with flexible format selection
  - **All same** — choose Audio/Video once, applies to every link
  - **Ask each** — select format individually per link
- 📸 **Instagram** — auto-detects post, reel, story, carousel (image or video)
- 🎵 **TikTok** — no-watermark download attempt
- 🐦 **Twitter / X** — image or video auto-detected
- ✈️ **Telegram** — single message or range download (`/100-110`)
- 🌐 **1000+ Sites** — via yt-dlp engine
- 📦 **Batch Mode** — paste multiple mixed-platform URLs at once
- 📂 **Load from .txt** — point to a file of URLs
- 📋 **Download History** — JSON log with timestamp, platform, status
- 🎨 **Colorful CLI** — powered by [pycolorx](https://github.com/kenijan/pycolorx)
- 💻 **Multi-OS Auto Install** — one script handles everything

---

## 🖥️ Supported OS

| OS | Package Manager | venv |
|---|---|---|
| 📱 **Termux** (Android) | `pkg` | ✗ not needed |
| 🐧 **Alpine** (Acode) | `apk` | ✅ auto |
| 🐧 **Kali Linux** | `apt` | ✅ auto |
| 🐧 **Ubuntu** | `apt` | ✅ auto |
| 🐧 **Debian** | `apt` | ✅ auto |
| 🐧 **Arch Linux** | `pacman` | ✅ auto |
| 🐧 **Fedora / RHEL** | `dnf` | ✅ auto |
| 🍎 **macOS** | `brew` | ✗ not needed |
| 🪟 **Windows** (Git Bash) | pip | ✗ not needed |

> On Kali, Ubuntu, Debian, Arch, Alpine — PEP 668 blocks system-wide pip.  
> `setup.sh` automatically creates a `venv` inside your project folder.

---

## 🚀 Quick Start

### 1. Clone or create your project folder

```bash
mkdir universal-downloader
cd universal-downloader
```

> ⚠️ **Important:** Run `setup.sh` from inside your project folder.  
> `PROJECT_DIR` is set to `$(pwd)` — wherever you run the script.

### 2. Run the installer

```bash
bash setup.sh
```

The installer will:
- Auto-detect your OS
- Install Python, Node.js, FFmpeg, Git, Wget
- Create `venv` inside the project folder (if needed)
- Install all Python packages
- Generate `run.sh` / `run.bat` and config files

### 3. Run the downloader

```bash
# Linux / macOS / Termux / Alpine
bash run.sh

# OR (on venv OS — Kali, Debian, Ubuntu, Arch, Alpine)
source env/bin/activate
python main.py

# Windows
run.bat
# OR
python main.py
```

---

## 📁 Project Structure

```
universal-downloader/       ← run setup.sh from here
├── main.py                 ← main downloader script
├── setup.sh                ← multi-OS installer
├── run.sh                  ← quick launch (Linux/macOS/Termux)
├── run.bat                 ← quick launch (Windows)
├── activate.sh             ← activate venv manually (venv OS only)
├── test_colors.py          ← verify pycolorx works
├── .env                    ← Telegram API credentials (not committed)
├── downloads/              ← all downloaded files saved here
│   └── history.log         ← JSON download log
└── env/                    ← Python venv (Kali/Debian/Ubuntu/Arch/Alpine)
```

---

## ▶️ YouTube Download Modes

When you paste multiple YouTube links, you get to choose:

```
  YouTube — 3 link(s) queued:
    1. https://youtube.com/watch?v=...
    2. https://youtube.com/watch?v=...
    3. https://youtu.be/...

  Download mode:
    [1]  All same  — choose Audio or Video once for all links
    [2]  Ask each  — I'll ask Audio or Video for every link
```

**Mode 1 — All same:** Pick format once → all links download with that format.

**Mode 2 — Ask each:** For every link you'll be asked:
```
  [2/3]
  URL: https://youtube.com/watch?v=...
  Format for this link:
    1) Audio — MP3
    2) Video — MP4
```

> Uses `yt-dlp --js-runtimes node` for best compatibility (Node.js required).

---

## 📸 Instagram Auto-Detection

No need to choose format for Instagram — it's automatic:

| URL Pattern | Detected As |
|---|---|
| `/reel/` or `/tv/` | Reel / Video |
| `/stories/` | Story |
| `/p/` | Post (image or video — auto) |
| Other | Auto-detect |

---

## ⚙️ Telegram Setup

1. Go to [https://my.telegram.org/apps](https://my.telegram.org/apps)
2. Create an app — copy `API ID` and `API Hash`
3. Edit `.env` in your project folder:

```env
API_ID=123456
API_HASH=your_api_hash_here
```

**Range download** — download multiple messages at once:
```
https://t.me/channelname/100-150
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `yt-dlp` | Core downloader (YouTube, Instagram, TikTok, etc.) |
| `telethon` | Telegram client |
| `python-dotenv` | Load `.env` credentials |
| `pycolorx` | Terminal colors (by kenijan) |
| `ffmpeg` | Video/audio merging |
| `node` | Required for `yt-dlp --js-runtimes node` |

---

## 🎨 pycolorx

This project uses [pycolorx](https://github.com/kenijan/pycolorx) — a Python terminal color library.

```python
from pycolorx import Color

print(Color.success("Download complete!"))
print(Color.error("Something went wrong"))
print(Color.yellow("[!] Warning message"))
print(Color.info("Connecting..."))
print(Color.bold("Main Menu"))
print(Color.rainbow("Welcome!"))
print(Color.gradient("Done!", (0,255,100),(0,200,255)))
print(Color.rgb(255, 128, 0, "Orange text"))
print(Color.hex("#ff69b4", "Pink text"))
```

Verify it works:
```bash
python test_colors.py
```

---

## 🔧 Manual Install

```bash
# System tools
pkg install python nodejs ffmpeg git wget    # Termux
apk add python3 nodejs ffmpeg git wget       # Alpine
sudo apt install python3 nodejs ffmpeg       # Kali/Ubuntu/Debian

# Python packages (inside venv if on Kali/Debian/Ubuntu/Arch/Alpine)
pip install pycolorx yt-dlp telethon python-dotenv
```

---

## 🤝 Contributing

Pull requests are welcome!

```bash
git fork https://github.com/kenijan/universal-downloader
git checkout -b feature/your-feature
git commit -m "feat: your feature"
git push origin feature/your-feature
# open a Pull Request
```

---

## 📄 License

```
MIT License
Copyright (c) 2026 kenijan
```

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/kenijan">kenijan</a>
  &nbsp;·&nbsp;
  <a href="https://instagram.com/kenijan">Instagram</a>
  &nbsp;·&nbsp;
  <a href="https://linkedin.com/in/kenijan">LinkedIn</a>
</p>

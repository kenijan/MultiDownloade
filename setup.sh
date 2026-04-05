#!/usr/bin/env bash

# ────────────── YouTube Downloader Setup Script ────────────── #

# ----------------- Python helper for colored output ----------------- #
color_print() {
python3 - <<END
from pycolorx import Color
print(Color.$1("$2"))
END
}

# ----------------- Detect OS ----------------- #
echo "🛠 Detecting your OS..."
OS_TYPE="unknown"

if [[ "$PREFIX" != "" ]] && command -v pkg &> /dev/null; then
    OS_TYPE="Termux"
elif [[ -f "/etc/debian_version" ]] || command -v apt &> /dev/null; then
    OS_TYPE="Debian"
elif [[ -f "/etc/arch-release" ]] || command -v pacman &> /dev/null; then
    OS_TYPE="Arch"
elif [[ -f "/etc/alpine-release" ]] || command -v apk &> /dev/null; then
    OS_TYPE="Alpine"
else
    color_print "error" "❌ Unsupported OS. Please install dependencies manually."
    exit 1
fi

color_print "success" "✅ Detected OS: $OS_TYPE"

# ----------------- Define package install commands ----------------- #
case "$OS_TYPE" in
    "Termux") INSTALL_CMD="pkg install -y"; PYTHON_CMD="python"; UPDATE_CMD="pkg update";;
    "Debian") INSTALL_CMD="sudo apt install -y"; PYTHON_CMD="python3"; UPDATE_CMD="sudo apt update";;
    "Arch") INSTALL_CMD="sudo pacman -S --noconfirm"; PYTHON_CMD="python"; UPDATE_CMD="sudo pacman -Syu --noconfirm";;
    "Alpine") INSTALL_CMD=" apk add"; PYTHON_CMD="python3"; UPDATE_CMD="apk update";;
esac

# ----------------- Update package list ----------------- #
color_print "info" "🔄 Updating package list..."
eval "$UPDATE_CMD"

# ----------------- Install essential packages ----------------- #
color_print "info" "📦 Installing Python, pip, FFmpeg, Git..."
case "$OS_TYPE" in
    "Debian") $INSTALL_CMD python3 python3-pip ffmpeg git;;
    "Alpine") $INSTALL_CMD python3 py3-pip ffmpeg git;;
    *) $INSTALL_CMD python3 python3-pip ffmpeg git;;
esac

# ----------------- Install Python modules ----------------- #
color_print "info" "📦 Installing Python modules: pycolorx, yt-dlp..."
$PYTHON_CMD -m pip install --upgrade pip
$PYTHON_CMD -m pip install pycolorx yt-dlp

# ----------------- Create Download folder ----------------- #
mkdir -p Download
color_print "success" "✅ Setup complete. You can now run '$PYTHON_CMD main.py'"
python main.py
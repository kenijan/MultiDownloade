#!/usr/bin/env bash

# ╔══════════════════════════════════════════════════════════╗
#  Universal Downloader — Setup Script v3.3                 ║
#  Run FROM your project folder: cd UniversalDownloader     ║
#  PROJECT_DIR = $(pwd)                                     ║
#                                                           ║
#  Supported OS:                                            ║
#    Termux · Kali · Ubuntu · Debian · Arch                 ║
#    Alpine (Acode) · macOS · Windows (Git Bash)            ║
# ╚══════════════════════════════════════════════════════════╝

RED="\033[1;31m"
GREEN="\033[1;32m"
YELLOW="\033[1;33m"
BLUE="\033[1;34m"
CYAN="\033[1;36m"
WHITE="\033[1;37m"
RESET="\033[0m"

ok()       { echo -e "  ${GREEN}[✔]${RESET} $1"; }
warn()     { echo -e "  ${YELLOW}[!]${RESET} $1"; }
hard_err() { echo -e "  ${RED}[✘]${RESET} $1"; exit 1; }
soft_err() { echo -e "  ${RED}[✘]${RESET} $1"; }
info()     { echo -e "  ${BLUE}[→]${RESET} $1"; }
divider()  { echo -e "  ${CYAN}$(printf '%.0s─' {1..52})${RESET}"; }

STEP=0; TOTAL=9

step() {
  STEP=$((STEP+1))
  echo ""
  echo -e "  ${CYAN}[${STEP}/${TOTAL}]${RESET} ${WHITE}${1}${RESET}"
  divider
}

banner() {
  clear
  echo -e "${CYAN}"
  echo "  ╔════════════════════════════════════════════════════╗"
  echo "  ║      UNIVERSAL MEDIA DOWNLOADER  v3.3             ║"
  echo "  ║      Multi-OS Auto Installer                      ║"
  echo "  ║  Termux · Kali · Ubuntu · Debian · Arch           ║"
  echo "  ║  Alpine (Acode) · macOS · Windows                 ║"
  echo "  ╚════════════════════════════════════════════════════╝"
  echo -e "${RESET}"
}

has_cmd() { command -v "$1" &>/dev/null; }


# ══════════════════════════════════════════════════════════
#  OS DETECTION
# ══════════════════════════════════════════════════════════

detect_os() {
  # Termux
  if [[ -d "/data/data/com.termux" ]] || [[ "${PREFIX:-}" == *"com.termux"* ]]; then
    echo "termux"; return
  fi
  # Windows (Git Bash / MSYS2 / WSL check skipped — WSL reports as linux)
  if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || \
     [[ "${OS:-}" == "Windows_NT" ]]; then
    echo "windows"; return
  fi
  # macOS
  if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "macos"; return
  fi
  # Alpine
  if [[ -f "/etc/alpine-release" ]] || has_cmd apk; then
    echo "alpine"; return
  fi
  # Linux distros
  if [[ -f "/etc/os-release" ]]; then
    source /etc/os-release 2>/dev/null
    case "${ID,,}" in
      kali)                          echo "kali";   return ;;
      ubuntu)                        echo "ubuntu"; return ;;
      debian)                        echo "debian"; return ;;
      arch|manjaro|endeavouros)      echo "arch";   return ;;
      fedora|centos|rhel|rocky|alma) echo "fedora"; return ;;
    esac
  fi
  echo "linux"
}

OS_TYPE=$(detect_os)

os_label() {
  case "$OS_TYPE" in
    termux)  echo "Termux (Android)"   ;;
    alpine)  echo "Alpine (Acode)"     ;;
    kali)    echo "Kali Linux"         ;;
    ubuntu)  echo "Ubuntu"             ;;
    debian)  echo "Debian"             ;;
    arch)    echo "Arch Linux"         ;;
    fedora)  echo "Fedora / RHEL"      ;;
    macos)   echo "macOS"              ;;
    windows) echo "Windows (Git Bash)" ;;
    *)       echo "Linux"              ;;
  esac
}

# Kali, Ubuntu, Debian, Arch, Alpine, Fedora block system pip (PEP 668) → need venv
needs_venv() {
  case "$OS_TYPE" in
    kali|ubuntu|debian|arch|fedora|alpine|linux) return 0 ;;
    termux|macos|windows)                        return 1 ;;
  esac
  return 1
}

sys_install() {
  case "$OS_TYPE" in
    termux)                    pkg install -y "$@" ;;
    alpine)                    apk add --no-cache "$@" ;;
    kali|ubuntu|debian|linux)  sudo apt install -y "$@" ;;
    arch)                      sudo pacman -S --noconfirm "$@" ;;
    fedora)                    sudo dnf install -y "$@" ;;
    macos)                     has_cmd brew && brew install "$@" || warn "brew not found" ;;
    windows)                   warn "Install manually: $*" ;;
  esac
}

sys_update() {
  case "$OS_TYPE" in
    termux)                    pkg update -y && pkg upgrade -y ;;
    alpine)                    apk update ;;
    kali|ubuntu|debian|linux)  sudo apt update -y ;;
    arch)                      sudo pacman -Syu --noconfirm ;;
    fedora)                    sudo dnf update -y ;;
    macos)                     has_cmd brew && brew update || true ;;
    windows)                   warn "Manage updates via Windows Settings" ;;
  esac
}


# ══════════════════════════════════════════════════════════
#  START
# ══════════════════════════════════════════════════════════

banner

# Project dir = exactly where you run this script
PROJECT_DIR="$(pwd)"
DOWNLOADS_DIR="$PROJECT_DIR/downloads"
VENV_DIR="$PROJECT_DIR/env"

echo -e "  ${WHITE}Detected OS  :${RESET} ${CYAN}$(os_label)${RESET}"
echo -e "  ${WHITE}Project dir  :${RESET} ${CYAN}$PROJECT_DIR${RESET}"
echo -e "  ${WHITE}Downloads    :${RESET} ${CYAN}$DOWNLOADS_DIR${RESET}"
if needs_venv; then
  echo -e "  ${WHITE}Python venv  :${RESET} ${CYAN}$VENV_DIR${RESET}"
  echo -e "  ${YELLOW}PEP 668 OS${RESET} — will use venv for pip packages"
else
  echo -e "  ${GREEN}System pip${RESET} — no venv needed on $(os_label)"
fi

echo ""
divider
echo ""

read -rp "$(echo -e "  ${YELLOW}Start installation? [y/N]:${RESET} ")" confirm
[[ "${confirm,,}" == "y" ]] || { warn "Cancelled."; exit 0; }


# ══════════════════════════════════════════════════════════
#  STEP 1 — System update
# ══════════════════════════════════════════════════════════

step "Updating system packages"
sys_update && ok "Done" || warn "Update had issues — continuing"


# ══════════════════════════════════════════════════════════
#  STEP 2 — Python 3.8+
# ══════════════════════════════════════════════════════════

step "Installing Python 3.8+"

install_python() {
  case "$OS_TYPE" in
    termux)                    sys_install python ;;
    alpine)                    sys_install python3 py3-pip py3-virtualenv ;;
    kali|ubuntu|debian|linux)  sys_install python3 python3-pip python3-venv python3-full ;;
    arch)                      sys_install python python-pip ;;
    fedora)                    sys_install python3 python3-pip ;;
    macos)                     sys_install python3 ;;
    windows)                   warn "Install Python from https://python.org" ;;
  esac
}

if has_cmd python3;  then PY_CMD="python3"
elif has_cmd python; then PY_CMD="python"
else PY_CMD=""; fi

if [[ -n "$PY_CMD" ]]; then
  PY_VER=$($PY_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>/dev/null)
  PY_MAJ=$(echo "$PY_VER" | cut -d. -f1)
  PY_MIN=$(echo "$PY_VER" | cut -d. -f2)
  if [[ "$PY_MAJ" -ge 3 && "$PY_MIN" -ge 8 ]]; then
    ok "Python $PY_VER — ready"
  else
    warn "Python $PY_VER — too old. Installing newer..."
    install_python
  fi
else
  info "Python not found — installing..."
  install_python
fi

has_cmd python3 && PY_CMD="python3" || PY_CMD="python"
ok "Using: $PY_CMD ($($PY_CMD --version 2>&1))"


# ══════════════════════════════════════════════════════════
#  STEP 3 — Node.js (required for yt-dlp --js-runtimes node)
# ══════════════════════════════════════════════════════════

step "Installing Node.js"

if has_cmd node; then
  ok "Node.js $(node --version) already installed"
else
  info "Installing Node.js..."
  case "$OS_TYPE" in
    termux)                    sys_install nodejs ;;
    alpine)                    sys_install nodejs npm ;;
    kali|ubuntu|debian|linux)  sys_install nodejs npm ;;
    arch)                      sys_install nodejs npm ;;
    fedora)                    sys_install nodejs npm ;;
    macos)                     sys_install node ;;
    windows)
      warn "Install Node.js from https://nodejs.org"
      warn "Or: winget install OpenJS.NodeJS" ;;
  esac
  has_cmd node && ok "Node.js installed" || warn "Node.js not found — yt-dlp video may fail"
fi


# ══════════════════════════════════════════════════════════
#  STEP 4 — FFmpeg
# ══════════════════════════════════════════════════════════

step "Installing FFmpeg"

if has_cmd ffmpeg; then
  ok "FFmpeg already installed"
else
  case "$OS_TYPE" in
    windows)
      echo ""
      echo -e "  ${YELLOW}FFmpeg — Windows install:${RESET}"
      echo -e "    ${GREEN}choco install ffmpeg${RESET}"
      echo -e "    ${GREEN}winget install Gyan.FFmpeg${RESET}"
      echo -e "    Download: ${CYAN}https://ffmpeg.org/download.html${RESET}"
      warn "Install FFmpeg manually" ;;
    *) sys_install ffmpeg
       has_cmd ffmpeg && ok "FFmpeg installed" || warn "FFmpeg not found" ;;
  esac
fi


# ══════════════════════════════════════════════════════════
#  STEP 5 — Git & Wget
# ══════════════════════════════════════════════════════════

step "Installing Git and Wget"

for tool in git wget; do
  if has_cmd "$tool"; then ok "$tool already installed"
  else
    sys_install "$tool"
    has_cmd "$tool" && ok "$tool installed" || warn "$tool may have failed"
  fi
done


# ══════════════════════════════════════════════════════════
#  STEP 6 — gallery-dl (Instagram image fallback)
# ══════════════════════════════════════════════════════════

step "Installing gallery-dl (Instagram image support)"

if has_cmd gallery-dl; then
  ok "gallery-dl already installed"
else
  case "$OS_TYPE" in
    termux)
      pip install -U gallery-dl --quiet
      has_cmd gallery-dl && ok "gallery-dl installed" || warn "gallery-dl failed" ;;
    alpine|kali|ubuntu|debian|arch|fedora|linux)
      # gallery-dl not in apt/apk — use pipx or download binary
      if has_cmd pipx; then
        pipx install gallery-dl
      else
        # Download standalone binary
        info "Downloading gallery-dl binary..."
        BIN_PATH="/usr/local/bin/gallery-dl"
        if wget -q "https://github.com/mikf/gallery-dl/releases/latest/download/gallery-dl.bin" \
             -O "$BIN_PATH" 2>/dev/null; then
          chmod +x "$BIN_PATH"
          ok "gallery-dl binary installed"
        else
          warn "gallery-dl download failed — Instagram images may not download"
        fi
      fi ;;
    macos)
      sys_install gallery-dl || pip install gallery-dl --quiet
      has_cmd gallery-dl && ok "gallery-dl installed" || warn "gallery-dl failed" ;;
    windows)
      pip install gallery-dl --quiet
      has_cmd gallery-dl && ok "gallery-dl installed" || warn "gallery-dl failed" ;;
  esac
fi


# ══════════════════════════════════════════════════════════
#  STEP 7 — Project directories
# ══════════════════════════════════════════════════════════

step "Creating project directories"

mkdir -p "$DOWNLOADS_DIR"
ok "downloads/ created → $DOWNLOADS_DIR"


# ══════════════════════════════════════════════════════════
#  STEP 8 — Python venv (PEP 668 OS) or system pip
#
#  KEY FIX: If a venv already exists but has a broken/old
#  shebang path (folder was renamed), delete and recreate.
# ══════════════════════════════════════════════════════════

step "Setting up Python environment"

if needs_venv; then

  # ── Detect broken venv ────────────────────────────────
  if [[ -d "$VENV_DIR" ]]; then
    info "Existing venv found — checking if healthy..."

    VENV_PY_TEST="$VENV_DIR/bin/python"
    if "$VENV_PY_TEST" --version &>/dev/null 2>&1; then
      ok "Existing venv is healthy — keeping it"
    else
      warn "Broken venv detected (stale path in shebang) — deleting..."
      rm -rf "$VENV_DIR"
      ok "Old venv removed"
    fi
  fi

  # ── Create venv if it doesn't exist (or was deleted) ──
  if [[ ! -d "$VENV_DIR" ]]; then
    info "Creating fresh venv at $VENV_DIR ..."

    if [[ "$OS_TYPE" == "alpine" ]]; then
      $PY_CMD -m venv "$VENV_DIR" || \
        virtualenv "$VENV_DIR" || \
        hard_err "venv creation failed — try: apk add py3-virtualenv"
    else
      $PY_CMD -m venv "$VENV_DIR" || \
        hard_err "venv failed — try: sudo apt install python3-venv python3-full"
    fi

    ok "venv created: $VENV_DIR"
  fi

  VENV_PIP="$VENV_DIR/bin/pip"
  VENV_PY="$VENV_DIR/bin/python"

  # Verify pip works
  if ! "$VENV_PIP" --version &>/dev/null 2>&1; then
    warn "venv pip broken — trying to bootstrap..."
    "$VENV_PY" -m ensurepip --upgrade 2>/dev/null || true
    "$VENV_PY" -m pip install --upgrade pip --quiet
  fi

  "$VENV_PIP" install --upgrade pip setuptools wheel --quiet
  ok "pip upgraded inside venv"

  PIP_CMD="$VENV_PIP"
  RUN_PY="$VENV_PY"

else
  # Termux / macOS / Windows — system pip is fine
  info "Using system pip on $(os_label)"
  $PY_CMD -m pip install --upgrade pip setuptools wheel --quiet
  ok "pip upgraded"
  PIP_CMD="pip"
  RUN_PY="$PY_CMD"
fi


# ══════════════════════════════════════════════════════════
#  STEP 9 — Python packages + config files
# ══════════════════════════════════════════════════════════

step "Installing Python packages & writing config files"

# ── Python packages ───────────────────────────────────────
PACKAGES=( "pycolorx" "yt-dlp" "telethon" "python-dotenv" )
FAILED=()

for pkg_name in "${PACKAGES[@]}"; do
  info "Installing ${pkg_name}..."
  "$PIP_CMD" install -U "$pkg_name" --quiet
  if [[ $? -eq 0 ]]; then ok "$pkg_name"
  else soft_err "$pkg_name FAILED"; FAILED+=("$pkg_name"); fi
done

echo ""
if [[ ${#FAILED[@]} -gt 0 ]]; then
  warn "Failed: ${FAILED[*]}"
  if needs_venv; then
    info "Retry:"
    info "  source $VENV_DIR/bin/activate"
    info "  pip install ${FAILED[*]}"
  else
    info "Retry: pip install ${FAILED[*]}"
  fi
else
  ok "All Python packages installed"
fi

# ── .env ──────────────────────────────────────────────────
if [[ ! -f "$PROJECT_DIR/.env" ]]; then
  cat > "$PROJECT_DIR/.env" << 'EOF'
# ──────────────────────────────────────────────────────────
#  Telegram API Credentials
#  Get from: https://my.telegram.org/apps
# ──────────────────────────────────────────────────────────
# API_ID=123456
# API_HASH=your_api_hash_here
EOF
  ok ".env created"
else
  warn ".env already exists — skipping"
fi

# ── run.sh / run.bat ──────────────────────────────────────
if [[ "$OS_TYPE" == "windows" ]]; then
  cat > "$PROJECT_DIR/run.bat" << EOF
@echo off
cd /d "$PROJECT_DIR"
python main.py
pause
EOF
  ok "run.bat created"
else
  if needs_venv && [[ -d "$VENV_DIR" ]]; then
    cat > "$PROJECT_DIR/run.sh" << EOF
#!/usr/bin/env bash
cd "$PROJECT_DIR" || exit 1
source "$VENV_DIR/bin/activate"
python main.py
EOF
  else
    cat > "$PROJECT_DIR/run.sh" << EOF
#!/usr/bin/env bash
cd "$PROJECT_DIR" || exit 1
python main.py
EOF
  fi
  chmod +x "$PROJECT_DIR/run.sh"
  ok "run.sh created"
fi


# ══════════════════════════════════════════════════════════
#  DONE
# ══════════════════════════════════════════════════════════

echo ""
echo -e "${GREEN}"
echo "  ╔════════════════════════════════════════════════════╗"
echo "  ║              SETUP COMPLETE  ✔                    ║"
echo "  ╚════════════════════════════════════════════════════╝"
echo -e "${RESET}"

echo -e "  ${WHITE}OS       :${RESET}  ${CYAN}$(os_label)${RESET}"
echo -e "  ${WHITE}Project  :${RESET}  ${CYAN}$PROJECT_DIR${RESET}"
echo ""
echo -e "  ${WHITE}Structure:${RESET}"
PNAME="$(basename "$PROJECT_DIR")"
echo -e "    ${CYAN}${PNAME}/${RESET}"
echo -e "    ${CYAN}├── main.py${RESET}"
echo -e "    ${CYAN}├── setup.sh${RESET}"
echo -e "    ${CYAN}├── .env${RESET}"
if [[ "$OS_TYPE" == "windows" ]]; then
  echo -e "    ${CYAN}├── run.bat${RESET}"
else
  echo -e "    ${CYAN}├── run.sh${RESET}"
fi
echo -e "    ${CYAN}├── downloads/${RESET}"
needs_venv && echo -e "    ${CYAN}└── env/${RESET}" || echo -e "    ${CYAN}└── ...${RESET}"
echo ""

if needs_venv && [[ -d "$VENV_DIR" ]]; then
  echo -e "  ${YELLOW}Activate venv first, then run:${RESET}"
  echo ""
  echo -e "    ${GREEN}source env/bin/activate${RESET}"
  echo -e "    ${GREEN}python main.py${RESET}"
  echo ""
  echo -e "  ${WHITE}Or shortcut:${RESET}"
  echo -e "    ${GREEN}bash run.sh${RESET}"
else
  echo -e "  ${WHITE}Run:${RESET}"
  if [[ "$OS_TYPE" == "windows" ]]; then
    echo -e "    ${GREEN}python main.py${RESET}"
  else
    echo -e "    ${GREEN}python main.py${RESET}"
    echo -e "    ${GREEN}bash run.sh${RESET}"
  fi
fi

echo ""
echo -e "  ${YELLOW}Telegram:${RESET} Edit ${CYAN}.env${RESET} → ${CYAN}https://my.telegram.org/apps${RESET}"
echo ""

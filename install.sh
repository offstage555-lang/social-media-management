#!/bin/bash
# One-command install on the owner's MacBook (D-15) or a Linux server (INSTALL_GUIDE.md). Free tools only (D-05); logins stay with the owner.
#
#   ./install.sh <account>            install everything free, then walk through each login one at a time
#   ./install.sh <account> --yes      no questions: install what is free and automatic; logins are listed as NEED
#
# Account name: letters, digits, _ and - (1-40). Test hook SMM_BREW_DIRS=<dir:dir> (where to look for brew).
# Steps: 1 Python 3.10+  2 private .venv + pip install -e "03_Instagram[all]"  3 agents and skills into Claude Code
#        4 account folder  5 every tool in 03_Instagram/team/tools.json (smm.setup_tools: also Docker and the self-hosted
#          Postiz stack, D-20)  6 hourly job (launchd on macOS, systemd user timer on Linux)  7 next step
# Safe to run again (each step checks first). Test hooks: SMM_SKIP_PIP=1, SMM_LAUNCHD_DIR=<dir>, SMM_PYTHON=<python>, SMM_SETUP_PYTHON=<python>.
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(pwd)"
ACCOUNT="${1:-}"
shift || true
FLAGS=("$@")
if [[ -z "$ACCOUNT" || "$ACCOUNT" == -* ]]; then
  echo "Usage: ./install.sh <account> [--yes]"; exit 2
fi
if [[ ! "$ACCOUNT" =~ ^[A-Za-z0-9_-]{1,40}$ ]]; then
  echo "Account name: letters, digits, _ and - only (1-40), e.g. offstage"; exit 2
fi
# Homebrew is in /opt/homebrew/bin (Apple Silicon) or /usr/local/bin (Intel); neither is always on PATH. brew shellenv adds it.
BREW_DIRS="${SMM_BREW_DIRS:-/opt/homebrew/bin:/usr/local/bin}"
brew_env() {
  local d IFS=:
  for d in $BREW_DIRS; do
    if [[ -x "$d/brew" ]]; then eval "$("$d/brew" shellenv)"; export PATH="$d:$PATH"; return 0; fi
  done
  return 1
}
brew_env || true
YES=0; for f in ${FLAGS[@]+"${FLAGS[@]}"}; do [[ "$f" == "--yes" ]] && YES=1; done
say() { printf '\n== %s\n' "$*"; }

# 1. Python 3.10+
say "1/7 Python 3.10+"
PY_SYS="${SMM_PYTHON:-}"
if [[ -z "$PY_SYS" ]]; then
  for c in python3.13 python3.12 python3.11 python3.10 /opt/homebrew/bin/python3 /usr/local/bin/python3 python3; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then PY_SYS="$(command -v "$c")"; break; fi
  done
fi
if [[ -z "$PY_SYS" ]]; then
  if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "NEED PYTHON: Python 3.10+ is missing. Linux server, run once: sudo apt-get install -y python3 python3-venv python3-pip git ffmpeg"; exit 1
  fi
  if ! command -v brew >/dev/null 2>&1; then
    if [[ $YES == 1 ]]; then
      echo 'NEED HOMEBREW: run once in your terminal: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'; exit 1
    fi
    read -r -p "Homebrew is not installed. Install it with the official script (it asks for your Mac password itself)? (y/N) " ans
    [[ "$ans" =~ ^[yY] ]] || { echo "NEED HOMEBREW: stopped; nothing changed."; exit 1; }
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    brew_env || { echo "NEED HOMEBREW: installed, but brew was not found in $BREW_DIRS; open a new terminal and run ./install.sh $ACCOUNT again"; exit 1; }
  fi
  brew install python@3.12
  PY_SYS="$(brew --prefix)/bin/python3.12"
fi
echo "using $PY_SYS ($("$PY_SYS" --version))"

# 2. private virtual environment (Homebrew Python refuses global pip installs)
say "2/7 .venv and Python packages"
[[ -x "$ROOT/.venv/bin/python" ]] || "$PY_SYS" -m venv "$ROOT/.venv"
PY="$ROOT/.venv/bin/python"
if [[ "${SMM_SKIP_PIP:-}" != "1" ]]; then
  "$PY" -m pip install -q --upgrade pip
  "$PY" -m pip install -q -e "$ROOT/03_Instagram[all]"
else
  echo "SMM_SKIP_PIP=1: pip skipped (test)"
fi
export PYTHONPATH="$ROOT/03_Instagram/src${PYTHONPATH:+:$PYTHONPATH}"
export SMM_SETUP_PYTHON="${SMM_SETUP_PYTHON:-$PY}"   # tests may point this at a fake python

# 3. agents and skills into Claude Code (.claude/ at the repo root)
say "3/7 agents and skills"
(cd "$ROOT/03_Instagram" && "$PY" -m smm.install)

# 4. account folder (git-ignored)
say "4/7 account folder accounts/$ACCOUNT"
(cd "$ROOT/03_Instagram" && "$PY" -m smm.runner start --account "$ACCOUNT" >/dev/null && echo "ok")

# 5. every tool: check, install the free ones, then the logins
say "5/7 tools (03_Instagram/team/tools.json)"
(cd "$ROOT/03_Instagram" && "$PY" -m smm.setup_tools --list)
set +e
(cd "$ROOT/03_Instagram" && "$PY" -m smm.setup_tools --account "$ACCOUNT" ${FLAGS[@]+"${FLAGS[@]}"})
TOOLS_RC=$?
set -e

# 6. hourly run (launchd, D-15)
say "6/7 hourly run (launchd on macOS, systemd timer on Linux)"
(cd "$ROOT/03_Instagram" && "$PY" -m smm.setup_tools --account "$ACCOUNT" --timer)

# 7. next human step
say "7/7 next step"
if [[ $TOOLS_RC == 0 ]]; then
  echo "Sab zaroori tools taiyaar. Claude Code mein ye folder kholo aur bolo: \"start, account $ACCOUNT\"."
else
  echo "Kuch logins/steps baaki hain (upar NEED lines). Dobara chalao: ./install.sh $ACCOUNT   (ya CUE se bolo: \"setup tools, account $ACCOUNT\")"
fi
echo "Status: accounts/$ACCOUNT/instagram/board/tools_status.md"
echo "Postiz (scheduler, D-20): python3 -m smm.postiz_stack status   (from 03_Instagram/; full guide: INSTALL_GUIDE.md)"

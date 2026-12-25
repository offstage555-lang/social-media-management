#!/bin/sh
# Thin wrapper for macOS and Linux: find (or, on a Mac, install) Python 3.10+, then run the real installer, install.py.
# Every step after that is Python and the same on every system (INSTALL_GUIDE.md, Deploy targets).
#
#   ./install.sh <account>            install everything free, then walk through each login one at a time
#   ./install.sh <account> --yes      no questions: install what is free and automatic; logins are listed as NEED
#
# Windows: .\install.ps1 <account>    (or: py install.py <account>)
# Test hooks: SMM_PYTHON=<python> (use this interpreter), SMM_BREW_DIRS=<dir:dir> (where to look for brew).
set -eu
cd "$(dirname "$0")"
ACCOUNT="${1:-}"
case "$ACCOUNT" in
  ""|-*) echo "Usage: ./install.sh <account> [--yes]"; exit 2 ;;
esac
if ! printf '%s' "$ACCOUNT" | grep -Eq '^[A-Za-z0-9_-]{1,40}$'; then
  echo "Account name: letters, digits, _ and - only (1-40), e.g. offstage"; exit 2
fi
YES=0
for f in "$@"; do [ "$f" = "--yes" ] && YES=1; done

ok_py() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; }

# Homebrew is in /opt/homebrew/bin (Apple Silicon) or /usr/local/bin (Intel); neither is always on PATH.
BREW_DIRS="${SMM_BREW_DIRS:-/opt/homebrew/bin:/usr/local/bin}"
OLDIFS="$IFS"; IFS=:
for d in $BREW_DIRS; do
  if [ -x "$d/brew" ]; then eval "$("$d/brew" shellenv)"; PATH="$d:$PATH"; export PATH; break; fi
done
IFS="$OLDIFS"

PY="${SMM_PYTHON:-}"
if [ -z "$PY" ]; then
  for c in python3.13 python3.12 python3.11 python3.10 /opt/homebrew/bin/python3 /usr/local/bin/python3 python3; do
    if command -v "$c" >/dev/null 2>&1 && ok_py "$(command -v "$c")"; then PY="$(command -v "$c")"; break; fi
  done
fi
if [ -z "$PY" ]; then
  if [ "$(uname -s)" != "Darwin" ]; then
    echo "NEED PYTHON: Python 3.10+ is missing. Run once: sudo apt-get install -y python3 python3-venv python3-pip git   (Fedora: sudo dnf install -y python3 git)"
    exit 1
  fi
  if ! command -v brew >/dev/null 2>&1; then
    if [ "$YES" = 1 ]; then
      echo 'NEED HOMEBREW: run once in your terminal: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'; exit 1
    fi
    printf "Homebrew is not installed. Install it with the official script (it asks for your Mac password itself)? (y/N) "
    read -r ans
    case "$ans" in y*|Y*) ;; *) echo "NEED HOMEBREW: stopped; nothing changed."; exit 1 ;; esac
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    for d in /opt/homebrew/bin /usr/local/bin; do [ -x "$d/brew" ] && eval "$("$d/brew" shellenv)" && break; done
    command -v brew >/dev/null 2>&1 || { echo "NEED HOMEBREW: installed, but brew is not on PATH; open a new terminal and run ./install.sh $ACCOUNT again"; exit 1; }
  fi
  brew install python@3.12
  PY="$(brew --prefix)/bin/python3.12"
fi
exec "$PY" install.py "$@"

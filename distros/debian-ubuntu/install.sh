#!/bin/sh
# Free-Random-Software installer for Debian / Ubuntu
# (also works for the family: Mint, Pop!_OS, elementary, and friends).
# Idea & icons by pixel mob. Code by Wren. MIT license.
#
# What it does: copies every tool into ~/.local/bin so you can run each
# one by name. No sudo, no package manager, nothing touches your
# system folders. The tools are plain Python 3 — the same files the
# Arch PKGBUILDs install, just placed by hand instead of by pacman.
#
# To update later:  git pull  in this repo, then run this script again.
# To install one:   ./install.sh dice-roller

set -eu

PREFIX="${PREFIX:-$HOME/.local}"
BIN="$PREFIX/bin"
HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
REPO="$(CDPATH= cd -- "$HERE/../.." && pwd)"

TOOLS="bouncing-logo chess-clock dice-roller disk-detective env-check file-renamer indent-fix jsonfmt linecount morse notebox passgen pkg-doctor pkg-forensics pomodoro snapdir syntax-check sys-snapshot terminal-toys text-tools todo-scan"

install_tool() {
    name="$1"
    case "$name" in
        pix-media-player|pixonix-store)
            # These two ship their own installer (files + folders).
            PREFIX="$PREFIX" sh "$REPO/$name/install.sh" >/dev/null
            echo "installed $name"
            ;;
        *)
            src="$REPO/$name/$name.py"
            if [ ! -f "$src" ]; then
                echo "skip: $name (not found in this repo copy)" >&2
                return 0
            fi
            install -Dm755 "$src" "$BIN/$name"
            echo "installed $name"
            ;;
    esac
    if [ "$name" = "bouncing-logo" ]; then
        install -Dm644 "$REPO/bouncing-logo/logo.png" "$PREFIX/share/bouncing-logo/logo.png"
    fi
}

# --- the one hard requirement: python3 ---
if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 is missing, and every tool here needs it. Install it first:"
    echo "  sudo apt install python3"
    exit 1
fi

mkdir -p "$BIN"

if [ $# -gt 0 ]; then
    for t in "$@"; do install_tool "$t"; done
else
    for t in $TOOLS pix-media-player pixonix-store; do install_tool "$t"; done
fi

# --- extras a few tools can use, with this distro's exact package names ---
echo
echo "Extras some tools can use (only if you want those tools):"
python3 -c 'import tkinter' 2>/dev/null || echo "  bouncing-logo needs tkinter:        sudo apt install python3-tk"
command -v mpv >/dev/null 2>&1 || echo "  pix-media-player needs mpv:         sudo apt install mpv"
command -v parec >/dev/null 2>&1 || echo "  terminal-toys equalizer can use:    sudo apt install pulseaudio-utils"

case ":$PATH:" in
    *":$BIN:"*) ;;
    *)
        echo
        echo "$BIN is not on your PATH yet. Add it once:"
        echo "  bash/zsh:  echo 'export PATH=\"$BIN:\$PATH\"' >> ~/.bashrc"
        echo "  fish:      fish_add_path $BIN"
        ;;
esac

echo
echo "Done. Try:  dice-roller 2d6"

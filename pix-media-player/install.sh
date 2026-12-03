#!/bin/sh
# Pix Media Player — installer.
# Engine  -> $PREFIX/bin/pix-media-player        (default PREFIX=/usr/local)
# Modules -> $PREFIX/share/pix-media-player/modules/
# Override the prefix like this:  PREFIX=~/.local ./install.sh
set -e

PREFIX="${PREFIX:-/usr/local}"
HERE="$(cd "$(dirname "$0")" && pwd)"

install -Dm755 "$HERE/pix-media-player" "$PREFIX/bin/pix-media-player"
install -d "$PREFIX/share/pix-media-player/modules"
install -Dm644 "$HERE"/modules/*.py "$PREFIX/share/pix-media-player/modules/"

echo "installed $PREFIX/bin/pix-media-player"
echo "installed modules in $PREFIX/share/pix-media-player/modules/"
echo "note: Pix Media Player needs mpv to play music: sudo pacman -S mpv"

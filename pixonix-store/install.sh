#!/usr/bin/env sh
set -eu

PREFIX="${PREFIX:-/usr/local}"
BINDIR="$PREFIX/bin"
SRC_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

install -Dm755 "$SRC_DIR/pixonix-store" "$BINDIR/pixonix-store"
echo "installed $BINDIR/pixonix-store"

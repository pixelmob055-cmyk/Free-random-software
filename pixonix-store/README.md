# Pixonix-store

Pixonix-store is a small, Nix-style package installer for Arch package files (`.pkg.tar.zst`). It installs packages into your home directory, keeps each package version in its own room, and puts runnable links on your PATH. It does **not** use sudo, and it does **not** touch pacman.

## Install

From this folder:

```sh
./install.sh
```

To install somewhere else (for testing or a custom prefix):

```sh
PREFIX="$HOME/.local" ./install.sh
```

This installs the `pixonix-store` command to `$PREFIX/bin/pixonix-store` (default `/usr/local/bin/pixonix-store`).

## One-time PATH setup

Pixonix-store puts program links in:

```text
~/.pixonix-store/profile/bin
```

If that folder is not on your PATH, add it once (fish):

```fish
fish_add_path ~/.pixonix-store/profile/bin
```

Pixonix-store prints this hint when needed. It never edits your shell config for you.

## Commands

```text
pixonix-store install <file.pkg.tar.zst>
pixonix-store list
pixonix-store remove <name> [<version>]
pixonix-store switch <name> <version>
pixonix-store -version
pixonix-store -help
```

## What it does

- Installs a real Arch package file into `~/.pixonix-store/store/<pkgname>-<pkgver>/`.
- Keeps package versions separate, so versions do not overwrite each other.
- Links programs from the package's `usr/bin/` into `~/.pixonix-store/profile/bin`.
- Records installed packages in `~/.pixonix-store/state.json`.
- Reports package dependencies as information only. Pacman still owns system dependencies.

## Known limitation (v1)

Programs that look for their data files at fixed system paths (for example `/usr/share/<name>/...`) will not find those files when the package lives in a store room, because the room is not `/`. Pure-program packages (scripts and binaries under `usr/bin`) work fully. This is a v1 limit, not a bug; a data-file fix is a later floor.

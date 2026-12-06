# Free-random-software

<img src="mineandcraft/icon.png" width="160" alt="pixel mob's glitch P">

this is an side project of mine all the code is open source, as it is my gift to the linux community. it will contain all of my software that I decide to make on a random Tuesday out of boredom, and feel free to audit it whenever,  cheers.

## Get it from the website — no clone needed

**[pixelmob055-cmyk.github.io/Free-random-software](https://pixelmob055-cmyk.github.io/Free-random-software/)** — browse every project and download just the one you want as a .zip, right from your browser. No `git clone` needed. There are no pre-made packages here — you build it yourself from the project's PKGBUILD with `makepkg -si`, the Arch way. Audit before you build: every file is right there to read, and **pkg-forensics** (below) can check a PKGBUILD for you first.

## Not on Arch? There's a folder for your distro

The tools themselves are plain Python 3 — they run on any Linux distro. Only the installing differs, so [`distros/`](distros/) has a folder per distro family — **Debian/Ubuntu, Fedora, and openSUSE** — each with an installer made for that distro (Arch is already covered by the PKGBUILDs above). Open your distro's folder, run `./install.sh`, done. On a distro that isn't listed yet? The tools still run straight from their folders with `python3` — and open an Issue naming your distro if you'd like a folder for it.

## What's in here

| Project | What it is | How to get it |
| --- | --- | --- |
| **MineANDcraft** (`mineandcraft/`) | A Minecraft addon maker that runs in your web browser. Make weapons, items, food, and now blocks, paint a 16×16 icon, download a real .mcaddon. | [Open the maker](https://pixelmob055-cmyk.github.io/Free-random-software/mineandcraft/) |
| **Bouncing Logo** (`bouncing-logo/`) | 1.2.0 — A logo that bounces around a window, DVD-style, now counting perfect corner hits. The glitch P is the factory default, and it's customizable. | `makepkg -si` in its folder |
| **pkg-forensics** (`pkg-forensics/`) | A small detective for Arch package build files. Run it on a PKGBUILD before you build, and it checks where the downloads come from, whether they're sealed, and whether anything looks sneaky. | `makepkg -si` in its folder |
| **terminal-toys** (`terminal-toys/`) | 1.4.1 — A box of 29 little terminal goodies: pipes, matrix rain, rainbow text, maze, fire, the Game of Life, playable snake and breakout, a spinning donut, fireworks, snow, rain, a starfield, a big clock, plasma, an aquarium, a lava lamp, a solar system, fortunes, a radar, a tunnel, and a faster equalizer that visualizes your real music. | `makepkg -si` in its folder |
| **pomodoro** (`pomodoro/`) | 1.1.0 — A tiny focus timer for the terminal, now with long breaks and a daily tally. | `makepkg -si` in its folder |
| **passgen** (`passgen/`) | 1.1.0 — Make passwords, PINs, and word-based passphrases — offline, with real randomness. | `makepkg -si` in its folder |
| **notebox** (`notebox/`) | A shoebox for little notes, kept in one plain text file. | `makepkg -si` in its folder |
| **disk-detective** (`disk-detective/`) | 1.1.0 — Find where your disk space went — now hunts down your biggest files. | `makepkg -si` in its folder |
| **file-renamer** (`file-renamer/`) | Rename a pile of files with one pattern, safely — dry run first. | `makepkg -si` in its folder |
| **text-tools** (`text-tools/`) | A pocket knife for text: count, sort, uniq, reverse, and more. | `makepkg -si` in its folder |
| **sys-snapshot** (`sys-snapshot/`) | Your machine on one screen, in plain words. | `makepkg -si` in its folder |
| **dice-roller** (`dice-roller/`) | Roll tabletop dice without finding the physical ones. | `makepkg -si` in its folder |
| **morse** (`morse/`) | 1.1.0 — Talk in dots and dashes, both directions — now with a quiz mode to practice. | `makepkg -si` in its folder |
| **snapdir** (`snapdir/`) | Take a timestamped snapshot of a folder before you break it. | `makepkg -si` in its folder |
| **syntax-check** (`syntax-check/`) | Check syntax for Python, JSON, bash, JavaScript, C, Lua, and fish files — using each language's own tool. | `makepkg -si` in its folder |
| **indent-fix** (`indent-fix/`) | A careful formatter: whitespace only, dry run first. | `makepkg -si` in its folder |
| **jsonfmt** (`jsonfmt/`) | Pretty-print, sort, and minify JSON. | `makepkg -si` in its folder |
| **todo-scan** (`todo-scan/`) | Find every TODO, FIXME, HACK, and NOTE you left in a project. | `makepkg -si` in its folder |
| **linecount** (`linecount/`) | Count code, comment, and blank lines per language. | `makepkg -si` in its folder |
| **env-check** (`env-check/`) | What dev tools live on this machine, and which versions. | `makepkg -si` in its folder |
| **chess-clock** (`chess-clock/`) | 1.1.0 — A chess clock in your terminal — SPACE slaps the clock, flag falls at zero. Fischer increment plus Bronstein delay. | `makepkg -si` in its folder |
| **Pixonix-store** (`pixonix-store/`) | An isolated, Nix-style installer for Arch packages: per-version rooms in your home folder, swap versions with one command, pacman never touched. Built by opencode from Wren's spec; all 8 acceptance tests pass (see its TEST-REPORT.md). | `makepkg -si` in its folder, or `sudo ./install.sh` |
| **Pix Media Player** (`pix-media-player/`) | 1.4.0 — Mouse support: click songs, pins and buttons, click settings to change them, wheel to scroll (switch it off in Settings → Mouse); on top of 1.3.0's local tag readers for mp3/flac/ogg/opus/m4a and A-B repeat practice loop; local-files-only CLI music player, modular themes/keymaps, mpv underneath. | `makepkg -si` in its folder, or `sudo ./install.sh` |

## 🧪 Unstable

New projects start here. They're fresh from the workshop and **not fully tested yet** — that's where you come in: download one, try it, break it, and report what happened in [Issues](https://github.com/pixelmob055-cmyk/Free-random-software/issues). You're the tester. When a project proves itself, it graduates to the stable list above. Pixel makes the final call on every graduation.

| Project | What it is | How to get it |
| --- | --- | --- |
| 🧪 **pkg-doctor** (`pkg-doctor/`) | 1.0.0 — Diagnoses package builds: missing source files, checksum mismatches, stale packages — VERDICT: HEALTHY or SICK. | `makepkg -si` in its folder |

## The team

- **pixel mob** — ideas, icons, and the final call on everything.
- **Wren** (AI) — designs and writes the code, and helps audit.

## House rules

- Everything here is open source (MIT). Use it, change it, share it.
- **Audit everything.** Nothing in this repo asks to be trusted blind — that's what pkg-forensics is for.
- Want to help? Ideas through Issues, code through Pull Requests, auditing most of all. No money is involved, on either side. Help is a gift, like the software.
- Pixel decides what gets in.

## A note about AI help

Packages offered to this project get checked for safety before they are accepted. Some of that checking is done with the help of AI (Wren). Pixel is still in school and can't tend to this repo 24/7, so the AI helps audit when he can't — and Pixel makes the final call on everything. If you think a check was wrong, open an Issue and say so.

# Pix Media Player

A VLC-versatile music player for the terminal — archinstall-style
arrow-key menus, an mpv engine, and a brain you can read: one Markdown
memory file.

**Version:** 1.4.0 · **Command:** `pix-media-player` · **License:** MIT

## The Privacy Promise

Pix Media Player **only plays local files. It never touches the
network** — no streaming, no accounts, no album-art downloads, no
lyric lookups, no telemetry. Hand it a streaming link and it refuses:

```
pix-media-player: I only play local files — that is the privacy promise
```

The promise is kept in code, not just in words: the player contains no
fetching machinery at all, and the module loader *scans every module
before loading it* and refuses, by name, any module that reaches for
the network. Metadata (title/artist) is read from inside your files
themselves — ID3v2 for mp3, Vorbis comments for flac, Ogg Vorbis and
Opus, and the ilst atoms of m4a/mp4 — which is local and safe.

## What you need

- Python 3 (standard library only — nothing to pip install)
- **mpv** — the playback engine. On Arch: `sudo pacman -S mpv`
  If mpv is missing, the player tells you exactly that and how to fix it.

## Install

```
sudo ./install.sh
```

That puts the engine in `/usr/local/bin` and the modules in
`/usr/share/pix-media-player/modules/`. Use another prefix with
`PREFIX=~/.local ./install.sh`.

## Using it

```
pix-media-player              open the player
pix-media-player <file>       open and play that file
pix-media-player <folder>     open with that folder's songs added for this run
pix-media-player -version     print the version
pix-media-player -help        short help
```

The menu works like the Arch installer: **↑/↓** to move, **Enter** to
choose. The top rows are buttons — **↪ Resume** (when you left a song
mid-way), **▶ Shuffle all**, **＋ add directory**, **⟳ Rescan**,
**⚙ Settings**, **⏻ Quit** — then your pinned folders, then every song
found in your remembered directories.

### Keys — default keymap

| Key | Does |
| --- | --- |
| ↑ / ↓ | Move the highlight |
| Enter | Play the song / choose the button |
| Space | Pause / resume |
| ← / → | Seek −/+ your seek step (10s to start) |
| + / − | Volume up / down |
| n / p | Next / previous song |
| s | Shuffle on/off |
| l | Loop: off → all → one |
| z / x | Speed down / up (0.25 steps) |
| / | Search — type to filter the list, Enter back, Esc clears |
| [ | A-B repeat: mark point **A** at the current position |
| ] | A-B repeat: mark point **B** — playback jumps back to A and loops |
| \ | A-B repeat: clear the markers |
| q | Quit (saves your place first) |

### A-B repeat

Learning a riff, a solo, or a language drill? Play the part once, press
**[** where it starts, then **]** where it ends. From then on the player
hops straight back to A each time it reaches B, so that stretch repeats
until you press **\** to clear it. The now-playing line shows the
markers (`A-B 1:12–1:20`), and the loop disappears by itself when you
start another song. It is local, live, and it never edits the file.

### Keys — vim keymap

Pick it in Settings → Keymap. `j`/`k` move, `h`/`l` seek, `L` cycles
the loop; everything else matches the default keymap. The hint line at
the bottom is generated from the active keymap, so it always tells the
truth.

### Mouse

If your terminal forwards mouse events (most xterm-family terminals
do), **click a row to choose it**. Click a song to play it, a pin to
open that folder, a button to run it. In Settings a click selects the
row and steps its value (text rows open the editor); on Modules and
Pins it selects the row. The
scroll wheel moves the highlight like ↑/↓. Clicks on the header, the
status line, the frame border, or outside the frame are ignored.

Mouse reporting is on by default. Turn it off in **Settings → Mouse**
(or set `mouse: off` in the memory file) if you would rather keep
plain click-drag text selection in your terminal — keyboard controls
work either way. While mouse reporting is on, most terminals let you
select text with **Shift+drag**.

## The memory file

Everything the player knows lives in **one file**:

```
~/.config/pix-media-player/PIX-MEDIA-PLAYER-MEMORY.md
```

Your directories, every setting, your pins, and where you left off —
all in plain Markdown you can open and read. It looks like this:

```markdown
# PIX-MEDIA-PLAYER-MEMORY

## Directories
- /home/you/Music

## Settings
- volume: 70
- shuffle: off
- loop: off
- speed: 1.0
- seek_step: 10
- resume: on
- recursive: on
- theme: ember
- keymap: default
- show_progress: on
- show_hints: on
- mouse: on
- time_display: both
- header_text: Pix Media Player
- start_view: menu

## Pins
- Road trip: /home/you/Music/road-trip

## Last session
- file: /home/you/Music/example-song.mp3
- position: 83
- queue_index: 4
```

There is no other config, cache, or database. If the file ever gets
corrupted, the player starts fresh and rewrites a valid one — it never
crashes over its own brain.

## Tags — title and artist, locally

The now-playing line shows the **title** and **artist** written inside
the file, falling back to the file name when a track has no tags. The
readers are pure Python, standard library only, and open the local file
— mp3 (ID3v2), flac (Vorbis comments), Ogg Vorbis and Opus (comment
header), and m4a/mp4 (ilst atoms). A malformed or tagless file is not
an error: it still plays, under its file name.

## Window size

The interface fits your terminal, live. The frame caps at 100 columns
and centers on wide windows, uses the full width on narrow ones, and
re-lays itself out the moment you resize — progress bar, lists, and
all. Long song names and paths are cut short with a "…" instead of
spilling over the frame. Shrink the window below 48×12 and the player
politely asks for a bigger window instead of drawing a broken frame.

## Configuring it — two ways

**The main way: the Settings screen.** Choose **⚙ Settings** in the
menu. One row per setting; ←/→ (or Enter) changes the value, and every
change is saved to the memory file *immediately* — no save step to
forget. Volume, seek step, resume, shuffle/loop/speed starting states,
recursive scanning, keymap, theme, progress bar, key hints, mouse
support, time display, the header text in the frame (make it greet you
by name), and the start view are all there. The Settings screen also holds:

- **🧩 Modules** — every module the loader found, with its honest
  status: ✓ loaded, ⚠ skipped (with the reason), ✕ refused (with the
  reason — the privacy refusal shows here in full).
- **📌 Pins** — pin favorite folders as your own menu buttons.

**The second way: edit the memory file.** It is plain Markdown on
purpose. Change `volume: 70` to `volume: 41` in any text editor and
the player honors it on the next start. Unknown keys are ignored, bad
values fall back to defaults, nothing crashes.

## Themes

Thirteen themes ship, each a tiny module file: **Ember** (the default —
warm dark, ember orange), **Crimson**, **Leaf**, **Sky**, **Grape**,
**Rose**, and **Mono** — plus the **Screen of Death** family, six themes
with a sense of humor about fatal errors: **BSOD** (Windows blue),
**GSOD** (Insider green), **PSOD** (VMware purple), **RSOD** (red),
**Black Screen** (Windows 11's black), and **Guru Meditation** (Amiga
red-on-black). Switch in Settings → Theme. A theme is just
five hex colors plus glyphs — copy one, change the values, drop it in
`~/.config/pix-media-player/modules/`, and it appears in the list.

## Modules — fully modular

The engine knows almost nothing; modules know everything else.

- Built-in modules live in `modules/` next to the engine (installed:
  `/usr/share/pix-media-player/modules/`). If you run the engine from
  its own checkout, the checkout's modules win over any older installed
  copy — what you see is what you're testing.
- **Your** modules live in `~/.config/pix-media-player/modules/` and
  override built-ins with the same file name.
- Rename a module to start with `_` to disable it.
- A broken module is skipped with one plain warning line — it can
  never take the player down.
- A module that reaches for the network is **refused by name** — the
  privacy promise binds modules too.

Module kinds: **engine** (playback backends — mpv ships), **theme**,
**keymap**, and **feature** (extra screens, keys, and settings — the
sleep timer ships as the worked example).

### Writing a module

Start from `modules/_template.py` — it is commented end to end and is
never loaded itself (the `_` prefix). A feature module is one
`register(api)` function; the api offers `add_menu_button`,
`add_setting`, `add_key`, `on_tick`, plus `queue`, `memory`,
`setting`/`set_setting`, `playback()`, `set_volume`, `pause`, and
`notify`. Themes and keymaps are pure data — see `ember.py` and
`keymap-default.py`.

## One honest limit

The terminal itself is not ours: your font, your window size, and how
many colors your terminal can show belong to your terminal emulator.
Everything *inside* the frame is customizable; the frame hangs in a
window the player doesn't own. On a limited terminal the player falls
back to the nearest standard colors and keeps playing.

## House rules

- The player never deletes, moves, renames, or modifies your music.
- It refuses to run as root. It is a personal player.
- Errors are plain, prefixed `pix-media-player: `, never a traceback.

Ideas & design by pixel mob · Code by Wren · Built to the spec in
`Spec — Pix Media Player.md` (18 acceptance tests; see TEST-REPORT.md).

# Pix Media Player — TEST-REPORT

- **Project:** Pix Media Player 1.0.0 (v1.0.1 fix section appended at the end)
- **Built by:** Wren (opencode died mid-build; Wren took over, per pixel mob)
- **Date:** Dec 3, 2026
- **Machine:** Muse's build VM — Ubuntu, Python 3.12.3, **no mpv installed**
  (target machine is pixel mob's Arch laptop, Python 3.14, where mpv will
  be installed with `sudo pacman -S mpv`)
- **Result: 17 PASS · 0 FAIL · 1 BLOCKED**

## How the tests were run (honestly)

- The CLI tests (1, 2, 5, root half of 8) ran the real binary directly.
- The UI tests drove the **real curses interface through a pty** (24×80,
  application-mode arrow keys, exactly what a terminal sends), running as
  user `nobody` because the player refuses root.
- The build VM has no mpv, so for UI tests the player ran in a **test
  copy** whose `modules/mpv.py` was swapped for a stub backend that
  implements the same engine contract with a wall-clock position. The
  engine and every other module under test were byte-identical to the
  shipped build — that swap is precisely what the modular design is for.
  The shipped build was never touched by the stub.
- Fixture audio: two 30-second pure-Python WAV sine tones (440 Hz / 660 Hz).
- Logic-level checks (palette values, loader override resolution) are
  marked as such below.

## The 18 acceptance tests

| # | Test | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Version & help | **PASS** | `-version` printed exactly `Pix Media Player 1.0.0`, exit 0. `-help` exit 0. Bare run with no terminal: plain `pix-media-player: I need a real terminal to open in`, exit 1, no traceback. |
| 2 | No mpv | **PASS** | Real build, mpv absent from PATH: exit 1 with the exact line `pix-media-player: mpv is not installed — install it with: sudo pacman -S mpv`, no traceback. (Availability is checked before the terminal check, so the message appears even without a tty.) |
| 3 | Fresh memory | **PASS** | First start in an empty HOME created `~/.config/pix-media-player/PIX-MEDIA-PLAYER-MEMORY.md` with the `# PIX-MEDIA-PLAYER-MEMORY` header and the Directories / Settings / Pins sections, all 14 default settings present. Clean exit 0. |
| 4 | add directory persists | **PASS** | Through the real UI: Enter on "add directory", typed the fixture path, Enter. Memory file gained `- /tmp/pmp-tests/fixtures`; a restart listed both fixture songs in the menu. |
| 5 | Privacy refusal | **PASS** | `pix-media-player https://example.com/song.mp3` → exact refusal `pix-media-player: I only play local files — that is the privacy promise`, exit 1. Code scan of the engine and all 12 shipped modules for network imports (`urllib`/`requests`/`http.client`/`ftplib`/`telnetlib`), `AF_INET`, `create_connection`, and download tools (`curl`/`wget`): **zero hits**. (The engine's own scanner assembles its forbidden tokens from string fragments so the scanner file itself stays clean under this scan.) |
| 6 | Playback controls | **BLOCKED** | No mpv binary exists on the build VM (`which mpv` is empty) and none was obtainable without sudo/network installs, so playback through real mpv could not be exercised — **not faked**. Supporting evidence through the stub backend + real UI: play tone1 → pause → resume → next landed on tone2, with the stub's recorded state agreeing at each step (`path`/`paused` values verified). The mpv module itself is a complete JSON-IPC implementation (unix socket, `loadfile`, property get/set, end-file events, `--no-video`) that compiles clean and passes test 2's availability path; it needs its first real run on the laptop. |
| 7 | Resume | **PASS** | Played tone1 through the UI, waited ~3 s, paused (which saves), quit. Memory's Last session: `file: …/tone1.wav`, `position: 3`. Restart showed `↪ Resume: tone1.wav at 0:03`. |
| 8 | Corrupt memory + root refusal | **PASS** | Memory file replaced with garbage: player started fresh, rewrote a valid file, exited 0, no traceback. Run as root: exit 1, `pix-media-player: I will not run as root — I am a personal player`. |
| 9 | The rice | **PASS** | Logic check: `ember.py`'s palette equals the spec's hex values exactly (`#14100C/#F5EAD9/#C9B391/#FFA942/#FF7847`). UI: framed menu with the header in the top border rendered on xterm-256color (custom-RGB color escapes observed in the pty stream). On `TERM=xterm` the player ran with fallback colors, reached the menu, exited 0, no traceback. (Colors themselves can't be eyeballed headless; the palette data and the render path are what was verified.) |
| 10 | Settings round-trip | **PASS** | In the Settings screen: seek step → 30, theme → crimson. Memory showed `- seek_step: 30` and `- theme: crimson` after quit. Hand-edited `- volume: 41` into the memory file; on restart the Settings screen showed 41. |
| 11 | Drop-in module | **PASS** | A new theme `ocean.py` dropped into `~/.config/pix-media-player/modules/` appeared in the Settings Theme picker with no change to built-in files. Loader-level check: a user `ember.py` with accent `#123456` overrode the built-in Ember (the loader resolved the user module). |
| 12 | Broken module survives | **PASS** | A user module with a syntax error produced the startup line `pix-media-player: skipped module broken — …`, the player reached the menu and exited 0. |
| 13 | Network module refused | **PASS** | A user module importing `urllib.request` produced `pix-media-player: refused module evil — it reaches for the network, and that breaks the privacy promise`; it was never loaded and the player ran normally. |
| 14 | Disable switch | **PASS** | The same module renamed to `_evil.py` produced no refusal line and was not loaded; the player ran normally. |
| 15 | Keymap switch | **PASS** | Settings → Keymap → vim persisted `- keymap: vim`. Restart showed vim hints (`j/k move …`) in the footer; pressing `j` moved the highlight and Enter opened the add-directory prompt. Switched back to default in Settings (navigating the main menu with `j`, as the vim keymap demands) and `- keymap: default` persisted. |
| 16 | Modules screen | **PASS** | With the broken and network modules from tests 12–13 present, Settings → 🧩 Modules listed every module with its status: `✓ loaded` for the shipped set, `⚠ skipped` with the reason for the broken one, `✕ refused` with the privacy reason for the network one. |
| 17 | Display round-trip | **PASS** | Header text set to `Pixel's Player` and progress bar set to off in Settings; both persisted in the memory file. Restart (playing a song): the frame's top border showed `Pixel's Player` and no `●` progress track was rendered. |
| 18 | Pins | **PASS** | Pinned the fixture folder as `Test Mix` in the Pins manager: the main menu showed `📌 Test Mix`, the memory file's `## Pins` held `- Test Mix: /tmp/pmp-tests/fixtures`, the pin survived a restart, and deleting it in the manager removed it from the memory file. |

## Bugs found during the build (and fixed before this report)

1. **Crash on first draw** — the highlight-bar fills called the text
   helper without its width argument; the player died on its first
   frame. Found by driving the real UI; fixed in all five places.
2. **Spaces vanished in prompts** — the spacebar produces a `SPACE`
   token, but the prompt and search editors only accepted single
   characters, so "Test Mix" was saved as "TestMix" and any path with
   a space would have failed. Found by test 18; fixed in both editors.
3. **Speed printed as `1` instead of `1.0`** in the memory file;
   formatting aligned with the spec's example.

## Interpretations (where the spec left a choice)

- The engine contract gained two small, documented extensions in
  `mpv.py`: `play(path, start=…)` (needed by Resume) and `poll()`
  returning `"ended"` (needed for auto-advance). Both are documented
  in the module and in `_template.py`.
- `metadata()` reads ID3v2 tags (mp3) in pure Python; other formats
  fall back to the file name, as the spec allows ("filename when no
  tags"). FLAC/OGG tag reading is a v2 candidate.
- The `## Last session` section is written only when a last session
  exists; a brand-new memory file has the other three sections.
- Choosing **Shuffle all** also turns the shuffle setting on (it is a
  shuffle playback, after all) and remembers that, like every setting.
- A nonexistent CLI path gets `pix-media-player: that is not a file or
  folder on this computer` (the spec fixes exact wording only for the
  URL, add-directory, and mpv cases).
- Settings/Pins/Modules sub-screens navigate with literal arrow keys,
  as the spec's own Settings description specifies; the keymap modules
  govern the main screen and playback keys.

## pkg-audit (repo readiness)

The build folder carries a repo-style `PKGBUILD` (pkgname
`pix-media-player`, depends `python` + `mpv`) whose sha256sums are the
real hashes of the built files, plus the repo's standard MIT `LICENSE`
(sha256 `c3a08d707aef210627761c9e8e6780f5be4ed0ea8507d67cab78e0754c6e495e` —
matches). `install.sh` was also exercised with a throwaway PREFIX and
produced the exact installed layout.

pkg-audit verdict on the PKGBUILD:

> Question 1 (Where does it come from?): ok — github.com
> Question 2 (Is it sealed?): ok — sha256sums has a real seal (not SKIP)
> Question 3 (Does it do anything sneaky?): no danger signs found by
> these checks — with the tool's own caveat that this does not prove
> safety and reading the package yourself is still the real audit.

## v1.0.1 — the runaway-skip fix (Dec 3, 2026)

**Field report (pixel mob's laptop):** with v1.0.0 installed, the player
sometimes cycled through songs uncontrollably. His videos showed tracks
genuinely starting (`[playing]`, correct durations, position 0:00→0:01)
and then being skipped after ~1 second, across mp3 and opus files; his
screenshot showed a `KeyboardInterrupt` traceback out of the mpv
module's IPC wait (he had to Ctrl+C to escape). A restart "kinda fixed
it" — a timing-sensitive bug on the 2-core Celeron.

**Root cause (found in the shipped code):** in `modules/mpv.py`,
`_Ipc._handle` treated *every* mpv `end-file` event as a finished track:

```python
if msg.get("event") == "end-file":
    self._ended = True
```

It ignored the event's `reason`. mpv fires `end-file` with reason
`"stop"` whenever a `loadfile … replace` unloads the playing track —
and `play()` always uses replace. So every track change planted a
spurious "ended"; the next `_tick` consumed it, `_on_ended()` advanced
again, that advance issued another replace → another `end-file(stop)`:
a self-sustaining skip chain, ~one skip per tick + IPC round-trip.
Second bug in the same story: `KeyboardInterrupt` is a `BaseException`,
so none of the `except Exception` nets (`_tick`, `run()`, `main()`)
caught it as it rose out of `_Ipc.command()`'s `time.sleep(0.01)` wait
loop — hence the traceback, against the spec's no-tracebacks rule.

**What changed:**

- `modules/mpv.py` — `_handle` only counts `end-file` with reason
  `"eof"` or `"error"` as a track ending; `"stop"`/`"quit"`/`"redirect"`
  are ignored. `play()` drains any stale end signal before loading.
  `position()`/`duration()` swallow IPC errors and answer `None`
  ("unknown"), never raise.
- `pix-media-player` (engine) —
  - End-detection is *armed* only once playback is confirmed (a real
    position seen for the track) or `END_ARM_TIMEOUT` (3 s) has passed;
    while disarmed the end signal is not even consumed, so a genuine
    end during the grace period is still honored once armed. "No
    answer" never means "ended".
  - Runaway brake: a track ending within `FAST_END_SECONDS` (2 s) of
    starting counts as a fast end; `FAST_END_LIMIT` (3) in a row stops
    the skipping, stays on the current track, and shows
    `pix-media-player: "<name>" would not play — skipping stopped`.
    Manual navigation resets the count.
  - All backend position/duration reads go through `_safe_position()` /
    `_safe_duration()` (the draw loop, pause, and last-session saving
    previously called the backend unguarded).
  - Ctrl+C: `KeyboardInterrupt` is caught in `Player.run()`, in
    `main()` around `curses.wrapper`, and in the `__main__` guard —
    quiet exit, terminal restored, exit code 0.
- Version bumped to **1.0.1** everywhere (engine docstring, `VERSION`,
  help text, README, PKGBUILD `pkgver=1.0.1`, `pkgrel=1`). PKGBUILD
  sha256sums recomputed from the final files and machine-verified:
  all 14 sums match the shipped bytes (only the engine and
  `modules/mpv.py` changed).

**Regression tests (run for real, same pty/stub method as v1.0.0;
oracle = the memory file's Last session entry, rewritten on every
track change):**

| # | Test | Result | Evidence |
| --- | --- | --- | --- |
| R1 | Misbehaving backend (position/duration randomly return None, raise, or stall 0.6 s; poll never ends) | **PASS** | After 7 s the current track was still tone1 (`last file = …/tone1.wav`); clean exit 0, no traceback. |
| R2 | Instant-end backend (poll reports "ended" every tick) | **PASS** | Player advanced tone1→tone2→tone3, then the brake tripped: it stayed on tone3 at +3 s and +6 s, and the pty stream shows the exact rendered line `pix-media-player: "tone3.wav" would not play — skipping stopped`. Clean exit 0. |
| R3 | Normal backend, genuine end at ~2.6 s | **PASS** | Advanced exactly once to tone2, no brake message, clean exit 0. |
| R4 | Ctrl+C while parked inside a backend position wait | **PASS** | SIGINT sent 2 s in: exit code 0, zero `Traceback`/`KeyboardInterrupt` text in the pty output. |
| R5 | Shipped `_Ipc._handle` reason filtering (unit test of the real module) | **PASS** | `stop`/`quit`/`redirect` → not ended; `eof`/`error` → ended; `take_ended()` drains. |
| R6 | v1.0.0 key checks re-run | **PASS** | `py_compile` clean on engine + all 12 modules; `-version` prints exactly `Pix Media Player 1.0.1`; privacy scan of engine + modules: zero hits; run as root → `pix-media-player: I will not run as root — I am a personal player`, exit 1; real build with no mpv → the exact mpv-missing line, exit 1. |

Harness, stubs, and raw pty captures: `/tmp/pmp101/` on the build VM
(`run_tests.py`, `stubs/{abuse,instant,normal,slow}.py`,
`out-*.bin`). Still outstanding, as with v1.0.0: a live run against
real mpv on pixel mob's laptop.

**PKGBUILD fix (later the same day):** the v1.0.1 PKGBUILD as first
written could not be built — running `makepkg -si` in the repo's
`pix-media-player/` folder failed on the laptop with
`ERROR: mpv.py was not found in the build directory and is not a URL`.
makepkg looks up local sources by their plain filename in the
PKGBUILD's own directory, so the twelve `modules/*.py` source entries
never resolved (v1.0.0 was installed via `install.sh`, so this never
surfaced). The PKGBUILD now lists only the two files that sit beside
it as sources (`pix-media-player`, `LICENSE`, with matching
sha256sums), and `package()` installs the modules from the source
tree (`$startdir/modules/*.py`) into
`/usr/share/pix-media-player/modules/`. The engine and module files
are unchanged. Verification: `makepkg` is not available on the build
VM, so makepkg's behaviour was simulated step by step — both sources
resolve by plain filename with matching sha256sums, and a real run
of the PKGBUILD's `package()` into a scratch root produced exactly
the intended tree (engine at `usr/bin/pix-media-player` mode 755,
all 12 modules and the LICENSE at mode 644, every file's sha256
identical to its source). A confirming `makepkg -si` on the laptop
is still the final proof.

## v1.1.0 — the UI scales with the terminal window (Dec 3, 2026)

**Ask (pixel mob):** make the interface support scaling — the UI
should fit the terminal window, live — or say plainly if that is
unstable. Verdict: it is not unstable; it is built and tested below.
Only the engine changed (`modules/` untouched, `mpv.py` still
`1a90b01b…`). New engine sha256:
`7eb82c98b8d1a6868d38f979a75e55700a0161e8e092ec31df46476500c99d62`.
Version bumped to **1.1.0** (engine docstring, `VERSION`, help text,
README, PKGBUILD `pkgver=1.1.0`, `pkgrel=1`, sha256sums recomputed —
both sums machine-verified, and `package()` simulated into a scratch
root producing the exact intended tree; `install.sh` also exercised
with a throwaway PREFIX). **Not published** — per the stable policy
this ships only after pixel mob's laptop test.

**What the v1.0.1 code did about terminal size (the audit):**

- `draw()` read `getmaxyx()` fresh on every draw and the engine
  redraws every 250 ms tick, so layout loosely followed the size —
  but the frame was `win.box()` on the whole screen: always the
  **full terminal width**, no cap, no centering. On a 200-column
  window the menu sprawled across all 200 columns.
- `_add()` clipped over-long text by slicing — a hard mid-word cut,
  **no ellipsis** — and never checked `y` against the height (the
  `curses.error` net caught the fallout).
- The Settings screen drew values at a **fixed column 34**: at 40
  columns a value had ~4 visible characters.
- List windowing (scroll-follow) already existed on all four list
  screens; the progress bar already scaled with the full width.
- **KEY_RESIZE was not handled — and worse, it leaked.** A resize
  makes `getch()` return `curses.KEY_RESIZE` (410); `_token()`'s
  fallthrough turned that into `chr(410)` = `'ƚ'`, a printable
  character, so resizing **while a text prompt was open typed a `ƚ`
  into the prompt** (and into the search filter while searching).
- **No minimum-size guard:** at small sizes the status line, hints,
  and list rows overlapped and the header was hard-clipped. (No crash
  at 40×10 — the try/except nets held — but the frame was a mess.)

**What changed (engine only):**

- **Responsive frame:** `draw()` computes the frame from the live
  size on every draw — `fw = min(w, 100)`, centered
  (`x0 = (w − fw) // 2`); narrow terminals use the full width. The
  border is drawn piece by piece (`hline`/`vline`/`addch`, guarded)
  instead of `win.box()`, and every `_draw_*` helper works in
  frame-relative coordinates with `_add()` applying the offset, so
  the main menu, song list, Settings, Modules, Pins, and prompts all
  lay out inside the frame. No hard-coded content widths remain
  (the Settings value column now sits at `min(34, max(22, w − 16))`).
- **Progress bar:** the track length follows the frame's inner width
  (`max(2, inner_w − 2)`), verified 76 cells at 80 cols and 96 at a
  capped 100-col frame in a 200-col window.
- **Truncation:** song names, the now-playing title/artist, the
  status line, header text, Settings labels/values, Modules lines,
  and Pins labels now end in "…" when cut (`ellipsize()`), never
  overflow and never wrap into the border.
- **Live resize:** `KEY_RESIZE` is intercepted in `run()` — the
  window is cleared and the next draw lays out from the fresh size;
  `_token()` also refuses it defensively (the `ƚ` leak is gone).
- **Too-small guard:** below 48×12 the player draws a plain centered
  two-line message — `pix-media-player: window too small` /
  `resize to at least 48x12` — instead of a frame. `_add()` is now
  bounds-guarded by arithmetic (y-range and room checks) on top of
  the existing `curses.error` net.
- Preserved: all 7 themes, both keymaps, settings, the privacy rule
  (scan still clean), and every v1.0.1 skip fix (regression suite
  below).

**Tests (same pty/stub method as before; screens scraped with pyte;
the tested engine copy is byte-identical to the build tree):**

| # | Test | Result | Evidence |
| --- | --- | --- | --- |
| S1 | Sizes 200×50, 120×40, 80×24, 60×20, 48×12: frame geometry (cap + centering), menu visible, selection moves, clean quit | **PASS** (25/25 checks) | Corners at the computed (fw, x0) at every size — e.g. fw=100, x0=50 at 200 cols; x0=10 at 120 cols; full width at ≤100 cols. No traceback anywhere. |
| S2 | 40×10 (below minimum) | **PASS** | Both too-small lines rendered, centered; no frame; keys still safe; clean quit. |
| S3 | Settings at 60×20 and 48×12 | **PASS** | Screen reached by real key navigation; Volume row shows its value `70` at both widths (previously clipped to ~4 chars at narrow widths); no traceback. |
| S4 | Progress track scales | **PASS** | Track run measured on the rendered screen: 76 cells at 80×24, 96 cells at 200×50 (100-col frame). |
| S5 | Mid-run resize 80×24 → 120×40 → 40×10 → 80×24 | **PASS** | Frame re-centers at the new size, old corner gone (no stale artifacts), too-small message at 40×10, menu fully restored on the way back. |
| S6 | Resize *during* a text prompt (add directory) | **PASS** | Prompt survives a resize to 100×30, the typed path is accepted (`Added /tmp/pmp110/extra`, persisted to the memory file), and no `ƚ` appears anywhere — the old KEY_RESIZE leak is fixed. |
| S7 | All 7 themes render at 80×24 | **PASS** | ember, crimson, leaf, sky, grape, rose, mono: menu rendered, clean quit, no traceback. (Colors still can't be eyeballed headless — same honesty note as test 9.) |
| S8 | Absurd sizes 20×5, 12×4, 30×3, plus 47×12 / 48×11 just below the minimum | **PASS** | Too-small message where it fits; where even the message cannot fit (20 cols < the 34-char line) the player still runs and quits cleanly — survival, not prettiness, is the guarantee there. |
| R1–R5 | v1.0.1 regression suite re-run against the 1.1.0 engine | **PASS** | R1 abuse backend: still on tone1 after 7 s. R2 instant-end: brake tripped, holds on tone3, exact brake line rendered. R3 genuine end: advanced exactly once to tone2, no brake. R4 Ctrl+C inside a 30 s backend wait: exit 0, no traceback. R5 shipped `_Ipc._handle`: stop/quit/redirect ignored, eof/error counted. |
| R6 | Static checks | **PASS** | `py_compile` clean on engine + all 12 modules; `-version` prints exactly `Pix Media Player 1.1.0`; privacy scan of engine + modules: zero hits; run as root → the root refusal, exit 1; real build with no mpv → the exact mpv-missing line, exit 1. |

Harness and captures: `/tmp/pmp110/` on the build VM (`rig.py`,
`test_ui.py` — 56/56 checks, `test_more.py` — 35/35 checks, stub
backend in `build/modules/mpv.py`, fixtures in `fixtures/`).

**Honest limits:** playback still ran through the stub backend (no
mpv on the VM — unchanged from v1.0.0/v1.0.1); rendered colors can't
be eyeballed headless; pyte renders the line-drawing characters as
their DEC source letters, so border assertions were made on those
equivalents (positions exact). The final proof, as ever, is a live
run on pixel mob's laptop.

## v1.2.0 — the Screen of Death theme family (Dec 3, 2026)

**Ask (pixel mob):** add a Blue Screen of Death skin for the music
player, plus variations — green, purple, and others. Themes in this
player are palette-only modules (five hex colors + glyphs; the layout
never changes per theme), so the whole family is six new files in
`modules/` and **no engine logic changes** — the engine only gained
its version strings. New engine sha256:
`59af89da961c2a0d3416e7f6a12be8ea2a27e8f0b0c2ad154478a43cc9cedece`
(the change vs 1.1.0 is the three `1.2.0` strings). `modules/mpv.py`
untouched, still `1a90b01b…`. Version bumped to **1.2.0** (engine
docstring, `VERSION`, help text, README — including the new family
line in Themes — PKGBUILD `pkgver=1.2.0`, `pkgrel=1`, sha256sums
recomputed and machine-verified; `package()` simulated into a
scratch root: the exact intended tree, now **18** module files).
**Not published** — local build only, per pixel mob's instruction;
it ships when he says so.

**The family** (theme ids follow the existing convention — `NAME`,
`THEME["name"]`, and file stem are one lowercase token, which the
memory file's theme validator `^[A-Za-z0-9_-]+$` requires; the full
names live in each module's header comment and the README):

| Theme | bg | text | muted | accent | accent2 | The real screen |
|---|---|---|---|---|---|---|
| `bsod` | `#0078D7` | `#FFFFFF` | `#C7E8FF` | `#FFFFFF` | `#7FD4FF` | Windows Blue Screen of Death (modern blue) |
| `gsod` | `#107C10` | `#FFFFFF` | `#C6EFCE` | `#FFFFFF` | `#7BE382` | Windows Insider Green Screen of Death |
| `psod` | `#5B2A86` | `#FFFFFF` | `#DCCBF2` | `#FFFFFF` | `#C39BFF` | VMware ESXi Purple Screen of Death |
| `rsod` | `#A4262C` | `#FFFFFF` | `#F8D7D9` | `#FFFFFF` | `#FF9E9E` | Windows Red Screen of Death |
| `black` | `#000000` | `#FFFFFF` | `#8C8C8C` | `#FFFFFF` | `#BFBFBF` | Windows 11 Black Screen of Death — pure black/stark white, where Mono is grayscale |
| `guru` | `#000000` | `#FF0000` | `#C00000` | `#FF0000` | `#FF5252` | Amiga Guru Meditation — red text on black; Crimson only wears red as an accent on near-black |

**Readability:** the selection bar is drawn as the theme's *bg* color
on its *accent* color (`P_HIGHLIGHT = (bg, accent)`), so the bright
death screens take a white accent and the bar becomes their own
color on white — blue-on-white, green-on-white, purple-on-white,
red-on-white — high contrast, and exactly how those screens feel.
The Guru's bar is black on red, like its flashing border.

**Tests** (pty + pyte harness, `/tmp/pmp110/test_v120.py`, stub
backend; tested copy byte-identical to this build tree):

| # | Check | Result | Evidence |
|---|---|---|---|
| T1 | Each new theme: main menu at 80×24 | **PASS** | Menu rendered, frame intact, alive, no traceback — 6/6 themes. |
| T2 | Each new theme actually applied | **PASS** | Stronger than a screenshot: the raw pty stream's OSC 4 palette definitions (slots 100–104 = bg, text, muted, accent, accent2) match each module's hex palette with max per-channel diff ≤ 1 (ncurses quantizes slightly). pyte's own cell attributes can't show this — it maps the custom slots to the stock xterm cube — so the wire bytes are the evidence. |
| T3 | Each new theme: now-playing screen | **PASS** | Launched on a fixture track with the calm stub: track shown, palette on the wire matches, no traceback, clean quit — 6/6 themes. |
| T4 | Settings theme picker lists 13 themes | **PASS** | Real key navigation into Settings → Theme, then → cycled through all values: exactly {black, bsod, crimson, ember, grape, gsod, guru, leaf, mono, psod, rose, rsod, sky}. |
| T5 | Modules screen shows the family loaded | **PASS** | `✓ bsod (theme, …) — loaded` and likewise gsod, psod, rsod, black, guru — no ⚠/✕, no refusal (the privacy scan passes them; they are pure data, no imports). |
| R1/R3 | v1.0.1 regression spot checks | **PASS** | Full `test_more.py` re-run against the 1.2.0 engine: **35/35** — R1 abuse backend still on tone1, R2 brake trips and holds, R3 genuine end advances exactly once, R4 Ctrl+C exits 0, R5 `_Ipc` reason filtering, all 7 original themes render, extreme sizes behave. |
| R6 | Static checks | **PASS** | `py_compile` clean on engine + all 18 modules; `-version` prints exactly `Pix Media Player 1.2.0`; privacy scan of the six new modules: zero network hits (the only scan hits anywhere remain mpv.py's documented local unix socket); run as root → the root refusal, exit 1; real build with no mpv → the exact mpv-missing line, exit 1. |

v1.2.0 suite total: **47/47** (`test_v120.py`) + **35/35**
(`test_more.py` regression).

**Honest limits:** playback still ran through the stub backend (no
mpv on the VM — unchanged from every prior version); the OSC 4 wire
check proves the exact palette values reach the terminal, but how
they *feel* — especially the Guru's red and the BSOD blue at real
brightness — is a by-eye judgment only pixel mob's laptop can give.

## v1.3.0 — tags for every format, A-B repeat, module precedence (Dec 5, 2026)

**Ask (pixel mob):** add more features while Wren is away; feature
choice delegated. The spec (line 7) already says metadata is read from
inside the files and lists richer tag reading as a v2 candidate, and
it marks file playlists and an equalizer **out of scope** — so this
release adds two small, local, engine-appropriate things instead.

### 1. Tag readers beyond mp3

`modules/mpv.py`'s `metadata()` now understands the formats a real
library is in:

| Format | Container read | Reader |
|---|---|---|
| `.mp3` | ID3v2 | `_read_id3` (unchanged) |
| `.flac` | metadata block type 4 | `_read_flac` → `_vorbis_fields` |
| `.ogg`, `.oga` | first Ogg pages, `\x03vorbis` packet | `_read_ogg` |
| `.opus` | first Ogg pages, `OpusTags` packet | same |
| `.m4a`, `.m4b`, `.mp4` | `moov/udta/meta/ilst` atoms | `_read_mp4` |

All pure Python, standard library only, opening only the local file.
Unknown extensions, tagless files, truncated headers and plain
garbage all answer `{}` — the player falls back to the file name and
never raises into the UI. `mpv.py` new sha256:
`282822c0114736e191e0240ce87ff1ba4a076bde198bb46d5026289b2e10acf4`.

### 2. A-B repeat

Engine-level, working in both shipped keymaps: **`[`** marks A at the
current position, **`]`** marks B (and jumps straight back to A),
**`\`** clears. The tick loop jumps back to A whenever playback
reaches B; markers are drawn on the now-playing line and reset
automatically when a different track starts. It is a practice loop —
nothing is written to the file or to the memory file.

The engine touches the backend only through the existing contract
(`seek(delta)`, `position()`), so any engine module gets A-B for free.
New engine sha256:
`c14cf5a209d265c6643b89fc4eab1f4a28fc215942e1f30dc6bf68bea665c4e5`.

### 3. Module precedence fix (found by the tests)

While testing the checkout, the installed 1.2.0 modules in
`/usr/share/pix-media-player/modules/` were loaded *after* the
checkout's own `modules/`, silently overriding the new keymap and tag
readers. Among built-in folders the first one now wins; user modules
in `~/.config/pix-media-player/modules/` still override everything.
A checkout now tests its own modules.

### Tests

| # | Check | Result | Evidence |
|---|---|---|---|
| M1 | Tag readers, all five formats | **PASS** | ffmpeg-made fixtures with known tags: mp3/flac/ogg/opus/m4a each returned the exact title+artist. |
| M2 | Malformed input never raises | **PASS** | empty `.flac`, garbage `.ogg`, zeroed `.m4a`, header-only `.flac` → all `{}`; no exception. |
| M3 | Real library files | **PASS** | Six real files from `~/Music` (mp3 + opus) read correctly; copies only, originals untouched. |
| A1–A8 | A-B repeat through the real curses UI | **PASS** | pty harness, 30×100, application-mode arrows, stub backend logging every call: A at 1.26s, first back-seek at `]` (`-1.50s`), two more loop seeks at ~1.5s intervals, **no seeks after `\`**, `A-B`/`looping`/`cleared` text on the wire, clean exit 0. 8/8. |
| A9 | Real mpv, real Opus files, silent output | **PASS** | `--ao=null` wrapper; tags shown on screen (`2 b perfect` / `Yung Cloudy`), three loop seeks, markers shown, clean exit, last-session position saved. |
| A10 | Clear with nothing marked | **PASS** | `A-B: nothing to clear.` — the honest no-op path. |
| S1 | Static checks | **PASS** | `py_compile` clean on engine + all modules; `-version` prints exactly `Pix Media Player 1.3.0`; no traceback or mpv-missing text in any run. |
| R1 | 1.2.0 stub suite re-run | **PASS** | Full `run_ab_test2.py` harness still 8/8 against the new engine. |

**Honest limits:** only the ID3/Vorbis/MP4 readers were exercised
against real files of each extension; exotic ID3v2 versions and
multi-picture MP4 atoms are out of scope. A-B accuracy is bounded by
the engine's tick rate (roughly a quarter second), which is right for
practice and not for sample-accurate splicing. The pty harness runs on
Muse's-style headless check as before; the feel of the loop is a
by-ear judgment for pixel mob's laptop.

**Version:** 1.3.0 — engine docstring, `VERSION`, help text, README,
`pix-media-player` PKGBUILD (`pkgver=1.3.0`, `pkgrel=1`, sha256sums
recomputed and machine-verified). **Not published.**

## v1.4.0 — mouse support (Dec 6, 2026)

**Ask (pixel mob):** "yk how some clis like opencode have the ability
for the cursor to click buttons, i want that in the pix media player."

Curses has its own mouse API, so this needed no dependency and no
network code: `mousemask()` turns reporting on, `KEY_MOUSE`/`getmouse()`
deliver events, and each draw records where its rows landed. A click is
turned into the same row selection and activation path the keyboard
already uses — no duplicated logic.

### What changed

- **Every screen is clickable.** Main: click a song to play it, a pin
  to open that folder, a row/button to run it. Settings: the click
  selects the row and steps its value (text rows open the editor;
  Modules/Pins rows enter that screen). Modules/Pins: the click selects
  the row; the Pins add-row starts the add flow.
- **Scroll wheel** moves the highlight like ↑/↓.
- **A `mouse` setting**, on by default, in Settings and the memory
  file. Turning it off calls `mousemask(0)` immediately; clicks then do
  nothing, so terminal click-drag selection works as before.
- **Geometry-aware and guarded.** Clicks outside the centered frame,
  on the header/status/frame border, on empty space below the list, in
  a too-small window, or arriving before the next draw after a screen
  change are ignored. Every path is wrapped like the rest of the UI;
  no terminal size or stale row can raise into the loop.
- Footer hints on Settings/Modules/Pins now mention clicking.

### Tests

Same honest method as 1.3.0: the real curses engine driven through a
pty, but this time sending **SGR mouse sequences** (`\x1b[<0;x;yM`) —
what an xterm-family terminal actually sends. The stub engine logged
every play/volume/speed call; memory was checked on disk; the whole
pty stream was checked for tracebacks. Harness: `/tmp/opencode/pmp14/`
(`test_mouse.py`), real-mpv smoke in `/tmp/opencode/pmp14-real/`.

| # | Check | Result | Evidence |
|---|---|---|---|
| P1 | Click a song | **PASS** | 120×24, frame centered at column 10; click on the first song row → stub `play tone1.wav`; clean exit 0, no traceback. |
| P2 | Click outside the frame | **PASS** | Click at column 3 (frame starts at 11) → zero backend calls. |
| P3 | Click a Settings row twice | **PASS** | Click Settings button → Settings screen; click Volume → memory `volume` 70→75; click again → 80. |
| P4 | Mouse setting really disables it | **PASS** | Click the Mouse row → memory `mouse: off`; the next Volume click changes nothing (stays 80). |
| P5 | Wheel + keyboard together | **PASS** | Wheel-down at the list moved the highlight; Enter then ran the landed row (status `Rescanned:`). Keyboard still drives every screen. |
| P6 | Click a pin | **PASS** | Pin row click walked the pinned folder and played `tone1.wav`. |
| P7 | Too-small window, then resize | **PASS** | In 30×10 the click was ignored (no map); after resize to 120×24 the same click played the song. |
| P8 | Real mpv, silent output | **PASS** | `--ao=null` wrapper, real 3s WAV: click played it — `[playing]` and `real-tone.wav` on the wire — with last-session saved, clean exit 0, no traceback. |
| P9 | Static | **PASS** | `py_compile` clean; `-version` prints exactly `Pix Media Player 1.4.0`. |

**One real finding from the tests:** with `mouseinterval(0)`, ncurses
reports every press as it arrives, but it needs the matching release
(`\x1b[<0;x;ym`) before it will report the next press. Real terminals
send both; the harness now does too. That is why mouse support is
verified with press+release pairs rather than synthetic press-only
events.

**Honest limits:** the harness is headless, so "does clicking *feel*
right" is still pixel mob's laptop call, and terminal mouse behavior
varies (xterm, kitty, foot, tmux all normalize to the same curses
events, but tmux needs its own `mouse on`). The shipped feature-button
path (module-contributed rows) was not exercised because the test tree
had no feature module; it uses the same `_activate_row` branch as
buttons. Playback ran through the stub for P1–P7 and real silent mpv
for P8.

**Version:** 1.4.0 — engine docstring, `VERSION`, help text, README,
`pix-media-player` PKGBUILD (`pkgver=1.4.0`, `pkgrel=1`, sha256sums
recomputed and machine-verified). **Not published.**

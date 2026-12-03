# Pix Media Player — TEST-REPORT

- **Project:** Pix Media Player 1.0.0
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

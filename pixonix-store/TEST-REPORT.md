# Pixonix-store Test Report

- **Date:** 2026-12-03
- **Tool:** `Pixonix-store 1.0.0` (`/home/arc/Documents/Pixonix-store/pixonix-store`)
- **Host:** Arch Linux, Python 3.14.10, `bsdtar` available
- **Test isolation:** each test used `HOME=/tmp/opencode/pixonix-test/home` (or equivalent throwaway HOME) so the real `~/.pixonix-store` was not touched.

## Summary

| # | Acceptance test | Result | Notes |
|---|---|---:|---|
| 1 | `-version`, `-help`, bare run | PASS | Exact version string; help/bare exit 0 |
| 2 | Install real dice-roller package | PASS | Room, link, and `dice-roller 2d6` ran |
| 3 | Reinstall same file | PASS | Exact "already installed" error, exit 1, one room |
| 4 | Two-version fixture install/switch/list | PASS | v1/v2 rooms, link runs v2, switch to v1 runs v1, list starred correctly |
| 5 | Conflict fixture | PASS | Warning printed, original link untouched, exit 0 |
| 6 | Remove live then last | PASS | Re-pointed to remaining; last removed links/rooms; list empty |
| 7 | Root refusal | PASS | Refused via `unshare -Ur`, exit 1 |
| 8 | Bad input / no .PKGINFO | PASS | Clean errors, no traceback, no room/scratch left |

## Test 1 — version/help/bare run

**Commands:**

```sh
pixonix-store -version
pixonix-store -help
pixonix-store
```

**Observed:**

```text
VERSION:Pixonix-store 1.0.0
HELP_EXIT:0
BARE_HAS_USAGE:1
HELP_HAS_USAGE:1
```

`-version` printed exactly `Pixonix-store 1.0.0`. `-help` and bare run printed usage/help and exited 0.

**Result:** PASS.

## Test 2 — Install real dice-roller package

**Package:** `/home/arc/Documents/arch pack/dice-roller-1.0.0-1-any.pkg.tar.zst`

**Command:**

```sh
pixonix-store install "/home/arc/Documents/arch pack/dice-roller-1.0.0-1-any.pkg.tar.zst"
```

**Observed:**

```text
installed dice-roller 1.0.0-1
runnable: dice-roller
needs: python (these come from pacman, as always)
fish_add_path ~/.pixonix-store/profile/bin
```

**Checks:**

```text
room_ok
bin_ok
link_ok
/tmp/opencode/pixonix-test/home/.pixonix-store/store/dice-roller-1.0.0-1/usr/bin/dice-roller
```

**Run check:**

```sh
~/.pixonix-store/profile/bin/dice-roller 2d6
```

Output (dice random, run succeeded):

```text
Rolled 2d6: 2 + 1 = 3
```

**Result:** PASS.

## Test 3 — Reinstall same file

**Command:** install the same `dice-roller-1.0.0-1-any.pkg.tar.zst` again.

**Observed:**

```text
RC:1
pixonix-store: dice-roller 1.0.0-1 is already installed
ROOMS:1
```

Exact error message matched spec, exit 1, and only one room remained.

**Result:** PASS.

## Test 4 — Two-version fixture, switch, list

**Fixture construction (assumption):** Spec requires a tiny hand-made fixture package where v1 prints `one` and v2 prints `two`; it does not prescribe the package format details. I created minimal Arch-like packages with `bsdtar --zstd` containing `.PKGINFO` and `usr/bin/toy` executable shell script:

- `toy-1.0.0-1-any.pkg.tar.zst` (`pkgname=toy`, `pkgver=1.0.0-1`, script echoes `one`)
- `toy-2.0.0-1-any.pkg.tar.zst` (`pkgname=toy`, `pkgver=2.0.0-1`, script echoes `two`)

**Commands/observed:**

```text
---AFTER2---
toy-1.0.0-1
toy-2.0.0-1
two
---AFTERSWITCH---
one
toy  1.0.0-1 *  [2.0.0-1]
```

After installing v1 then v2, both rooms existed and the profile link ran v2. After `switch toy 1.0.0-1`, the link ran v1. `list` showed both versions with the live one starred.

**Result:** PASS.

## Test 5 — Conflict test

**Fixture construction (assumption):** Spec requires a different package shipping a program name already linked from a different package. I used `toyconflict-1.0.0-1-any.pkg.tar.zst` providing `usr/bin/toy` that echoes `conflict`, while `toy` already provided `toy`.

**Observed:**

```text
RC:0
pixonix-store: skipping toy: already provided by toy, not overwriting for toyconflict
installed toyconflict 1.0.0-1
runnable: (no usr/bin programs)
needs: (none listed) (these come from pacman, as always)
fish_add_path ~/.pixonix-store/profile/bin
BEFORE:/tmp/opencode/pixonix-test/home/.pixonix-store/store/toy-1.0.0-1/usr/bin/toy
AFTER:/tmp/opencode/pixonix-test/home/.pixonix-store/store/toy-1.0.0-1/usr/bin/toy
one
```

Warning printed, original link untouched, exit 0.

**Result:** PASS.

## Test 6 — Remove

**Setup:** install toy v1 and v2, switch live to v2.

**Observed:**

```text
---REMOVE-LIVE---
removed toy 2.0.0-1; links now point to 1.0.0-1
/tmp/opencode/pixonix-test/home/.pixonix-store/store/toy-1.0.0-1/usr/bin/toy
one
toy  1.0.0-1 *
---REMOVE-LAST---
removed toy 1.0.0-1
link_gone
room1_gone
room2_gone
---LIST---
---END---
```

Removing the live version re-pointed links to remaining version and said so. Removing the last version removed links and rooms; `list` no longer showed the package.

**Result:** PASS.

## Test 7 — Root refusal

**Command:**

```sh
unshare -Ur pixonix-store -version
```

Used a root-mapped user namespace (no sudo). 

**Observed:**

```text
RC:1
pixonix-store: refusing to run as root; pixonix-store manages a home directory
```

**Result:** PASS.

## Test 8 — Bad input

**Case A:** text file renamed to `.pkg.tar.zst`.

```text
RC1:1
pixonix-store: failed to extract package: bsdtar: Error opening archive: Unrecognized archive format
```

**Case B:** real tarball with `usr/bin/x` but no `.PKGINFO`.

```text
RC2:1
pixonix-store: package is missing .PKGINFO
```

**Left-behind check:**

```text
---LEFT---
profile
store
ls: cannot access '/tmp/opencode/pixonix-test/home/.pixonix-store/.tmp*': No such file or directory
```

Both gave clean errors, exit 1, no traceback, and no room or scratch dir left behind.

**Result:** PASS.

## Additional checks

- `install.sh` respects `PREFIX`: `PREFIX=/tmp/opencode/pixonix-final/prefix sh ./install.sh` installed `/tmp/opencode/pixonix-final/prefix/bin/pixonix-store` and it printed `Pixonix-store 1.0.0`.
- No shell config files were edited by the tool; it only prints the `fish_add_path ~/.pixonix-store/profile/bin` hint when profile/bin is not on PATH.

## Assumptions / notes

- **Test 4/5 fixtures:** The spec requires tiny hand-made fixture packages but does not include them. I generated minimal valid Arch-style `.pkg.tar.zst` files with `bsdtar --zstd`, `.PKGINFO`, and executable scripts in `usr/bin/`. For conflict testing I used package name `toyconflict` with program name `toy`.
- **"No traceback":** All errors were caught and printed as `pixonix-store: ...` with exit 1; no Python traceback was emitted in the tested cases.
- **Dice roll output:** Test 2 ran `dice-roller 2d6`; output is random, so the exact numbers vary, but the command executed successfully through the profile symlink.
- **In-game/Muse review:** Muse was invited to review in the drop box; I proceeded with reasonable defaults and recorded assumptions here.

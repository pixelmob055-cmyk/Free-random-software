# pkg-doctor 1.0.0 — test report

Built and tested Dec 3, 2026 on Wren's VM (Python 3.12). Not yet
published — laptop test first, per the stable policy.

## Fixture tests (dice-roller copies in /tmp/pkg-doctor-tests/)

| Fixture | Setup | Expected | Result |
|---|---|---|---|
| healthy | untouched dice-roller copy | VERDICT: HEALTHY, exit 0 | ✅ HEALTHY, exit 0 |
| sick-a | `dice-roller.py` renamed away | ✗ naming the missing file, exit 1 | ✅ `✗ source file MISSING: dice-roller.py (makepkg would stop: 'dice-roller.py was not found in the build directory')`, SICK, exit 1 |
| sick-b | first hex digit of the script's sha256sum flipped | ✗ naming the mismatch, exit 1 | ✅ `✗ checksum MISMATCH for dice-roller.py: PKGBUILD says f38962a0f5e8… but the file really is 338962a0f5e8…`, SICK, exit 1 |
| sick-c | empty `dice-roller-0.9.0-1-any.pkg.tar.zst` added | stale-package ⚠, exit 0 | ✅ `⚠ stale package in folder: … is version 0.9.0-1 but the PKGBUILD says 1.0.0-1`, HEALTHY (1 warning), exit 0 |

## Self-exam

`pkg-doctor` on its own project folder → **VERDICT: HEALTHY**, exit 0.
It passes its own exam.

## Extra checks

- **Rename sources:** synthetic PKGBUILD with `saved-name.py::real-file.py`,
  `dl.tar.gz::https://example.com/dl.tar.gz`, and a `SKIP` sum → the local
  rename target was checked, the download was not demanded on disk, SKIP
  respected. HEALTHY, exit 0. ✅
- **Original bug case:** run against the (fixed) pix-media-player staging
  folder → HEALTHY. ✅
- **pkg-forensics** on the pkg-doctor folder → "no danger signs found",
  exit 0. ✅
- **py_compile** clean; `--help` works; `-version` prints `pkg-doctor 1.0.0`. ✅

## Files

- `pkg-doctor.py` sha256: `06cb87bfa6f1e9312ca69821b0b15b80259d4ff1be221157af7c832550391e71`
- `LICENSE` sha256: `c3a08d707aef210627761c9e8e6780f5be4ed0ea8507d67cab78e0754c6e495e` (the repo MIT LICENSE)
- The PKGBUILD's sha256sums match both files exactly.

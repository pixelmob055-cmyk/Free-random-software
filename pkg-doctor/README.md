# pkg-doctor

Give an Arch package build folder a health check before you build it.

Its companion **pkg-forensics** asks *"is this build SAFE?"*
**pkg-doctor** asks the other question: *"is this build HEALTHY —
will it actually build, and does everything match?"*

## Use it

```
pkg-doctor              # examine the folder you are standing in
pkg-doctor ~/some/pkg   # or point at a folder
```

## What it checks

1. The PKGBUILD is there, with its basic fields (pkgname, pkgver,
   pkgrel, arch, license). Missing fields are warnings; a missing
   PKGBUILD is fatal.
2. Every local file named in `source=()` really exists in the folder —
   the classic `… was not found in the build directory` failure.
3. The `sha256sums` line up: same count as `source=()`, and each local
   file's real hash matches the listed one (`SKIP` is allowed).
4. The version numbers are legal: no `-` or `:` in `pkgver`, and
   `pkgrel` is a positive number.
5. No stale built package (`*.pkg.tar.zst`) is sitting in the folder
   wearing an older version than the PKGBUILD.
6. The `install=` file, if one is named, really exists.
7. The package does not depend on itself.

Every check prints a line marked ✓ (fine), ⚠ (warning) or ✗ (problem),
and the run ends with a verdict:

```
VERDICT: HEALTHY
VERDICT: SICK — 2 problem(s), 1 warning(s)
```

**Exit code:** 0 = healthy (warnings are allowed), 1 = sick — at least
one ✗ problem — or the folder could not be read. That makes it usable
in scripts too.

The PKGBUILD is only ever read as text. It is never run. No network.

**Honest note:** "HEALTHY" means nothing on the checklist is broken.
It does not prove the build will succeed, and it says nothing about
safety — for safety, run pkg-forensics.

## Install

Build the Arch package from this folder:

```
makepkg -si
```

**Idea:** by pixel mob. **Code:** written by Wren.

## License

MIT — see the LICENSE file in this folder.

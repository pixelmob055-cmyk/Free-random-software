# pkg-forensics

A small detective for Arch package build files.

![The pkg-forensics logo: a worried file, waiting to be examined.](logo.png)

**Idea & logo:** by pixel mob. **Code:** written by Wren.
Part of [Free-Random-Software](https://github.com/pixelmob055-cmyk/Free-random-software). MIT license.

## What it does

Before you build a package from a PKGBUILD, let pkg-forensics examine
the evidence first. It asks three questions:

1. **Where does it come from?** — Do the downloads really come from
   the program's home, or from some stranger's website?
2. **Is it sealed?** — Are the downloads sealed with real sha256
   checksums, or does it say `SKIP` (no seal) where a seal matters?
3. **Does it do anything sneaky?** — Downloads piped into a shell,
   scrambled code, builds that write straight onto your real system,
   install scripts with code hiding outside their functions, and
   other known bad shapes.

It prints what it finds in plain words and ends with a verdict.

**The honest part:** this tool only finds the bad patterns it knows
about. "No danger signs" does NOT prove a package is safe. Reading
the package yourself is still the real audit. This tool is a
flashlight, not a guard dog.

## Install

In this folder:

```
makepkg -si
```

That installs the `pkg-forensics` command.

## Use

```
pkg-forensics some-package-folder
pkg-forensics path/to/PKGBUILD
```

Any `.install` file in the same folder is examined too — those run
as root on your machine, so they deserve the closest look of all.

Exit code: `0` means no danger signs were found, `1` means danger
signs (or a mistake in how the tool was called), so it can be used
in scripts.

## Remove

```
pacman -R pkg-forensics
```

#!/usr/bin/env python3
"""
pkg-doctor — a health check for Arch package build folders.

pkg-forensics asks "is this build SAFE?" before you build.
pkg-doctor asks the other question: "is this build HEALTHY —
will it actually build, and does everything match?"

    pkg-doctor <folder>     examine the PKGBUILD in a folder
    pkg-doctor              examine the folder you are standing in

It checks the things that actually break builds:

    1. The PKGBUILD is there and has its basic fields.
    2. Every local file named in source=() really exists.
    3. The sha256sums line up: same count as source=(), and
       each local file's real hash matches the listed one.
    4. The version numbers are legal (no '-' or ':' in pkgver,
       pkgrel is a positive number).
    5. No stale built package is sitting in the folder wearing
       an old version number.
    6. The install= file, if one is named, really exists.
    7. The package does not depend on itself.

The PKGBUILD is only ever READ as text. It is never run.

Exit code: 0 = healthy (warnings are allowed), 1 = sick
(at least one real problem), or the folder could not be read.

HONEST NOTE
    This tool checks the health problems it knows about.
    "HEALTHY" means nothing on its checklist is broken —
    it does not prove the build will succeed, and it says
    nothing about safety. For safety, run pkg-forensics.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""

import argparse
import glob
import hashlib
import os
import re
import sys

VERSION = "1.0.0"

OK = "✓"
WARN = "⚠"
BAD = "✗"


# ----------------------------------------------------------------------
# Reading the PKGBUILD as text (never running it)
# ----------------------------------------------------------------------

def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def strip_quotes(text):
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    return text


def get_scalar(text, name):
    """Find a simple  name=value  line. Returns the value or None.
    For an array-style value like pkgname=('a' 'b') the first
    entry is returned."""
    m = re.search(r"(?m)^\s*" + re.escape(name) + r"\s*=\s*\(([^)]*)\)", text)
    if m:
        entries = split_entries(m.group(1))
        return entries[0] if entries else None
    m = re.search(r"(?m)^\s*" + re.escape(name) + r"\s*=\s*([^\s#]+)", text)
    if m:
        return strip_quotes(m.group(1))
    return None


def split_entries(block):
    """Split the inside of a ( ... ) block into its entries,
    respecting quotes. Comments are dropped."""
    entries = []
    current = ""
    quote = None
    i = 0
    while i < len(block):
        ch = block[i]
        if quote:
            if ch == quote:
                quote = None
            else:
                current += ch
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            while i < len(block) and block[i] != "\n":
                i += 1
            continue
        elif ch.isspace():
            if current:
                entries.append(current)
                current = ""
        else:
            current += ch
        i += 1
    if current:
        entries.append(current)
    return entries


def get_array(text, name):
    """Find a  name=( ... )  array, possibly over many lines.
    Returns a list of entries, or None if the array is absent."""
    m = re.search(r"(?m)^\s*" + re.escape(name) + r"\s*=\s*\(", text)
    if not m:
        return None
    start = m.end()
    depth = 1
    quote = None
    i = start
    while i < len(text) and depth > 0:
        ch = text[i]
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        i += 1
    return split_entries(text[start:i - 1])


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def short(hash_text):
    return hash_text[:12] + "…"


def split_source(entry):
    """Split one source=() entry into (saved_name, origin).
    'name::https://…' saves a download under 'name'.
    'name::localfile' renames a local file.
    Anything with '://' in the origin is a download."""
    if "::" in entry:
        saved, origin = entry.split("::", 1)
        return saved, origin
    return entry, entry


def is_download(origin):
    return "://" in origin


# ----------------------------------------------------------------------
# The examination
# ----------------------------------------------------------------------

class Report:
    def __init__(self):
        self.problems = 0
        self.warnings = 0

    def ok(self, msg):
        print(f"{OK} {msg}")

    def warn(self, msg):
        self.warnings += 1
        print(f"{WARN} {msg}")

    def bad(self, msg):
        self.problems += 1
        print(f"{BAD} {msg}")


def examine(folder):
    rep = Report()
    pkgbuild_path = os.path.join(folder, "PKGBUILD")

    # -- Check 1: PKGBUILD present, with its basic fields -------------
    if not os.path.isfile(pkgbuild_path):
        rep.bad(f"no PKGBUILD found in {folder} — nothing to examine")
        return rep
    try:
        text = read_text(pkgbuild_path)
    except OSError as e:
        rep.bad(f"PKGBUILD exists but cannot be read ({e})")
        return rep

    fields = {}
    for name in ("pkgname", "pkgver", "pkgrel"):
        fields[name] = get_scalar(text, name)
    arch = get_array(text, "arch")
    license_ = get_array(text, "license")

    present = []
    missing = []
    for name in ("pkgname", "pkgver", "pkgrel"):
        (present if fields[name] else missing).append(name)
    (present if arch else missing).append("arch")
    (present if license_ else missing).append("license")

    who = fields["pkgname"] or "?"
    ver = fields["pkgver"] or "?"
    rel = fields["pkgrel"] or "?"
    rep.ok(f"PKGBUILD found — {who}, version {ver}-{rel}")
    if missing:
        for name in missing:
            rep.warn(f"field missing from PKGBUILD: {name}")
    else:
        rep.ok("all basic fields present (pkgname, pkgver, pkgrel, arch, license)")

    pkgname = fields["pkgname"]
    pkgver = fields["pkgver"]
    pkgrel = fields["pkgrel"]

    # -- Check 4: version sanity --------------------------------------
    if pkgver:
        if "-" in pkgver or ":" in pkgver:
            rep.bad(f"pkgver '{pkgver}' contains a '-' or ':' — Arch versions may not")
        else:
            rep.ok(f"pkgver '{pkgver}' is a legal version")
    if pkgrel:
        try:
            if float(pkgrel) > 0:
                rep.ok(f"pkgrel '{pkgrel}' is a positive number")
            else:
                rep.bad(f"pkgrel '{pkgrel}' is not positive — it must be 1 or more")
        except ValueError:
            rep.bad(f"pkgrel '{pkgrel}' is not a number")

    # -- Checks 2 & 3: sources exist, checksums line up ---------------
    sources = get_array(text, "source")
    sums = get_array(text, "sha256sums")
    if sources is None:
        rep.warn("no source=() array found — nothing local to check")
        sources = []
    if sums is None:
        sums = []

    local_files = []          # (entry, filename) for files living in the folder
    for entry in sources:
        saved, origin = split_source(entry)
        if is_download(origin):
            continue
        local_files.append((entry, origin))

    missing_files = 0
    for entry, filename in local_files:
        if os.path.isfile(os.path.join(folder, filename)):
            rep.ok(f"source file exists: {filename}")
        else:
            missing_files += 1
            rep.bad(f"source file MISSING: {filename} "
                    f"(makepkg would stop: '{os.path.basename(filename)} was not found "
                    f"in the build directory')")
    if sources and not local_files:
        rep.ok("all sources are downloads — no local files to check")
    if not sources:
        pass

    if sources:
        if len(sums) != len(sources):
            rep.bad(f"sha256sums has {len(sums)} entries but source has "
                    f"{len(sources)} — the counts must match")
        else:
            rep.ok(f"sha256sums count matches source count ({len(sources)})")

    checked = 0
    for idx, entry in enumerate(sources):
        if idx >= len(sums):
            break
        saved, origin = split_source(entry)
        if is_download(origin):
            continue
        listed = sums[idx]
        if listed == "SKIP":
            continue
        path = os.path.join(folder, origin)
        if not os.path.isfile(path):
            continue        # already reported missing above
        real = sha256_of(path)
        checked += 1
        if real.lower() == listed.lower():
            rep.ok(f"checksum matches: {origin}")
        else:
            rep.bad(f"checksum MISMATCH for {origin}: PKGBUILD says "
                    f"{short(listed.lower())} but the file really is {short(real)}")
    if local_files and checked == 0 and len(sums) == len(sources):
        rep.ok("no local checksums to compare (all SKIP or already reported)")

    # -- Check 5: stale built packages --------------------------------
    stale_found = False
    for path in sorted(glob.glob(os.path.join(folder, "*.pkg.tar.zst"))):
        base = os.path.basename(path)[:-len(".pkg.tar.zst")]
        parts = base.rsplit("-", 3)
        if len(parts) != 4:
            continue
        p_name, p_ver, p_rel, _p_arch = parts
        if pkgname and p_name != pkgname:
            continue
        if pkgver and pkgrel and (p_ver != pkgver or p_rel != pkgrel):
            stale_found = True
            rep.warn(f"stale package in folder: {os.path.basename(path)} is version "
                     f"{p_ver}-{p_rel} but the PKGBUILD says {pkgver}-{pkgrel} — "
                     f"an old build is lying around")
    if not stale_found:
        rep.ok("no stale built packages in the folder")

    # -- Check 6: install= file ---------------------------------------
    install_file = get_scalar(text, "install")
    if install_file:
        if os.path.isfile(os.path.join(folder, install_file)):
            rep.ok(f"install file exists: {install_file}")
        else:
            rep.bad(f"install= names '{install_file}' but that file is MISSING")
    else:
        rep.ok("no install= file named (that is fine)")

    # -- Check 7: self-dependency -------------------------------------
    depends = get_array(text, "depends") or []
    if pkgname:
        dep_names = [re.split(r"[<>=]", d, 1)[0].strip() for d in depends]
        if pkgname in dep_names:
            rep.warn(f"{pkgname} depends on itself — that cannot be right")
        else:
            rep.ok("the package does not depend on itself")

    return rep


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "-version" in argv or "--version" in argv:
        print(f"pkg-doctor {VERSION}")
        return 0

    parser = argparse.ArgumentParser(
        prog="pkg-doctor",
        description="Give an Arch package build folder a health check: "
                    "are the files there, do the checksums match, "
                    "is anything stale?")
    parser.add_argument("directory", nargs="?", default=".",
                        help="folder holding the PKGBUILD (default: here)")
    args = parser.parse_args(argv)

    folder = args.directory
    if not os.path.isdir(folder):
        print(f"pkg-doctor: '{folder}' is not a folder")
        return 1

    print(f"pkg-doctor examining {folder}\n")
    rep = examine(folder)
    print()
    if rep.problems:
        print(f"VERDICT: SICK — {rep.problems} problem(s), {rep.warnings} warning(s)")
        return 1
    print(f"VERDICT: HEALTHY" + (f" ({rep.warnings} warning(s))" if rep.warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())

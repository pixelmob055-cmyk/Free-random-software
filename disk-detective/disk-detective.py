#!/usr/bin/env python3
"""
disk-detective — where did all the disk space go?

    disk-detective          look in the current folder
    disk-detective ~        look in your home folder
    disk-detective --biggest [N] [folder]
                            hunt the N biggest files (default 10)

Walks one level deep plus everything under it, adds up the size of
each top-level thing, and shows the biggest ones with a little bar.
With --biggest it walks everything under the folder instead and
lists the biggest single files, biggest first, with full paths.
Symlinks are never followed and symlinked files are not listed.
Read-only: it never deletes or changes anything.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import sys

VERSION = "1.1.0"


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return "%.1f %s" % (n, unit) if unit != "B" else "%d B" % n
        n /= 1024.0


def size_of(path):
    if os.path.isfile(path) and not os.path.islink(path):
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def biggest(target, count):
    found = []
    skipped = [0]

    def on_error(_e):
        skipped[0] += 1

    for root, dirs, files in os.walk(target, onerror=on_error):
        dirs[:] = [d for d in dirs
                   if not os.path.islink(os.path.join(root, d))]
        for name in files:
            path = os.path.join(root, name)
            if os.path.islink(path):
                continue
            try:
                found.append((os.path.getsize(path), path))
            except OSError:
                skipped[0] += 1
    found.sort(reverse=True)
    print("disk-detective: biggest %d files in %s"
          % (count, os.path.abspath(target)))
    for size, path in found[:count]:
        print("%10s  %s" % (human(size), os.path.abspath(path)))
    if skipped[0]:
        print("disk-detective: skipped %d unreadable file(s)/folder(s)"
              % skipped[0])
    return 0


def main():
    args = [a for a in sys.argv[1:] if a not in ("-version", "--version")]
    if len(args) != len(sys.argv[1:]):
        print("disk-detective " + VERSION)
        return 0
    hunt = None
    rest = []
    i = 0
    while i < len(args):
        if args[i] == "--biggest":
            hunt = 10
            if i + 1 < len(args) and args[i + 1].isdigit():
                hunt = int(args[i + 1])
                i += 1
        else:
            rest.append(args[i])
        i += 1
    args = rest
    target = os.path.expanduser(args[0]) if args else "."
    if not os.path.isdir(target):
        print("disk-detective: '%s' is not a folder" % target)
        return 1
    if hunt is not None:
        return biggest(target, hunt)
    try:
        entries = sorted(os.listdir(target))
    except OSError as e:
        print("disk-detective: cannot read '%s': %s" % (target, e))
        return 1
    sizes = []
    for name in entries:
        sizes.append((size_of(os.path.join(target, name)), name))
    sizes.sort(reverse=True)
    total = sum(s for s, _ in sizes)
    print("disk-detective: %s — %s total" % (os.path.abspath(target), human(total)))
    for size, name in sizes[:15]:
        if total <= 0:
            bar = ""
        else:
            bar = "█" * max(1, int(24 * size / total)) if size > 0 else ""
        print("%10s  %-24s %s" % (human(size), bar, name))
    return 0


if __name__ == "__main__":
    sys.exit(main())

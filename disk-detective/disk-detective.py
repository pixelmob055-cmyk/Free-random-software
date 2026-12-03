#!/usr/bin/env python3
"""
disk-detective — where did all the disk space go?

    disk-detective          look in the current folder
    disk-detective ~        look in your home folder

Walks one level deep plus everything under it, adds up the size of
each top-level thing, and shows the biggest ones with a little bar.
Read-only: it never deletes or changes anything.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import sys

VERSION = "1.0.0"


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


def main():
    args = [a for a in sys.argv[1:] if a not in ("-version", "--version")]
    if len(args) != len(sys.argv[1:]):
        print("disk-detective " + VERSION)
        return 0
    target = os.path.expanduser(args[0]) if args else "."
    if not os.path.isdir(target):
        print("disk-detective: '%s' is not a folder" % target)
        return 1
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

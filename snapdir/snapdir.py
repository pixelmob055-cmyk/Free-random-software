#!/usr/bin/env python3
"""
snapdir — take a timestamped snapshot of a folder before you break it.

    snapdir ~/my-project
    snapdir . --to ~/backups

Packs the folder into a .tar.gz named like
    my-project-2026-12-02-201500.tar.gz
inside ~/snapshots (or --to somewhere), and prints where it landed
and how big it is. Your future self says thanks.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import sys
import tarfile
import time

VERSION = "1.0.0"


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.1f %s" % (n, unit) if unit != "B" else "%d B" % n
        n /= 1024.0


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("snapdir " + VERSION)
        return 0
    target = None
    dest = os.path.expanduser("~/snapshots")
    i = 0
    while i < len(args):
        if args[i] == "--to" and i + 1 < len(args):
            dest = os.path.expanduser(args[i + 1])
            i += 2
        else:
            target = args[i]
            i += 1
    if target is None:
        print("snapdir: usage: snapdir <folder> [--to <where>]")
        return 1
    target = os.path.abspath(os.path.expanduser(target))
    if not os.path.isdir(target):
        print("snapdir: '%s' is not a folder" % target)
        return 1
    os.makedirs(dest, exist_ok=True)
    name = os.path.basename(target.rstrip("/")) or "root"
    stamp = time.strftime("%Y-%m-%d-%H%M%S")
    out = os.path.join(dest, "%s-%s.tar.gz" % (name, stamp))
    count = 0

    def count_files(tarinfo):
        nonlocal count
        count += 1
        return tarinfo

    with tarfile.open(out, "w:gz") as tar:
        tar.add(target, arcname=name, filter=count_files)
    print("snapdir: %s" % out)
    print("snapdir: %d entries, %s" % (count, human(os.path.getsize(out))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

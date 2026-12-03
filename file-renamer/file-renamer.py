#!/usr/bin/env python3
"""
file-renamer — rename a pile of files with one pattern, safely.

    file-renamer 'IMG_(.*)' 'photo-\\1' *.jpg
    file-renamer --apply 'IMG_(.*)' 'photo-\\1' *.jpg

Without --apply it only SHOWS what would happen (a dry run). Nothing
is renamed until you say --apply. Files that would collide or
overwrite are skipped and reported, never forced.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import re
import sys

VERSION = "1.0.0"


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("file-renamer " + VERSION)
        return 0
    apply = "--apply" in args
    args = [a for a in args if a != "--apply"]
    if len(args) < 3:
        print("file-renamer: usage: file-renamer [--apply] 'pattern' "
              "'replacement' file1 file2 ...")
        return 1
    pattern, replacement, files = args[0], args[1], args[2:]
    try:
        rx = re.compile(pattern)
    except re.error as e:
        print("file-renamer: bad pattern: %s" % e)
        return 1
    plan = []
    seen = set()
    problems = 0
    for path in files:
        folder, name = os.path.split(path)
        if not rx.search(name):
            continue
        new_name = rx.sub(replacement, name)
        new_path = os.path.join(folder, new_name) if folder else new_name
        if new_path == path:
            continue
        if new_path in seen or (os.path.exists(new_path) and new_path not in files):
            print("SKIP  %s -> %s (name already taken)" % (path, new_path))
            problems += 1
            continue
        seen.add(new_path)
        plan.append((path, new_path))
    for old, new in plan:
        print("%s  %s -> %s" % ("MOVE " if apply else "WOULD", old, new))
        if apply:
            os.rename(old, new)
    if not plan and problems == 0:
        print("file-renamer: no file names matched the pattern.")
    elif not apply and plan:
        print("file-renamer: dry run only — add --apply to really rename.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

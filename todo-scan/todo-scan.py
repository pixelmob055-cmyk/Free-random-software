#!/usr/bin/env python3
"""
todo-scan — find every promise you left yourself in the comments.

    todo-scan             scan the current folder
    todo-scan ~/project   scan a project

Looks for TODO, FIXME, HACK, XXX, and NOTE in text files, and prints
them grouped by file with line numbers. Skips .git and anything that
looks binary. Read-only — it only reports.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import re
import sys

VERSION = "1.0.0"
PATTERN = re.compile(r"\b(TODO|FIXME|HACK|XXX|NOTE)\b[:\s]*(.*)")
SKIP_DIRS = {".git", ".hg", "node_modules", "__pycache__", ".venv"}


def is_text(path):
    try:
        with open(path, "rb") as f:
            chunk = f.read(4096)
        return b"\x00" not in chunk
    except OSError:
        return False


def main():
    args = [a for a in sys.argv[1:] if a not in ("-version", "--version")]
    if len(args) != len(sys.argv[1:]):
        print("todo-scan " + VERSION)
        return 0
    root = os.path.expanduser(args[0]) if args else "."
    if not os.path.isdir(root):
        print("todo-scan: '%s' is not a folder" % root)
        return 1
    found = 0
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            path = os.path.join(current, name)
            if not is_text(path):
                continue
            hits = []
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    for n, line in enumerate(f, 1):
                        m = PATTERN.search(line)
                        if m:
                            hits.append((n, m.group(1), m.group(2).strip()))
            except OSError:
                continue
            if hits:
                print("%s" % os.path.relpath(path, root))
                for n, tag, text in hits:
                    print("  %5d  %-6s %s" % (n, tag, text))
                    found += 1
    print("todo-scan: %d note(s) found." % found)
    return 0


if __name__ == "__main__":
    sys.exit(main())

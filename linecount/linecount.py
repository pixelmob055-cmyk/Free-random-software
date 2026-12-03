#!/usr/bin/env python3
"""
linecount — how much code is in this project, really?

    linecount             count the current folder
    linecount ~/project   count a project

Counts total, code, comment, and blank lines per language, using the
file extension and each language's comment marks. Skips .git and
binary files. Read-only.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import sys

VERSION = "1.0.0"

LANGUAGES = {
    ".py": ("Python", "#"), ".sh": ("Shell", "#"), ".bash": ("Shell", "#"),
    ".fish": ("Fish", "#"), ".js": ("JavaScript", "//"), ".ts": ("TypeScript", "//"),
    ".c": ("C", "//"), ".h": ("C", "//"), ".cpp": ("C++", "//"),
    ".java": ("Java", "//"), ".rs": ("Rust", "//"), ".go": ("Go", "//"),
    ".lua": ("Lua", "--"), ".html": ("HTML", None), ".css": ("CSS", None),
    ".md": ("Markdown", None), ".json": ("JSON", None),
}
SKIP_DIRS = {".git", ".hg", "node_modules", "__pycache__", ".venv"}


def main():
    args = [a for a in sys.argv[1:] if a not in ("-version", "--version")]
    if len(args) != len(sys.argv[1:]):
        print("linecount " + VERSION)
        return 0
    root = os.path.expanduser(args[0]) if args else "."
    if not os.path.isdir(root):
        print("linecount: '%s' is not a folder" % root)
        return 1
    stats = {}  # lang -> [files, code, comment, blank]
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            ext = os.path.splitext(name)[1].lower()
            if ext not in LANGUAGES:
                continue
            lang, mark = LANGUAGES[ext]
            path = os.path.join(current, name)
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError:
                continue
            entry = stats.setdefault(lang, [0, 0, 0, 0])
            entry[0] += 1
            for line in lines:
                s = line.strip()
                if not s:
                    entry[3] += 1
                elif mark and s.startswith(mark):
                    entry[2] += 1
                else:
                    entry[1] += 1
    if not stats:
        print("linecount: no countable code files found.")
        return 0
    print("%-12s %6s %8s %8s %8s %8s" % ("Language", "Files", "Code",
                                         "Comments", "Blank", "Total"))
    totals = [0, 0, 0, 0]
    for lang in sorted(stats, key=lambda l: -sum(stats[l][1:])):
        f, c, cm, b = stats[lang]
        totals[0] += f; totals[1] += c; totals[2] += cm; totals[3] += b
        print("%-12s %6d %8d %8d %8d %8d" % (lang, f, c, cm, b, c + cm + b))
    print("%-12s %6d %8d %8d %8d %8d" % ("TOTAL", totals[0], totals[1],
                                        totals[2], totals[3], sum(totals[1:])))
    return 0


if __name__ == "__main__":
    sys.exit(main())

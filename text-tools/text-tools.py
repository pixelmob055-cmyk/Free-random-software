#!/usr/bin/env python3
"""
text-tools — a pocket knife for text.

    text-tools count [file]     lines, words, characters
    text-tools upper [file]     SHOUT IT
    text-tools lower [file]     quiet it
    text-tools sort [file]      sort the lines
    text-tools uniq [file]      drop repeated lines (keeps order)
    text-tools reverse [file]   last line first
    text-tools squeeze [file]   one space between words, tidy lines

Reads the file, or standard input when no file is given.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import sys

VERSION = "1.0.0"
COMMANDS = ("count", "upper", "lower", "sort", "uniq", "reverse", "squeeze")


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("text-tools " + VERSION)
        return 0
    if not args or args[0] not in COMMANDS:
        print("text-tools: pick a tool: " + ", ".join(COMMANDS))
        return 1
    cmd = args[0]
    if len(args) > 1:
        try:
            with open(args[1], encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError as e:
            print("text-tools: %s" % e)
            return 1
    else:
        text = sys.stdin.read()
    lines = text.splitlines()
    if cmd == "count":
        print("lines: %d" % len(lines))
        print("words: %d" % len(text.split()))
        print("chars: %d" % len(text))
    elif cmd == "upper":
        print(text.upper(), end="" if text.endswith("\n") else "\n")
    elif cmd == "lower":
        print(text.lower(), end="" if text.endswith("\n") else "\n")
    elif cmd == "sort":
        for line in sorted(lines):
            print(line)
    elif cmd == "uniq":
        seen = set()
        for line in lines:
            if line not in seen:
                seen.add(line)
                print(line)
    elif cmd == "reverse":
        for line in reversed(lines):
            print(line)
    elif cmd == "squeeze":
        for line in lines:
            print(" ".join(line.split()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

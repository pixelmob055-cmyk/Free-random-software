#!/usr/bin/env python3
"""
notebox — a shoebox for little notes, kept in one plain text file.

    notebox add buy milk tomorrow
    notebox list
    notebox search milk
    notebox del 2
    notebox clear

Notes live in ~/.local/share/notebox/notes.txt (or $XDG_DATA_HOME),
one per line, with the date in front. No database, no account, no sync
— just a file you could read with any text editor.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import sys
from datetime import datetime

VERSION = "1.0.0"


def notes_path():
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "notebox", "notes.txt")


def load():
    path = notes_path()
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f if line.strip()]


def save(notes):
    path = notes_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for note in notes:
            f.write(note + "\n")


def show(notes, indexes=None):
    if not notes:
        print("notebox: no notes yet. Add one: notebox add your words here")
        return
    for i, note in enumerate(notes, 1):
        if indexes is None or i in indexes:
            print("%3d. %s" % (i, note))


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("notebox " + VERSION)
        return 0
    if not args:
        show(load())
        return 0
    cmd, rest = args[0], args[1:]
    if cmd == "add":
        if not rest:
            print("notebox: add needs some words: notebox add buy milk")
            return 1
        notes = load()
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        notes.append("%s  %s" % (stamp, " ".join(rest)))
        save(notes)
        print("notebox: saved note %d." % len(notes))
        return 0
    if cmd == "list":
        show(load())
        return 0
    if cmd == "search":
        if not rest:
            print("notebox: search needs a word: notebox search milk")
            return 1
        notes = load()
        word = " ".join(rest).lower()
        hits = {i for i, n in enumerate(notes, 1) if word in n.lower()}
        if not hits:
            print("notebox: no notes mention '%s'." % word)
        else:
            show(notes, hits)
        return 0
    if cmd == "del":
        notes = load()
        try:
            n = int(rest[0])
            if not 1 <= n <= len(notes):
                raise ValueError
        except (ValueError, IndexError):
            print("notebox: del needs a note number from: notebox list")
            return 1
        gone = notes.pop(n - 1)
        save(notes)
        print("notebox: deleted: %s" % gone)
        return 0
    if cmd == "clear":
        answer = input("Delete ALL notes? [y/N] ").strip().lower()
        if answer == "y":
            save([])
            print("notebox: all notes deleted.")
        else:
            print("notebox: kept everything.")
        return 0
    print("notebox: unknown command '%s' (try add, list, search, del, clear)" % cmd)
    return 1


if __name__ == "__main__":
    sys.exit(main())

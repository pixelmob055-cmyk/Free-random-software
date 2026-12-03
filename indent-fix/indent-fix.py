#!/usr/bin/env python3
"""
indent-fix — a careful little formatter for any code or text file.

    indent-fix file.py            show what would change
    indent-fix --apply file.py    make the changes
    indent-fix --tabs file.c      use tabs instead of 4 spaces

It only ever touches whitespace, never your words or code:
  - line endings become LF (goodbye, CRLF)
  - trailing spaces at line ends are trimmed
  - leading tabs become 4 spaces (or the reverse with --tabs)
  - runs of 3+ blank lines become 1 blank line
  - the file ends with exactly one newline

Without --apply it only reports. One file, Python standard library
only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import sys

VERSION = "1.0.0"


def fix(text, use_tabs):
    notes = []
    if "\r\n" in text or "\r" in text:
        notes.append("line endings -> LF")
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    out = []
    blanks = 0
    changed_lines = 0
    for line in lines:
        stripped = line.rstrip(" \t")
        if stripped != line:
            changed_lines += 1
        line = stripped
        # Leading whitespace only — never touch spaces inside the line.
        i = 0
        while i < len(line) and line[i] in " \t":
            i += 1
        lead, rest = line[:i], line[i:]
        if use_tabs:
            new_lead = lead.replace("    ", "\t")
        else:
            new_lead = lead.replace("\t", "    ")
        if new_lead != lead:
            changed_lines += 1
        line = new_lead + rest
        if line == "":
            blanks += 1
            if blanks > 1:
                continue
        else:
            blanks = 0
        out.append(line)
    while out and out[-1] == "":
        out.pop()
    result = "\n".join(out) + "\n"
    if changed_lines:
        notes.append("%d lines tidied" % changed_lines)
    if result != text and not notes:
        notes.append("blank lines / final newline tidied")
    return result, notes


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("indent-fix " + VERSION)
        return 0
    apply = "--apply" in args
    use_tabs = "--tabs" in args
    files = [a for a in args if not a.startswith("--")]
    if not files:
        print("indent-fix: usage: indent-fix [--apply] [--tabs] file1 ...")
        return 1
    any_change = False
    for path in files:
        try:
            with open(path, encoding="utf-8", newline="") as f:
                original = f.read()
        except OSError as e:
            print("indent-fix: %s" % e)
            return 1
        fixed, notes = fix(original, use_tabs)
        if fixed == original:
            print("CLEAN  %s" % path)
            continue
        any_change = True
        print("FIX    %s — %s" % (path, "; ".join(notes)))
        if apply:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(fixed)
    if any_change and not apply:
        print("indent-fix: dry run only — add --apply to write the changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

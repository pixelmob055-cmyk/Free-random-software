#!/usr/bin/env python3
"""
jsonfmt — pretty-print, sort, and minify JSON.

    jsonfmt data.json             pretty-print to the screen
    jsonfmt --write data.json     pretty-print the file in place
    jsonfmt --sort data.json      pretty-print with keys sorted
    jsonfmt --min data.json       one tight line
    cat data.json | jsonfmt       works on pipes too

Bad JSON gets a plain error with the line number, exit code 1.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import json
import sys

VERSION = "1.0.0"


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("jsonfmt " + VERSION)
        return 0
    sort_keys = "--sort" in args
    minify = "--min" in args
    write = "--write" in args
    files = [a for a in args if not a.startswith("--")]
    if len(files) > 1:
        print("jsonfmt: one file at a time (or pipe JSON in)")
        return 1
    if files:
        try:
            with open(files[0], encoding="utf-8") as f:
                raw = f.read()
        except OSError as e:
            print("jsonfmt: %s" % e)
            return 1
    else:
        raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print("jsonfmt: invalid JSON — line %d, column %d: %s"
              % (e.lineno, e.colno, e.msg))
        return 1
    if minify:
        out = json.dumps(data, sort_keys=sort_keys, separators=(",", ":"))
    else:
        out = json.dumps(data, indent=2, sort_keys=sort_keys,
                         ensure_ascii=False)
    if write and files:
        with open(files[0], "w", encoding="utf-8") as f:
            f.write(out + "\n")
        print("jsonfmt: %s formatted." % files[0])
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

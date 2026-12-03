#!/usr/bin/env python3
"""
syntax-check — is this file's syntax valid? Ask the real tools.

    syntax-check file.py file.js file.sh file.json
    syntax-check --lang python script.txt

How it works, honestly: Python and JSON are checked right here with
Python's own parser. Everything else is checked by the language's own
tool on your machine — bash for shell scripts, node for JavaScript,
gcc for C, luac for Lua, fish for fish scripts. If that tool isn't
installed, syntax-check says so instead of guessing.

Exit code: 0 when every file checks out, 1 when anything fails.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import json
import os
import shutil
import subprocess
import sys

VERSION = "1.0.0"

BY_EXT = {
    ".py": "python", ".json": "json", ".sh": "bash", ".bash": "bash",
    ".js": "javascript", ".c": "c", ".h": "c", ".lua": "lua",
    ".fish": "fish",
}

# language -> (command list or None for built-in, program to look for)
CHECKERS = {
    "python": (None, None),
    "json": (None, None),
    "bash": (["bash", "-n"], "bash"),
    "javascript": (["node", "--check"], "node"),
    "c": (["gcc", "-fsyntax-only"], "gcc"),
    "lua": (["luac", "-p"], "luac"),
    "fish": (["fish", "--no-execute"], "fish"),
}


def check_python(path):
    try:
        with open(path, "rb") as f:
            compile(f.read(), path, "exec")
        return True, ""
    except SyntaxError as e:
        return False, "line %s: %s" % (e.lineno, e.msg)
    except OSError as e:
        return False, str(e)


def check_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            json.load(f)
        return True, ""
    except json.JSONDecodeError as e:
        return False, "line %d: %s" % (e.lineno, e.msg)
    except OSError as e:
        return False, str(e)


def check_external(lang, path):
    cmd, program = CHECKERS[lang]
    if shutil.which(program) is None:
        return None, "%s is not installed, so %s files can't be checked" % (
            program, lang)
    try:
        proc = subprocess.run(cmd + [path], capture_output=True,
                              text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)
    if proc.returncode == 0:
        return True, ""
    err = (proc.stderr or proc.stdout).strip().splitlines()
    return False, err[0] if err else "checker exited %d" % proc.returncode


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("syntax-check " + VERSION)
        return 0
    lang = None
    files = []
    i = 0
    while i < len(args):
        if args[i] == "--lang" and i + 1 < len(args):
            lang = args[i + 1].lower()
            i += 2
        else:
            files.append(args[i])
            i += 1
    if not files:
        print("syntax-check: usage: syntax-check [--lang NAME] file1 file2 ...")
        print("syntax-check: languages: " + ", ".join(sorted(set(BY_EXT.values()))))
        return 1
    failures = 0
    for path in files:
        use = lang or BY_EXT.get(os.path.splitext(path)[1].lower())
        if use is None:
            print("??    %s — don't know this file type (try --lang)" % path)
            failures += 1
            continue
        if use not in CHECKERS:
            print("??    %s — no checker for '%s'" % (path, use))
            failures += 1
            continue
        if use == "python":
            ok, why = check_python(path)
        elif use == "json":
            ok, why = check_json(path)
        else:
            ok, why = check_external(use, path)
        if ok is None:
            print("SKIP  %s — %s" % (path, why))
        elif ok:
            print("OK    %s (%s)" % (path, use))
        else:
            print("FAIL  %s (%s): %s" % (path, use, why))
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

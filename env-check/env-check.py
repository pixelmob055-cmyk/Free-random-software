#!/usr/bin/env python3
"""
env-check — what dev tools live on this machine, and which versions?

    env-check

Checks for the usual suspects (compilers, interpreters, shells,
build tools), asks each one its version, and prints a tidy report.
Anything missing is listed plainly at the end, with the pacman
package that provides it. It installs nothing.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import shutil
import subprocess
import sys

VERSION = "1.0.0"

# (program, version args, pacman package)
TOOLS = [
    ("python3", ["--version"], "python"),
    ("pip", ["--version"], "python-pip"),
    ("gcc", ["--version"], "gcc"),
    ("clang", ["--version"], "clang"),
    ("make", ["--version"], "make"),
    ("git", ["--version"], "git"),
    ("node", ["--version"], "nodejs"),
    ("npm", ["--version"], "npm"),
    ("lua", ["-v"], "lua"),
    ("luac", ["-v"], "lua"),
    ("bash", ["--version"], "bash"),
    ("fish", ["--version"], "fish"),
    ("zsh", ["--version"], "zsh"),
    ("vim", ["--version"], "vim"),
    ("nvim", ["--version"], "neovim"),
    ("code", ["--version"], "code"),
    ("docker", ["--version"], "docker"),
    ("cargo", ["--version"], "rust"),
    ("go", ["version"], "go"),
    ("java", ["-version"], "jdk-openjdk"),
]


def version_of(program, args):
    try:
        proc = subprocess.run([program] + args, capture_output=True,
                              text=True, timeout=10)
        out = (proc.stdout or proc.stderr).strip().splitlines()
        return out[0].strip() if out else "installed"
    except (OSError, subprocess.TimeoutExpired):
        return "installed"


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-version", "--version"):
        print("env-check " + VERSION)
        return 0
    missing = []
    print("env-check — what's on this machine:")
    for program, args, package in TOOLS:
        if shutil.which(program):
            print("  ✓ %-8s %s" % (program, version_of(program, args)))
        else:
            missing.append((program, package))
    if missing:
        print("Not installed:")
        for program, package in missing:
            print("  ✗ %-8s (pacman package: %s)" % (program, package))
    else:
        print("Everything checked is installed. Fully loaded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

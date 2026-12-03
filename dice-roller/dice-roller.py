#!/usr/bin/env python3
"""
dice-roller — roll tabletop dice without finding the physical ones.

    dice-roller 2d6        two six-siders
    dice-roller d20        one twenty-sider (advantage not included)
    dice-roller 3d8+4      three eight-siders, plus 4
    dice-roller 1d100-5    you get the idea

Shows every die, then the total. Real randomness (secrets module).
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import re
import secrets
import sys

VERSION = "1.0.0"
PATTERN = re.compile(r"^(\d*)d(\d+)([+-]\d+)?$")


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-version", "--version"):
        print("dice-roller " + VERSION)
        return 0
    spec = args[0].lower() if args else "1d6"
    m = PATTERN.match(spec.replace(" ", ""))
    if not m:
        print("dice-roller: say it like 2d6, d20, or 3d8+4")
        return 1
    count = int(m.group(1)) if m.group(1) else 1
    sides = int(m.group(2))
    modifier = int(m.group(3)) if m.group(3) else 0
    if not (1 <= count <= 100 and 2 <= sides <= 1000):
        print("dice-roller: keep it sane: 1-100 dice, 2-1000 sides")
        return 1
    rolls = [secrets.randbelow(sides) + 1 for _ in range(count)]
    total = sum(rolls) + modifier
    text = " + ".join(str(r) for r in rolls)
    if modifier:
        text += "  (%+d)" % modifier
    print("Rolled %s: %s = %d" % (spec, text, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())

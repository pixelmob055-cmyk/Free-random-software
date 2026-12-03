#!/usr/bin/env python3
"""
pomodoro — a tiny focus timer for the terminal.

    pomodoro            25 minutes of focus
    pomodoro 10         10 minutes (fractions work: 0.05 is 3 seconds)
    pomodoro 25 --break 5 --rounds 2

One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import argparse
import sys
import time

VERSION = "1.0.0"


def countdown(label, seconds):
    """Show a ticking mm:ss countdown on one line. Ctrl+C stops."""
    end = time.monotonic() + seconds
    while True:
        left = end - time.monotonic()
        if left <= 0:
            break
        mm, ss = divmod(int(left + 0.999), 60)
        print("\r%s  %02d:%02d left   " % (label, mm, ss), end="", flush=True)
        time.sleep(min(0.25, left))
    print("\r%s  00:00 — done!        " % label)


def bell():
    for _ in range(3):
        print("\a", end="", flush=True)
        time.sleep(0.3)


def main():
    parser = argparse.ArgumentParser(
        prog="pomodoro", description="A tiny focus timer.")
    parser.add_argument("minutes", nargs="?", type=float, default=25.0,
                        help="focus minutes (default 25)")
    parser.add_argument("--break", dest="break_minutes", type=float,
                        default=0.0, help="break minutes between rounds")
    parser.add_argument("--rounds", type=int, default=1,
                        help="how many focus rounds (default 1)")
    parser.add_argument("-version", action="version",
                        version="pomodoro " + VERSION)
    args = parser.parse_args()
    if args.minutes <= 0 or args.rounds < 1:
        print("pomodoro: minutes must be positive and rounds at least 1")
        return 1
    try:
        for r in range(1, args.rounds + 1):
            print("Round %d of %d — focus!" % (r, args.rounds))
            countdown("🍅 Focus", args.minutes * 60)
            bell()
            if args.break_minutes > 0 and r < args.rounds:
                print("Take a break.")
                countdown("☕ Break", args.break_minutes * 60)
                bell()
        print("All rounds done. Nice work.")
    except KeyboardInterrupt:
        print("\nTimer stopped. No guilt — come back when you're ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

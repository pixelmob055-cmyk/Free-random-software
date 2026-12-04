#!/usr/bin/env python3
"""
pomodoro — a tiny focus timer for the terminal.

    pomodoro            25 minutes of focus
    pomodoro 10         10 minutes (fractions work: 0.05 is 3 seconds)
    pomodoro 25 --break 5 --rounds 2
    pomodoro 25 --break 5 --long-break 15 --rounds 4

After every 4th focus round the break is a long one (15 minutes
unless you say otherwise with --long-break); rounds 1-3 of each
cycle get the normal short break. It also keeps a daily tally of
finished focus rounds in ~/.config/pomodoro/tally.md and shows
"🍅 today: N" at the start and after each finished round. A new
day starts the tally from zero again.

One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import argparse
import os
import sys
import time
from datetime import date

VERSION = "1.1.0"

STATE_FILE = os.path.join(
    os.path.expanduser("~"), ".config", "pomodoro", "tally.md")


def load_tally():
    """Today's finished-round count from the state file.

    Missing or corrupt state, or a state file from another day,
    all just mean zero — this never crashes.
    """
    try:
        with open(STATE_FILE, "r", encoding="utf-8",
                  errors="replace") as f:
            text = f.read()
    except (OSError, ValueError):
        return 0
    saved_date = ""
    count = 0
    for line in text.splitlines():
        line = line.strip().lstrip("- ").strip()
        if line.lower().startswith("date:"):
            saved_date = line.split(":", 1)[1].strip()
        elif line.lower().startswith("today:"):
            try:
                count = int(line.split(":", 1)[1].strip())
            except ValueError:
                return 0
    if saved_date != date.today().isoformat():
        return 0
    return count


def save_tally(count):
    """Write today's tally as a small readable Markdown file."""
    try:
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            f.write("# Pomodoro tally\n\n")
            f.write("- Date: %s\n" % date.today().isoformat())
            f.write("- Today: %d\n" % count)
    except OSError:
        pass  # a tally that can't be saved must never crash the timer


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
    parser.add_argument("--long-break", dest="long_break_minutes",
                        type=float, default=15.0,
                        help="long break minutes after every 4th round "
                             "(default 15)")
    parser.add_argument("--rounds", type=int, default=1,
                        help="how many focus rounds (default 1)")
    parser.add_argument("-version", action="version",
                        version="pomodoro " + VERSION)
    args = parser.parse_args()
    if args.minutes <= 0 or args.rounds < 1:
        print("pomodoro: minutes must be positive and rounds at least 1")
        return 1
    if args.break_minutes < 0 or args.long_break_minutes < 0:
        print("pomodoro: break minutes must not be negative")
        return 1
    today = load_tally()
    print("🍅 today: %d" % today)
    try:
        for r in range(1, args.rounds + 1):
            print("Round %d of %d — focus!" % (r, args.rounds))
            countdown("🍅 Focus", args.minutes * 60)
            bell()
            today += 1
            save_tally(today)
            print("🍅 today: %d" % today)
            if r < args.rounds:
                if r % 4 == 0:
                    break_minutes = args.long_break_minutes
                    break_label = "☕ Long break"
                    break_message = "Take a long break."
                else:
                    break_minutes = args.break_minutes
                    break_label = "☕ Break"
                    break_message = "Take a break."
                if break_minutes > 0:
                    print(break_message)
                    countdown(break_label, break_minutes * 60)
                    bell()
        print("All rounds done. Nice work.")
    except KeyboardInterrupt:
        print("\nTimer stopped. No guilt — come back when you're ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
chess-clock — a chess clock in your terminal.

    chess-clock          10 minutes each, no increment
    chess-clock 5        5 minutes each (blitz!)
    chess-clock 5 3      5 minutes + 3 seconds per move (Fischer)
    chess-clock 5 3 2    ...plus a 2 second Bronstein delay: think
                         faster than the delay and the time is free
    chess-clock 0.5      fractions work too — bullet, or a quick test

How to play: put the laptop between you and your opponent.
Press SPACE after your move to start your opponent's clock —
the same slap a real chess clock gets. P pauses, Q quits.
When a clock reaches zero, the flag falls: that player loses on time.

One file, Python standard library only (curses). Works on any
Arch machine with a terminal.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import curses
import sys
import time

VERSION = "1.1.0"

DIGITS = {
    "0": ["███", "█ █", "█ █", "█ █", "███"],
    "1": [" █ ", " █ ", " █ ", " █ ", " █ "],
    "2": ["███", "  █", "███", "█  ", "███"],
    "3": ["███", "  █", " ██", "  █", "███"],
    "4": ["█ █", "█ █", "███", "  █", "  █"],
    "5": ["███", "█  ", "███", "  █", "███"],
    "6": ["███", "█  ", "███", "█ █", "███"],
    "7": ["███", "  █", "  █", " █ ", " █ "],
    "8": ["███", "█ █", "███", "█ █", "███"],
    "9": ["███", "█ █", "███", "  █", "███"],
    ":": [" ", "█", " ", "█", " "],
    ".": [" ", " ", " ", " ", "█"],
    "-": ["   ", "   ", "███", "   ", "   "],
}


def big_text(text):
    rows = ["", "", "", "", ""]
    for ch in text:
        glyph = DIGITS.get(ch, DIGITS["-"])
        for i in range(5):
            rows[i] += glyph[i] + " "
    return rows


def fmt(seconds):
    seconds = max(0.0, seconds)
    m = int(seconds) // 60
    s = seconds - m * 60
    return "%d:%04.1f" % (m, s)


def run(stdscr, base_seconds, increment, delay):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)
    if curses.has_colors():
        curses.start_color()
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_WHITE)
        curses.init_pair(3, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
    time_left = [base_seconds, base_seconds]  # 0 = White, 1 = Black
    moves = [0, 0]
    turn = None        # whose clock is running; None = not started
    move_elapsed = 0.0  # seconds the current player has spent on this move
    paused = False
    flagged = None
    last = time.monotonic()
    while True:
        now = time.monotonic()
        dt = now - last
        last = now
        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            return
        if flagged is not None:
            if key in (ord("r"), ord("R")):
                time_left = [base_seconds, base_seconds]
                moves = [0, 0]
                turn = None
                move_elapsed = 0.0
                flagged = None
                paused = False
            time.sleep(0.05)
        elif key == ord(" ") and not paused:
            if turn is None:
                turn = 0  # White to move, White's clock runs
                move_elapsed = 0.0
            else:
                # Bronstein delay: give back the time spent on the move,
                # up to the delay — then the Fischer increment on top.
                time_left[turn] += min(move_elapsed, delay) + increment
                moves[turn] += 1
                move_elapsed = 0.0
                turn = 1 - turn
        elif key in (ord("p"), ord("P")):
            paused = not paused
        if turn is not None and not paused and flagged is None:
            time_left[turn] -= dt
            move_elapsed += dt
            if time_left[turn] <= 0:
                time_left[turn] = 0.0
                flagged = turn
                print("\a", end="", flush=True)
        height, width = stdscr.getmaxyx()
        stdscr.erase()
        names = ["WHITE", "BLACK"]
        for side in (0, 1):
            rows = big_text(fmt(time_left[side]))
            text_w = len(rows[0])
            left = width // 4 - text_w // 2 if side == 0 else 3 * width // 4 - text_w // 2
            top = max(1, height // 2 - 4)
            active = (turn == side and not paused and flagged is None)
            pair = 4 if active else 1
            if flagged == side:
                pair = 3
            try:
                label = " %s — %d moves " % (names[side], moves[side])
                stdscr.addstr(top - 2, max(0, left), label,
                              curses.color_pair(pair) | curses.A_BOLD)
                for i, row in enumerate(rows):
                    stdscr.addstr(top + i, max(0, left), row,
                                  curses.color_pair(pair) | curses.A_BOLD)
                if flagged == side:
                    stdscr.addstr(top + 6, max(0, left), " FLAG! ",
                                  curses.color_pair(3) | curses.A_BOLD)
            except curses.error:
                pass
        try:
            if flagged is not None:
                msg = "%s flagged — %s wins on time!  R to restart, Q to quit" % (
                    names[flagged], names[1 - flagged])
            elif turn is None:
                msg = "SPACE to start — White moves first"
                bits = []
                if increment:
                    bits.append("+%gs per move" % increment)
                if delay:
                    bits.append("%gs delay" % delay)
                if bits:
                    msg += "  ·  " + "  ·  ".join(bits)
            elif paused:
                msg = "PAUSED — P to resume"
            else:
                msg = "SPACE after your move  ·  P pause  ·  Q quit"
            stdscr.addstr(height - 2, max(0, (width - len(msg)) // 2), msg,
                          curses.color_pair(1))
        except curses.error:
            pass
        stdscr.refresh()
        time.sleep(0.03)


def main():
    args = [a for a in sys.argv[1:] if a not in ("-version", "--version")]
    if len(args) != len(sys.argv[1:]):
        print("chess-clock " + VERSION)
        return 0
    try:
        minutes = float(args[0]) if len(args) > 0 else 10.0
        increment = float(args[1]) if len(args) > 1 else 0.0
        delay = float(args[2]) if len(args) > 2 else 0.0
        if minutes <= 0 or increment < 0 or delay < 0:
            raise ValueError
    except ValueError:
        print("chess-clock: usage: chess-clock [minutes] [increment-seconds] [delay-seconds]")
        return 1
    try:
        curses.wrapper(lambda s: run(s, minutes * 60.0, increment, delay))
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

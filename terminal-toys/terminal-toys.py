#!/usr/bin/env python3
"""
terminal-toys — a box of little terminal goodies.

    terminal-toys pipes     colored pipes crawling across the screen
    terminal-toys matrix    the green falling-code rain
    terminal-toys rainbow   paint text in a rolling rainbow
    terminal-toys maze      the endless self-drawing maze
    terminal-toys fire      a cozy ASCII fire
    terminal-toys life      Conway's Game of Life
    terminal-toys list      show this list

Every screen toy quits with Q or Ctrl+C.
One file, Python standard library only.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""

import argparse
import math
import random
import sys
import time

VERSION = "1.0.0"

TOYS = "pipes, matrix, rainbow, maze, fire, life"


# ----------------------------------------------------------------------
# rainbow — the one toy that is not a screen toy. It paints text.
# Works on arguments or on piped input, like:  echo hello | terminal-toys rainbow
# ----------------------------------------------------------------------

def rainbow_color(i):
    """A 256-color rainbow that rolls as i grows (the lolcat trick)."""
    r = int((math.sin(0.30 * i + 0) * 0.5 + 0.5) * 5)
    g = int((math.sin(0.30 * i + 2.1) * 0.5 + 0.5) * 5)
    b = int((math.sin(0.30 * i + 4.2) * 0.5 + 0.5) * 5)
    return 16 + 36 * r + 6 * g + b


def toy_rainbow(words):
    if words:
        lines = [" ".join(words)]
    else:
        lines = sys.stdin.read().splitlines()
    for line in lines:
        out = []
        for i, ch in enumerate(line):
            out.append("\x1b[38;5;%dm%s" % (rainbow_color(i), ch))
        out.append("\x1b[0m")
        print("".join(out))
    return 0


# ----------------------------------------------------------------------
# The screen toys (curses). Shared little stage first.
# ----------------------------------------------------------------------

import curses


def stage(stdscr):
    """Set up the stage every toy plays on."""
    curses.curs_set(0)
    stdscr.nodelay(True)
    if curses.has_colors():
        curses.start_color()
        curses.use_default_colors()
        for i, color in enumerate(
            [curses.COLOR_RED, curses.COLOR_GREEN, curses.COLOR_YELLOW,
             curses.COLOR_BLUE, curses.COLOR_MAGENTA, curses.COLOR_CYAN,
             curses.COLOR_WHITE],
            start=1,
        ):
            curses.init_pair(i, color, -1)
    return stdscr.getmaxyx()


def wants_quit(stdscr):
    key = stdscr.getch()
    return key in (ord("q"), ord("Q"), 27)  # q, Q, or Esc


# ----------------------------------------------------------------------
# pipes — colored pipes crawling and turning (written from scratch,
# in the spirit of pipes.sh but our own code)
# ----------------------------------------------------------------------

# Arms a pipe segment can have, and the character that draws them.
SEGMENTS = {
    frozenset("UD"): "│",
    frozenset("LR"): "─",
    frozenset("DR"): "╭",
    frozenset("DL"): "╮",
    frozenset("UR"): "╰",
    frozenset("UL"): "╯",
}
DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}


class Pipe:
    def __init__(self, height, width):
        self.y = random.randrange(height)
        self.x = random.randrange(width)
        self.dir = random.choice("UDLR")
        self.color = random.randint(1, 7)

    def step(self, stdscr, height, width):
        # Mostly go straight, sometimes turn.
        new_dir = self.dir
        if random.random() < 0.16:
            new_dir = random.choice([d for d in "UDLR" if d != OPPOSITE[self.dir]])
        arms = frozenset([OPPOSITE[self.dir], new_dir])
        ch = SEGMENTS[arms]
        try:
            stdscr.addstr(self.y, self.x, ch, curses.color_pair(self.color) | curses.A_BOLD)
        except curses.error:
            pass
        dy, dx = DIRS[new_dir]
        self.y = (self.y + dy) % height
        self.x = (self.x + dx) % width
        self.dir = new_dir


def toy_pipes(stdscr):
    height, width = stage(stdscr)
    pipes = [Pipe(height, width) for _ in range(3)]
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        for pipe in pipes:
            pipe.step(stdscr, height, width)
        stdscr.refresh()
        time.sleep(0.03)


# ----------------------------------------------------------------------
# matrix — the green falling-code rain
# ----------------------------------------------------------------------

RAIN_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789@#$%&*<>/=+:"


class Drop:
    def __init__(self, width, height):
        self.x = random.randrange(width)
        self.reset(height)

    def reset(self, height):
        self.y = random.randrange(-height, 0)
        self.length = random.randint(6, max(7, height // 2))
        self.chars = []
        self.wait = random.randint(0, 3)


def toy_matrix(stdscr):
    height, width = stage(stdscr)
    drops = [Drop(width, height) for _ in range(max(1, width // 2))]
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        stdscr.erase()
        for drop in drops:
            if drop.wait > 0:
                drop.wait -= 1
                continue
            drop.y += 1
            drop.chars.insert(0, random.choice(RAIN_CHARS))
            drop.chars = drop.chars[: drop.length]
            for i, ch in enumerate(drop.chars):
                y = drop.y - i
                if 0 <= y < height and 0 <= drop.x < width:
                    attr = curses.color_pair(2)
                    if i == 0:
                        attr = curses.color_pair(7) | curses.A_BOLD  # bright head
                    elif i < 3:
                        attr |= curses.A_BOLD
                    try:
                        stdscr.addstr(y, drop.x, ch, attr)
                    except curses.error:
                        pass
            if drop.y - drop.length > height:
                drop.reset(height)
                drop.x = random.randrange(width)
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# maze — the endless self-drawing maze (a Commodore 64 classic, reborn)
# ----------------------------------------------------------------------

def toy_maze(stdscr):
    height, width = stage(stdscr)
    stdscr.scrollok(True)
    y = 0
    color = 6
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        for _ in range(width * 2):
            ch = random.choice(["╱", "╲"])
            try:
                stdscr.addstr(y, stdscr.getyx()[1], ch, curses.color_pair(color))
            except curses.error:
                pass
            y, x = stdscr.getyx()
            if x >= width - 1:
                if y >= height - 1:
                    stdscr.scroll(1)
                    color = color % 7 + 1  # new screen, new color
                else:
                    stdscr.move(y + 1, 0)
        stdscr.refresh()
        time.sleep(0.03)


# ----------------------------------------------------------------------
# fire — a cozy ASCII fire
# ----------------------------------------------------------------------

FIRE_CHARS = " .:-=+*#%@"
FIRE_MAX = len(FIRE_CHARS) - 1


def toy_fire(stdscr):
    height, width = stage(stdscr)
    grid = [[0] * width for _ in range(height)]
    grid[-1] = [FIRE_MAX] * width  # the log: always fully lit
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        if len(grid) != height or len(grid[0]) != width:
            grid = [[0] * width for _ in range(height)]
            grid[-1] = [FIRE_MAX] * width
        # Heat rises: each cell takes heat from the one below, minus a
        # random bite of cooling, drifting a little sideways.
        for y in range(height - 1):
            for x in range(width):
                src = grid[y + 1][min(width - 1, max(0, x + random.randint(-1, 1)))]
                grid[y][x] = max(0, src - random.randint(0, 2))
        grid[-1] = [FIRE_MAX] * width
        stdscr.erase()
        for y in range(height):
            for x in range(width):
                heat = grid[y][x]
                if heat == 0:
                    continue
                if heat <= 3:
                    attr = curses.color_pair(1)          # red embers
                elif heat <= 6:
                    attr = curses.color_pair(3)          # yellow flame
                else:
                    attr = curses.color_pair(7) | curses.A_BOLD  # white-hot
                try:
                    stdscr.addstr(y, x, FIRE_CHARS[heat], attr)
                except curses.error:
                    pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# life — Conway's Game of Life
# ----------------------------------------------------------------------

def seed_life(height, width):
    return {
        (random.randrange(height), random.randrange(width))
        for _ in range(int(height * width * 0.18))
    }


def toy_life(stdscr):
    height, width = stage(stdscr)
    cells = seed_life(height, width)
    still = 0
    while True:
        # One key read per generation — a second getch would eat the
        # quit key before the quit check could see it.
        key = stdscr.getch()
        if key in (ord("q"), ord("Q"), 27):
            break
        if key in (ord("r"), ord("R")):
            cells = seed_life(height, width)
        height, width = stdscr.getmaxyx()
        stdscr.erase()
        for (y, x) in cells:
            try:
                stdscr.addstr(y, x, "█", curses.color_pair(2) | curses.A_BOLD)
            except curses.error:
                pass
        stdscr.refresh()
        time.sleep(0.12)
        # Count neighbors (edges wrap around, so nothing dies on a wall).
        counts = {}
        for (y, x) in cells:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dy == 0 and dx == 0:
                        continue
                    pos = ((y + dy) % height, (x + dx) % width)
                    counts[pos] = counts.get(pos, 0) + 1
        new = {
            pos for pos, n in counts.items()
            if n == 3 or (n == 2 and pos in cells)
        }
        if new == cells:
            still += 1
            if still > 8:  # frozen or empty — plant a fresh world
                cells = seed_life(height, width)
                still = 0
        else:
            still = 0
        cells = new


# ----------------------------------------------------------------------
# The toy box lid: argument handling
# ----------------------------------------------------------------------

SCREEN_TOYS = {
    "pipes": toy_pipes,
    "matrix": toy_matrix,
    "maze": toy_maze,
    "fire": toy_fire,
    "life": toy_life,
}


def main():
    parser = argparse.ArgumentParser(
        prog="terminal-toys",
        description="A box of little terminal goodies: " + TOYS + ".",
    )
    parser.add_argument("toy", nargs="?", default="list",
                        help="which toy to play with (" + TOYS + ", list)")
    parser.add_argument("words", nargs="*", help="text for the rainbow toy")
    parser.add_argument("-version", action="version",
                        version=f"terminal-toys {VERSION}")
    args = parser.parse_args()

    if args.toy == "list":
        print("terminal-toys — pick a toy:")
        print("  pipes     colored pipes crawling across the screen")
        print("  matrix    the green falling-code rain")
        print("  rainbow   paint text in a rolling rainbow")
        print("  maze      the endless self-drawing maze")
        print("  fire      a cozy ASCII fire")
        print("  life      Conway's Game of Life")
        print("Screen toys quit with Q or Ctrl+C.")
        return 0
    if args.toy == "rainbow":
        return toy_rainbow(args.words)
    if args.toy in SCREEN_TOYS:
        try:
            curses.wrapper(SCREEN_TOYS[args.toy])
        except KeyboardInterrupt:
            pass
        return 0
    print("terminal-toys: no toy called '" + args.toy + "'. Try: " + TOYS + ", list")
    return 1


if __name__ == "__main__":
    sys.exit(main())

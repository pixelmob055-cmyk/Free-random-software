#!/usr/bin/env python3
"""
terminal-toys — a box of little terminal goodies.

    terminal-toys pipes     colored pipes crawling across the screen
    terminal-toys matrix    the green falling-code rain
    terminal-toys rainbow   paint text in a rolling rainbow
    terminal-toys maze      the endless self-drawing maze
    terminal-toys fire      a cozy ASCII fire
    terminal-toys life      Conway's Game of Life
    terminal-toys snake     the classic snake game, playable
    terminal-toys donut     a spinning ASCII donut
    terminal-toys bounce    a word bouncing around, DVD-style
    terminal-toys snow      snow that piles up
    terminal-toys rain      rain with little splashes
    terminal-toys stars     a starfield warp
    terminal-toys clock     a big friendly clock
    terminal-toys plasma    demoscene plasma
    terminal-toys aquarium  fish, bubbles, and seaweed
    terminal-toys fortune   a random fortune
    terminal-toys breakout  paddle, ball, bricks — playable
    terminal-toys fireworks rockets and sparks
    terminal-toys wave      rolling ocean waves
    terminal-toys hack      type anything, look like a movie hacker
    terminal-toys banner    your words in big block letters
    terminal-toys lava      a lava lamp
    terminal-toys orbit     a little solar system
    terminal-toys spiral    a hypnotic spiral
    terminal-toys tron      light cycles racing on their own
    terminal-toys dna       a double helix
    terminal-toys radar     a sweeping radar with fading blips
    terminal-toys equalizer music bars that dance to your audio
    terminal-toys tunnel    flying through a ring tunnel
    terminal-toys fast-fetch your text, fastfetch-style (--color, --rainbow)
    terminal-toys yes       your text, forever, in rainbow letters
    terminal-toys list      show this list

Every screen toy quits with Q or Ctrl+C.
One file, Python standard library only.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import argparse
import math
import os
import random
import sys
import time

VERSION = "1.4.1"

TOYS = ("pipes, matrix, rainbow, maze, fire, life, snake, donut, bounce, "
        "snow, rain, stars, clock, plasma, aquarium, fortune, breakout, "
        "fireworks, wave, hack, banner, lava, orbit, spiral, tron, dna, "
        "radar, equalizer, tunnel, fast-fetch, yes")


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
# snake — the classic game. Arrows or WASD. Eat, grow, don't bite yourself.
# ----------------------------------------------------------------------

def toy_snake(stdscr):
    height, width = stage(stdscr)
    stdscr.keypad(True)
    while True:  # one round per loop; R starts another
        height, width = stdscr.getmaxyx()
        snake = [(height // 2, width // 2 - i) for i in range(5)]
        direction = (0, 1)
        pending = direction
        food = (random.randrange(1, height - 1), random.randrange(1, width - 1))
        score = 0
        dead = False
        while not dead:
            key = stdscr.getch()
            if key in (ord("q"), ord("Q"), 27):
                return
            moves = {
                curses.KEY_UP: (-1, 0), curses.KEY_DOWN: (1, 0),
                curses.KEY_LEFT: (0, -1), curses.KEY_RIGHT: (0, 1),
                ord("w"): (-1, 0), ord("s"): (1, 0),
                ord("a"): (0, -1), ord("d"): (0, 1),
            }
            if key in moves and moves[key] != (-direction[0], -direction[1]):
                pending = moves[key]
            direction = pending
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
            if not (0 <= head[0] < height and 0 <= head[1] < width) or head in snake:
                dead = True
                break
            snake.insert(0, head)
            if head == food:
                score += 1
                while food in snake:
                    food = (random.randrange(height), random.randrange(width))
            else:
                snake.pop()
            stdscr.erase()
            try:
                stdscr.addstr(food[0], food[1], "◆", curses.color_pair(1) | curses.A_BOLD)
                for (y, x) in snake:
                    stdscr.addstr(y, x, "█", curses.color_pair(2) | curses.A_BOLD)
                stdscr.addstr(0, 0, " Score: %d " % score, curses.color_pair(7))
            except curses.error:
                pass
            stdscr.refresh()
            time.sleep(0.11)
        # Game over: wait for R (retry) or Q (quit).
        msg = " GAME OVER — score %d — R to retry, Q to quit " % score
        try:
            stdscr.addstr(height // 2, max(0, (width - len(msg)) // 2), msg,
                          curses.color_pair(3) | curses.A_BOLD)
        except curses.error:
            pass
        stdscr.refresh()
        while True:
            key = stdscr.getch()
            if key in (ord("q"), ord("Q"), 27):
                return
            if key in (ord("r"), ord("R")):
                break
            time.sleep(0.05)


# ----------------------------------------------------------------------
# donut — a spinning ASCII donut (the famous torus, our own renderer)
# ----------------------------------------------------------------------

DONUT_CHARS = ".,-~:;=!*#$@"


def toy_donut(stdscr):
    height, width = stage(stdscr)
    angle_a = 0.0
    angle_b = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        cos_a, sin_a = math.cos(angle_a), math.sin(angle_a)
        cos_b, sin_b = math.cos(angle_b), math.sin(angle_b)
        zbuf = [[0.0] * width for _ in range(height)]
        out = [[" "] * width for _ in range(height)]
        scale = min(width, height * 2) * 0.55
        for theta_i in range(0, 628, 12):
            theta = theta_i / 100.0
            cos_t, sin_t = math.cos(theta), math.sin(theta)
            ring_x = 2.0 + cos_t          # R2=2, R1=1
            ring_y = sin_t
            for phi_i in range(0, 628, 6):
                phi = phi_i / 100.0
                cos_p, sin_p = math.cos(phi), math.sin(phi)
                # Torus point and its surface normal.
                x = ring_x * cos_p
                y = ring_x * sin_p
                z = ring_y
                nx, ny, nz = cos_t * cos_p, cos_t * sin_p, sin_t
                # Rotate around X (angle A), then around Z (angle B).
                y, z = y * cos_a - z * sin_a, y * sin_a + z * cos_a
                ny, nz = ny * cos_a - nz * sin_a, ny * sin_a + nz * cos_a
                x, y = x * cos_b - y * sin_b, x * sin_b + y * cos_b
                nx, ny = nx * cos_b - ny * sin_b, nx * sin_b + ny * cos_b
                depth = 1.0 / (z + 5.0)
                sx = int(width / 2 + scale * depth * x * 1.6)
                sy = int(height / 2 - scale * depth * y * 0.8)
                if 0 <= sx < width and 0 <= sy < height and depth > zbuf[sy][sx]:
                    zbuf[sy][sx] = depth
                    light = nx * 0.0 + ny * 0.7071 + nz * -0.7071
                    idx = int(max(0.0, light) * (len(DONUT_CHARS) - 1) + 0.5)
                    out[sy][sx] = DONUT_CHARS[idx]
        stdscr.erase()
        for y in range(height):
            line = "".join(out[y]).rstrip()
            if line:
                try:
                    stdscr.addstr(y, 0, line, curses.color_pair(7))
                except curses.error:
                    pass
        stdscr.refresh()
        angle_a += 0.045
        angle_b += 0.025
        time.sleep(0.03)


# ----------------------------------------------------------------------
# bounce — a word bouncing around the terminal, DVD-style
# (the Bouncing Logo's little cousin)
# ----------------------------------------------------------------------

def toy_bounce(stdscr, word="terminal-toys"):
    height, width = stage(stdscr)
    x, y = 3.0, 3.0
    dx, dy = 0.55, 0.32
    color = 1
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        x += dx
        y += dy
        hit_x = hit_y = False
        if x <= 0 or x + len(word) >= width:
            dx = -dx
            x = min(max(0.0, x), max(0.0, width - len(word)))
            hit_x = True
        if y <= 0 or y >= height - 1:
            dy = -dy
            y = min(max(0.0, y), max(0.0, height - 1))
            hit_y = True
        if hit_x or hit_y:
            color = color % 7 + 1
        stdscr.erase()
        try:
            stdscr.addstr(int(y), int(x), word,
                          curses.color_pair(color) | curses.A_BOLD)
            if hit_x and hit_y:
                msg = "PERFECT CORNER!"
                stdscr.addstr(height // 2, max(0, (width - len(msg)) // 2), msg,
                              curses.color_pair(7) | curses.A_BOLD)
        except curses.error:
            pass
        stdscr.refresh()
        time.sleep(0.03)


# ----------------------------------------------------------------------
# snow — snowflakes that drift down and pile up at the bottom
# ----------------------------------------------------------------------

def toy_snow(stdscr):
    height, width = stage(stdscr)
    piles = [0] * width
    flakes = [
        [random.uniform(0, width), random.uniform(0, height),
         random.uniform(0.4, 1.1), random.uniform(0, 6.28), random.choice(".*+")]
        for _ in range(max(10, width // 2))
    ]
    t = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        if len(piles) != width:
            piles = [0] * width
        t += 0.05
        stdscr.erase()
        for flake in flakes:
            fx, fy, speed, phase, ch = flake
            fy += speed * 0.35
            fx += math.sin(t + phase) * 0.25
            col = int(fx) % width
            ground = height - 1 - piles[col]
            if fy >= ground:
                if piles[col] < height // 3:
                    piles[col] += 1
                fy = 0.0
                fx = random.uniform(0, width)
            flake[0], flake[1] = fx, fy
            try:
                stdscr.addstr(int(fy), col, ch, curses.color_pair(7))
            except curses.error:
                pass
        for col in range(width):
            for level in range(piles[col]):
                try:
                    stdscr.addstr(height - 1 - level, col, "█", curses.color_pair(7))
                except curses.error:
                    pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# rain — fast rain with little splashes at the ground
# ----------------------------------------------------------------------

def toy_rain(stdscr):
    height, width = stage(stdscr)
    drops = [
        [random.uniform(0, width), random.uniform(0, height), random.uniform(1.2, 2.2)]
        for _ in range(max(10, width // 2))
    ]
    splashes = []  # (x, ttl)
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        stdscr.erase()
        for drop in drops:
            drop[1] += drop[2]
            drop[0] += drop[2] * 0.18
            if drop[1] >= height - 1:
                splashes.append([int(drop[0]) % width, 2])
                drop[0] = random.uniform(0, width)
                drop[1] = random.uniform(-4, 0)
            try:
                stdscr.addstr(int(drop[1]), int(drop[0]) % width, "│", curses.color_pair(6))
            except curses.error:
                pass
        alive = []
        for sx, ttl in splashes:
            if ttl > 0:
                try:
                    stdscr.addstr(height - 1, sx, "·", curses.color_pair(6) | curses.A_BOLD)
                except curses.error:
                    pass
                alive.append([sx, ttl - 1])
        splashes = alive
        stdscr.refresh()
        time.sleep(0.04)


# ----------------------------------------------------------------------
# stars — a starfield warp, flying toward you
# ----------------------------------------------------------------------

def toy_stars(stdscr):
    height, width = stage(stdscr)
    stars = [
        [random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.1, 1.0)]
        for _ in range(90)
    ]
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        stdscr.erase()
        for star in stars:
            star[2] -= 0.008
            if star[2] <= 0.05:
                star[0] = random.uniform(-1, 1)
                star[1] = random.uniform(-1, 1)
                star[2] = 1.0
            sx = int(width / 2 + (star[0] / star[2]) * width * 0.35)
            sy = int(height / 2 + (star[1] / star[2]) * height * 0.35)
            if 0 <= sx < width and 0 <= sy < height:
                z = star[2]
                ch = "." if z > 0.7 else ("+" if z > 0.35 else "*")
                attr = curses.color_pair(7) | (curses.A_BOLD if z <= 0.35 else 0)
                try:
                    stdscr.addstr(sy, sx, ch, attr)
                except curses.error:
                    pass
        stdscr.refresh()
        time.sleep(0.03)


# ----------------------------------------------------------------------
# clock — a big friendly clock
# ----------------------------------------------------------------------

DIGITS = {
    "0": ["███", "█ █", "█ █", "█ █", "███"],
    "1": [" █ ", "██ ", " █ ", " █ ", "███"],
    "2": ["███", "  █", "███", "█  ", "███"],
    "3": ["███", "  █", "███", "  █", "███"],
    "4": ["█ █", "█ █", "███", "  █", "  █"],
    "5": ["███", "█  ", "███", "  █", "███"],
    "6": ["███", "█  ", "███", "█ █", "███"],
    "7": ["███", "  █", "  █", "  █", "  █"],
    "8": ["███", "█ █", "███", "█ █", "███"],
    "9": ["███", "█ █", "███", "  █", "███"],
    ":": [" ", "█", " ", "█", " "],
    " ": ["  ", "  ", "  ", "  ", "  "],
}


def big_text(text):
    rows = ["", "", "", "", ""]
    for ch in text:
        glyph = DIGITS.get(ch, DIGITS[" "])
        for i in range(5):
            rows[i] += glyph[i] + " "
    return rows


def toy_clock(stdscr):
    height, width = stage(stdscr)
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        now = time.strftime("%H:%M:%S")
        rows = big_text(now)
        top = max(0, height // 2 - 3)
        stdscr.erase()
        for i, row in enumerate(rows):
            try:
                stdscr.addstr(top + i, max(0, (width - len(row)) // 2), row,
                              curses.color_pair(6) | curses.A_BOLD)
            except curses.error:
                pass
        date = time.strftime("%A, %B %d, %Y")
        try:
            stdscr.addstr(top + 6, max(0, (width - len(date)) // 2), date,
                          curses.color_pair(7))
        except curses.error:
            pass
        stdscr.refresh()
        time.sleep(0.2)


# ----------------------------------------------------------------------
# plasma — demoscene plasma, rolling color waves
# ----------------------------------------------------------------------

PLASMA_CHARS = " .:-=+*#%@"


def toy_plasma(stdscr):
    height, width = stage(stdscr)
    t = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        t += 0.11
        stdscr.erase()
        for y in range(height):
            for x in range(width):
                v = (math.sin(x * 0.22 + t)
                     + math.sin(y * 0.31 + t * 1.4)
                     + math.sin((x + y) * 0.14 + t * 0.7)
                     + math.sin(math.hypot(x - width / 2, (y - height / 2) * 2) * 0.25 - t))
                idx = int((v + 4) / 8 * (len(PLASMA_CHARS) - 1) + 0.5)
                idx = min(len(PLASMA_CHARS) - 1, max(0, idx))
                if idx == 0:
                    continue
                pair = [4, 5, 1, 3, 2, 6][idx % 6]
                attr = curses.color_pair(pair) | (curses.A_BOLD if idx > 6 else 0)
                try:
                    stdscr.addstr(y, x, PLASMA_CHARS[idx], attr)
                except curses.error:
                    pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# aquarium — fish, bubbles, and seaweed
# ----------------------------------------------------------------------

FISH_R = ["><>", "><((>"]
FISH_L = ["<><", "<))><"]


def toy_aquarium(stdscr):
    height, width = stage(stdscr)
    fish = []
    for i in range(6):
        right = i % 2 == 0
        sprite = random.choice(FISH_R if right else FISH_L)
        fish.append({
            "x": random.uniform(0, width), "y": random.randrange(2, max(3, height - 4)),
            "speed": random.uniform(0.25, 0.6) * (1 if right else -1),
            "sprite": sprite, "color": random.randint(1, 7),
        })
    weeds = sorted(random.sample(range(max(1, width)), min(7, max(1, width // 10))))
    bubbles = []  # [x, y, speed]
    t = 0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        t += 1
        stdscr.erase()
        # Sand and seaweed.
        for x in range(width):
            try:
                stdscr.addstr(height - 1, x, ".", curses.color_pair(3))
            except curses.error:
                pass
        for wx in weeds:
            for level in range(4):
                ch = "(" if (level + t // 6) % 2 == 0 else ")"
                try:
                    stdscr.addstr(height - 2 - level, wx, ch, curses.color_pair(2))
                except curses.error:
                    pass
        # Fish.
        for f in fish:
            f["x"] += f["speed"]
            if f["x"] > width + 6:
                f["x"] = -6.0
            if f["x"] < -6:
                f["x"] = float(width + 6)
            if random.random() < 0.02:
                bubbles.append([f["x"] + len(f["sprite"]), float(f["y"]), 0.3])
            try:
                stdscr.addstr(f["y"], int(f["x"]), f["sprite"],
                              curses.color_pair(f["color"]) | curses.A_BOLD)
            except curses.error:
                pass
        # Bubbles rise and wobble.
        alive = []
        for b in bubbles:
            b[1] -= b[2]
            b[0] += math.sin(t * 0.4 + b[1]) * 0.2
            if b[1] > 0:
                alive.append(b)
                try:
                    stdscr.addstr(int(b[1]), int(b[0]), "o", curses.color_pair(6))
                except curses.error:
                    pass
        bubbles = alive
        stdscr.refresh()
        time.sleep(0.06)


# ----------------------------------------------------------------------
# fortune — a random fortune (not a screen toy, like rainbow)
# ----------------------------------------------------------------------

FORTUNES = [
    "A clean terminal is a happy terminal.",
    "The bug you are looking for is on the line you skipped.",
    "Save early. Save often. Commit like you mean it.",
    "Your next compile will work on the first try. (No promises.)",
    "A watched build never finishes.",
    "Somewhere, a semicolon is missing. It believes in you.",
    "The corner hit is rare, but so are you. Keep bouncing.",
    "RTFM: Read The Friendly Manual.",
    "You will meet a mysterious stranger. It is a man page.",
    "Backup your files. Future you says thanks.",
    "The answer is in the error message. Read it twice.",
    "Small scripts, big powers.",
    "Today is a good day to delete old downloads.",
    "May your pipes be colorful and your checksums match.",
    "An untested backup is just a rumor.",
    "The maze draws itself. You just have to watch.",
    "Luck favors the one who reads the PKGBUILD.",
    "Your keyboard will outlive three laptops. Treat it kindly.",
    "A fortune a day keeps the segfaults away. (Unverified.)",
    "Everything is a file. Even this fortune, in a way.",
    "The best feature is the one you actually finish.",
    "Ship it on a random Tuesday.",
]


def toy_fortune():
    print(random.choice(FORTUNES))
    return 0


# ----------------------------------------------------------------------
# fast-fetch — show off any text, fastfetch-style (not a screen toy:
# it prints once and leaves, just like the real fastfetch)
# ----------------------------------------------------------------------

FAST_FETCH_ART = [
    "█████",
    "█   █",
    "█████",
    "█    ",
    "█    ",
]
FAST_FETCH_COLORS = {
    "red": 196, "green": 46, "yellow": 226, "blue": 21,
    "magenta": 201, "cyan": 51, "white": 15,
}


def _ansi256(code, text):
    return "\033[38;5;%dm%s\033[0m" % (code, text)


def toy_fast_fetch(words, color, rainbow_mode):
    if color is not None and color not in FAST_FETCH_COLORS:
        print("terminal-toys: unknown color '%s' (try red, green, yellow, "
              "blue, magenta, cyan, white)" % color)
        return 1
    text = " ".join(words) if words else "terminal-toys"
    lines = text.split("\\n")
    art_code = FAST_FETCH_COLORS[color] if color else FAST_FETCH_COLORS["cyan"]
    right = []
    for i, line in enumerate(lines):
        right.append(line)
        if i == 0:
            right.append("─" * max(3, len(line)))
    palette = [196, 46, 226, 21, 201, 51]
    for row in range(max(len(FAST_FETCH_ART), len(right))):
        art = FAST_FETCH_ART[row] if row < len(FAST_FETCH_ART) else "     "
        cell = right[row] if row < len(right) else ""
        if cell:
            if rainbow_mode and row != 1:
                cell = _ansi256(palette[row % len(palette)], cell)
            elif color:
                cell = _ansi256(FAST_FETCH_COLORS[color], cell)
        print("%s   %s" % (_ansi256(art_code, art), cell))
    return 0


# ----------------------------------------------------------------------
# yes — the classic `yes`, but every letter wears its own color
# ----------------------------------------------------------------------

RAINBOW_CODES = [196, 202, 208, 214, 220, 226, 190, 154, 118, 82,
                 46, 47, 48, 49, 50, 51, 45, 39, 33, 27,
                 21, 57, 93, 129, 165, 201, 200, 199, 198, 197]


def _rainbow_line(text, offset):
    parts = []
    for i, ch in enumerate(text):
        if ch == " ":
            parts.append(" ")
        else:
            parts.append("\033[38;5;%dm%s\033[0m"
                         % (RAINBOW_CODES[(offset + i) % len(RAINBOW_CODES)], ch))
    return "".join(parts)


def toy_yes(words):
    text = " ".join(words) if words else "yes"
    offset = 0
    try:
        while True:
            block = []
            for _ in range(60):
                block.append(_rainbow_line(text, offset))
                offset += 1
            sys.stdout.write("\n".join(block) + "\n")
            sys.stdout.flush()
    except KeyboardInterrupt:
        pass
    except BrokenPipeError:
        # Someone piped us into `head` — bow out quietly, like yes should.
        try:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
        except OSError:
            pass
    return 0


# ----------------------------------------------------------------------
# breakout — paddle, ball, bricks. Arrows or A/D. A real little game.
# ----------------------------------------------------------------------

def toy_breakout(stdscr):
    height, width = stage(stdscr)
    stdscr.keypad(True)
    while True:  # one game per loop; R starts another
        height, width = stdscr.getmaxyx()
        paddle_w = 9
        paddle_x = (width - paddle_w) // 2
        paddle_y = height - 2
        ball = [float(paddle_y - 1), float(width // 2)]
        vel = [-0.45, 0.28]
        lives = 3
        brick_rows = 5
        brick_cols = max(4, width // 4)
        bricks = {(r, c) for r in range(brick_rows) for c in range(brick_cols)}
        over = None
        while over is None:
            key = stdscr.getch()
            if key in (ord("q"), ord("Q"), 27):
                return
            if key in (curses.KEY_LEFT, ord("a")):
                paddle_x = max(0, paddle_x - 2)
            if key in (curses.KEY_RIGHT, ord("d")):
                paddle_x = min(width - paddle_w, paddle_x + 2)
            ball[0] += vel[0]
            ball[1] += vel[1]
            if ball[1] <= 0 or ball[1] >= width - 1:
                vel[1] = -vel[1]
                ball[1] = min(max(0.0, ball[1]), width - 1.0)
            if ball[0] <= 0:
                vel[0] = -vel[0]
                ball[0] = 0.0
            if int(ball[0]) == paddle_y and vel[0] > 0 and paddle_x - 1 <= ball[1] <= paddle_x + paddle_w:
                vel[0] = -vel[0]
                vel[1] = (ball[1] - (paddle_x + paddle_w / 2)) / (paddle_w / 2) * 0.5
                ball[0] = paddle_y - 1.0
            by, bx = int(ball[0]), int(ball[1])
            brick = (by // 1 - 1, bx // 4) if 1 <= by <= brick_rows else None
            if brick in bricks:
                bricks.discard(brick)
                vel[0] = -vel[0]
                if not bricks:
                    over = "YOU WIN!"
            if ball[0] >= height - 1:
                lives -= 1
                if lives <= 0:
                    over = "GAME OVER"
                else:
                    ball = [float(paddle_y - 1), float(width // 2)]
                    vel = [-0.45, 0.28]
            stdscr.erase()
            try:
                for (r, c) in bricks:
                    stdscr.addstr(1 + r, c * 4, "███",
                                  curses.color_pair(1 + r % 7) | curses.A_BOLD)
                stdscr.addstr(paddle_y, paddle_x, "▓" * paddle_w,
                              curses.color_pair(7) | curses.A_BOLD)
                stdscr.addstr(int(ball[0]), int(ball[1]), "●",
                              curses.color_pair(3) | curses.A_BOLD)
                stdscr.addstr(0, 0, " Lives: %d  Bricks: %d " % (lives, len(bricks)),
                              curses.color_pair(7))
            except curses.error:
                pass
            stdscr.refresh()
            time.sleep(0.045)
        msg = " %s — R to play again, Q to quit " % over
        try:
            stdscr.addstr(height // 2, max(0, (width - len(msg)) // 2), msg,
                          curses.color_pair(3) | curses.A_BOLD)
        except curses.error:
            pass
        stdscr.refresh()
        while True:
            key = stdscr.getch()
            if key in (ord("q"), ord("Q"), 27):
                return
            if key in (ord("r"), ord("R")):
                break
            time.sleep(0.05)


# ----------------------------------------------------------------------
# fireworks — rockets go up, sparks come down
# ----------------------------------------------------------------------

def toy_fireworks(stdscr):
    height, width = stage(stdscr)
    rockets = []  # [x, y, vy, color, burst_height]
    sparks = []   # [x, y, vx, vy, life, color]

    def launch(h, w):
        return [float(random.randrange(4, max(5, w - 4))),
                float(h - 1), -random.uniform(0.9, 1.3),
                random.randint(1, 7), h * random.uniform(0.15, 0.4)]

    rockets.append(launch(height, width))
    rockets.append(launch(height, width))
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        if random.random() < 0.09 and len(rockets) < 4:
            rockets.append(launch(height, width))
        flying = []
        for r in rockets:
            r[1] += r[2]
            if r[1] < r[4]:
                for _ in range(26):  # boom
                    ang = random.uniform(0, 6.283)
                    spd = random.uniform(0.2, 1.1)
                    sparks.append([r[0], r[1], math.cos(ang) * spd,
                                   math.sin(ang) * spd * 0.55,
                                   random.randint(14, 26), r[3]])
            else:
                flying.append(r)
        rockets = flying
        alive = []
        for s in sparks:
            s[0] += s[2]
            s[1] += s[3]
            s[3] += 0.03  # gravity
            s[4] -= 1
            if s[4] > 0:
                alive.append(s)
        sparks = alive
        stdscr.erase()
        try:
            for r in rockets:
                stdscr.addstr(int(r[1]), int(r[0]), "▲", curses.color_pair(7) | curses.A_BOLD)
            for s in sparks:
                ch = "*" if s[4] > 7 else "."
                stdscr.addstr(int(s[1]), int(s[0]), ch,
                              curses.color_pair(s[5]) | curses.A_BOLD)
        except curses.error:
            pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# wave — layered ocean waves rolling by
# ----------------------------------------------------------------------

def toy_wave(stdscr):
    height, width = stage(stdscr)
    t = 0.0
    layers = [(0.16, 1.4, 0.0, 6, "~"), (0.11, -1.0, 2.2, 4, "~"), (0.07, 0.6, 4.4, 7, "≈")]
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        t += 0.09
        stdscr.erase()
        for freq, speed, phase, pair, ch in layers:
            base = height * 0.55 + phase * 2
            for x in range(width):
                y = int(base + math.sin(x * freq + t * speed + phase) * 2.2)
                if 0 <= y < height:
                    try:
                        stdscr.addstr(y, x, ch, curses.color_pair(pair) | curses.A_BOLD)
                    except curses.error:
                        pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# hack — press keys, look like a movie hacker (Esc or Q to stop)
# ----------------------------------------------------------------------

HACK_LINES = [
    "int main(int argc, char **argv) {",
    "  if (argc < 2) return usage();",
    "  socket_t s = connect(HOST, 443);",
    "  // TODO: refactor the flux capacitor",
    "  for (i = 0; i < n; i++) buf[i] ^= key[i % klen];",
    "  while ((n = read(fd, buf, 4096)) > 0) write(out, buf, n);",
    "  uint32_t crc = crc32(payload, len);",
    "  if (crc != expected) die(\"checksum mismatch\");",
    "  pid = fork(); if (pid == 0) execve(cmd, args, env);",
    "  signal(SIGINT, cleanup); signal(SIGTERM, cleanup);",
    "  #define MAGIC 0xDEADBEEF",
    "  struct node *p = malloc(sizeof *p); p->next = head;",
    "  assert(queue_push(q, job) == OK);",
    "  } else { retries++; backoff *= 2; }",
    "  return EXIT_SUCCESS; }",
    "  x = (a << 13) ^ a; y = (x >> 17) ^ x;",
    "  printf(\"[*] handshake ok, %d bytes\\n\", n);",
    "  memset(secret, 0, sizeof secret);",
]


def toy_hack(stdscr):
    height, width = stage(stdscr)
    stdscr.scrollok(True)
    stream = (" ".join(HACK_LINES) + " ")
    pos = 0
    shown = 0
    while True:
        key = stdscr.getch()
        if key in (27,):  # Esc (Q types too — hackers need their Q)
            return
        if key == 3:      # Ctrl+C arrives as 3 when curses catches it
            return
        if key != -1:
            shown += 5    # every keypress reveals a few more chars
        while pos < min(shown, len(stream) * 4):
            ch = stream[pos % len(stream)]
            try:
                stdscr.addstr(ch, curses.color_pair(2))
            except curses.error:
                pass
            pos += 1
        stdscr.refresh()
        time.sleep(0.02)


# ----------------------------------------------------------------------
# banner — big block letters (DIGITS grew up into a full font)
# ----------------------------------------------------------------------

LETTERS = {
    "A": [" █ ", "█ █", "███", "█ █", "█ █"],
    "B": ["██ ", "█ █", "██ ", "█ █", "██ "],
    "C": [" ██", "█  ", "█  ", "█  ", " ██"],
    "D": ["██ ", "█ █", "█ █", "█ █", "██ "],
    "E": ["███", "█  ", "██ ", "█  ", "███"],
    "F": ["███", "█  ", "██ ", "█  ", "█  "],
    "G": [" ██", "█  ", "█ █", "█ █", " ██"],
    "H": ["█ █", "█ █", "███", "█ █", "█ █"],
    "I": ["███", " █ ", " █ ", " █ ", "███"],
    "J": ["███", "  █", "  █", "█ █", " █ "],
    "K": ["█ █", "█ █", "██ ", "█ █", "█ █"],
    "L": ["█  ", "█  ", "█  ", "█  ", "███"],
    "M": ["█ █", "███", "█ █", "█ █", "█ █"],
    "N": ["█ █", "███", "███", "█ █", "█ █"],
    "O": ["███", "█ █", "█ █", "█ █", "███"],
    "P": ["███", "█ █", "███", "█  ", "█  "],
    "Q": [" █ ", "█ █", "█ █", "███", " ██"],
    "R": ["███", "█ █", "██ ", "█ █", "█ █"],
    "S": [" ██", "█  ", " █ ", "  █", "██ "],
    "T": ["███", " █ ", " █ ", " █ ", " █ "],
    "U": ["█ █", "█ █", "█ █", "█ █", "███"],
    "V": ["█ █", "█ █", "█ █", "█ █", " █ "],
    "W": ["█ █", "█ █", "█ █", "███", "█ █"],
    "X": ["█ █", "█ █", " █ ", "█ █", "█ █"],
    "Y": ["█ █", "█ █", " █ ", " █ ", " █ "],
    "Z": ["███", "  █", " █ ", "█  ", "███"],
    "!": [" █ ", " █ ", " █ ", "   ", " █ "],
    "?": ["███", "  █", " ██", "   ", " █ "],
    "-": ["   ", "   ", "███", "   ", "   "],
    "'": [" █ ", " █ ", "   ", "   ", "   "],
    ".": ["  ", "  ", "  ", "  ", "█ "],
    " ": ["  ", "  ", "  ", "  ", "  "],
}
BIGFONT = dict(DIGITS)
BIGFONT.update(LETTERS)


def big_text_font(text, font):
    rows = ["", "", "", "", ""]
    for ch in text.upper():
        glyph = font.get(ch, font[" "])
        for i in range(5):
            rows[i] += glyph[i] + " "
    return rows


def toy_banner(stdscr, text):
    height, width = stage(stdscr)
    rows = big_text_font(text, BIGFONT)
    text_w = len(rows[0])
    offset = 0
    color = 6
    frames = 0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        stdscr.erase()
        top = max(0, height // 2 - 3)
        if text_w <= width:
            left = (width - text_w) // 2
            for i, row in enumerate(rows):
                try:
                    stdscr.addstr(top + i, left, row,
                                  curses.color_pair(color) | curses.A_BOLD)
                except curses.error:
                    pass
        else:
            # Too wide: scroll it like a marquee.
            for i, row in enumerate(rows):
                padded = row + "   " + row
                seg = padded[offset: offset + width]
                try:
                    stdscr.addstr(top + i, 0, seg,
                                  curses.color_pair(color) | curses.A_BOLD)
                except curses.error:
                    pass
            offset = (offset + 1) % (text_w + 3)
        frames += 1
        if frames % 40 == 0:
            color = color % 7 + 1
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# lava — a lava lamp: warm blobs rising and sinking
# ----------------------------------------------------------------------

def toy_lava(stdscr):
    height, width = stage(stdscr)
    blobs = [
        {"x": random.uniform(0.15, 0.85), "r": random.uniform(0.10, 0.20),
         "phase": random.uniform(0, 6.28), "speed": random.uniform(0.10, 0.22)}
        for _ in range(6)
    ]
    t = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        t += 0.05
        centers = []
        for b in blobs:
            cy = 0.5 + 0.38 * math.sin(t * b["speed"] * 6.28 / 6.28 + b["phase"])
            centers.append((b["x"] * width, cy * height, b["r"] * min(width, height * 2)))
        stdscr.erase()
        for y in range(height):
            for x in range(width):
                heat = 0.0
                for (cx, cy, r) in centers:
                    d2 = (x - cx) ** 2 + ((y - cy) * 2) ** 2
                    heat += (r * r) / (d2 + 30.0)
                if heat > 1.15:
                    ch, pair = "█", 1
                elif heat > 0.8:
                    ch, pair = "▓", 1
                elif heat > 0.55:
                    ch, pair = "▒", 3
                else:
                    continue
                try:
                    stdscr.addstr(y, x, ch, curses.color_pair(pair) | curses.A_BOLD)
                except curses.error:
                    pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# orbit — a little solar system
# ----------------------------------------------------------------------

def toy_orbit(stdscr):
    height, width = stage(stdscr)
    planets = [
        {"r": 7, "speed": 0.050, "ch": "●", "pair": 6, "a": 0.0},
        {"r": 13, "speed": 0.032, "ch": "●", "pair": 4, "a": 2.1},
        {"r": 20, "speed": 0.020, "ch": "●", "pair": 1, "a": 4.2},
        {"r": 27, "speed": 0.012, "ch": "●", "pair": 3, "a": 1.2},
    ]
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        cx, cy = width // 2, height // 2
        stdscr.erase()
        try:
            stdscr.addstr(cy, cx, "☀", curses.color_pair(3) | curses.A_BOLD)
        except curses.error:
            pass
        for p in planets:
            p["a"] += p["speed"]
            # Faint orbit path.
            for step in range(0, 628, 10):
                ang = step / 100.0
                ox = int(cx + math.cos(ang) * p["r"])
                oy = int(cy + math.sin(ang) * p["r"] * 0.45)
                if 0 <= ox < width and 0 <= oy < height:
                    try:
                        stdscr.addstr(oy, ox, "·", curses.color_pair(7))
                    except curses.error:
                        pass
            px = int(cx + math.cos(p["a"]) * p["r"])
            py = int(cy + math.sin(p["a"]) * p["r"] * 0.45)
            if 0 <= px < width and 0 <= py < height:
                try:
                    stdscr.addstr(py, px, p["ch"], curses.color_pair(p["pair"]) | curses.A_BOLD)
                except curses.error:
                    pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# spiral — a hypnotic rotating spiral
# ----------------------------------------------------------------------

def toy_spiral(stdscr):
    height, width = stage(stdscr)
    t = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        t += 0.07
        stdscr.erase()
        cx, cy = width / 2, height / 2
        max_r = min(width / 2, height)
        for arm in (0.0, math.pi):
            for i in range(140):
                r = i / 140.0 * max_r
                ang = r * 0.32 + t + arm
                x = int(cx + math.cos(ang) * r * 2.0)
                y = int(cy + math.sin(ang) * r)
                if 0 <= x < width and 0 <= y < height:
                    pair = 1 + (i // 20) % 7
                    try:
                        stdscr.addstr(y, x, "*", curses.color_pair(pair) | curses.A_BOLD)
                    except curses.error:
                        pass
        stdscr.refresh()
        time.sleep(0.04)


# ----------------------------------------------------------------------
# tron — light cycles racing on their own
# ----------------------------------------------------------------------

def toy_tron(stdscr):
    height, width = stage(stdscr)
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        cycles = []
        starts = [(height // 4, width // 4, "R", 1), (height // 4, 3 * width // 4, "L", 6),
                  (3 * height // 4, width // 4, "R", 3), (3 * height // 4, 3 * width // 4, "L", 5)]
        for (y, x, d, pair) in starts:
            cycles.append({"y": y, "x": x, "dir": d, "pair": pair, "alive": True})
        trails = set()
        stdscr.erase()
        rounds = 0
        while sum(1 for c in cycles if c["alive"]) > 1 and rounds < 4000:
            if wants_quit(stdscr):
                return
            rounds += 1
            for c in cycles:
                if not c["alive"]:
                    continue
                if random.random() < 0.12:
                    options = [d for d in "UDLR" if d != OPPOSITE[c["dir"]]]
                    c["dir"] = random.choice(options)
                dy, dx = DIRS[c["dir"]]
                ny, nx = c["y"] + dy, c["x"] + dx
                if not (0 <= ny < height and 0 <= nx < width) or (ny, nx) in trails:
                    c["alive"] = False
                    try:
                        stdscr.addstr(c["y"], c["x"], "✸", curses.color_pair(7) | curses.A_BOLD)
                    except curses.error:
                        pass
                    continue
                c["y"], c["x"] = ny, nx
                trails.add((ny, nx))
                try:
                    stdscr.addstr(ny, nx, "█", curses.color_pair(c["pair"]) | curses.A_BOLD)
                except curses.error:
                    pass
            stdscr.refresh()
            time.sleep(0.03)
        time.sleep(1.2)  # admire the wreckage, then race again


# ----------------------------------------------------------------------
# dna — a double helix, drifting
# ----------------------------------------------------------------------

def toy_dna(stdscr):
    height, width = stage(stdscr)
    t = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        t += 0.12
        stdscr.erase()
        cx = width // 2
        amp = min(16.0, width / 4)
        for y in range(height):
            ph = y * 0.42 + t
            x1 = int(cx + math.sin(ph) * amp)
            x2 = int(cx + math.sin(ph + math.pi) * amp)
            lo, hi = min(x1, x2), max(x1, x2)
            try:
                if hi - lo > 3 and int(ph * 2) % 6 == 0:
                    for x in range(lo + 1, hi):
                        stdscr.addstr(y, x, "─", curses.color_pair(4))
                stdscr.addstr(y, x1, "●", curses.color_pair(2) | curses.A_BOLD)
                stdscr.addstr(y, x2, "●", curses.color_pair(5) | curses.A_BOLD)
            except curses.error:
                pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# secret — an easter egg. Not listed anywhere. You didn't hear it from me.
# ----------------------------------------------------------------------

def toy_secret(stdscr):
    height, width = stage(stdscr)
    plain = big_text_font("I ENJOY", BIGFONT)
    glyphs = [(BIGFONT["Z"], 1), (BIGFONT["E"], 2), (BIGFONT["I"], 4)]  # red, green, blue
    stars = []
    frames = 0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        frames += 1
        if frames % 12 == 1:
            stars = [(random.randrange(height), random.randrange(width))
                     for _ in range(30)]
        stdscr.erase()
        for (y, x) in stars:
            try:
                stdscr.addstr(y, x, "·", curses.color_pair(7))
            except curses.error:
                pass
        top = max(0, height // 2 - 6)
        left1 = max(0, (width - len(plain[0])) // 2)
        for i, row in enumerate(plain):
            try:
                stdscr.addstr(top + i, left1, row,
                              curses.color_pair(7) | curses.A_BOLD)
            except curses.error:
                pass
        total_w = sum(len(g[0]) + 1 for g, _pair in glyphs) - 1
        x = max(0, (width - total_w) // 2)
        for glyph, pair in glyphs:
            for i in range(5):
                try:
                    stdscr.addstr(top + 6 + i, x, glyph[i],
                                  curses.color_pair(pair) | curses.A_BOLD)
                except curses.error:
                    pass
            x += len(glyph[0]) + 1
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# radar — a sweeping radar: the beam circles, blips flare as it passes
# ----------------------------------------------------------------------

RADAR_TRAIL = "█▒░·"  # the beam and its fading wake


def _radar_point(cx, cy, radius, angle):
    """Terminal characters are about twice as tall as wide, so x
    distances double up to make the circle round."""
    return (cy + int(round(math.sin(angle) * radius)),
            cx + int(round(math.cos(angle) * radius * 2)))


def toy_radar(stdscr):
    height, width = stage(stdscr)
    angle = 0.0
    blips = []  # [angle, radius fraction, brightness]
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        cy, cx = height // 2, width // 2
        radius = max(2, min(height // 2 - 1, width // 4))
        # Fresh contacts appear now and then.
        if len(blips) < 7 and random.random() < 0.05:
            blips.append([random.uniform(0, math.tau),
                          random.uniform(0.15, 0.95), 0.0, False])
        angle = (angle + 0.09) % math.tau
        grid = {}
        # Range rings and cross hairs.
        for frac in (1.0, 2 / 3, 1 / 3):
            for step in range(72):
                y, x = _radar_point(cx, cy, radius * frac, step * math.tau / 72)
                if 0 <= y < height and 0 <= x < width:
                    grid[(y, x)] = ("·", curses.color_pair(2))
        for r in range(1, radius + 1):
            for a in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
                y, x = _radar_point(cx, cy, r, a)
                if 0 <= y < height and 0 <= x < width:
                    grid.setdefault((y, x), ("·", curses.color_pair(2)))
        # Blips: the passing beam lights them up, then they fade.
        alive = []
        for bang, bfrac, bright, lit in blips:
            diff = (angle - bang) % math.tau
            if diff < 0.12:
                bright = 1.0
                lit = True
            bright = max(0.0, bright - 0.012)
            if not lit or bright > 0.0:
                alive.append([bang, bfrac, bright, lit])
                y, x = _radar_point(cx, cy, radius * bfrac, bang)
                if 0 <= y < height and 0 <= x < width:
                    if bright > 0.6:
                        grid[(y, x)] = ("●", curses.color_pair(2) | curses.A_BOLD)
                    elif bright > 0.25:
                        grid[(y, x)] = ("●", curses.color_pair(2))
                    else:
                        grid[(y, x)] = ("·", curses.color_pair(2))
        blips = alive
        # The beam itself, with its fading wake behind it.
        for back in range(10):
            a = angle - back * 0.055
            ch = RADAR_TRAIL[min(back // 3, len(RADAR_TRAIL) - 1)]
            attr = curses.color_pair(2) | (curses.A_BOLD if back < 3 else 0)
            for r in range(1, radius + 1):
                y, x = _radar_point(cx, cy, r, a)
                if 0 <= y < height and 0 <= x < width:
                    grid[(y, x)] = (ch, attr)
        stdscr.erase()
        for (y, x), (ch, attr) in grid.items():
            try:
                stdscr.addstr(y, x, ch, attr)
            except curses.error:
                pass
        stdscr.refresh()
        time.sleep(0.05)


# ----------------------------------------------------------------------
# equalizer — a real music visualizer. It taps whatever the machine
# is playing (parec or pw-record on the monitor source), FFTs the
# audio in pure Python, and dances to the actual music. No tap, or
# no sound? It dances a demo instead and says so in the corner.
# ----------------------------------------------------------------------

import shutil
import subprocess
from array import array

EQ_RATE = 44100   # samples per second from the tap
EQ_FFT = 512      # FFT size — half the 1.4.0 window, half the lag
EQ_MIN_HZ = 30.0
EQ_MAX_HZ = 16000.0
EQ_BARS = 12      # frequency bands across (pixel mob's spec)
EQ_MAX_ROWS = 20  # tallest a bar may grow, in rows (his spec too)
EQ_FRAME = 1.0 / 30.0  # ~30 fps (was ~20) — beats land sooner
EQ_FALL = 0.09    # bar fall per frame — quick, so beats read as beats
EQ_PEAK_FALL = 0.011  # peak-cap fall per frame — a touch quicker too
EQ_LATENCY_MS = 25    # low-latency ask for the tap, where supported


def _fft_magnitudes(frame):
    """Magnitudes of a radix-2 FFT — iterative, pure Python.
    frame: EQ_FFT numbers. Returns the first EQ_FFT//2 magnitudes."""
    n = len(frame)
    a = [complex(v, 0.0) for v in frame]
    # Bit-reversal shuffle.
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    size = 2
    while size <= n:
        half = size // 2
        ang = -2.0 * math.pi / size
        wlen = complex(math.cos(ang), math.sin(ang))
        for base in range(0, n, size):
            w = 1.0 + 0.0j
            for k in range(base, base + half):
                u = a[k]
                v = a[k + half] * w
                a[k] = u + v
                a[k + half] = u - v
                w *= wlen
        size *= 2
    return [abs(a[i]) for i in range(n // 2)]


def _levels_from_pcm(data, bars):
    """Raw s16le mono PCM bytes -> one level per bar (before
    auto-gain). Log-spaced bands, Hann window, sqrt compression.
    A full-volume sine lands near 1.0 in its band."""
    samples = array("h")
    samples.frombytes(data[: len(data) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    if len(samples) < EQ_FFT:
        return [0.0] * bars
    frame = samples[-EQ_FFT:]
    windowed = [
        frame[i] * (0.5 - 0.5 * math.cos(2 * math.pi * i / (EQ_FFT - 1)))
        for i in range(EQ_FFT)
    ]
    mags = _fft_magnitudes(windowed)
    levels = []
    ratio = EQ_MAX_HZ / EQ_MIN_HZ
    for b in range(bars):
        lo = EQ_MIN_HZ * ratio ** (b / bars)
        hi = EQ_MIN_HZ * ratio ** ((b + 1) / bars)
        first = max(1, int(lo * EQ_FFT / EQ_RATE))
        last = min(len(mags) - 1, max(first, int(hi * EQ_FFT / EQ_RATE)))
        avg = sum(mags[first:last + 1]) / (last + 1 - first)
        levels.append(math.sqrt(avg) / 3000.0)
    return levels


def _start_tap(low_latency=True):
    """Start a monitor tap. Returns (proc, is_raw_pcm, problem,
    used_low_latency). parec gives raw PCM on stdout — the simple
    route, and it takes a --latency-msec ask so the sound arrives
    with less delay. pw-record writes a WAV stream instead; the
    reader skips its header."""
    parec = shutil.which("parec")
    used_ll = False
    if parec:
        cmd = [parec, "--device=@DEFAULT_MONITOR@", "--format=s16le",
               "--rate=%d" % EQ_RATE, "--channels=1"]
        if low_latency:
            cmd.append("--latency-msec=%d" % EQ_LATENCY_MS)
            used_ll = True
        raw = True
    elif shutil.which("pw-record"):
        cmd = [shutil.which("pw-record"), "--rate=%d" % EQ_RATE,
               "--channels=1", "--format=s16", "-"]
        raw = False
    else:
        return None, True, "no audio tap", False
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL)
    except OSError:
        return None, True, "audio tap would not start", False
    os.set_blocking(proc.stdout.fileno(), False)
    return proc, raw, None, used_ll


def toy_equalizer(stdscr):
    height, width = stage(stdscr)
    proc, raw, problem, tap_ll = _start_tap()
    status = (problem + " — demo mode") if proc is None else None
    pcm = bytearray()
    wav_done = raw
    live = False
    started = time.monotonic()
    tap_started = started  # when the current tap process was spawned
    tap_bytes = 0          # bytes heard from the current tap
    ll_retried = False     # the no-low-latency retry happens once
    gain_peak = 0.001  # auto-gain: running peak, slowly decaying
    values = []
    peaks = []
    targets = []
    try:
        while not wants_quit(stdscr):
            frame_start = time.monotonic()
            height, width = stdscr.getmaxyx()
            bars = EQ_BARS
            if len(values) != bars:
                values = [0.0] * bars
                peaks = [0.0] * bars
                targets = [random.random() for _ in range(bars)]
            # --- drain the tap (non-blocking) ---------------------
            if proc is not None and proc.poll() is not None:
                # A tap that dies instantly, having said nothing,
                # may simply hate the low-latency flag (older parec
                # builds vary) — retry once without it before
                # giving up to demo mode.
                if (tap_ll and not ll_retried and tap_bytes == 0
                        and time.monotonic() - tap_started < 1.5):
                    ll_retried = True
                    proc, raw, problem, tap_ll = _start_tap(
                        low_latency=False)
                    wav_done = raw
                    tap_started = time.monotonic()
                    started = tap_started
                    status = None
                    if proc is None:
                        status = (problem + " — demo mode") if problem \
                            else "tap stopped — demo mode"
                else:
                    proc = None
                    live = False
                    status = "tap stopped — demo mode"
            if proc is not None:
                try:
                    while True:
                        chunk = os.read(proc.stdout.fileno(), 65536)
                        if not chunk:
                            break
                        pcm += chunk
                        tap_bytes += len(chunk)
                except (BlockingIOError, InterruptedError):
                    pass
                except OSError:
                    proc = None
                    live = False
                    status = "tap stopped — demo mode"
                # pw-record sends WAV: skip ahead to the data chunk.
                if proc is not None and not wav_done:
                    at = pcm.find(b"data")
                    if at >= 0:
                        del pcm[: at + 8]
                        wav_done = True
                    elif len(pcm) > 8192:
                        wav_done = True  # no header after all — go raw
                if len(pcm) > EQ_FFT * 4:
                    del pcm[: len(pcm) - EQ_FFT * 4]
            # --- levels: live audio if we can hear it, else demo --
            if proc is not None and wav_done and len(pcm) >= EQ_FFT * 2:
                raw_levels = _levels_from_pcm(bytes(pcm[-EQ_FFT * 2:]), bars)
                frame_max = max(raw_levels) if raw_levels else 0.0
                if frame_max > 0.03:
                    live = True
                    status = None
                if live:
                    gain_peak = max(frame_max, gain_peak * 0.995, 0.001)
                    for i in range(bars):
                        shown = min(1.0, raw_levels[i] / gain_peak)
                        # Instant attack, quick fall — a beat hits
                        # the bar the frame it lands, and the bar
                        # is back down in time for the next one.
                        if shown > values[i]:
                            values[i] = shown
                        else:
                            values[i] = max(shown, values[i] - EQ_FALL)
            if not live:
                if (status is None and proc is not None
                        and time.monotonic() - started > 2.0):
                    status = "no audio heard — demo mode"
                for i in range(bars):
                    if abs(values[i] - targets[i]) < 0.06:
                        targets[i] = random.random()
                    values[i] += (targets[i] - values[i]) * 0.25
            # The cap jumps up with the bar, then falls — a touch
            # quicker than it used to, to keep up with the bars.
            for i in range(bars):
                peaks[i] = max(values[i], peaks[i] - EQ_PEAK_FALL)
            # --- draw ----------------------------------------------
            # 12 bars, at most 20 rows tall; on a shorter terminal
            # the ceiling shrinks to fit. Bars sit in even slots
            # with a gap, centered: at 80 columns each bar is 5
            # wide and the dozen of them span 72 columns.
            rows = max(1, min(EQ_MAX_ROWS, height - 1))
            slot = max(1, width // bars)
            bar_w = max(1, slot - 1)
            x0 = max(0, (width - slot * bars) // 2)
            stdscr.erase()
            for i in range(bars):
                x = x0 + i * slot
                level = int(values[i] * rows)
                for j in range(level):
                    y = height - 1 - j
                    frac = j / rows
                    if frac < 0.55:
                        attr = curses.color_pair(2)          # green lows
                    elif frac < 0.8:
                        attr = curses.color_pair(3)          # yellow mids
                    else:
                        attr = curses.color_pair(1) | curses.A_BOLD  # red tops
                    try:
                        stdscr.addstr(y, x, "█" * bar_w, attr)
                    except curses.error:
                        pass
                peak_y = height - 1 - int(peaks[i] * rows)
                if 0 <= peak_y < height:
                    try:
                        stdscr.addstr(peak_y, x, "▀" * bar_w,
                                      curses.color_pair(7) | curses.A_BOLD)
                    except curses.error:
                        pass
            if status:
                try:
                    stdscr.addstr(0, 0, status[: max(1, width - 1)],
                                  curses.color_pair(3))
                except curses.error:
                    pass
            stdscr.refresh()
            # Pace to ~30 fps, counting the time the frame itself
            # took, so the rate holds steady instead of drifting.
            delay = EQ_FRAME - (time.monotonic() - frame_start)
            if delay > 0:
                time.sleep(delay)
    finally:
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=1)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass


# ----------------------------------------------------------------------
# tunnel — flying through rings that rush out from the center
# ----------------------------------------------------------------------

TUNNEL_CHARS = "·:+*#"  # dim far away, bright up close


def toy_tunnel(stdscr):
    height, width = stage(stdscr)
    phases = [i / 6 for i in range(6)]  # rings spread through the tunnel
    spin = 0.0
    while not wants_quit(stdscr):
        height, width = stdscr.getmaxyx()
        cy, cx = height // 2, width // 2
        max_r = max(2.0, min(height / 2, width / 4))
        spin += 0.02
        phases = [(p + 0.006) % 1.0 for p in phases]
        grid = {}
        for p in phases:
            # Rings accelerate as they come at you: radius grows as p².
            radius = max(0.6, p * p * max_r)
            idx = min(len(TUNNEL_CHARS) - 1, int(p * len(TUNNEL_CHARS)))
            pair = [4, 6, 5, 2, 3][idx % 5]
            attr = curses.color_pair(pair) | (curses.A_BOLD if p > 0.6 else 0)
            steps = max(10, int(radius * 10))
            for s in range(steps):
                a = spin + s * math.tau / steps
                # Dashed rings: gaps swirl as the tunnel turns.
                if (a * 6 + p * 9) % 2.2 < 0.8:
                    continue
                y = cy + int(round(math.sin(a) * radius))
                x = cx + int(round(math.cos(a) * radius * 2))
                if 0 <= y < height and 0 <= x < width:
                    grid[(y, x)] = (TUNNEL_CHARS[idx], attr)
        # The glow at the end of the tunnel.
        if 0 <= cy < height and 0 <= cx < width:
            grid[(cy, cx)] = ("✦", curses.color_pair(7) | curses.A_BOLD)
        stdscr.erase()
        for (y, x), (ch, attr) in grid.items():
            try:
                stdscr.addstr(y, x, ch, attr)
            except curses.error:
                pass
        stdscr.refresh()
        time.sleep(0.03)


# ----------------------------------------------------------------------
# The toy box lid: argument handling
# ----------------------------------------------------------------------

SCREEN_TOYS = {
    "pipes": toy_pipes,
    "matrix": toy_matrix,
    "maze": toy_maze,
    "fire": toy_fire,
    "life": toy_life,
    "snake": toy_snake,
    "donut": toy_donut,
    "snow": toy_snow,
    "rain": toy_rain,
    "stars": toy_stars,
    "clock": toy_clock,
    "plasma": toy_plasma,
    "aquarium": toy_aquarium,
    "breakout": toy_breakout,
    "fireworks": toy_fireworks,
    "wave": toy_wave,
    "hack": toy_hack,
    "lava": toy_lava,
    "orbit": toy_orbit,
    "spiral": toy_spiral,
    "tron": toy_tron,
    "dna": toy_dna,
    "radar": toy_radar,
    "equalizer": toy_equalizer,
    "tunnel": toy_tunnel,
    "secret": toy_secret,  # easter egg — deliberately not in TOYS or list
}


def main():
    # fast-fetch's --color/--rainbow are pulled out by hand first:
    # argparse trips over flags sitting between the toy and its words.
    ff_color = None
    ff_rainbow = False
    cleaned = []
    raw = sys.argv[1:]
    i = 0
    while i < len(raw):
        arg = raw[i]
        if arg == "--color" and i + 1 < len(raw):
            ff_color = raw[i + 1]
            i += 2
        elif arg.startswith("--color="):
            ff_color = arg.split("=", 1)[1]
            i += 1
        elif arg == "--rainbow":
            ff_rainbow = True
            i += 1
        else:
            cleaned.append(arg)
            i += 1
    parser = argparse.ArgumentParser(
        prog="terminal-toys",
        description="A box of little terminal goodies: " + TOYS + ".",
    )
    parser.add_argument("toy", nargs="?", default="list",
                        help="which toy to play with (" + TOYS + ", list)")
    parser.add_argument("words", nargs="*", help="text for the rainbow toy")
    parser.add_argument("-version", action="version",
                        version=f"terminal-toys {VERSION}")
    args = parser.parse_args(cleaned)

    if args.toy == "list":
        print("terminal-toys — pick a toy:")
        print("  pipes     colored pipes crawling across the screen")
        print("  matrix    the green falling-code rain")
        print("  rainbow   paint text in a rolling rainbow")
        print("  maze      the endless self-drawing maze")
        print("  fire      a cozy ASCII fire")
        print("  life      Conway's Game of Life")
        print("  snake     the classic snake game, playable")
        print("  donut     a spinning ASCII donut")
        print("  bounce    a word bouncing around, DVD-style")
        print("  snow      snow that piles up")
        print("  rain      rain with little splashes")
        print("  stars     a starfield warp")
        print("  clock     a big friendly clock")
        print("  plasma    demoscene plasma")
        print("  aquarium  fish, bubbles, and seaweed")
        print("  fortune   a random fortune")
        print("  breakout  paddle, ball, bricks — playable")
        print("  fireworks rockets and sparks")
        print("  wave      rolling ocean waves")
        print("  hack      type anything, look like a movie hacker")
        print("  banner    your words in big block letters")
        print("  lava      a lava lamp")
        print("  orbit     a little solar system")
        print("  spiral    a hypnotic spiral")
        print("  tron      light cycles racing on their own")
        print("  dna       a double helix")
        print("  radar     a sweeping radar with fading blips")
        print("  equalizer music bars that dance to your audio")
        print("  tunnel    flying through a ring tunnel")
        print("  fast-fetch  your text, fastfetch-style (--color NAME, --rainbow)")
        print("  yes       your text, forever, in rainbow letters")
        print("Screen toys quit with Q or Ctrl+C (hack quits with Esc).")
        return 0
    if args.toy == "rainbow":
        return toy_rainbow(args.words)
    if args.toy == "fortune":
        return toy_fortune()
    if args.toy == "fast-fetch":
        return toy_fast_fetch(args.words, ff_color, ff_rainbow)
    if args.toy == "yes":
        return toy_yes(args.words)
    if args.toy == "bounce":
        word = " ".join(args.words) if args.words else "terminal-toys"
        try:
            curses.wrapper(lambda s: toy_bounce(s, word))
        except KeyboardInterrupt:
            pass
        return 0
    if args.toy == "banner":
        text = " ".join(args.words) if args.words else "TERMINAL TOYS"
        try:
            curses.wrapper(lambda s: toy_banner(s, text))
        except KeyboardInterrupt:
            pass
        return 0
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

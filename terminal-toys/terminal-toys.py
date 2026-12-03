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

VERSION = "1.1.0"

TOYS = ("pipes, matrix, rainbow, maze, fire, life, snake, donut, bounce, "
        "snow, rain, stars, clock, plasma, aquarium, fortune")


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
        print("Screen toys quit with Q or Ctrl+C.")
        return 0
    if args.toy == "rainbow":
        return toy_rainbow(args.words)
    if args.toy == "fortune":
        return toy_fortune()
    if args.toy == "bounce":
        word = " ".join(args.words) if args.words else "terminal-toys"
        try:
            curses.wrapper(lambda s: toy_bounce(s, word))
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

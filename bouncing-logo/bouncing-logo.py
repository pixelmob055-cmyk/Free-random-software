#!/usr/bin/env python3
"""
bouncing-logo — a logo that bounces around a window, DVD-style.

Launch it from a terminal:   bouncing-logo
Kill it from the terminal:   Ctrl+C   (or close the window, or press Q)

Factory default art is pixel mob's glitch P. Make it yours with a
settings file at ~/.config/bouncing-logo/config.txt — see the README.

Art by pixel mob. Code by Wren. MIT license.
Part of Free-Random-Software: https://github.com/pixelmob055-cmyk/Free-random-software
"""

import argparse
import os
import signal
import sys
from pathlib import Path

try:
    import tkinter as tk
except ImportError:
    sys.exit("bouncing-logo: tkinter is missing - install the 'tk' package")

VERSION = "1.2.0"

# Factory settings. Anything in the config file overrides these;
# command-line flags override the config file.
FACTORY = {
    "image": "",            # empty = the factory glitch P
    "speed": 4.0,
    "size": 240,
    "background": "black",
    "fullscreen": False,
    "corner_text": "PERFECT CORNER!",
    "show_corner_count": True,
}

# The last-resort fallback art: a chunky pixel P (pixel mob's mark),
# drawn as rectangles if no logo file exists anywhere. 1 = black block.
PIXEL_P = [
    "0111110000",
    "1111111000",
    "1100011100",
    "1100011100",
    "1100011100",
    "1111111000",
    "1111110000",
    "1100000000",
    "1100000000",
    "1100000000",
    "1100000000",
    "1100000000",
]
RAINBOW = ["#f5a83d", "#59c135", "#2e5bff", "#ff1a1a", "#ffd93b", "#ff7ac8", "#4ff2dc"]


def config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "bouncing-logo" / "config.txt"


def parse_config(text):
    """Read 'key = value' lines. Notes start with #. Junk is ignored."""
    found = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        found[key.strip().lower()] = value.strip()
    return found


def load_settings():
    """Factory settings, with the config file laid over the top."""
    settings = dict(FACTORY)
    path = config_path()
    if path.is_file():
        raw = parse_config(path.read_text(errors="replace"))
        if raw.get("image"):
            settings["image"] = raw["image"]
        if raw.get("background"):
            settings["background"] = raw["background"]
        if raw.get("corner_text"):
            settings["corner_text"] = raw["corner_text"]
        if raw.get("fullscreen", "").lower() in ("yes", "true", "1", "on"):
            settings["fullscreen"] = True
        if raw.get("corner_count", "").lower() in ("no", "false", "0", "off"):
            settings["show_corner_count"] = False
        try:
            settings["speed"] = float(raw["speed"])
        except (KeyError, ValueError):
            pass
        try:
            settings["size"] = int(raw["size"])
        except (KeyError, ValueError):
            pass
    return settings


def find_logo(wanted):
    """Look for the logo: the wanted path first, then the usual places.
    /usr/share/bouncing-logo/logo.png is the factory glitch P."""
    candidates = []
    if wanted:
        candidates.append(Path(wanted).expanduser())
    candidates += [
        Path("logo.png"),
        Path("/usr/share/bouncing-logo/logo.png"),
        Path.home() / ".local/share/bouncing-logo/logo.png",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


class Bouncer:
    def __init__(self, root, settings):
        self.root = root
        self.settings = settings
        self.speed = settings["speed"]
        self.dx = self.speed
        self.dy = self.speed * 0.75
        self.color_step = 0
        self.tag = "logo"
        self.corner_text_id = None
        self.corner_hits = 0
        self.corner_count_id = None
        self._corner_latched = False
        self.fullscreen = settings["fullscreen"]

        root.title("Bouncing Logo")
        root.configure(bg=settings["background"])
        if self.fullscreen:
            root.attributes("-fullscreen", True)
        else:
            root.geometry("800x600")

        self.canvas = tk.Canvas(root, bg=settings["background"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.photo = None
        logo = find_logo(settings["image"])
        if logo is not None:
            self.photo = tk.PhotoImage(file=str(logo))
            # Integer-only shrinking: Tk cannot smoothly scale PNGs.
            big = max(self.photo.width(), self.photo.height())
            if big > settings["size"]:
                factor = -(-big // settings["size"])  # ceiling division
                self.photo = self.photo.subsample(factor, factor)
            self.canvas.create_image(60, 60, image=self.photo, anchor="nw", tags=self.tag)
        else:
            self.draw_pixel_p(settings["size"])

        if settings["show_corner_count"]:
            self.corner_count_id = self.canvas.create_text(
                10, 8, anchor="nw", text="Corners: 0", fill="white",
                font=("sans", 12, "bold"), tags="cornercount",
            )

        root.bind("<q>", lambda _e: root.destroy())
        root.bind("<Escape>", lambda _e: root.destroy())
        root.bind("<plus>", lambda _e: self.change_speed(1))
        root.bind("<equal>", lambda _e: self.change_speed(1))
        root.bind("<minus>", lambda _e: self.change_speed(-1))
        root.bind("<f>", lambda _e: self.toggle_fullscreen())
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        self.tick()

    def change_speed(self, step):
        self.speed = min(20.0, max(1.0, self.speed + step))
        sign_x = 1 if self.dx >= 0 else -1
        sign_y = 1 if self.dy >= 0 else -1
        self.dx = sign_x * self.speed
        self.dy = sign_y * self.speed * 0.75

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def draw_pixel_p(self, size):
        block = max(6, size // 14)
        rows, cols = len(PIXEL_P), len(PIXEL_P[0])
        self.canvas.create_rectangle(
            40, 40, 40 + (cols + 2) * block, 40 + (rows + 2) * block,
            fill=RAINBOW[0], outline="", tags=(self.tag, "bgblock"),
        )
        for r, row in enumerate(PIXEL_P):
            for c, cell in enumerate(row):
                if cell == "1":
                    x0 = 40 + (c + 1) * block
                    y0 = 40 + (r + 1) * block
                    self.canvas.create_rectangle(
                        x0, y0, x0 + block, y0 + block,
                        fill="black", outline="", tags=self.tag,
                    )

    def tick(self):
        box = self.canvas.bbox(self.tag)
        if box is not None:
            x0, y0, x1, y1 = box
            w = self.canvas.winfo_width()
            h = self.canvas.winfo_height()
            if w <= 1 or h <= 1:
                # The window is not mapped yet (Tk reports 1x1 until it
                # is), so nothing can really bounce. Wait for a real size.
                self.root.after(16, self.tick)
                return
            hit_x = hit_y = False
            if x0 + self.dx < 0 or x1 + self.dx > w:
                self.dx = -self.dx
                hit_x = True
            if y0 + self.dy < 0 or y1 + self.dy > h:
                self.dy = -self.dy
                hit_y = True
            self.canvas.move(self.tag, self.dx, self.dy)
            # A corner only counts on the step that lands in it. The latch
            # keeps one corner visit from being counted again on later
            # steps while the logo is still pressed into that corner.
            corner_now = hit_x and hit_y
            corner_event = corner_now and not self._corner_latched
            if corner_now:
                self._corner_latched = True
            else:
                self._corner_latched = False
            if hit_x or hit_y:
                self.on_bounce(corner_event)
        self.root.after(16, self.tick)

    def on_bounce(self, corner):
        # Recolor the fallback art's backing square; real photo art stays true.
        self.color_step = (self.color_step + 1) % len(RAINBOW)
        for item in self.canvas.find_withtag("bgblock"):
            self.canvas.itemconfigure(item, fill=RAINBOW[self.color_step])
        if corner:
            self.corner_hits += 1
            if self.corner_count_id is not None:
                self.canvas.itemconfigure(
                    self.corner_count_id, text=f"Corners: {self.corner_hits}"
                )
            text = self.settings["corner_text"]
            if self.settings["show_corner_count"]:
                text = f"{text} ×{self.corner_hits}"
            if self.corner_text_id is not None:
                self.canvas.delete(self.corner_text_id)
            self.corner_text_id = self.canvas.create_text(
                self.canvas.winfo_width() // 2, self.canvas.winfo_height() // 2,
                text=text, fill="white",
                font=("sans", 28, "bold"),
            )
            self.root.after(900, self.clear_corner)

    def clear_corner(self):
        if self.corner_text_id is not None:
            self.canvas.delete(self.corner_text_id)
            self.corner_text_id = None


def main():
    settings = load_settings()
    parser = argparse.ArgumentParser(
        prog="bouncing-logo",
        description="A logo that bounces around a window, DVD-style.",
    )
    parser.add_argument("--image", help="path to your own logo PNG (factory default: the glitch P)")
    parser.add_argument("--speed", type=float, help="bounce speed")
    parser.add_argument("--size", type=int, help="logo size in pixels")
    parser.add_argument("--background", help="window background color, e.g. black or #101018")
    parser.add_argument("--fullscreen", action="store_true", help="fill the whole screen")
    parser.add_argument("--no-corner-count", action="store_true", help="hide the corner-hit counter")
    parser.add_argument("-version", action="version", version=f"bouncing-logo {VERSION}")
    args = parser.parse_args()

    # Command-line flags sit on top of the config file.
    if args.image:
        settings["image"] = args.image
    if args.speed is not None:
        settings["speed"] = args.speed
    if args.size is not None:
        settings["size"] = args.size
    if args.background:
        settings["background"] = args.background
    if args.fullscreen:
        settings["fullscreen"] = True
    if args.no_corner_count:
        settings["show_corner_count"] = False

    root = tk.Tk()

    # Let Ctrl+C in the terminal kill us cleanly: Tk's main loop is a C
    # loop, so a little repeating timer lets Python notice the signal.
    def poll():
        root.after(200, poll)
    root.after(200, poll)
    signal.signal(signal.SIGINT, lambda *_a: root.destroy())

    Bouncer(root, settings)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

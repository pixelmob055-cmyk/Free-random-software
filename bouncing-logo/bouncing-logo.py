#!/usr/bin/env python3
"""
bouncing-logo — a logo that bounces around a window, DVD-style.

Launch it from a terminal:   bouncing-logo
Kill it from the terminal:   Ctrl+C   (or close the window, or press Q)

Art by pixel mob. Code by Wren. MIT license.
Part of Free-Random-Software: https://github.com/pixelmob055-cmyk/Free-random-software
"""

import argparse
import signal
import sys
from pathlib import Path

try:
    import tkinter as tk
except ImportError:
    sys.exit("bouncing-logo: tkinter is missing - install the 'tk' package")

# The built-in fallback art: a chunky pixel P (pixel mob's mark),
# drawn as rectangles when no logo.png is around. 1 = black block.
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


def find_logo(cli_path):
    """Look for the logo in the places a user would expect."""
    candidates = []
    if cli_path:
        candidates.append(Path(cli_path))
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
    def __init__(self, root, image_path, speed, size, fullscreen):
        self.root = root
        self.speed = speed
        self.dx = speed
        self.dy = speed * 0.75
        self.color_step = 0
        self.tag = "logo"
        self.corner_text = None

        root.title("Bouncing Logo")
        root.configure(bg="black")
        if fullscreen:
            root.attributes("-fullscreen", True)
        else:
            root.geometry("800x600")

        self.canvas = tk.Canvas(root, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.photo = None
        if image_path is not None:
            self.photo = tk.PhotoImage(file=str(image_path))
            # Integer-only shrinking: Tk cannot smoothly scale PNGs.
            big = max(self.photo.width(), self.photo.height())
            if big > size:
                factor = -(-big // size)  # ceiling division
                self.photo = self.photo.subsample(factor, factor)
            self.canvas.create_image(60, 60, image=self.photo, anchor="nw", tags=self.tag)
        else:
            self.draw_pixel_p(size)

        root.bind("<q>", lambda _e: root.destroy())
        root.bind("<Escape>", lambda _e: root.destroy())
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        self.tick()

    def draw_pixel_p(self, size):
        block = max(6, size // 14)
        pad = block
        rows, cols = len(PIXEL_P), len(PIXEL_P[0])
        # orange backing square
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
            hit_x = hit_y = False
            if x0 + self.dx < 0 or x1 + self.dx > w:
                self.dx = -self.dx
                hit_x = True
            if y0 + self.dy < 0 or y1 + self.dy > h:
                self.dy = -self.dy
                hit_y = True
            self.canvas.move(self.tag, self.dx, self.dy)
            if hit_x or hit_y:
                self.on_bounce(hit_x and hit_y)
        self.root.after(16, self.tick)

    def on_bounce(self, corner):
        # Recolor the fallback art's backing square; real photo art stays true.
        self.color_step = (self.color_step + 1) % len(RAINBOW)
        for item in self.canvas.find_withtag("bgblock"):
            self.canvas.itemconfigure(item, fill=RAINBOW[self.color_step])
        if corner:
            if self.corner_text is not None:
                self.canvas.delete(self.corner_text)
            self.corner_text = self.canvas.create_text(
                self.canvas.winfo_width() // 2, self.canvas.winfo_height() // 2,
                text="PERFECT CORNER!", fill="white",
                font=("sans", 28, "bold"),
            )
            self.root.after(900, self.clear_corner)

    def clear_corner(self):
        if self.corner_text is not None:
            self.canvas.delete(self.corner_text)
            self.corner_text = None


def main():
    parser = argparse.ArgumentParser(
        prog="bouncing-logo",
        description="A logo that bounces around a window, DVD-style.",
    )
    parser.add_argument("--image", help="path to the logo PNG (default: logo.png if one is nearby)")
    parser.add_argument("--speed", type=float, default=4, help="bounce speed (default: 4)")
    parser.add_argument("--size", type=int, default=240, help="logo size in pixels (default: 240)")
    parser.add_argument("--fullscreen", action="store_true", help="fill the whole screen")
    parser.add_argument("-version", action="version", version="bouncing-logo 1.0.0")
    args = parser.parse_args()

    root = tk.Tk()

    # Let Ctrl+C in the terminal kill us cleanly: Tk's main loop is a C
    # loop, so a little repeating timer lets Python notice the signal.
    def poll():
        root.after(200, poll)
    root.after(200, poll)
    signal.signal(signal.SIGINT, lambda *_a: root.destroy())

    Bouncer(root, find_logo(args.image), args.speed, args.size, args.fullscreen)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

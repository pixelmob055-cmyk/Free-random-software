# Pix Media Player — theme module: Black Screen
# --- THEME (rice it here) ---
# This file is the whole theme: five colors and the glyphs.
# Copy it, change the values, drop it in ~/.config/pix-media-player/modules/
# and it appears in Settings -> Theme. The Black Screen of Death — Windows
# 11's new fatal screen: pure black, stark white text, no warmth at all.
# Mono is grayscale; this one is just black and white, full stop.

KIND = "theme"
NAME = "black"

THEME = {
    "name": "black",
    "bg": "#000000",
    "text": "#FFFFFF",
    "muted": "#8C8C8C",
    "accent": "#FFFFFF",
    "accent2": "#BFBFBF",
    "glyphs": {
        "note": "\u266a",      # ♪
        "resume": "\u21aa",    # ↪
        "play": "\u25b6",      # ▶
        "add": "\uff0b",       # ＋
        "rescan": "\u27f3",    # ⟳
        "settings": "\u2699",  # ⚙
        "quit": "\u23fb",      # ⏻
        "pin": "\U0001f4cc",   # 📌
        "modules": "\U0001f9e9",  # 🧩
    },
}

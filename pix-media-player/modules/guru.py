# Pix Media Player — theme module: Guru Meditation
# --- THEME (rice it here) ---
# This file is the whole theme: five colors and the glyphs.
# Copy it, change the values, drop it in ~/.config/pix-media-player/modules/
# and it appears in Settings -> Theme. The Amiga Guru Meditation — red on
# black, straight from 1985. Software Failure. Press left mouse button to
# continue. (Crimson wears red as an accent; the Guru *is* red.)

KIND = "theme"
NAME = "guru"

THEME = {
    "name": "guru",
    "bg": "#000000",
    "text": "#FF0000",
    "muted": "#C00000",
    "accent": "#FF0000",
    "accent2": "#FF5252",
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

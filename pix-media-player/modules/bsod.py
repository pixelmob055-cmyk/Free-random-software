# Pix Media Player — theme module: BSOD
# --- THEME (rice it here) ---
# This file is the whole theme: five colors and the glyphs.
# Copy it, change the values, drop it in ~/.config/pix-media-player/modules/
# and it appears in Settings -> Theme. The Windows Blue Screen of Death —
# modern BSOD blue, white text, and a white highlight bar with blue text,
# just like the real screen inverts nothing and apologizes with a :-( .

KIND = "theme"
NAME = "bsod"

THEME = {
    "name": "bsod",
    "bg": "#0078D7",
    "text": "#FFFFFF",
    "muted": "#C7E8FF",
    "accent": "#FFFFFF",
    "accent2": "#7FD4FF",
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

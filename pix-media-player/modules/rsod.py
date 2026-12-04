# Pix Media Player — theme module: RSOD
# --- THEME (rice it here) ---
# This file is the whole theme: five colors and the glyphs.
# Copy it, change the values, drop it in ~/.config/pix-media-player/modules/
# and it appears in Settings -> Theme. The Red Screen of Death — the rare
# Windows fatal-error screen, red background and all (not to be confused
# with Crimson, which keeps its red on a near-black background).

KIND = "theme"
NAME = "rsod"

THEME = {
    "name": "rsod",
    "bg": "#A4262C",
    "text": "#FFFFFF",
    "muted": "#F8D7D9",
    "accent": "#FFFFFF",
    "accent2": "#FF9E9E",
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

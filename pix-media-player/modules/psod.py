# Pix Media Player — theme module: PSOD
# --- THEME (rice it here) ---
# This file is the whole theme: five colors and the glyphs.
# Copy it, change the values, drop it in ~/.config/pix-media-player/modules/
# and it appears in Settings -> Theme. The Purple Screen of Death — the
# VMware ESXi diagnostic screen, in all its alarming violet glory.

KIND = "theme"
NAME = "psod"

THEME = {
    "name": "psod",
    "bg": "#5B2A86",
    "text": "#FFFFFF",
    "muted": "#DCCBF2",
    "accent": "#FFFFFF",
    "accent2": "#C39BFF",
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

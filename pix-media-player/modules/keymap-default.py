# Pix Media Player — keymap module: default
# A keymap is just data: action name -> list of key tokens.
# Tokens: "UP" "DOWN" "LEFT" "RIGHT" "ENTER" "SPACE" "ESC", or a single
# character like "q". Copy this file, change the tokens, drop it in
# ~/.config/pix-media-player/modules/ and pick it in Settings -> Keymap.

KIND = "keymap"
NAME = "default"

KEYMAP = {
    "up": ["UP"],
    "down": ["DOWN"],
    "select": ["ENTER"],
    "pause": ["SPACE"],
    "seek_back": ["LEFT"],
    "seek_fwd": ["RIGHT"],
    "volume_up": ["+"],
    "volume_down": ["-"],
    "next": ["n"],
    "prev": ["p"],
    "shuffle": ["s"],
    "loop": ["l"],
    "speed_down": ["z"],
    "speed_up": ["x"],
    "search": ["/"],
    "ab_a": ["["],
    "ab_b": ["]"],
    "ab_clear": ["\\"],
    "quit": ["q"],
}

# Footer hints, generated from this keymap: (key label, action label).
HINTS = [
    ("↑↓", "move"),
    ("Enter", "play"),
    ("Space", "pause"),
    ("←/→", "seek"),
    ("+/−", "volume"),
    ("n/p", "next/prev"),
    ("s", "shuffle"),
    ("l", "loop"),
    ("z/x", "speed"),
    ("/", "search"),
    ("[/]", "A-B"),
    ("q", "quit"),
]

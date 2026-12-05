# Pix Media Player — keymap module: vim
# j/k move, h/l seek, L loops. Everything else matches the default keymap.
# A keymap is just data — see keymap-default.py for the full token list.

KIND = "keymap"
NAME = "vim"

KEYMAP = {
    "up": ["k"],
    "down": ["j"],
    "select": ["ENTER"],
    "pause": ["SPACE"],
    "seek_back": ["h"],
    "seek_fwd": ["l"],
    "volume_up": ["+"],
    "volume_down": ["-"],
    "next": ["n"],
    "prev": ["p"],
    "shuffle": ["s"],
    "loop": ["L"],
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
    ("j/k", "move"),
    ("Enter", "play"),
    ("Space", "pause"),
    ("h/l", "seek"),
    ("+/−", "volume"),
    ("n/p", "next/prev"),
    ("s", "shuffle"),
    ("L", "loop"),
    ("z/x", "speed"),
    ("/", "search"),
    ("[/]", "A-B"),
    ("q", "quit"),
]

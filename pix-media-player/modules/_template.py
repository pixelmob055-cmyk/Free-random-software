# Pix Media Player — module template (never loaded: the _ prefix disables it)
# Copy this file, rename it (no leading _), drop it in
# ~/.config/pix-media-player/modules/ and the player will find it.
#
# Every module declares:
#   KIND — one of "engine", "theme", "feature", "keymap"
#   NAME — its name (a user module with the same file name as a built-in
#          module overrides the built-in)
#
# THE PRIVACY PROMISE BINDS MODULES TOO: a module that reaches for the
# network (any HTTP library, any download tool, any outbound socket)
# is refused by name at load time and never runs. Local files only.

KIND = "feature"
NAME = "template"


# --- Feature modules --------------------------------------------------
# A feature module defines register(api). The api offers:
#   api.add_menu_button(label, callback)  — a button on the main menu
#   api.add_setting(key, label, values)   — a row on the Settings screen;
#                                           the value is remembered in
#                                           the memory file
#   api.add_key(key, callback)            — an extra key (one character)
#   api.on_tick(callback)                 — callback(api) while playing
#   api.queue                             — the current song list
#   api.memory                            — the player's memory object
#   api.setting(key) / api.set_setting(key, value)
#   api.playback()                        — {"playing": bool, "paused": bool}
#   api.set_volume(n), api.pause(), api.notify(message)
def register(api):
    pass


# --- Theme modules ----------------------------------------------------
# Instead of register(), a theme module defines THEME, a dict with
# "name", "bg", "text", "muted", "accent", "accent2" (hex colors) and a
# "glyphs" dict. See ember.py — it is the whole example.
#
# --- Keymap modules ---------------------------------------------------
# A keymap module defines KEYMAP (action -> [key tokens]) and HINTS
# (a list of (key label, action label) for the footer). See
# keymap-default.py and keymap-vim.py.
#
# --- Engine modules ---------------------------------------------------
# An engine module defines available() -> (ok, message) and create()
# returning a backend with: play(path, start=0), pause(), resume(),
# stop(), seek(delta), set_volume(n), set_speed(x), position(),
# duration(), metadata(path), poll(), shutdown(). See mpv.py.

# Pix Media Player — feature module: sleep timer
# The worked example for feature modules. It uses the register(api)
# contract: add_setting() puts a row on the Settings screen, on_tick()
# gets called while the player runs. When the timer runs out it fades
# the volume down over the last few seconds and pauses playback.
#
# The api also offers: add_menu_button(label, callback),
# add_key(key, callback), api.queue, api.memory, api.setting(key),
# api.set_setting(key, value), api.playback(), api.set_volume(n),
# api.pause(), api.notify(message).

import time

KIND = "feature"
NAME = "sleep-timer"

_state = {"armed_for": None, "deadline": 0.0, "fading": False}


def register(api):
    api.add_setting(
        "sleep_timer",
        "Sleep timer",
        ["off", "5", "10", "15", "30", "45", "60"],
    )
    api.on_tick(_tick)


def _tick(api):
    value = api.setting("sleep_timer")
    if value == "off" or not value:
        _state["armed_for"] = None
        _state["fading"] = False
        return
    if _state["armed_for"] != value:
        _state["armed_for"] = value
        _state["deadline"] = time.time() + int(value) * 60
        _state["fading"] = False
        api.notify("Sleep timer set: %s minutes." % value)
        return
    if not api.playback().get("playing"):
        return
    remaining = _state["deadline"] - time.time()
    if remaining <= 0:
        api.pause()
        api.set_setting("sleep_timer", "off")
        _state["armed_for"] = None
        api.notify("Sleep timer: playback paused. Good night.")
        return
    if remaining <= 10:
        # Fade out over the final seconds.
        try:
            volume = int(api.setting("volume"))
        except (TypeError, ValueError):
            volume = 0
        if volume > 0:
            api.set_volume(max(0, volume - 3))

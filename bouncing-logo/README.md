# Bouncing Logo

<img src="logo.png" width="160" alt="pixel mob's glitch P, the factory default logo">

A real Linux program, not a web page: a logo bounces around a window,
DVD-style, changes color when it hits a wall, and celebrates when it
hits the exact corner — and since 1.2.0 it keeps count: a little
"Corners: N" tally sits in the top-left of the window, and the
celebration flash shows the running total too.

**Art:** by pixel mob — his glitch **P**, included in the package as `logo.png`. **Code:** written by Wren.

## Run it

Install the package (below), then launch it from a terminal:

```
bouncing-logo
```

Kill it from the same terminal with **Ctrl+C** — or close the window,
or press **Q**.

Handy extras:

```
bouncing-logo --fullscreen        # fill the whole screen
bouncing-logo --image mylogo.png  # bounce your own picture
bouncing-logo --speed 8           # faster
```

The package comes with pixel mob's glitch **P** as its logo. If you run
it in a folder that has a different `logo.png`, it bounces that one
instead — and with no logo anywhere, it bounces a built-in pixel **P**.

## Make it yours (customizing)

The glitch P is the **factory default** — it's what the package ships
with. Anything you set is an override, and deleting your settings puts
the factory behavior back.

Make a settings file at `~/.config/bouncing-logo/config.txt`:

```
# bouncing-logo settings — lines starting with # are just notes
image = /home/you/Pictures/mylogo.png
speed = 6
size = 300
background = #101018
fullscreen = no
corner_text = PERFECT CORNER!
corner_count = yes
```

Leave a line out and that setting stays factory. A typo can't break
anything — a bad value is ignored and the factory setting is used.

Command-line flags (`--image`, `--speed`, `--size`, `--background`,
`--fullscreen`) beat the settings file for that one run. Don't want the
corner counter? Set `corner_count = no` in the settings file, or pass
`--no-corner-count` for one run.

While it runs, these keys work too:

- **+** / **-** — faster / slower
- **F** — fullscreen on/off
- **Q** or **Esc** — quit (Ctrl+C in the terminal also works)

## Install it (Arch Linux)

In this folder:

```
makepkg -si
```

That builds the package from the `PKGBUILD` here and installs it like
any other Arch package. Remove it any time with `pacman -R bouncing-logo`.

## License

MIT — see the LICENSE file in this folder.

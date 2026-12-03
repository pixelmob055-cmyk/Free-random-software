# Bouncing Logo

A real Linux program, not a web page: a logo bounces around a window,
DVD-style, changes color when it hits a wall, and celebrates when it
hits the exact corner.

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

## Install it (Arch Linux)

In this folder:

```
makepkg -si
```

That builds the package from the `PKGBUILD` here and installs it like
any other Arch package. Remove it any time with `pacman -R bouncing-logo`.

## License

MIT — see the LICENSE file in this folder.

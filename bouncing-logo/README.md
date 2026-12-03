# Bouncing Logo

A real Linux program, not a web page: a logo bounces around a window,
DVD-style, changes color when it hits a wall, and celebrates when it
hits the exact corner.

**Art:** by pixel mob. **Code:** written by Wren.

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

Without a `logo.png` nearby it bounces a built-in pixel **P**. Drop a
`logo.png` next to where you run it (or in `/usr/share/bouncing-logo/`)
and it bounces that instead.

## Install it (Arch Linux)

In this folder:

```
makepkg -si
```

That builds the package from the `PKGBUILD` here and installs it like
any other Arch package. Remove it any time with `pacman -R bouncing-logo`.

## License

MIT — see the LICENSE file in this folder.

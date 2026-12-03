# terminal-toys

A box of little terminal goodies.

**Idea:** by pixel mob. **Code:** written by Wren.
Part of [Free-Random-Software](https://github.com/pixelmob055-cmyk/Free-random-software). MIT license.

## The toys

```
terminal-toys pipes     colored pipes crawling across the screen
terminal-toys matrix    the green falling-code rain
terminal-toys rainbow   paint text in a rolling rainbow
terminal-toys maze      the endless self-drawing maze
terminal-toys fire      a cozy ASCII fire
terminal-toys life      Conway's Game of Life
terminal-toys list      show the toy list
```

Every screen toy quits with **Q** or **Ctrl+C**. In `life`, **R**
plants a fresh world.

The rainbow toy takes words directly:

```
terminal-toys rainbow hello colorful world
```

...or paints whatever is piped into it:

```
ls | terminal-toys rainbow
```

The pipes toy is written from scratch for this project, in the
spirit of the classic pipes screensavers.

## Install

In this folder:

```
makepkg -si
```

That installs the `terminal-toys` command. One file, Python
standard library only — no dependencies beyond Python itself.

## Remove

```
pacman -R terminal-toys
```

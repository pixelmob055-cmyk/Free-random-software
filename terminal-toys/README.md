# terminal-toys

```
$ terminal-toys list
terminal-toys — pick a toy:
  pipes     colored pipes crawling across the screen
  matrix    the green falling-code rain
  rainbow   paint text in a rolling rainbow
  maze      the endless self-drawing maze
  fire      a cozy ASCII fire
  life      Conway's Game of Life
  snake     the classic snake game, playable
  donut     a spinning ASCII donut
  ...and more. 16 toys in the box.
```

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
terminal-toys snake     the classic snake game, playable
terminal-toys donut     a spinning ASCII donut
terminal-toys bounce    a word bouncing around, DVD-style
terminal-toys snow      snow that piles up
terminal-toys rain      rain with little splashes
terminal-toys stars     a starfield warp
terminal-toys clock     a big friendly clock
terminal-toys plasma    demoscene plasma
terminal-toys aquarium  fish, bubbles, and seaweed
terminal-toys fortune   a random fortune
terminal-toys list      show the toy list
```

Every screen toy quits with **Q** or **Ctrl+C**. In `life`, **R**
plants a fresh world. In `snake`, steer with the arrow keys or WASD.
`bounce` takes your own word: `terminal-toys bounce hello`.
And a fortune tastes better in rainbow:
`terminal-toys fortune | terminal-toys rainbow`.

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

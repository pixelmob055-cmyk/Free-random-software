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
  ...and more. 29 toys in the box.
```

A box of little terminal goodies.

**New in 1.4.1:** the `equalizer` reacts faster — a half-size FFT
window (512 points), ~30 frames a second, a low-latency ask to
the audio tap, and quicker bar and peak-cap falls, so beats land
the moment they play.

**New in 1.4.0:** three new toys — `radar` (a sweeping radar with
fading blips), `equalizer` (a real music visualizer: it taps the
system's playing audio with parec/pw-record and dances to the
actual music — no tap or no sound and it dances a demo instead,
saying so in the corner), and `tunnel` (flying through a ring
tunnel).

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
terminal-toys breakout  paddle, ball, bricks — playable
terminal-toys fireworks rockets and sparks
terminal-toys wave      rolling ocean waves
terminal-toys hack      type anything, look like a movie hacker
terminal-toys banner    your words in big block letters
terminal-toys lava      a lava lamp
terminal-toys orbit     a little solar system
terminal-toys spiral    a hypnotic spiral
terminal-toys tron      light cycles racing on their own
terminal-toys dna       a double helix
terminal-toys radar     a sweeping radar with fading blips
terminal-toys equalizer music bars that dance to your audio
terminal-toys tunnel    flying through a ring tunnel
terminal-toys fast-fetch your text, fastfetch-style
terminal-toys yes       your text, forever, in rainbow letters
terminal-toys list      show the toy list
```

For fast-fetch, the color options go anywhere:
`terminal-toys fast-fetch --color magenta hello laptop`, or add
`--rainbow` to give every line its own color. Write `\n` in the text
to start a new line. Colors: red, green, yellow, blue, magenta,
cyan, white.

Every screen toy quits with **Q** or **Ctrl+C** (`hack` quits with
**Esc**, so Q can type). In `life`, **R** plants a fresh world. In
`snake`, steer with the arrow keys or WASD; in `breakout`, arrows or
A/D move the paddle. `bounce` and `banner` take your own words:
`terminal-toys bounce hello`, `terminal-toys banner WREN`.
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

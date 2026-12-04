# pomodoro

A tiny focus timer for the terminal.

## Use it

```
pomodoro            25 minutes of focus
pomodoro 10         10 minutes
pomodoro 25 --break 5 --rounds 2
pomodoro 25 --break 5 --long-break 15 --rounds 4
```

After every 4th focus round the break is a long one (15 minutes
unless you change it with `--long-break`); the other rounds get
the normal short break. Finished rounds are tallied for the day
in `~/.config/pomodoro/tally.md` — the timer shows
`🍅 today: N` at the start and after each round, and a new day
starts the tally from zero.

## Install

Build the Arch package from this folder:

```
makepkg -si
```

**Idea:** by pixel mob. **Code:** written by Wren.

## License

MIT — see the LICENSE file in this folder.

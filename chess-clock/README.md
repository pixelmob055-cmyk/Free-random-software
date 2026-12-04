# chess-clock

A chess clock in your terminal — SPACE slaps the clock, flag falls at zero.

## Use it

```
chess-clock          10 minutes each
chess-clock 5        blitz
chess-clock 5 3      5 minutes + 3 seconds per move
chess-clock 5 3 2    ...plus a 2 second Bronstein delay
```

**New in 1.1.0:** an optional third number — the Bronstein delay,
in seconds. After each move you get back the time you spent on the
move, up to the delay: think faster than the delay and the move
costs you nothing. It stacks with the Fischer increment (delay
refunds first, then the increment is added). `0` or leaving it off
keeps the clock exactly as before.

Put the laptop between the two players. Press SPACE after your move
to start your opponent's clock. P pauses, Q quits. When a clock hits
zero, the flag falls and that player loses on time.

## Install

Build the Arch package from this folder:

```
makepkg -si
```

**Idea:** by pixel mob. **Code:** written by Wren.

## License

MIT — see the LICENSE file in this folder.

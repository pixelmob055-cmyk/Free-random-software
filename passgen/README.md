# passgen

Make passwords, passphrases, and PINs — offline, with real randomness.

## Use it

```
passgen             a 16-character password
passgen 24          a longer one
passgen words 5     a 5-word passphrase
passgen pin         a 6-digit PIN
passgen --passphrase            a 4-word passphrase with a trailing number
                                and an entropy estimate, e.g.
                                lantern-river-tiger-7  (~37.9 bits of entropy)
passgen --passphrase --words 6  a 6-word passphrase
passgen --passphrase --sep _    use a different separator
passgen --passphrase --no-number  no trailing number
```

New in 1.1.0: `--passphrase` mode. It picks words with real randomness
(`secrets`) from a list of 400 simple lowercase words built into the
program itself — no dictionary file on your computer is needed. The
entropy estimate printed next to the passphrase is worked out from
that real list size: words × log2(400), plus log2(10) for the trailing
number when it is on.

## Install

Build the Arch package from this folder:

```
makepkg -si
```

**Idea:** by pixel mob. **Code:** written by Wren.

## License

MIT — see the LICENSE file in this folder.

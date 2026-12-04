# frs-update

One command that updates **every package you installed from this repo**.

Going folder to folder running `makepkg -si` by hand gets old fast. `frs-update` does the rounds for you:

1. Pulls the newest code from GitHub (`git pull`).
2. Looks at every project folder that has a PKGBUILD.
3. Compares the version in the PKGBUILD with the version pacman says is installed — if they match, it skips that project.
4. Only the changed ones get rebuilt and installed.
5. At the end it prints a summary: upgraded / already current / failed.

It reads PKGBUILDs as **text only** — it never runs them to peek inside. Same rule as pkg-forensics: a build file is guilty until proven innocent.

This is a helper script for the repo itself, not a package — there's no PKGBUILD here, and `frs-update`'s own folder-scan skips folders without one, so it never tries to install itself.

## Install (one time)

After a `git pull` (or clone) of the repo:

```sh
mkdir -p ~/.local/bin && install -m755 ~/Documents/Free-random-software/frs-update/frs-update ~/.local/bin/frs-update && fish_add_path ~/.local/bin
```

(If your clone lives somewhere else, swap the path. Bash/zsh users: make sure `~/.local/bin` is on your `PATH` instead of the `fish_add_path` step.)

## Use

```sh
frs-update
```

That's it. You can also point it at a different clone: `frs-update /path/to/repo`.

## Honest notes

- **Sudo asks once** — the first build that needs it will prompt for your password, like any `makepkg -si`.
- **Only changed projects rebuild.** If nothing changed, it just says so and finishes fast.
- **If a build fails, it keeps going** with the rest, names the failures at the end, and suggests running **pkg-doctor** inside the failed project's folder — it usually knows why.
- Don't run it as root — makepkg refuses, and so does it.

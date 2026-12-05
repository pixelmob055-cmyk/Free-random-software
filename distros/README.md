# Pick your distro

Every tool in Free-Random-Software is plain Python 3 — the programs themselves don't care what distro you run. Only the *installing* differs, so each distro gets its own folder here, with an installer made for it.

| Folder | For |
| --- | --- |
| [`arch/`](arch/) | Arch, Manjaro, EndeavourOS, Garuda — the home distro |
| [`debian-ubuntu/`](debian-ubuntu/) | Debian, Ubuntu, Mint, Pop!_OS, elementary |
| [`fedora/`](fedora/) | Fedora, RHEL, Rocky, Alma |
| [`opensuse/`](opensuse/) | openSUSE Leap and Tumbleweed |

**On any distro besides Arch**, the install is the same three steps:

1. Download or clone this repo.
2. Open a terminal in your distro's folder, e.g. `cd distros/debian-ubuntu`
3. Run `./install.sh` — it copies every tool into `~/.local/bin`, no sudo, nothing in your system folders. (Or `./install.sh dice-roller` for just one.)

To update later: `git pull` in the repo, then run your folder's `install.sh` again.

Something not covered? The tools also run straight from their folders with `python3` — e.g. `python3 dice-roller/dice-roller.py 2d6`. And if your distro isn't here yet, open an Issue and say which one — new folders are welcome.

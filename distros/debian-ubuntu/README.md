# Debian / Ubuntu (and family: Mint, Pop!_OS, elementary)

## Install

```sh
cd distros/debian-ubuntu
./install.sh
```

That copies every tool into `~/.local/bin` — no sudo, nothing in your system folders. Just one tool? `./install.sh dice-roller`.

## Extras, with this distro's package names

Most tools need nothing but Python 3. Three can use more, and the installer will remind you if you're missing them:

| Tool | Needs | Install it |
| --- | --- | --- |
| bouncing-logo | tkinter | `sudo apt install python3-tk` |
| pix-media-player | mpv | `sudo apt install mpv` |
| terminal-toys (equalizer toy) | parec | `sudo apt install pulseaudio-utils` |

## Update

`git pull` in the repo, then run `./install.sh` again.

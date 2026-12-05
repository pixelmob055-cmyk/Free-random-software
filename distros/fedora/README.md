# Fedora (and family: RHEL, Rocky, Alma)

## Install

```sh
cd distros/fedora
./install.sh
```

That copies every tool into `~/.local/bin` — no sudo, nothing in your system folders. Just one tool? `./install.sh dice-roller`.

## Extras, with this distro's package names

Most tools need nothing but Python 3. Three can use more, and the installer will remind you if you're missing them:

| Tool | Needs | Install it |
| --- | --- | --- |
| bouncing-logo | tkinter | `sudo dnf install python3-tkinter` |
| pix-media-player | mpv | `sudo dnf install mpv` |
| terminal-toys (equalizer toy) | parec | `sudo dnf install pulseaudio-utils` |

## Update

`git pull` in the repo, then run `./install.sh` again.

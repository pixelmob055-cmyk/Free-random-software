# openSUSE (Leap and Tumbleweed)

## Install

```sh
cd distros/opensuse
./install.sh
```

That copies every tool into `~/.local/bin` — no sudo, nothing in your system folders. Just one tool? `./install.sh dice-roller`.

## Extras, with this distro's package names

Most tools need nothing but Python 3. Three can use more, and the installer will remind you if you're missing them:

| Tool | Needs | Install it |
| --- | --- | --- |
| bouncing-logo | tkinter | `sudo zypper install python3-tk` |
| pix-media-player | mpv | `sudo zypper install mpv` |
| terminal-toys (equalizer toy) | parec | `sudo zypper install pulseaudio-utils` |

## Update

`git pull` in the repo, then run `./install.sh` again.

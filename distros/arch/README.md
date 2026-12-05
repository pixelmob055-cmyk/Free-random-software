# Arch Linux (and family: Manjaro, EndeavourOS, Garuda)

You're on the home distro — there's no separate installer here because Arch support is built into every project folder already:

- **One project:** open a terminal in its folder and run `makepkg -si`.
- **Everything at once, kept up to date:** use [`frs-update`](../../frs-update/) — it pulls the repo and rebuilds only what changed.

Audit first, like always: read the PKGBUILD, or run **pkg-forensics** on the folder before you build.

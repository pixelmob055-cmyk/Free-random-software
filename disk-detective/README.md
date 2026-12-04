# disk-detective

Find where your disk space went.

## Use it

```
disk-detective      look in the current folder
disk-detective ~    look in your home folder
disk-detective --biggest [N] [folder]
                    hunt the N biggest files (default 10),
                    biggest first, with full paths
```

Symlinks are never followed and symlinked files are not listed
in a `--biggest` hunt. Unreadable files and folders are skipped,
with one count line at the end if anything was skipped.

## Install

Build the Arch package from this folder:

```
makepkg -si
```

**Idea:** by pixel mob. **Code:** written by Wren.

## License

MIT — see the LICENSE file in this folder.

# file-renamer

Rename a pile of files with one pattern, safely — dry run first.

## Use it

```
file-renamer 'IMG_(.*)' 'photo-\1' *.jpg          show the plan
file-renamer --apply 'IMG_(.*)' 'photo-\1' *.jpg  do it
```

## Install

Build the Arch package from this folder:

```
makepkg -si
```

**Idea:** by pixel mob. **Code:** written by Wren.

## License

MIT — see the LICENSE file in this folder.

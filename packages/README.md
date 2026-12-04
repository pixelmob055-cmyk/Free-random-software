# Pre-made packages — retired

bye bye pre-made package - pixel

The ready-built `.pkg.tar.zst` packages that used to live here were removed on
**December 3, 2026**, by pixel mob's decision. Keeping pre-made binaries fresh
for every project was more tending than it was worth — and honestly, building
it yourself is the Arch way.

**How to get the software now:** every project folder in this repo has its own
PKGBUILD. Download the project (the website hands you a .zip of just that one
project), then build and install it yourself:

```
makepkg -si
```

**Audit before you build:** every file is right there to read, and
`pkg-forensics` (in its own folder in this repo) can check a PKGBUILD for you
first — where the downloads come from, whether they're sealed, and whether
anything looks sneaky.

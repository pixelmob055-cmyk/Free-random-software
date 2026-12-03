# Ready-built packages

These are the finished Arch packages for every project in Free-Random-Software —
built with `makepkg` from the PKGBUILDs in this repo, so you don't have to build
them yourself. They live in the **`arch pack`** folder next to this file
(the whole bundle, `all-packages-built-2026-12-03.tar.gz`, is in there too).

**To install one:** download its `.pkg.tar.zst` file, then open it with your
package installer, or run `pacman -U <file>` in a terminal.

**Audit first, like always:** every package was built from the source in this
repo, and `SHA256SUMS` lets you check your download arrived untouched:

```
sha256sum -c SHA256SUMS
```

Built 2026-12-03 by opencode on pixel mob's laptop, verified by Wren
(checksums + package contents), from the exact PKGBUILDs in this repo.

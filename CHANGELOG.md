# Changelog

All notable changes to tigersay itself (not the inherited ponysay engine)
are documented here. See `CHANGELOG-ponysay.md` for the pre-fork history of
the upstream project this was forked from.

## v0.1.1 — Homebrew installation support

- Added a Homebrew formula (`HomebrewFormula/tigersay.rb`) so macOS users can
  `brew tap` + `brew install` instead of running `setup.py` by hand.
- Fixed `setup.py`'s `TIGERSAY_VERSION` constant, which was still hardcoded
  to ponysay's `3.0.4` and never updated during the tiger-rename — it now
  correctly reports `0.1.0`/the current release.
- Replaced the stale, ponysay-era Homebrew reference in
  `manuals/tigersay.texinfo` (which pointed at the defunct `mxcl/homebrew`
  org) with accurate instructions.

## v0.1.0 — initial fork

- Forked from [ponysay](https://github.com/erkin/ponysay) at commit `00b8c84d`.
- Renamed commands, source modules, directories, and shell completions from
  pony → tiger naming (`ponysay` → `tigersay`, `ponythink` → `tigerthink`,
  `.pony` files → `.tiger` files, etc).
- Removed all pony-specific art (1,148 `.pony` files), MLP show quotes, and
  pony-body GIMP templates — none of it carries over to a tiger fork.
- Added 5 original tiger poses: `standing`, `roaring`, `sitting`,
  `prowling`, `cub`, generated from geometric primitives rather than
  reusing third-party art.
- Added original tiger one-line quotes for `-q`.
- Dropped translated (es/sv/tr) man pages for v1 — English only.

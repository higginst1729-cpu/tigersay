# Changelog

All notable changes to tigersay itself (not the inherited ponysay engine)
are documented here. See `CHANGELOG-ponysay.md` for the pre-fork history of
the upstream project this was forked from.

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

# Changelog

All notable changes to tigersay itself (not the inherited ponysay engine)
are documented here. See `CHANGELOG-ponysay.md` for the pre-fork history of
the upstream project this was forked from.

## v0.1.2 — Fix invalid escape sequence in balloon.py

- Fixed two docstring instances of `\-` in `src/balloon.py` (an invalid
  escape sequence in a non-raw string). Harmless under the `python@3.14`
  Homebrew dependency today (`brew test` only printed a `SyntaxWarning`),
  but Python has flagged this class of escape for removal for several
  releases and it's already a hard `SyntaxError` when running with
  warnings-as-errors — worth fixing before it breaks the formula outright
  on a future Python release.

## v0.1.1 — Homebrew installation support

- Added a Homebrew formula (`HomebrewFormula/tigersay.rb`) so macOS users can
  `brew tap` + `brew install` instead of running `setup.py` by hand.
- Fixed `setup.py`'s `TIGERSAY_VERSION` constant, which was still hardcoded
  to ponysay's `3.0.4` and never updated during the tiger-rename. Bumped to
  `0.1.1` in this same commit (rather than `0.1.0`, which was already
  released under the `v0.1.0` tag) so the constant and the tag it ships
  under always match going forward — see "Releasing" in `CONTRIBUTING`.
- Replaced the stale, ponysay-era Homebrew reference in
  `manuals/tigersay.texinfo` (which pointed at the defunct `mxcl/homebrew`
  org) with accurate instructions.
- Computed the real `sha256` for the `v0.1.1` release archive and updated
  the formula (was a placeholder pending the tag).
- Fixed a real install bug found while actually running `brew install` +
  `brew test`: `setup.py` decides whether installed scripts get
  `#!/usr/bin/env python` or `...python3` by probing what a bare `python`
  resolves to *on the build machine*, which is the wrong thing to guess in
  a Homebrew build (broke exactly in `brew test`'s sandboxed PATH, which
  has no bare `python`). The formula now passes
  `--with-custom-env-python=python3` explicitly.
- Documented a lightweight release process in `CONTRIBUTING`.
- Documented the `brew trust higginst1729-cpu/tigersay` step in README and
  the texinfo manual — a real-world tester hit "Refusing to load formula
  ... from untrusted tap" following the previous instructions, since
  non-official taps require a one-time, per-machine trust step that we'd
  left undocumented.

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

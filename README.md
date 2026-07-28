`tigersay` — cowsay reimplementation for tigers.

Today your terminal, tomorrow the world!

This is a fork of [ponysay](https://github.com/erkin/ponysay) (itself a
from-scratch reimplementation of `cowsay`), retextured for tigers instead of
ponies. It is licensed GPLv3, same as upstream ponysay — see `COPYING` and
`LICENSE`.


Dependencies
------------

### Runtime dependencies

`coreutils`: `stty` in coreutils is used to determine the size of the terminal.

`python>=3`: `tigersay` is written in Python 3.

`texinfo` (optional): for generating documentation during installation. Pass
`--without-info --without-man` to `setup.py` to skip this.

Run `./dependency-test.sh` if things are not working for you.


Installation
------------

### macOS (Homebrew)

    brew tap higginst1729-cpu/tigersay https://github.com/higginst1729-cpu/tigersay
    brew trust higginst1729-cpu/tigersay
    brew install tigersay

`brew trust` is required the first time on any machine — Homebrew refuses
to load formulae from a non-official tap otherwise ("Refusing to load
formula ... from untrusted tap"). This is a one-time, per-machine step
(recorded in `~/.homebrew/trust.json`, independent of the tap itself), not
something this repo can pre-approve on your behalf.

### From source

Clone the repository, `cd` into it, then run:

    ./setup.py --freedom=partial --without-info --without-man install --private

`--private` installs into your user directory without needing superuser
permissions; drop it (and prefix with `sudo`) for a system-wide install.
`--freedom=strict` installs only the tigers marked fully free-to-redistribute
(`FREE: yes` in their metadata) instead of the full set.

In order to use tigersay, run:

    tigersay "I am just the cutest tiger!"

Or if you have a specific tiger in mind:

    tigersay -f roaring "Partay!~"

Consult `man 6 tigersay` or `tigersay -h` for additional information.


Available tigers (v0.1.0 MVP)
------------------------------

Five original tiger poses ship in this initial release: `standing`,
`roaring`, `sitting`, `prowling`, and `cub`. Run `tigersay -l` to list them,
or `tigersay -f <name> "message"` to pick one directly. More poses are
planned for `extratigers/` in future releases.


Tiger quotes
------------

Running `tigersay -q` will print a random tiger saying one of its own quotes.
A specific tiger can be requested: `tigersay -q roaring`. Just as with `-f`,
`-q` can be used multiple times to specify a set of tigers from which one is
chosen at random.


Tigers in TTY (Unix VT)
------------------------

If you have a custom colour palette, edit your `~/.bashrc` and add:

```
if [ "$TERM" = "linux" ]; then
    function tigersay
    {
        exec tigersay "$@"
        #RESET PALETTE HERE
    }
fi
```


FAQ
---

__Q:__ The output looks like a mess in _(TTY/PuTTY/other)_!

__A:__ We use block characters for printing the tigers — if blocks look
misaligned, try a truly monospaced font with aligned block glyphs, such as
'Fixed' or 'Liberation Mono'.

__Q:__ You're missing _(my-favourite-pose)_!

__A:__ This is a small personal project with an MVP set of 5 poses — feel
free to open an issue or a PR with a new `.tiger` file.

__Q:__ How are the tiger files made?

__A:__ Original pixel art, generated from simple geometric shapes (ellipses
and triangles for head/body/ears) with a stripe overlay, then rendered to
256-colour ANSI block art. See `dev/` for the generation approach. Unlike
ponysay's community-sourced pony art, none of tigersay's art is reused from
third parties, to keep licensing unambiguous.

__Q:__ What's the relationship to ponysay?

__A:__ `tigersay` is a GPLv3 fork of [ponysay](https://github.com/erkin/ponysay).
The core rendering engine (balloon styles, metadata format, CLI) is
carried over from ponysay largely unchanged; the pony-specific art, quotes,
and MLP-themed content have been removed and replaced with original tiger
content. See `CREDITS` for the full ponysay contributor list.

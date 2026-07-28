`tigersay` — cowsay reimplemention for tigers.

![Derp](http://i.imgur.com/xOJbE.png)

Today your terminal, tomorrow the world!


Dependencies
------------

### Runtime dependencies

`coreutils`: `stty` in coreutils used to determine size of the terminal.

`python>=3`: `tigersay` is written in Python 3.

`texinfo`: for generating documentation during the installation.

### Package building dependencies

`gzip`: Used for compressing manuals (suppressable with `./configure --without-info-compression --without-man-compression`).

`texinfo`: Used for building the info manual (suppressable with `./configure --without-info`).

`python>=3`: The installation process is written in Python 3.

Run `./dependency-test.sh` if things are not working for you.



Installation on GNU/Linux (or other Unix implementations)
---------------------------------------------------------

[Download](https://github.com/erkin/tigersay/releases) or clone the project.
In the terminal, `cd` into the tigersay directory and `./setup.py --freedom=partial install` or `python3 setup.py --freedom=partial install`.
Superuser permissions might be required in order to run `./setup.py --freedom=partial install` without `--private`, on most systems this
can be achieved by running `sudo ./setup.py --freedom=partial install`.
If installing only the completely free tigers is desired, `--freedom=strict` should be used instead of `--freedom=partial`.
For additional information, an extensive [manual in PDF](https://github.com/erkin/tigersay/blob/master/tigersay.pdf?raw=true) is provided.

In order to use tigersay, run:

    tigersay "I am just the cutest tiger!"

Or if you have a specific tiger in your mind:

    tigersay -f pinkie "Partay!~"

Consult `info tigersay`, `man 6 tigersay` or `tigersay -h` for additional information.
Spanish and Turkish manuals are also available: `man -L es 6 tigersay` and `man -L tr 6 tigersay` respectively.

#### Arch Linux
The package is in the official repositories as `community/tigersay`. A Git version is also present, named `tigersay-git` in AUR thanks to an upstream.

#### Chakra
A git version of the package is available as `tigersay-git` in CCR, alongside a stable package called `tigersay` thanks to an upstream.

#### x86_64 (64bit) Linux
The package can be installed via [Homebrew on Linux (Linuxbrew)](https://docs.brew.sh/Homebrew-on-Linux).
Linuxbrew formula is [available](https://formulae.brew.sh/formula-linux/tigersay).

#### Docker
Running tigersay on [Docker](https://hub.docker.com/r/mpepping/tigersay/) thanks to 'mpepping' is a easy as:

```
docker run -ti --rm mpepping/tigersay --help
docker run -ti --rm mpepping/tigersay -q
docker run -ti --rm mpepping/tigersay "foo"
```

#### Gentoo Linux
The package is in the official Gentoo repository as [games-misc/tigersay](https://packages.gentoo.org/packages/games-misc/tigersay).

#### Mac OS X (OSX) (macOS)
A `tigersay` [Homebrew](https://formulae.brew.sh/formula/tigersay) formula is available.

#### Microsoft™ Windows®
[¯\\\_(ツ)\_/¯](http://fc05.deviantart.net/fs71/i/2011/266/d/e/shrugtiger_firefly_by_imaplode-d4aqtvx.png)

You could either run tigersay on:

* Cygwin
* [Windows Subsystem for Linux](https://msdn.microsoft.com/en-us/commandline/wsl/about) (more compatible)

  Make sure you install the latest Windows updates to [enable true colour console support](https://blogs.msdn.microsoft.com/commandline/2016/09/22/24-bit-color-in-the-windows-console/), then follow the install instructions for Ubuntu in a bash console.

#### OpenSuSe 13.2 or OpenSuSe Factory
The package is available in OpenSuSe 13.2 and Factory since 6th april 2014, if you want the individual rpm look [here](http://www.rpmfind.net/linux/rpm2html/search.php?query=tigersay).

#### Ubuntu
There is a PPA available thanks to 'vincent-c', specifically for tigersay, containing packages for all currently supported Ubuntu releases [here](https://launchpad.net/~vincent-c/+archive/tigersay).

### Print a tiger fortune upon terminal startup

This requires the `fortune` utility to be installed. It can install be from the distribution's repositories (might be named `fortune-mod`).
Alternatively, one can just fetch the source code from [here](http://ftp.ibiblio.org/pub/linux/games/amusements/fortune/).

You can try [this](http://www.reddit.com/r/mylittlelinux/comments/srixi/using_tigersay_with_a_ponified_fortune_warning/) script or
[tigerpipe](https://github.com/maandree/tigerpipe) to ponify fortunes.

Edit your `~/.bashrc` and add this to the end of the file

    fortune | tigersay

Afterwards, every time you open a terminal a tiger should give you a fortune.

### Tiger quotes

Running `tigersay -q` will print a random tiger saying one of its quotes from My Little Tiger: Friendship is Magic. The tiger can be specified: `tigersay -q pinkie`.
Just as with `-f`, `-q` can be used multiple times to specify a set of tigers from which a single one will be selected randomly.

When running `tigersay -l` or `tigersay -L` the tigers with quotes will be printed in bold or bright (depending on the used terminal).

### Tigers in TTY (Unix VT)

If you have a custom colour palette edit your `~/.bashrc` and add

```
if [ "$TERM" = "linux" ]; then
    function tigersay
    {
        exec tigersay "$@"
        #RESET PALETTE HERE
    }
fi
```

Read the PDF or info manual for more information.

FAQ
---

__Q:__ The output looks like a mess in _(TTY/PuTTY/other)_!

__A:__ Unfortunately we cannot make it perfect, see [issue 1](//github.com/erkin/tigersay/issues/1). But we have done a lot, read more about how to get the best of the current state of the art has to offer in the [manual](//github.com/erkin/tigersay/blob/master/tigersay.pdf?raw=true).

__Q:__ The output looks like a mess in _(xfce4-terminal/mate-terminal/xterm/[...])_ with _(this)_ font!

__A:__ We use blocks for printing the tigers, if the blocks are misaligned, or if you do not use a truly monospaced font with aligned blocks try another monospaced font, such as 'Fixed [...]' or 'Liberation Mono.'

__Q:__ You are missing _(my-favourite-tiger)_!

__A:__ [Ask](//github.com/erkin/tigersay/issues) and we'll add!

__Q:__ Which programs do you use to generate the tiger files?

__A:__ The tiger files are in fact mostly a bunch of selected [browser tigers](//panzi.github.io/Browser-Tigers/), converted using [util-say](//github.com/maandree/util-say),
Other are taken from desktop tigers, and the others are created specifically for tigersay.

__Q:__ This project look like abandoned...

__A:__ Well, most dev and contributors has moved to more time consuming tasks so our time has been reduced, but we accept most
PR for bugfixs and tigers (correctly built) and we're still looking for bug fixes and tigers, so stay tuned for the next
release or pushes on the repository.

The [PDF manual](//github.com/erkin/tigersay/blob/master/tigersay.pdf?raw=true) should answer most of your questions.

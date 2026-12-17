<div align="center">

# Tiger Say

**Let your terminal roar.**

A playful command-line companion that turns your text into a speech bubble delivered by a colorful pixel-art tiger. Inspired by `cowsay` and built on `ponysay`, Tiger Say brings a little personality to your everyday terminal sessions.

[Quick start](#quick-start) · [Meet the tigers](#meet-the-tigers) · [Commands](#commands) · [Install from source](#install-from-source)

</div>

![A roaring pixel-art tiger saying "Let your terminal roar!" in a terminal](docs/tigersay-demo.png)

## Quick start

### macOS (Homebrew)

Install once from any directory:

```sh
brew tap higginst1729-cpu/tigersay https://github.com/higginst1729-cpu/tigersay
brew trust higginst1729-cpu/tigersay
brew install tigersay
```

Homebrew may require you to explicitly trust this third-party tap on your first installation. This is a one-time, per-machine step.

Then give your tiger something to say:

```sh
tigersay "Hello, world!"
```

Or choose a pose:

```sh
tigersay -f roaring "Let your terminal roar!"
```

Tiger Say runs right in your terminal — no separate app or account required. It uses 256-color ANSI block art, so a color-capable terminal with a monospaced font works best.

## Meet the tigers

Five original pixel-art tiger poses come with Tiger Say. Each has its own quotes and personality.

![The five tiger poses: standing, roaring, sitting, prowling, and cub](docs/tigersay-poses.png)

| Pose | Try it |
| --- | --- |
| Standing | `tigersay -f standing "I'm on it!"` |
| Roaring | `tigersay -f roaring "Ship it!"` |
| Sitting | `tigersay -f sitting "You got this!"` |
| Prowling | `tigersay -f prowling "On the hunt for bugs."` |
| Cub | `tigersay -f cub "Hello, little world!"` |

Run `tigersay -l` to list the available poses.

## Make it your own

**Get a little encouragement.** Let a random tiger surprise you with one of its built-in quotes:

```sh
tigersay -q
```

Or ask a particular tiger:

```sh
tigersay -q roaring
```

**Pipe text into Tiger Say.** It also accepts standard input, so it can be combined with other terminal commands:

```sh
printf 'All tests passed!\n' | tigersay -f sitting
```

**Change the speech bubble.** Choose a different balloon style, or print the tiger on its own:

```sh
tigersay -b round "Hello!"
tigersay -o -f cub
```

## Commands

| Command | What it does |
| --- | --- |
| `tigersay "message"` | Print a tiger saying your message |
| `tigersay -f roaring "message"` | Select a specific tiger pose |
| `tigersay -l` | List available tigers |
| `tigersay -q` | Print a random tiger quote |
| `tigersay -q cub` | Get a quote from a specific tiger |
| `tigersay -B` | List speech balloon styles |
| `tigersay -b round "message"` | Choose a balloon style |
| `tigersay -o -f cub` | Display the tiger without a message |
| `tigersay -v` | Show the installed version |
| `tigersay -h` | Show the CLI help |

Multiple `-f` or `-q` options can be used to choose randomly from a set of tigers.

## Install from source

You'll need:

- Python 3 (the Homebrew formula currently uses Python 3.14).
- `stty` from your system's core utilities to determine terminal size.
- Texinfo, optionally, if you want to build the info and man documentation.

```sh
git clone https://github.com/higginst1729-cpu/tigersay.git
cd tigersay
./setup.py --freedom=partial --without-info --without-man install --private
```

The `--private` option installs into your user directory without requiring superuser permissions. For a system-wide install, omit it and run the installer with the appropriate privileges. Use `--freedom=strict` instead of `--freedom=partial` to install only tiger files whose metadata marks them fully free to redistribute.

## Troubleshooting

- **The art looks misaligned:** try a monospaced font with aligned block glyphs, such as Fixed or Liberation Mono, in a terminal that supports ANSI colors.
- **Something is missing:** run `./dependency-test.sh` from a source checkout to check dependencies.
- **Need more options?** Run `tigersay -h`. If you installed the optional manuals, try `man 6 tigersay` or `info tigersay`.

For custom color palettes in Linux virtual terminals, the upstream-style palette reset can be configured in your shell after Tiger Say runs.

## About the project

Tiger Say is a personal project by Tanya Higgins, adapted from [ponysay](https://github.com/erkin/ponysay), which is itself a from-scratch reimplementation of `cowsay`.

The rendering engine, balloon styles, metadata format, and command-line interface are largely inherited from ponysay. Its pony-specific art and quotes have been replaced with original tiger content. The tiger artwork uses simple geometric forms, stripe overlays, and 256-color ANSI blocks rather than third-party illustrations.

The visual examples in this README are rendered from the actual Tiger Say terminal output.

## Contributing

Have an idea for a new pose, quote, or little terminal surprise? Open an issue or submit a pull request.

- [tigers/](tigers/) — original ANSI tiger art and pose metadata
- [tigerquotes/](tigerquotes/) — tiger-specific quotes
- [balloons/](balloons/) — speech balloon styles
- [src/](src/) — Python command-line and rendering engine

See [CONTRIBUTING](CONTRIBUTING) and [CREDITS](CREDITS) for more information.

## License

Tiger Say retains ponysay's GNU General Public License v3 or later. See [LICENSE](LICENSE), [COPYING](COPYING), and [CREDITS](CREDITS).

# pico-dev

[日本語](README.ja.md) · [Storyware authoring](docs/storyware.md) · [Licenses and upstream](NOTICE.md)

Build homebrew ROMs and Storyware for the original SEGA Pico with C and SGDK. The repository includes a minimal input viewer to start your own ROM and a picture-book adventure with page-linked FM/PSG music and a drawing pad.

| Project | What it demonstrates | Build |
| --- | --- | --- |
| [Starter](roms/starter/README.md) | Pen coordinates, page sensor and buttons | `make starter` |
| [Taro's Adventure](roms/taro-no-bouken/README.md) | Seven Storyware states, star collection and a notebook | `make taro` |

## Build on Linux or WSL

Use a checkout path without spaces. On Ubuntu 24.04 or Debian with the corresponding packages:

```sh
git clone https://github.com/Bongorian/pico-dev.git
cd pico-dev
sudo apt-get install git build-essential gcc-m68k-linux-gnu binutils-m68k-linux-gnu openjdk-17-jre-headless python3
export PREFIX=m68k-linux-gnu-
./scripts/bootstrap.sh
make check
```

`bootstrap.sh` fetches the locked SGDK revision, builds the native tools and compiles the SGDK library. Run it again when you change compilers. Keep the same `PREFIX` for subsequent builds. `make check` builds both ROMs and validates their headers, reset vectors and checksums.

## Build on macOS

Install Xcode Command Line Tools and Homebrew, then run from the checkout:

```sh
brew bundle
export PATH="$(brew --prefix openjdk@17)/bin:$PATH"
./scripts/bootstrap.sh
make check
```

Open `roms/starter/out/rom.bin` or `roms/taro-no-bouken/out/rom.bin` with a Pico-capable emulator such as PicoDrive.

## Start your own project

```sh
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

Edit `roms/my-pico-rom/src/main.c` for the game loop. Shared register and pen helpers live in [`include/pico/input.h`](include/pico/input.h). [`AGENTS.md`](AGENTS.md) gives coding agents the build commands, hardware constraints and a map of the project.

## Create a Storyware book

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/storyware.py init my-book --title 'My Pico Book'
python3 scripts/storyware.py build my-book/storyware.json --pdf
```

Replace the templates with a portrait cover and six spreads. The tool validates the layout and touch regions, and exports a Picobrain `.PBK` and a print proof. Use `make book` to build the demo's matching `.BIN`, `.PBK` and PDF. [Storyware authoring guide](docs/storyware.md)

Project code is MIT. Taro's story, artwork and score are CC BY 4.0. The license files and upstream revisions are recorded in [NOTICE.md](NOTICE.md).

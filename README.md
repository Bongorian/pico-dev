<div align="center">

# pico-dev

**A homebrew kit for making ROMs and Storyware books for the original SEGA Pico**

[![Build status](https://github.com/Bongorian/pico-dev/actions/workflows/build.yml/badge.svg)](https://github.com/Bongorian/pico-dev/actions/workflows/build.yml)
[![Code license is MIT](https://img.shields.io/badge/code-MIT-27638b)](LICENSE)
[![Demo media license is CC BY 4.0](https://img.shields.io/badge/media-CC%20BY%204.0-557a46)](NOTICE.md)

[日本語](README.ja.md) · [🚀 Quick start](#quick-start) · [🎮 Play the demo](#demo) · [📖 Make a book](docs/storyware.md) · [🧪 Known limits](docs/known-limitations.md)

<img src="roms/taro-no-bouken/book/spread4.png" alt="Mountain spread from Taro's Adventure, showing a flag and a star at the summit and Taro at the foot of the mountain" width="700">

<sub>The mountain spread from Taro's Adventure. The book gives the clue to the star, and the game screen shows the way up.</sub>

</div>

---

Write a ROM in C with SGDK, then give it something to do when the reader turns a page or touches the book. The starter shows the Pico's input registers. The adventure demo puts those inputs to work with its illustrated book, music and drawing notebook.

| What you want to do | Start here | Command |
| --- | --- | --- |
| 🕹️ Inspect Pico input | Starter ROM with pen, button and page readouts and an ADPCM test sound | `make starter` |
| ⭐ See a book and ROM work together | An adventure with page-linked scenes and PSG music, stars to collect and a drawing pad | `make taro` |
| 📖 Build the demo's book | Matching `.BIN` and `.PBK` for Picobrain and an A4 proof | `make book` |
| 🛠️ Start your own ROM | Project generator with ROM title and metadata | `python3 scripts/new-rom.py my-pico-rom` |

<a name="quick-start"></a>

## 🚀 Build and run

Use a checkout path without spaces. On Ubuntu 24.04 (including a Linux filesystem in WSL), or Debian with the corresponding packages:

```sh
git clone https://github.com/Bongorian/pico-dev.git
cd pico-dev
sudo apt-get install git build-essential gcc-m68k-linux-gnu binutils-m68k-linux-gnu openjdk-17-jre-headless python3
export PREFIX=m68k-linux-gnu-
./scripts/bootstrap.sh
make check
```

On macOS, install Xcode Command Line Tools and Homebrew, then run from the checkout:

```sh
brew bundle
export PATH="$(brew --prefix openjdk@17)/bin:$PATH"
./scripts/bootstrap.sh
make check
```

`bootstrap.sh` fetches the locked SGDK revision and builds its host tools and library. Run it again after changing compilers, then keep the same `PREFIX` for subsequent builds. `make check` builds both ROMs and checks their headers, reset vectors and checksums.

The build prepares a disposable Pico copy in `toolchain/SGDK-pico`. Rerun `./scripts/bootstrap.sh` after updating the SDK or [Pico setup script](scripts/prepare-pico-sdk.py). The original Pico lacks the Genesis Z80 and YM2612. Startup, VBlank and DMA skip Genesis bus and controller operations. Use `PICO_readState()`, PSG and Pico ADPCM. Hardware reset starts a fresh session.

`make check` includes `make test`, which checks input, FIFO handling and WAV encoding on the host. In the starter, press red to play or restart the tone and D-pad down to stop it. [Input modes](roms/starter/README.md)

Open `roms/starter/out/rom.bin` or `roms/taro-no-bouken/out/rom.bin` in a Pico-capable emulator such as PicoDrive.

<a name="demo"></a>

## 🎮 Play the demo

In **Taro's Adventure**, turn from the cover through the mountains and sea to the drawing page. On PicoDrive's RetroPad, use **L/R** to turn pages, **Y** for the book pen and **X** for the pad pen. In pen mode the D-pad moves the pen, and **Start** toggles contact. On the final page, pick an ink colour from the book and draw on the lower pad. [Full controls and Picobrain setup](roms/taro-no-bouken/README.md)

| Taro's Adventure title screen | Page 4, the mountain |
| :---: | :---: |
| ![The title scene with Taro walking between a house and a tree](docs/images/taro-cover.png) | ![A trail winds up the mountain below a flag and a star](docs/images/taro-mountain.png) |
| **Page 6, the notebook** | **Starter input viewer** |
| ![Three stars in two colours drawn in Taro's notebook](docs/images/taro-notebook.png) | ![Starter showing the Pico's pen coordinates, page mask and button state](docs/images/starter-registers.png) |

Each 320×224 game screen was captured from a running ROM in PicoDrive.

## 📖 Make your own Storyware book

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/storyware.py init my-book --title 'My Pico Book'
python3 scripts/storyware.py build my-book/storyware.json --pdf
```

Replace the templates with a portrait cover and six spreads. The tool checks the book layout and touch regions and writes a Picobrain `.PBK`, an A4 proof and a C header your ROM can read. `make book` builds a matching pair of ROM and book files for the demo. [Touch coordinates and export guide](docs/storyware.md)

## 🛠️ Start your own ROM

```sh
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

| Where to look | What you'll find |
| --- | --- |
| `roms/my-pico-rom/src/main.c` | Your game loop |
| [`include/pico/input.h`](include/pico/input.h) | Page sensor, buttons, and pen coordinates for the book and pad |
| [`roms/taro-no-bouken/`](roms/taro-no-bouken/) | An example of page changes, music, drawing, and a book manifest |
| [`AGENTS.md`](AGENTS.md) | Build commands, code map and 68000 constraints for coding agents |

## 🧪 Verification

| Environment | Verification status |
| --- | --- |
| **Ubuntu 24.04** | CI builds the included ROMs and a project generated from the starter, then checks checksums and book export |
| **PicoDrive** | Booted both ROMs and verified page turns, music, all six stars, colour selection, drawing persistence across pages and clearing the notebook |
| **Picobrain** | A player confirmed they could collect stars by touching their illustrated locations in the book and draw by following the instructions on the final spread |
| **Original SEGA Pico hardware** | Boot, pen input and audio output are unverified |

## ⚙️ Implementation and known limits

The starter plays an **ADPCM** test tone when you press the red button. The playback helper and 10 kHz PCM16 WAV encoder are available for your own ROMs. The adventure keeps the notebook and collected stars in RAM. They clear on reset. [ADPCM guide](docs/adpcm.md) · [Known limitations](docs/known-limitations.md)

## 📚 Licenses and upstream

Project code is MIT. Taro's story, artwork and score are CC BY 4.0. The original `sega-pico-dev` tree, pinned SGDK revision and Picobrain format are credited in the source notices. [Licenses and upstream](NOTICE.md)

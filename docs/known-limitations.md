# Known limitations

[日本語](known-limitations.ja.md) · [Project README](../README.md)

## Audio

- **ADPCM plays one stream at a time.** Starting a clip interrupts the previous one. The included encoder accepts mono or stereo 10 kHz PCM16 WAV and produces mono ADPCM. [ADPCM guide](adpcm.md)
- **Tempo follows the frame rate.** The sequencer counts frames per step. At 50 Hz the same arrangement runs slower than at 60 Hz.

## Controls and game behavior

- **Physical book touch.** The original Pico has separate pen surfaces for the lower pad and the last spread of the book. Taro's six-star route expects book touch on pages 1–6, so completing it requires an emulator setup that accepts contact on those earlier spreads. Page turns and lower-pad drawing are independent inputs. [SEGA Pico hardware overview](https://www.computinghistory.org.uk/det/39949/Sega-Pico/)
- **Notebook and star collection.** The notebook holds 160×112 logical pixels. The canvas and the star count are kept in RAM. They survive page turns during the current session and are lost when the ROM resets. The canvas uploads up to 48 changed tiles per frame, so a large redraw can take several frames. [Canvas implementation](../roms/taro-no-bouken/src/canvas.c)

## Build environment

Use a checkout path without spaces, as required by the SGDK makefiles.

## Storyware output

- The template and exporter use seven states in order. Page 0 is a single portrait cover, pages 1–5 are spreads, and page 6 is the final touch spread. `.PBK` uses the Picobrain `PBK1` layout with seven 452×250 RGB565 images. `--rom` writes a separate `.BIN` with the same base name.
- Touch targets are rectangles in normalized coordinates. The tool validates their bounds and warns about overlap with the recommended gutter. The generated C header supplies coordinates. The ROM handles contact and decides what each target does.
- The A4 PDF is a print proof. A physical cartridge needs its own page dimensions, binding and sensor tabs.

[Storyware authoring guide](storyware.md) · [Taro's Adventure controls](../roms/taro-no-bouken/README.md)

# Known limitations

[日本語](known-limitations.ja.md) · [Project README](../README.md)

## Verification coverage

| Environment | Current coverage |
| --- | --- |
| **Ubuntu 24.04** | GitHub Actions builds the two ROMs and a project generated from the starter. It verifies the SGDK checksums and exercises Storyware export. [Build workflow](https://github.com/Bongorian/pico-dev/actions/workflows/build.yml) |
| **PicoDrive libretro** | Both ROMs booted. The adventure was exercised through manual and sensor page turns, music playback, all six stars, ink selection, drawing, returning to the notebook, and clearing it. The README captures come from this emulator. [Tested PicoDrive revision](https://github.com/notaz/picodrive/tree/91a378c503e3ae7fa1966b19b55b18f234b98f60) |
| **Picobrain** | A player confirmed they could collect stars by touching the illustrated stars at their locations in the book and draw by following the instructions on the final spread. The `.PBK` magic, dimensions, page offsets and pairing with a matching `.BIN` were also checked. |
| **Original SEGA Pico** | The ROMs still need hardware validation, including boot, pen coordinates, audio output and timing across console revisions. |
| **Other build hosts** | The README provides instructions for macOS and WSL. Continuous integration covers Ubuntu 24.04. SGDK's makefiles require paths without spaces. |

## Controls and game behavior

- **Physical book touch.** The original Pico has separate pen surfaces for the lower pad and the last spread of the book. Taro's six-star route expects book touch on pages 1–6, so completing it requires an emulator setup that accepts contact on those earlier spreads. Page turns and lower-pad drawing are independent inputs. [SEGA Pico hardware overview](https://www.computinghistory.org.uk/det/39949/Sega-Pico/)
- **Emulator bindings.** The documented L/R, X, Y and Start bindings apply to PicoDrive's RetroPad configuration. In its pen modes the D-pad moves the pointer. Check the frontend's input mapping if the same buttons have different effects. [PicoDrive libretro input handling](https://github.com/notaz/picodrive/blob/91a378c503e3ae7fa1966b19b55b18f234b98f60/platform/libretro/libretro.c)
- **Notebook and star collection.** The notebook holds 160×112 logical pixels. The canvas and the star count are kept in RAM. They survive page turns during the current session and are lost when the ROM resets. The canvas uploads up to 48 changed tiles per frame, so a large redraw can take several frames. [Canvas implementation](../roms/taro-no-bouken/src/canvas.c)
- **Music timing.** The sequencer uses frames per step, so playback tempo follows the frame rate. At 50 Hz the same arrangement runs slower than at 60 Hz. Playback has been checked in PicoDrive. [Sequencer](../roms/taro-no-bouken/src/music.c)

## Storyware output

- The template and exporter use seven states in order. Page 0 is a single portrait cover, pages 1–5 are spreads, and page 6 is the final touch spread. `.PBK` uses the Picobrain `PBK1` layout with seven 452×250 RGB565 images. `--rom` writes a separate `.BIN` with the same base name.
- Touch targets are rectangles in normalized coordinates. The tool validates their bounds and warns about overlap with the recommended gutter. The generated C header supplies coordinates. The ROM handles contact and decides what each target does.
- The A4 PDF is a print proof. A physical cartridge needs its own page dimensions, binding and sensor tabs.

[Storyware authoring guide](storyware.md) · [Taro's Adventure controls](../roms/taro-no-bouken/README.md)

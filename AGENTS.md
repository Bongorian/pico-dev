# Working on pico-dev

- Build with `./scripts/bootstrap.sh` and `make check`. On Ubuntu/WSL, export `PREFIX=m68k-linux-gnu-` first. On macOS, use the defaults after `brew bundle` and set Java on `PATH` as shown in the README.
- For a new game, run `python3 scripts/new-rom.py <name>` and edit `roms/<name>/src/main.c`. Both included ROMs use `mk/rom.mk` and `include/pico/input.h`.
- For the adventure, start in `roms/taro-no-bouken/src/main.c` for controls and scenes, `canvas.c` for tile transfers, and `music.c` for playback. `inc/music_score.h` contains licensed song data. `res/gfx.res` declares SGDK resources and `gfx.h` is generated.
- For Storyware, read `docs/storyware.md` before changing `scripts/storyware.py` or the book manifest. The art generator under `roms/taro-no-bouken/tools/` emits the images and aligned `inc/star_pos.h`, `inc/taro_pos.h` and `inc/draw_tools.h`.
- For Pico ADPCM, read `docs/adpcm.md`. The starter's red button exercises `include/pico/adpcm.h` and the test tone from `scripts/encode-adpcm.py`. The FIFO driver owns SGDK's `intCB`; preserve its level 3 refill and per-frame fallback.
- Target the 68000 with per-frame input and `SYS_doVBlankProcess()`. Use the pinned SGDK `libgcc.a`. Raw pen X uses `0x03C..0x17C`, PAD Y uses `0x1FC..0x2F7`, and BOOK Y uses `0x2F8..0x3F3`. Mask the pen-up flag before coordinate comparisons. Physical Storyware touch normally applies to the final page.
- Keep source files and resource inputs in Git. Build output in `out/`, downloaded SDK files and locally generated books belong outside version control. Preserve the license scope in `NOTICE.md` and update the paired English and Japanese READMEs when commands or controls change.
- Verify changes with `make check`; use `make book` after setting up optional Python dependencies for book changes. For input/audio/video changes, exercise the relevant controls in PicoDrive and report physical-hardware validation separately.

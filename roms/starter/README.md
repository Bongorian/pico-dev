# Pico starter

[日本語](README.ja.md) · [Setup](../../README.md)

A minimal Pico ROM with a register viewer. The screen reports raw pen coordinates, button state, page mask and decoded page. Move the pen between the lower pad and the Storyware surface to check the coordinate ranges. Press the red button to play an ADPCM test tone. [ADPCM guide](../../docs/adpcm.md)

```sh
make starter
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

Run the commands from the repository root. ROMs appear at `roms/<name>/out/rom.bin`. The project generator fills the fixed-width metadata in `src/rom_header.c` and changes the on-screen title. Use `src/main.c` for your program and [`include/pico/input.h`](../../include/pico/input.h) for the Pico registers.

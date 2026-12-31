# Pico starter

[日本語](README.ja.md) · [Setup](../../README.md)

A minimal Pico ROM with a register viewer. The screen reports raw pen coordinates, button state, page mask and decoded page. Move the pen between the lower pad and the Storyware surface to check the coordinate ranges. Press the red button to play an ADPCM test tone. [ADPCM guide](../../docs/adpcm.md)

```sh
make starter
python3 scripts/new-rom.py my-pico-rom --title 'MY PICO ROM'
make -C roms/my-pico-rom
```

Run the commands from the repository root. ROMs appear at `roms/<name>/out/rom.bin`. The project generator fills the fixed-width metadata in `src/rom_header.c` and changes the on-screen title. Use `src/main.c` for your program and [`include/pico/input.h`](../../include/pico/input.h) for the Pico registers.

## Checking input

The PAD field shows U/D/L/R. Press red to play from the start and down to stop. In PicoDrive, toggle the active X or Y mode off first so the D-pad controls buttons again.

Pass raw coordinates to `PICO_penSurface()` and the normalization helpers. Contact requires an in-range point and either active-low I/O bit 7 or bit 15 clear on both axes. If hover coordinates lack pen-up flags, define `PICO_PEN_IO_ONLY` as 1 before including `<pico/input.h>`. Page masks 00, 01, 03, 07, 0F, 1F and 3F (hex) map to pages 0–6. Mask 2A selects test page 7. Other masks return `PICO_PAGE_INVALID`.

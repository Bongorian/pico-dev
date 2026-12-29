# Taro's Adventure (たろうのぼうけん)

[日本語](README.ja.md) · [Setup](../../README.md) · [Artwork and music credits](../../NOTICE.md) · [Known limitations](../../docs/known-limitations.md)

Turn the book from the cover to the drawing page. Each page has a scene and a different arrangement of the supplied FM/PSG score. Touch the stars on pages 1–6 to collect them. On page 6, select ink, eraser and brush size on the book, then draw on the lower pad.

```sh
make taro   # ROM only
make book   # Matching BIN/PBK and an A4 proof. Requires Pillow.
```

Run both commands from the repository root. Files are in `roms/taro-no-bouken/out/`. Copy `Taro Adventure.BIN` and `Taro Adventure.PBK` to the same `ROMS/PICO/` folder in Picobrain. The ROM alone can run in PicoDrive.

| Input | Action |
| --- | --- |
| Book page sensor or D-pad Left/Right | Turn pages |
| Red button | Restart music, or clear the notebook on page 6 |
| D-pad Up | Mute or unmute music |
| Book pen | Collect stars and choose drawing tools |
| Pad pen | Draw on page 6 |

PicoDrive's RetroPad bindings use L/R for the page sensor, X for the pad, Y for Storyware and Start for pen contact. In pen mode, the D-pad moves the pen. On original hardware the last spread supports book touch. The earlier book stars are playable in Picobrain and in emulator modes that implement touch on every spread.

To regenerate artwork, install the optional Python requirements and the Noto Sans/Serif CJK JP fonts in regular and bold. The renderer updates the PNGs and geometry headers together and writes a larger print edition under `book/`.

```sh
python3 roms/taro-no-bouken/tools/generate_assets.py
```

Use `--font-dir /path/to/fonts` if Fontconfig cannot locate the fonts. The tracked images are sufficient for a ROM or book build.

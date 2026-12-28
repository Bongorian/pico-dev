# Author a Storyware book

[日本語](storyware.ja.md) · [Project README](../README.md)

A standard seven-state SEGA Pico book has a closed cover at page 0, five page turns at 1–5, and a final spread at 6 above the Storyware touch surface. The lower drawing pad is a separate surface. For physical hardware, design pages 0–5 around turning the book and reserve essential Book Pen actions for page 6. Picobrain can handle direct book touch on all seven states. [Storyware hardware overview](https://www.computinghistory.org.uk/det/39949/Sega-Pico/) · [Page sensor behavior](https://qufb.gitlab.io/writeups/pico#keyboard-pico)

## Create the images

```sh
python3 -m pip install -r requirements.txt
python3 scripts/storyware.py init my-book --title 'My Pico Book'
```

Replace the seven PNGs with your artwork. The templates use 452×500 for the single portrait cover and 904×500 for each spread. Keep the aspect ratio if you use a larger canvas. Page 6 can put tool buttons on one side and instructions on the other. The guide stripe marks x=44–56% across the open book. Keep text, faces and interactive targets clear of the binding and remove the template marks in the finished artwork.

| State | `kind` | File from `init` | Role |
| --- | --- | --- | --- |
| 0 | `cover` | `cover.png` | Single portrait cover. Centred in the digital book view. |
| 1–5 | `spread` | `spread1.png` to `spread5.png` | Full open spreads in page-turn order |
| 6 | `touch` | `spread6.png` | The last spread with touch controls |

## Define touch targets

Edit `storyware.json`. Keep one entry per state in order. The default `pico` profile allows touch targets on page 6. Use `"profile": "picobrain"` to define touch targets on earlier pages too. Each lower-case ID is unique across the book. For example, add this field to the page 6 object:

```json
"hotspots": [{"id": "red_ink", "rect": [620, 220, 730, 400]}]
```

The rectangle is `[left, top, right, bottom]` in book coordinates from 0 to 1000, with the origin at the top left. The digital cover occupies X 250–750. The compiler warns when a spread hotspot overlaps the recommended gutter. The `.PBK` stores the artwork. Use the generated `storyware_hotspots.h` alongside `PICO_penNormX()` and `PICO_penNormY()` to connect the targets to ROM behavior, checking both `PICO_PEN_BOOK` and the page number.

## Export and load

```sh
python3 scripts/storyware.py build my-book/storyware.json --pdf \
  --rom roms/my-pico-rom/out/rom.bin
```

Outputs go to `my-book/out/` by default. `--output DIR` chooses another directory. You can export the book before you have a ROM by omitting `--rom`.

- `My Pico Book.PBK` contains seven 452×250 RGB565 little-endian images in Picobrain's `PBK1` format.
- `My Pico Book.BIN` is the supplied raw ROM copied with a matching name. Put both files in the same `ROMS/PICO/` directory in Picobrain.
- `My Pico Book.pdf` is an A4 proof with a portrait cover and landscape spreads. It is for print and layout review. A physical cartridge needs a binding and page tabs that match its own shell and sensors.
- `storyware_hotspots.h` contains one C constant for each touch target in the manifest.

For a working manifest and artwork, see [Taro's Adventure](../roms/taro-no-bouken/book/storyware.json).

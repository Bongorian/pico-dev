#!/usr/bin/env python3
"""Create and build a seven-state SEGA Pico Storyware book."""
import argparse
from array import array
import json
from pathlib import Path
import re
import struct
import sys

from PIL import Image, ImageDraw, ImageOps

WIDTH, HEIGHT = 452, 250  # Picobrain's page image size
PAPER = "#f5e9c9"
PAGE_KINDS = ("cover", "spread", "spread", "spread", "spread", "spread", "touch")
BOOK_HEADER = struct.Struct("<4sI7I")


def validate_title(title):
    if not isinstance(title, str) or not re.fullmatch(r'[^<>:"/\\|?*\x00-\x1f]+', title) or title.strip(" .") != title:
        raise ValueError("Enter a title that can be used as a filename")


def init_book(folder, title):
    validate_title(title)
    folder.mkdir(parents=True)
    pages = []
    for number, kind in enumerate(PAGE_KINDS):
        name = "cover.png" if number == 0 else f"spread{number}.png"
        w, h = ((WIDTH if number == 0 else WIDTH * 2), HEIGHT * 2)
        page = Image.new("RGB", (w, h), PAPER)
        draw = ImageDraw.Draw(page)
        draw.rectangle((30, 30, w - 31, h - 31), outline="#72654f", width=3)
        caption = f"{number}  |  {kind.upper()}"
        draw.text((50, 50), caption, fill="#3e3429")
        if number:
            draw.rectangle((round(w * .44), 0, round(w * .56), h), fill="#dfd1ac")
            draw.text((round(w * .44) + 8, 50), "GUTTER", fill="#3e3429")
        page.save(folder / name)
        pages.append({"page": number, "kind": kind, "image": name, "hotspots": []})
    manifest = {"version": 1, "title": title, "profile": "pico", "pages": pages}
    target = folder / "storyware.json"
    target.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(target)


def load_pages(path):
    book = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(book, dict) or book.get("version") != 1:
        raise ValueError("Expected a version 1 Storyware manifest")
    title = book.get("title")
    validate_title(title)
    profile = book.get("profile", "pico")
    if profile not in ("pico", "picobrain"):
        raise ValueError("Profile must be pico or picobrain")
    entries = book.get("pages")
    if not isinstance(entries, list) or len(entries) != len(PAGE_KINDS):
        raise ValueError("Expected cover 0, spreads 1–5 and the final touch page 6")

    pages = []
    hotspots = []
    used_names = set()
    for number, (entry, kind) in enumerate(zip(entries, PAGE_KINDS)):
        if (not isinstance(entry, dict) or type(entry.get("page")) is not int
                or entry["page"] != number or entry.get("kind") != kind):
            raise ValueError(f"Page {number} must be a {kind}")
        name = entry.get("image")
        if not isinstance(name, str) or not name:
            raise ValueError(f"Page {number} needs an image filename")
        with Image.open(path.parent / name) as src:
            image = ImageOps.exif_transpose(src).convert("RGBA")
        target_w = WIDTH // 2 if kind == "cover" else WIDTH
        if abs(image.width * HEIGHT - image.height * target_w) > HEIGHT:
            raise ValueError(f"Page {number}: use an image in the {target_w}:{HEIGHT} aspect ratio")
        page = Image.new("RGB", image.size, PAPER)
        page.paste(image, mask=image.getchannel("A"))
        pages.append(page)

        rectangles = entry.get("hotspots", [])
        if not isinstance(rectangles, list):
            raise ValueError(f"Page {number}: hotspots must be a list")
        if rectangles and profile == "pico" and kind != "touch":
            raise ValueError(f"Page {number}: physical Storyware touch is on page 6")
        for region in rectangles:
            key = region.get("id") if isinstance(region, dict) else None
            rect = region.get("rect") if isinstance(region, dict) else None
            if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", key) or key in used_names:
                raise ValueError(f"Page {number}: hotspot IDs must be unique lowercase identifiers")
            if not isinstance(rect, list) or len(rect) != 4 or any(type(value) is not int for value in rect):
                raise ValueError(f"{key}: expected four integers [x0, y0, x1, y1]")
            x0, y0, x1, y1 = rect
            if not (0 <= x0 < x1 <= 1000 and 0 <= y0 < y1 <= 1000):
                raise ValueError(f"{key}: use an increasing rectangle within 0–1000")
            if kind == "cover" and not (250 <= x0 < x1 <= 750):
                raise ValueError(f"{key}: the cover is centred at x=250–750 in the Storyware view")
            if kind != "cover" and x0 < 560 and x1 > 440:
                print(f"Page {number}: {key} intersects the recommended gutter at x=440–560", file=sys.stderr)
            used_names.add(key)
            hotspots.append((key, number, rect))
    return title, pages, hotspots


def pbk_bytes(pages):
    data = bytearray(BOOK_HEADER.size)
    offsets = []
    for number, image in enumerate(pages):
        if number == 0:
            page = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
            page.paste(image.resize((WIDTH // 2, HEIGHT), Image.Resampling.LANCZOS), (WIDTH // 4, 0))
        else:
            page = image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
        pixels = array("H", ((r >> 3) << 11 | (g >> 2) << 5 | (b >> 3) for r, g, b in page.getdata()))
        if sys.byteorder != "little":
            pixels.byteswap()
        offsets.append(len(data))
        data.extend(pixels.tobytes())
    BOOK_HEADER.pack_into(data, 0, b"PBK1", len(data), *offsets)
    return data


def save_pdf(path, title, pages):
    # A4 proof at 150 DPI, portrait cover and landscape spreads, with margins.
    sheets = []
    for number, art in enumerate(pages):
        w, h = (1240, 1754) if number == 0 else (1754, 1240)
        inset = 75
        image = ImageOps.contain(art, (w - inset * 2, h - inset * 2), Image.Resampling.LANCZOS)
        sheet = Image.new("RGB", (w, h), "white")
        sheet.paste(image, ((w - image.width) // 2, (h - image.height) // 2))
        sheets.append(sheet)
    sheets[0].save(path, save_all=True, append_images=sheets[1:], resolution=150, title=title)


def save_header(path, hotspots):
    lines = ["/* Generated by scripts/storyware.py. Coordinates use the full book view. */",
             "#ifndef STORYWARE_HOTSPOTS_H", "#define STORYWARE_HOTSPOTS_H", "",
             "#include <stdint.h>", "",
             "typedef struct { uint16_t x0, y0, x1, y1; uint8_t page; } StorywareHotspot;", ""]
    for key, number, rect in hotspots:
        values = ", ".join(str(value) for value in (*rect, number))
        lines.append(f"static const StorywareHotspot book_{key} = {{ {values} }};")
    lines.extend(("", "#endif", ""))
    path.write_text("\n".join(lines), encoding="utf-8")


def build_book(manifest, output, rom_path, pdf):
    title, pages, hotspots = load_pages(manifest)
    rom = None
    if rom_path is not None:
        rom = rom_path.read_bytes()
        reset = int.from_bytes(rom[4:8], "big")
        if not (0x200 <= len(rom) <= 0x400000 and 0x200 <= reset < len(rom) and reset % 2 == 0
                and rom[0x100:0x109] == b"SEGA PICO"):
            raise ValueError("Use a raw SEGA Pico ROM (.bin), between 512 bytes and 4 MiB")
    output = output if output is not None else manifest.parent / "out"
    if output.resolve() == manifest.parent.resolve():
        raise ValueError("Choose a separate output directory for generated files")
    data = pbk_bytes(pages)
    output.mkdir(parents=True, exist_ok=True)
    book = output / f"{title}.PBK"
    book.write_bytes(data)
    print(book)
    if rom is not None:
        (output / f"{title}.BIN").write_bytes(rom)
    save_header(output / "storyware_hotspots.h", hotspots)
    if pdf:
        save_pdf(output / f"{title}.pdf", title, pages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    init = subcommands.add_parser("init", help="create a manifest and seven editable PNG templates")
    init.add_argument("folder", type=Path)
    init.add_argument("--title", required=True)
    build = subcommands.add_parser("build", help="validate the manifest and export a book")
    build.add_argument("manifest", type=Path)
    build.add_argument("--output", type=Path)
    build.add_argument("--rom", type=Path, help="also export the matching raw ROM as TITLE.BIN")
    build.add_argument("--pdf", action="store_true", help="also create a print proof")
    args = parser.parse_args()
    try:
        if args.command == "init":
            init_book(args.folder, args.title)
        else:
            build_book(args.manifest, args.output, args.rom, args.pdf)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

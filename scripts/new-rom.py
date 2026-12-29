#!/usr/bin/env python3
"""Create roms/<name> from the starter."""
import argparse
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="lowercase ASCII letters, digits and hyphens (max 64 characters)")
    parser.add_argument("--title", help="ROM title using ASCII letters, digits, spaces and ._- (max 30 characters)")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.name):
        parser.error("name must start with a lowercase letter or digit and contain only lowercase letters, digits and hyphens")
    title = args.title if args.title is not None else args.name.replace("-", " ").upper()[:30]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,29}", title):
        parser.error("title must be 1–30 ASCII characters, starting with a letter or digit")

    dest = ROOT / "roms" / args.name
    try:
        dest.mkdir()
    except FileExistsError:
        parser.error(f"project already exists: {dest}")
    starter = ROOT / "roms/starter"
    try:
        shutil.copytree(starter / "src", dest / "src")
        shutil.copytree(starter / "inc", dest / "inc")
        shutil.copy2(starter / "Makefile", dest / "Makefile")
        header = dest / "src/rom_header.c"
        header.write_text(re.sub(r'"SEGA PICO STARTER +"',
                                 lambda match: f'"{title.ljust(len(match[0]) - 2)}"',
                                 header.read_text(encoding="utf-8")), encoding="utf-8")
        main_c = dest / "src/main.c"
        main_c.write_text(main_c.read_text(encoding="utf-8").replace('"SEGA PICO STARTER"', f'"{title}"'),
                          encoding="utf-8")
        build = f"make -C roms/{args.name}"
        (dest / "README.md").write_text(
            f"# {title}\n\n[日本語](README.ja.md) · [Starter guide](../starter/README.md)\n\n"
            f"```sh\n{build}\n```\n\nEdit `src/main.c`. The ROM is `out/rom.bin`.\n", encoding="utf-8")
        (dest / "README.ja.md").write_text(
            f"# {title}\n\n[English](README.md) · [スターターガイド](../starter/README.ja.md)\n\n"
            f"```sh\n{build}\n```\n\n`src/main.c` を編集します。ROM は `out/rom.bin` に生成されます。\n", encoding="utf-8")
    except Exception:
        shutil.rmtree(dest)
        raise

    print(f"Created roms/{args.name}\nBuild: {build}\nROM: roms/{args.name}/out/rom.bin")


if __name__ == "__main__":
    main()

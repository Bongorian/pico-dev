#!/usr/bin/env python3
"""Check reset vectors, console signature and checksum in raw Pico ROMs."""
import argparse
from functools import reduce
from operator import xor
from pathlib import Path
from struct import iter_unpack, unpack_from


def check(path):
    rom = path.read_bytes()
    if not (0x200 <= len(rom) <= 0x400000 and len(rom) % 2 == 0):
        raise ValueError("expected an even-sized raw ROM up to 4 MiB")
    stack, entry = unpack_from(">II", rom)
    # SGDK starts at the wrapped address above RAM, then the stack grows down.
    stack_address = stack & 0xFFFFFF
    if stack & 1 or (stack_address != 0 and stack_address < 0xFF0002):
        raise ValueError(f"invalid stack vector ${stack:08X}")
    if not 0x200 <= entry < len(rom) or entry & 1:
        raise ValueError(f"invalid reset vector ${entry:08X}")
    if rom[0x100:0x110].rstrip() != b"SEGA PICO":
        raise ValueError("missing SEGA PICO console signature")
    # SGDK sizebnd -checksum XORs all 16-bit words, including the header.
    if reduce(xor, (word for (word,) in iter_unpack(">H", rom)), 0):
        raise ValueError("SGDK checksum does not match ROM data")
    checksum = unpack_from(">H", rom, 0x18E)[0]
    print(f"{path}: {len(rom)} bytes, entry ${entry:04X}, checksum ${checksum:04X}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="+")
    args = parser.parse_args()
    for path in args.rom:
        try:
            check(path)
        except (OSError, ValueError) as error:
            parser.exit(1, f"{path}: {error}\n")


if __name__ == "__main__":
    main()

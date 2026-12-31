#!/usr/bin/env python3
"""Prepare a Pico build tree without modifying the locked SGDK checkout."""
from pathlib import Path
import shutil

tools = Path(__file__).resolve().parent.parent / "toolchain"
sdk = tools / "SGDK-pico"


def replace_between(path, start, end, replacement="", count=1):
    source = sdk / path
    text = source.read_text()
    if text.count(start) != count:
        raise SystemExit(f"Unexpected SGDK source in {path}: {start!r}")
    for _ in range(count):
        first = text.index(start)
        last = text.index(end, first + len(start))
        text = text[:first] + replacement + text[last:]
    source.write_text(text)


if sdk.exists():
    if not (sdk / ".generated").is_file():
        raise SystemExit(f"Refusing to overwrite an unrecognized SDK tree: {sdk}")
    shutil.rmtree(sdk)
sdk.mkdir()
(sdk / ".generated").touch()
shutil.copytree(tools / "SGDK", sdk, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "out"))

# No Genesis controller ports for reset detection, Z80 bus or Genesis TMSS.
boot = "src/boot/sega.s"
replace_between(boot, "* Halt Z80", "        jmp     _start_entry",
                """        move.b  #'S',0x800019
        move.b  #'E',0x80001B
        move.b  #'G',0x80001D
        move.b  #'A',0x80001F
""")
replace_between(boot, "SkipInit:", "*------------------------------------------------")
replace_between(boot, "        move.l  z80VIntCB", "        btst    #1, VBlankProcess")
replace_between("src/sys_a.s", "    move.l  #0xA11100", "    jmp", count=2)
replace_between("inc/config.h", "#define HALT_Z80_ON_DMA", "\n", "#define HALT_Z80_ON_DMA 0")
replace_between("src/sys.c", "    JOY_init();", "    // enable interrupts")
replace_between("src/sys.c", "        // enable bus protection for Z80",
                "#if (LIB_LOG_LEVEL", "        DMA_flushQueue();\n\n")
replace_between("src/sys.c", "    // joy state refresh", "\n\n")
# The default MD debugger polls Genesis controller ports on exceptions.
replace_between("inc/config.h", "#define LEGACY_ERROR_HANDLER", "\n", "#define LEGACY_ERROR_HANDLER 1")

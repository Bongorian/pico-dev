# SGDK's default -lgcc may contain instructions newer than the 68000.
PICO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
GDK ?= $(PICO_ROOT)/toolchain/SGDK
PREFIX ?= m68k-elf-
LIBGCC ?= $(GDK)/lib/libgcc.a
export PATH := $(PICO_ROOT)/toolchain/sgdk-tools/bin:$(PATH)

SGDK_MAKE = $(MAKE) -f "$(GDK)/makefile.gen" GDK="$(GDK)" PREFIX="$(PREFIX)" \
	CC="$(PREFIX)gcc -Wl,--build-id=none" LIBGCC="$(LIBGCC)" \
	EXTRA_FLAGS="-I$(PICO_ROOT)/include $(EXTRA_FLAGS)"

.PHONY: all clean
all:
	@test -f "$(PICO_ROOT)/toolchain/sgdk-tools/compiler" || { \
		echo 'Run ./scripts/bootstrap.sh from the repository root first.' >&2; exit 1; }
	@test "$$(cat "$(PICO_ROOT)/toolchain/sgdk-tools/compiler")" = "$$(command -v "$(PREFIX)gcc" && "$(PREFIX)gcc" -dumpfullversion)" || { \
		echo 'Toolchain changed. Run ./scripts/bootstrap.sh with the same PREFIX.' >&2; exit 1; }
	@if ! cmp -s out/.compiler "$(PICO_ROOT)/toolchain/sgdk-tools/compiler"; then \
		$(RM) -r out && mkdir -p out && cp "$(PICO_ROOT)/toolchain/sgdk-tools/compiler" out/.compiler; \
	fi
	+$(SGDK_MAKE)

clean:
	$(RM) -r out

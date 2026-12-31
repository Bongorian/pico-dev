.DEFAULT_GOAL := all

.PHONY: all starter taro book check test clean
all: starter taro

starter:
	$(MAKE) -C roms/starter

taro:
	$(MAKE) -C roms/taro-no-bouken

book: taro
	python3 scripts/storyware.py build roms/taro-no-bouken/book/storyware.json \
		--output roms/taro-no-bouken/out --rom roms/taro-no-bouken/out/rom.bin --pdf

check: all test
	python3 scripts/check-rom.py roms/starter/out/rom.bin roms/taro-no-bouken/out/rom.bin

clean:
	$(RM) out/test-pico out/test-io
	$(MAKE) -C roms/starter clean
	$(MAKE) -C roms/taro-no-bouken clean

test:
	@mkdir -p out
	$(CC) -std=c99 -Wall -Wextra -Werror -Itests -Iinclude tests/pico.c -o out/test-pico
	./out/test-pico
	$(CC) -std=c99 -Wall -Wextra -Werror -Itests -Iinclude -DPICO_PEN_IO_ONLY=1 tests/pico.c -o out/test-io
	./out/test-io
	python3 tests/encoder.py

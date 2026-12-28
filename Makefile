.DEFAULT_GOAL := all

.PHONY: all starter taro book check clean
all: starter taro

starter:
	$(MAKE) -C roms/starter

taro:
	$(MAKE) -C roms/taro-no-bouken

book: taro
	python3 scripts/storyware.py build roms/taro-no-bouken/book/storyware.json \
		--output roms/taro-no-bouken/out --rom roms/taro-no-bouken/out/rom.bin --pdf

check: all
	python3 scripts/check-rom.py roms/starter/out/rom.bin roms/taro-no-bouken/out/rom.bin

clean:
	$(MAKE) -C roms/starter clean
	$(MAKE) -C roms/taro-no-bouken clean

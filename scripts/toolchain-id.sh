#!/bin/sh
# Invalidate cached ROM objects (including sega.o) when the SDK profile changes.
set -eu
cd "$(dirname "$0")/.."
command -v "${1}gcc"
"${1}gcc" -dumpfullversion
cksum dependencies.lock.json scripts/prepare-pico-sdk.py

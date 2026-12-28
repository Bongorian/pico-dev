#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 "$ROOT/scripts/fetch-sgdk.py"
exec "$ROOT/scripts/build-toolchain.sh"

#!/bin/sh
# Build host-native SGDK helpers and rebuild libmd.a with the active compiler.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
GDK="$ROOT/toolchain/SGDK-pico"
PREFIX=${PREFIX:-m68k-elf-}
TOOLS="$ROOT/toolchain/sgdk-tools/bin"
CC=${CC:-cc}
CXX=${CXX:-c++}

# Homebrew's JDK is keg-only; use it without requiring global symlinks.
if [ -z "${JAVA_HOME:-}" ] && command -v brew >/dev/null 2>&1; then
    JDK_PREFIX=$(brew --prefix openjdk@17 2>/dev/null || true)
    if [ -d "$JDK_PREFIX/libexec/openjdk.jdk/Contents/Home" ]; then
        JAVA_HOME="$JDK_PREFIX/libexec/openjdk.jdk/Contents/Home"
        export JAVA_HOME
        PATH="$JAVA_HOME/bin:$PATH"
    fi
fi
export PATH="$TOOLS:$PATH"
for tool in make "$CC" "$CXX" java "${PREFIX}gcc" "${PREFIX}ar" "${PREFIX}nm" "${PREFIX}objcopy"; do
    command -v "$tool" >/dev/null 2>&1 || { echo "Missing tool: $tool (see README.md)" >&2; exit 1; }
done
[ -f "$ROOT/toolchain/SGDK/makelib.gen" ] || { echo "Run ./scripts/bootstrap.sh first" >&2; exit 1; }
mkdir -p "$TOOLS"
rm -f "$TOOLS/../compiler"
python3 "$ROOT/scripts/prepare-pico-sdk.py"
"$CC" -O2 "$GDK/tools/bintos/src/bintos.c" -o "$TOOLS/bintos"
"$CXX" -std=c++20 -O2 -I"$GDK/tools/convsym/include" \
    "$GDK/tools/convsym/src/main.cpp" -o "$TOOLS/convsym"
"$CXX" -O2 -DMAX_PATH=MAXPATHLEN "$GDK"/tools/sjasm/src/*.cpp -o "$TOOLS/sjasm"
# Rebuild even when upstream ships libmd.a or objects from another GCC version.
(cd "$GDK" && make -B -f makelib.gen PREFIX="$PREFIX")
sh "$ROOT/scripts/toolchain-id.sh" "$PREFIX" > "$TOOLS/../compiler"
printf '\nToolchain ready. Run make starter or make taro with the same PREFIX.\n'

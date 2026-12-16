#!/bin/sh
# Rebuild the bench's emulator (tools/playtest/web/s9x.js + s9x.wasm): snes9x's libretro core, compiled to
# WebAssembly with emscripten and statically linked to frontend.c. Pin SNES9X_REV to the commit the headless
# harness (/home/user/ext/snes9x) is built from, or browser recordings will not replay frame for frame.
set -e
SNES9X_REV=${SNES9X_REV:-e466fef5b122825090097eb78370638d554fd492}
EXT=${EXT:-/home/user/ext}
HERE=$(cd "$(dirname "$0")" && pwd)
[ -d "$HOME/emsdk" ] || { git clone --depth 1 https://github.com/emscripten-core/emsdk.git "$HOME/emsdk"; "$HOME/emsdk/emsdk" install latest; "$HOME/emsdk/emsdk" activate latest; }
. "$HOME/emsdk/emsdk_env.sh" >/dev/null 2>&1
# a separate tree: the native and wasm builds share object file names
[ -d "$EXT/snes9x-wasm" ] || git clone https://github.com/snes9xgit/snes9x "$EXT/snes9x-wasm"
git -C "$EXT/snes9x-wasm" checkout -q "$SNES9X_REV"
emmake make -C "$EXT/snes9x-wasm/libretro" platform=emscripten -j8
T=$(mktemp -d)
cp "$EXT/snes9x-wasm/libretro/snes9x_libretro_emscripten.bc" "$T/libs9x.a"   # it is an archive, despite the name
emcc -O3 -c "$HERE/frontend.c" -I"$EXT/snes9x-wasm/libretro" -I"$EXT/snes9x-wasm/libretro/libretro-common/include" -o "$T/frontend.o"
# keep the default in-memory FILESYSTEM: with FILESYSTEM=0 snes9x thinks an MSU-1 file exists and its save
# states grow an MSU block that the native core refuses (and vice versa)
em++ -O3 "$T/frontend.o" "$T/libs9x.a" -o "$HERE/../web/s9x.js" -s MODULARIZE=1 -s EXPORT_NAME=S9X \
  -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=67108864 -s ENVIRONMENT=web,worker,node \
  -s EXPORTED_RUNTIME_METHODS='["HEAPU8","HEAP16","HEAPU32"]'
cp "$EXT/snes9x-wasm/LICENSE" "$HERE/../web/LICENSE-snes9x.txt"
rm -rf "$T"
ls -la "$HERE/../web/s9x.js" "$HERE/../web/s9x.wasm"

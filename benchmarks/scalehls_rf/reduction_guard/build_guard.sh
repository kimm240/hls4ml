#!/bin/bash
set -eu
cd /work/scalehls-reduction-guard
a=$PWD/tools/scalehls-opt/CMakeLists.txt
b=$PWD/tools/scalehls-translate/CMakeLists.txt
tmp=$(mktemp -d)
cp "$a" "$tmp/opt"
cp "$b" "$tmp/translate"
trap 'cp "$tmp/opt" "$a"; cp "$tmp/translate" "$b"; rm -rf "$tmp"' EXIT
sed -i 's/scalehls-opt.cpp/__OPT_SOURCE__/g; s/scalehls-opt/scalehls-reduction-opt/g; s/__OPT_SOURCE__/scalehls-opt.cpp/g' "$a"
sed -i 's/scalehls-translate.cpp/__TRANSLATE_SOURCE__/g; s/scalehls-translate/scalehls-reduction-translate/g; s/__TRANSLATE_SOURCE__/scalehls-translate.cpp/g' "$b"
mkdir -p build-reduction
cd build-reduction
cmake -G Ninja .. -DMLIR_DIR=/work/scalehls/build-benchmark/lib/cmake/mlir -DLLVM_DIR=/work/scalehls/build-benchmark/lib/cmake/llvm -DCMAKE_BUILD_TYPE=Release -DLLVM_ENABLE_ASSERTIONS=ON -DLLVM_USE_LINKER=lld -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++
ninja -j1 scalehls-reduction-opt scalehls-reduction-translate

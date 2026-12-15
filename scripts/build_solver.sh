#!/bin/sh
# Build the row program.  The counting recurrence is scalar.cpp from
# https://github.com/LimLi0930/posets-and-topologies-21 at a fixed commit.  It is
# downloaded here and is not part of this repository.  Two programs result:
#   build/row          the published recurrence behind the wrapper src/pair_wheel.cpp
#   build/row_shared   the same with the store of solved problems made shareable
# Usage: scripts/build_solver.sh [FBITS]    (size of the store, 21 to 23 for build/row)
set -e
cd "$(dirname "$0")/.."
COMMIT=c63d5524fa11747b159c3024415f9ebb3d6d209e
SHA=0c6ff743b85483408bf4d236268d925cf9b27d5ba1fada01cbd9152df20fa8d3
FBITS=${1:-22}
CXX=${CXX:-c++}
mkdir -p build/plain build/shared
if [ ! -f build/plain/scalar.cpp ]; then
  curl -fsSL "https://raw.githubusercontent.com/LimLi0930/posets-and-topologies-21/$COMMIT/scalar.cpp" -o build/plain/scalar.cpp
fi
if command -v sha256sum >/dev/null 2>&1; then GOT=$(sha256sum build/plain/scalar.cpp | cut -d' ' -f1)
else GOT=$(shasum -a 256 build/plain/scalar.cpp | cut -d' ' -f1); fi
[ "$GOT" = "$SHA" ] || { echo "scalar.cpp does not have the expected SHA-256"; exit 1; }
python3 src/make_shm.py build/plain/scalar.cpp build/shared/scalar.cpp
# the published source includes a header that only GCC provides
if echo '#include <bits/stdc++.h>' | $CXX -x c++ -fsyntax-only - 2>/dev/null; then INC=""; else INC="-I src/compat"; fi
$CXX -O3 -std=c++17 -DFBITS=$FBITS $INC -I build/plain src/pair_wheel.cpp -o build/row
$CXX -O3 -std=c++17 -DFBITS=$FBITS $INC -I build/shared src/pair_wheel.cpp -o build/row_shared
echo "built build/row and build/row_shared"

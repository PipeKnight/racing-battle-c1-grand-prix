#!/usr/bin/env bash
# Translate and build the native runner. usage: tools/build.sh IMAGE.iso [misses.txt ...]
# It builds for this PC: AVX2, SSE4.1 or SSE2; PS2_SIMD=avx2, sse4.1 or sse2 forces one. BACKEND names another prepared backend.
# Set GT4_SCRIPTS to scripts/ of AlexWooz/gt4-staticrecomp at fa4ce44e.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
backend=$(realpath "${BACKEND:-$root/local/backend}") game=$backend/games/rbc1
iso=$(realpath "$1"); shift
program=$game/disc/SLPM_658.97
first=$root/local/first-pass-$$
if [ ! -x "$backend/build/tools/eerecomp" ] || [ ! -f "$program" ]; then
  (cd "$backend" && bash scripts/port.sh rbc1 "$iso" --native-only --no-explore)
fi
rm -rf "$first"
"$backend/build/tools/eerecomp" "$program" --out "$first" | tail -2
python3 -B "$root/tools/entries.py" "${GT4_SCRIPTS:?}" "$program" "$first" "$root/local/entries.txt" --misses "$@"
rm -rf "$first"
cp "$root/local/entries.txt" "$game/entries.txt"
"$backend/build/tools/eerecomp" "$program" --entries "$game/entries.txt" --out "$root/local/second-pass-$$" | tail -2
rm -rf "$root/local/second-pass-$$"
cd "$backend"
bash scripts/port.sh rbc1 "$iso" --native-only --no-explore

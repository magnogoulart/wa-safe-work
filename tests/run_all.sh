#!/bin/sh
# Runs every end-to-end test against the unpacked build in dist/.
set -e
cd "$(dirname "$0")/.."
EXT=dist/wa-safe-work

python3 tests/run.py "$EXT"
python3 tests/focus_test2.py "$EXT"
python3 tests/focus_test3.py "$EXT"
python3 tests/wa_fx_test.py "$EXT"

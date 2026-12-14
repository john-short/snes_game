#!/bin/sh
# Pre-push check: every thread runs this before pushing to dev (docs/README.md "Before you push").
set -e
cd "$(dirname "$0")/.."
python3 tools/build.py > build/check_build.log 2>&1 || { tail -20 build/check_build.log; echo "check: BUILD FAILED"; exit 1; }
grep -q "^built build/lantern.sfc" build/check_build.log || { tail -20 build/check_build.log; echo "check: no ROM"; exit 1; }
python3 -m pytest -q || { echo "check: TESTS FAILED"; exit 1; }
echo "check: build + pytest OK"

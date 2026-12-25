#!/bin/sh
# Rebuild page/ from sources/ and build/. Python 3.12 or later, standard library only.
set -e
cd "$(dirname "$0")"
export PYTHONUTF8=1
mkdir -p build/out
for f in indo_aryan iranian nuristani dravidian europe semitic turkic proto page; do python3 "build/$f.py" > "build/out/$f.log"; done

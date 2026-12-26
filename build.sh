#!/bin/sh
# Rebuild page/ from katantra/numbers/, families.json and template.html. Python 3.12 or later, standard library only.
set -e
cd "$(dirname "$0")"
[ -d katantra/numbers ] || git submodule update --init katantra
python3 build/page.py

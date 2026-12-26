#!/bin/sh
# Rebuild page/ from katantra/numbers/, families.json and template.html. Python 3.12 or later, standard library only.
set -e
cd "$(dirname "$0")"
python3 katantra/vendor.py check katantra
python3 build/page.py

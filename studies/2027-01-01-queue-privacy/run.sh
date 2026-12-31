#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c protocol.sha256
python3 -ESB -m unittest -v tests
python3 -ESB analyze.py results --verify
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -ESB lab.py "$tmp"
python3 -ESB recovery.py "$tmp"
python3 -ESB analyze.py "$tmp"
cmp results/raw.csv "$tmp/raw.csv"
cmp results/recovery.csv "$tmp/recovery.csv"
python3 -ESB - "$tmp" <<'PY'
import json,sys
from pathlib import Path
from xml.etree import ElementTree
def report(p):
    ElementTree.parse(p/'paths.svg')
    return json.loads((p/'summary.json').read_text())
old,new=map(report,[Path('results'),Path(sys.argv[1])])
assert new['decision']==old['decision'] and old['placement_supported']
print("Exact event and recovery match. Decision reproduced.")
PY

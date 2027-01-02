#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONPATH PYTHONHOME PYTHONOPTIMIZE
python3 -B -E -s -S -c 'import sys; assert sys.version_info[:2] == (3,12); print(sys.version)'
sha256sum -c SHA256SUMS
python3 -B -E -s -S test_lab.py -v
python3 -B -E -s -S verify.py results
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for variant in original corrected; do
    dir="$tmp"
    ref=results
    if [ "$variant" = original ]; then
        dir="$tmp/original"
        ref=results/original
    fi
    python3 -I -B -S lab.py "$dir" "$variant"
    python3 -I -B -S pack.py "$dir/edges.csv"
    python3 -B -E -s -S analyze.py "$dir" write
    cmp "$ref/edges.csv" "$dir/edges.csv"
done
python3 -B -E -s -S verify.py "$tmp"

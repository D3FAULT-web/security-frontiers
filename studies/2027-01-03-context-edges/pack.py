"""Lossless compression of repeated labels, after measurement."""
import csv
import hashlib
import io
import sys
from itertools import groupby
from pathlib import Path


def pack(s):
    return ' '.join(f'{len(list(g))}*{k}' for k,g in groupby(s.split()))


def unpack(s):
    out = []
    for item in s.split():
        n, value = item.split('*')
        assert 0 < int(n) <= 32
        out.extend([value]*int(n))
    assert len(out) == 32
    return ' '.join(out)


def transform(data, func):
    rows = csv.reader(io.StringIO(data))
    dest = io.StringIO()
    writer = csv.writer(dest, lineterminator='\n')
    writer.writerow(next(rows))
    for p, e, o, r, x, y in rows:
        writer.writerow([p, e, o, r, func(x), func(y)])
    return dest.getvalue()


if __name__ == '__main__':
    path = Path(sys.argv[1])
    before = path.read_text()
    compact = transform(before, pack)
    assert transform(compact, unpack) == before
    print(hashlib.sha256(before.encode()).hexdigest(), 'expanded')
    path.write_text(compact)

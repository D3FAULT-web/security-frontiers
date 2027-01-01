"""Lossless representation of the fixed enumeration in run.finite."""
import csv
import itertools
from pathlib import Path


def expand(path):
    lines = path.read_text().splitlines()
    if len(lines) != 2:
        raise ValueError('two policies required')
    for p, line in zip(('prefix','trailing'), lines):
        words = itertools.product('12345', repeat=6)
        for word, digit in zip(words, line, strict=True):
            d, m = divmod(ord(digit)-33, 6)
            yield p, ''.join(word), str(d), str(m)


def pack(root):
    path = root/'finite.csv'
    target = root/'finite.txt'
    with path.open() as f:
        rows = list(csv.reader(f))[1:]
    target.write_text(''.join(''.join(chr(33+int(d)*6+int(m))
                              for name, word, d, m in rows if name == p)+'\n'
                              for p in ('prefix','trailing')))
    if list(expand(target)) != list(map(tuple,rows)):
        raise ValueError('packing mismatch')

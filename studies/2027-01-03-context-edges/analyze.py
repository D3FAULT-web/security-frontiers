"""Reconstruct both contracts from raw observations without executing dispatch code."""
from pack import unpack
import csv
import itertools
import random
import re
import sys
from pathlib import Path
from statistics import median

ARMS = 'default scrub explicit task_only shared pair'.split()


def decision(bad, delta, locale, low, high):
    if bad or delta < 16 or low > 5:
        return 'REJECT'
    if high > 5:
        return 'INCONCLUSIVE'
    return 'CONDITIONAL' if locale else 'ADOPT'


def rows(path):
    with path.open() as f:
        yield from itertools.islice(csv.reader(f), 1, None)


def compute(root):
    keys = set(itertools.product(ARMS, 'clean known plugin write combined'.split(),
                                 'ok error cancel'.split(), 'early_A early_B late_B'.split()))
    counts = {a: [0]*5 for a in ARMS}
    cells = {}
    for arm, env, end, reg, x, y in rows(root/'edges.csv'):
        k = arm, env, end, reg
        keys.remove(k)
        xs, ys = unpack(x).split(), unpack(y).split()
        assert len(xs) == len(ys) == 32
        cells[k] = 0
        for u, v in zip(xs, ys):
            assert all(re.fullmatch(r'(worker|[AB-])[AB-][01]{2}', s) for s in (u, v))
            w, c = (not s.startswith('--') for s in (u, v))
            miss = u[-2] != '1' or v[-2] != '1'
            lang = miss or u[-1] != '1' or v[-1] != '1'
            if env == 'clean':
                assert not (w or c)
            cells[k] += w or c
            for i, value in enumerate((w, c, w or c, miss, lang)):
                counts[arm][i] += value
    assert not keys
    gain = {a: max(n - cells['pair', e, o, r] for (p, e, o, r), n in cells.items()
                   if p == a) for a in ['scrub', 'task_only']}
    sample = {a: {} for a in ARMS}
    rng = random.Random(103)
    order = [rng.sample(ARMS, 6) for _ in range(25)]
    for b, pos, a, n, elapsed in rows(root/'time.csv'):
        b, pos = int(b), int(pos)
        assert 0 <= b < 25 and 0 <= pos < 6 and order[b][pos] == a
        assert n == '512' and int(elapsed) > 0 and b not in sample[a]
        sample[a][b] = int(elapsed)/512000
    assert all(len(d) == 25 for d in sample.values())
    diff = [sample['pair'][i] - sample['explicit'][i] for i in range(25)]
    rng = random.Random(103)
    boot = sorted(median(rng.choices(diff, k=25)) for _ in range(4000))
    low, high = boot[99], boot[3899]
    result = decision(sum(counts['pair'][2:4]) + sum(counts['explicit'][2:4]),
                      min(gain.values()), counts['pair'][4], low, high)
    lines = ['arm,worker,callback,either,trace_fail,locale_profile_fail,median_us']
    for a in ARMS:
        lines.append(','.join(map(str, [a, *counts[a], f'{median(sample[a].values()):.3f}'])))
    summary = (f'{result}\nBest paired reductions out of 32 {gain}\n'
               f'Paired median us/job {median(diff):.3f}, 95% bootstrap [{low:.3f}, {high:.3f}]\n'
               f'Block differences [{min(diff):.3f}, {max(diff):.3f}]\n')
    return {'matrix.csv': '\n'.join(lines)+'\n', 'verdict.txt': summary,
            'edges.svg': chart(counts)}


def chart(counts):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="620" viewBox="0 0 1120 620">',
           '<rect width="1120" height="620" fill="#f6f8fc"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#132740">']
    def label(x, y, s, size=18, weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{s}</text>')
    label(42, 58, 'What crosses the completion boundary?', 36, 700)
    label(43, 97, 'Jobs affected per 1,440 synthetic jobs in each policy   /   CPython asyncio', 21)
    for j, t in enumerate(['Private read¹', 'Trace failure', 'Trace or locale failure']):
        label(285+j*275, 163, t, 19, 700)
    for i, (a, title) in enumerate(zip(ARMS, ['Default', 'Clear known field', 'Explicit trace', 'Task only',
                                              'Shared context', 'Separate contexts'])):
        y = 215+i*55
        label(43, y, title, 19, 700 if a == 'pair' else 400)
        for j, n in enumerate(counts[a][2:]):
            x = 285+j*275
            for width, color in [(175, '#dce3ed'), (175*n/1440, ['#ad4234','#176986','#6953a0'][j])]:
                svg.append(f'<rect x="{x}" y="{y-15}" width="{width:.3f}" height="15" fill="{color}"/>')
            label(x+185, y, str(n), 18)
    label(43, 553, '¹ Either edge saw a forbidden field. Columns overlap. Each bar spans 0 to 1,440 jobs.')
    label(43, 586, 'The last column applies a stricter service contract to the same observations.')
    return '\n'.join(svg+['</g></svg>',''])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    outputs = compute(root)
    for name, data in outputs.items():
        if sys.argv[2] == 'write':
            (root/name).write_text(data)
        else:
            assert (root/name).read_text() == data, name
    print(outputs['matrix.csv'], outputs['verdict.txt'])

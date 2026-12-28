"""Reconstruct the decision and plot directly from saved CSVs."""
import csv
import itertools
import random
import sys
from pathlib import Path
from statistics import median
from lab import METHODS, READERS, SIZES, EVENTS


def require(condition):
    if not condition:
        raise ValueError('incomplete or inconsistent observations')


def records(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def assess(rows):
    require(len(rows) == 400)
    keys = set(itertools.product(SIZES, READERS, EVENTS, METHODS))
    total = {m: [0]*5 for m in METHODS}
    safe = True
    for r in rows:
        n, c, e, m = int(r['size']), int(r['readers']), r['event'], r['method']
        keys.remove((n, c, e, m))
        w, d = int(r['wrong']), int(r['denied'])
        require(min(w, d) >= 0 and w+d <= c)
        if m == 'sealed':
            safe &= not w and (d == c if e == 'bad' else d == 0)
            if e in ('write', 'grow', 'shrink'):
                safe &= r['operation'] == 'errno1'
        a = total[m]
        a[0] += w
        a[1] += d if e in ('clean', 'identical') else 0
        a[2] += d if e != 'bad' else 0
        a[3] += c-d if e == 'bad' else 0
        a[4] += w if e in ('write', 'grow', 'shrink') else 0
    if not safe:
        return 'REJECT', total
    if not total['copy'][4] or any(total['private']):
        return 'INCONCLUSIVE', total
    return 'PASS', total


def calculate(folder):
    status, totals = assess(records(folder/'faults.csv'))
    rows = records(folder/'times.csv')
    require(len(rows) == 310)
    gen = random.Random(2912)
    boot = random.Random(2912)
    table = []
    for n, c in itertools.product(SIZES, READERS):
        blocks = [r for r in rows if int(r['size']) == n and int(r['readers']) == c]
        require([int(b['block']) for b in blocks] == list(range(31)))
        for i in range(-2, 31):
            order = ''.join(map(str, gen.sample(range(5), 5)))
            if i >= 0:
                require(blocks[i]['order'] == order)
        med = [median(int(b[m]) for b in blocks) for m in METHODS]
        require(all(int(b[m]) > 0 for m in METHODS for b in blocks))
        ratios = [int(b['sealed'])/int(b['reader']) for b in blocks]
        samples = sorted(median(boot.choices(ratios, k=31)) for _ in range(2000))
        lo, hi = samples[49], samples[1949]
        table.append([n, c, *med, median(ratios), lo, hi, hi < .85])
    wins = sum(row[-1] for row in table)
    if status == 'PASS':
        status = ('REJECT' if wins == 0 else 'ADOPT' if wins == len(table)
                  and all(r[4] >= r[6] for r in table) else 'CONDITIONAL')
    return status, totals, table


def plot(table):
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="680" viewBox="0 0 1120 680">',
         '<rect width="1120" height="680" fill="#f6f7f2"/>',
         '<g font-family="DejaVu Sans,sans-serif" fill="#163144">']
    def label(x, y, t, size=18, bold=400):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}">{t}</text>')
    label(48, 55, 'When does sealing pay for itself?', 35, 700)
    label(48, 94, 'Batch time relative to verifying every read   /   lower is faster   /   31 paired blocks per row', 20)
    label(48, 143, 'Artifact', 17, 700)
    label(180, 143, 'Readers', 17, 700)
    label(825, 143, 'Median  [95% bootstrap CI]', 17, 700)
    scale = max(2, max(r[-2] for r in table)*1.03)
    def x(v):
        return round(280 + 510*v/scale, 2)
    for v in (0, .85, 1, scale):
        s.append(f'<path d="M{x(v)} 155v410" stroke="#82939b" stroke-dasharray="4 4"/>')
        label(x(v)-10, 590 if v != .85 else 145, f'{v:.2f}', 15)
    for i, row in enumerate(table):
        n, count = row[:2]
        v, l, h, win = row[-4:]
        color = '#007368' if win else '#b14723'
        y = 175 + i*40 + 14*(i//5)
        if i % 5 == 0:
            label(48, y+6, '4 KiB' if not i else '1 MiB', 21, 700)
        label(205, y+6, count)
        s.append(f'<path d="M{x(l)} {y}H{x(h)}" stroke="{color}" stroke-width="4"/>')
        s.append(f'<circle cx="{x(v)}" cy="{y}" r="7" fill="{color}"/>')
        label(825, y+6, f'{v:.2f}   [{l:.2f}, {h:.2f}]')
    label(48, 635, 'Teal marks an upper bound below 0.85. Orange marks all other cells.', 18, 700)
    label(48, 662, 'Local Linux experiment   /   sequential readers   /   warm synthetic files   /   no IPC cost', 16)
    return '\n'.join(s+['</g></svg>'])+'\n'


def render(folder, check):
    status, totals, table = calculate(folder)
    summary = status+'\nmethod wrong false_reject missed_valid accepted_bad wrong_staged\n'
    for m, a in totals.items():
        summary += ' '.join(map(str, [m]+a))+'\n'
    summary += 'bytes readers pin_ns reader_ns private_ns copy_ns sealed_ns ratio low high win\n'
    for r in table:
        summary += ' '.join(f'{v:.5f}' if isinstance(v, float) else str(v) for v in r)+'\n'
    for name, data in [('summary.txt', summary), ('cost.svg', plot(table))]:
        if check:
            require((folder/name).read_text() == data)
        else:
            (folder/name).write_text(data)
    print(summary)


if __name__ == '__main__':
    render(Path(sys.argv[1]), '--check' in sys.argv)

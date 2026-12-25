"""Verify raw observations against the fixture model and summarize paired costs."""
import csv
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


def report(folder):
    if not __debug__:
        raise RuntimeError('Assertions required')
    with (folder / 'raw.csv').open() as f:
        rows = list(csv.DictReader(f))
    pairs = defaultdict(dict)
    audit = defaultdict(Counter)
    seen = set()
    for row in rows:
        n, p, seed, h, received, ok, time = map(int, (row[k] for k in
            'rows percent seed high received released decision_ns'.split()))
        fault, arm = row['fault'], row['arm']
        key = n, p, seed, fault, arm
        assert key not in seen and time > 0
        seen.add(key)
        assert n in (2000, 20000) and p in (0, 1, 50) and seed in range(2500, 2512)
        assert arm in ('gate', 'view', 'replay')
        assert fault == 'complete' or (p and fault in ('gap', 'tail', 'stale'))
        k = n*p//100
        missing = int(fault != 'complete')
        assert h == k - (fault == 'stale') and received == k - missing
        assert ok == int(arm == 'replay' or fault in ('complete', 'stale'))
        totals = audit[fault, arm]
        totals.update(trials=1, blocked=1-ok)
        fields = [row[x] for x in 'first_ns eight_ns routed_bad routed_lost direct_bad direct_lost'.split()]
        if not ok:
            assert fields == ['']*6
            continue
        first, eight, bad, lost, direct, dropped = map(int, fields)
        assert 0 < first < eight
        assert (bad, lost, direct, dropped) == (missing, 0, k if arm == 'view' else missing, 0)
        totals.update(routed_bad=bad, direct_bad=direct, direct_unsafe=int(direct > 0))
        if fault == 'complete':
            for scans, cost in [(1, first), (8, eight)]:
                pairs[n, p, scans][seed, arm] = (time + cost)/1e6
    assert len(seen) == 648
    with (folder / 'safety.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        keys = 'trials blocked routed_bad direct_bad direct_unsafe'.split()
        w.writerow(['fault', 'arm', *keys])
        for key, counts in sorted(audit.items()):
            w.writerow([*key, *(counts[x] for x in keys)])
    rng = random.Random(812)
    chart = []
    with (folder / 'summary.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('rows percent scans replay_ms view_ms gate_ms paired_ratio low high'.split())
        for key, data in sorted(pairs.items()):
            arms = [[data[s, a] for s in range(2500, 2512)] for a in ('replay', 'view', 'gate')]
            ratios = [g/v for g, v in zip(arms[2], arms[1])]
            draws = sorted(median(rng.choices(ratios, k=12)) for _ in range(5000))
            stats = [*map(median, arms), median(ratios), draws[125], draws[4874]]
            w.writerow([*key, *(f'{x:.4f}' for x in stats)])
            chart.append((*key, *stats[-3:]))
    plot(folder, chart)
    print('Verified', len(rows), 'trials in', folder)


def plot(folder, chart):
    top = max(1.5, max(r[-1] for r in chart))*1.08
    def x(v):
        return 210 + 550*v/top
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="590" viewBox="0 0 920 590">',
           '<rect width="920" height="590" fill="#f7fafc"/><g font-family="DejaVu Sans" fill="#162e45">',
           '<text x="30" y="42" font-size="25" font-weight="bold">Recovery cost by export volume</text>',
           '<text x="30" y="74">Checked replay / checked view   ·   Lower is faster   ·   Complete feeds only</text>']
    for val, label in [(1, 'Parity'), (1.2, 'Budget')]:
        svg.append(f'<path d="M{x(val)} 124V510" stroke="#748294" stroke-dasharray="4 4"/>')
        svg.append(f'<text x="{x(val)}" y="{103 if val==1 else 120}" text-anchor="middle" font-size="13">{label}</text>')
    for i, (n, pct, scans, ratio, lo, hi) in enumerate(chart):
        y = 140 + 31*i
        color = '#a64517' if scans == 1 else '#00756b'
        if scans == 1:
            svg.append(f'<text x="30" y="{y+20}">{n//1000}k  /  {pct}%</text>')
        svg += [f'<text x="145" y="{y+5}" fill="{color}">{scans}×</text>',
                f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="3"/>',
                f'<circle cx="{x(ratio)}" cy="{y}" r="6" fill="{color}"/>',
                f'<text x="790" y="{y+5}" fill="{color}">{ratio:.2f}×</text>']
    svg += ['<text x="30" y="542">Rows / deleted share    ·    1× or 8× full ID scans    ·    Paired median and 95% bootstrap interval</text>',
            '<text x="30" y="570">12 seeds per row   ·   SQLite   ·   Synthetic records   ·   2026-12-25-R</text></g></svg>']
    (folder/'cost.svg').write_text('\n'.join(svg)+'\n')


if __name__ == '__main__':
    report(Path('results'))

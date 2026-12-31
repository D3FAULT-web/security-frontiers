"""Recompute the decision and figure from safe observations."""
import csv
import itertools
import json
import random
import statistics
import sys
from pathlib import Path
from lab import GRID, ARMS, N, KNOWN


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def analyze(folder):
    raw = rows(folder/'raw.csv')
    expected = list(itertools.product(*GRID))
    assert len(raw) == len(expected)
    for r, key in zip(raw, expected):
        assert tuple(r[k] for k in 'arm place route full diag rep'.split()) == tuple(map(str, key))
        for k in 'accepted counted queued stderr sink diagnostic'.split():
            assert r[k] in ('0','1')
            r[k] = int(r[k])
        assert r['accepted'] == int(bool(r['output']))
        assert r['accepted'] + int(r['full']) == 1
        if r['place'] == 'clean':
            assert not (r['queued'] or r['stderr'] or r['sink'])
    timings = rows(folder/'time.csv')
    t = {(int(r['block']),r['arm'],int(r['full'])): int(r['ns'])/N/1000 for r in timings}
    assert len(t) == len(timings) and set(t) == set(itertools.product(range(21), ARMS, range(2)))
    assert all(int(r['n']) == N and int(r['ns']) > 0 for r in timings)
    stats = {}
    median = statistics.median
    for a in ARMS:
        sub = [r for r in raw if r['arm']==a]
        active = [r for r in sub if r['full']=='1' and r['diag']=='1' and r['place']!='clean']
        assert len(active)==48
        known, drift = [[r for r in sub if r['full']=='0' and (r['route'] in KNOWN)==flag]
                        for flag in (True,False)]
        stats[a] = dict(queue=sum(r['queued'] for r in sub),
                        err_on=sum(r['stderr'] for r in active),
                        err_off=sum(r['stderr'] for r in sub if r['diag']=='0'),
                        output=sum(r['sink'] for r in sub),
                        uncounted=sum(r['counted']!=int(r['full']) for r in sub),
                        known_loss=sum(r['output']!=r['route'] for r in known),
                        new_loss=sum(r['output']!=r['route'] for r in drift),
                        free_us=round(median(t[i,a,0] for i in range(21)),4),
                        full_us=round(median(t[i,a,1] for i in range(21)),4))
    assert stats['sink']['queue']==96
    delta = [t[i,'count_filter',0]-t[i,'count_prepare',0] for i in range(21)]
    rng = random.Random(42)
    boot = sorted(median(rng.choices(delta,k=21)) for _ in range(5000))
    effect = 100*(stats['prepare']['err_on']-stats['filter']['err_on'])/48
    s = stats['count_filter']
    mix = {str(p):round((100-p)*s['known_loss']/90+p*s['new_loss']/30,4)
           for p in [0,1,2,5,25]}
    recovery = rows(folder/'recovery.csv')
    assert [r['arm'] for r in recovery]==list(ARMS)
    recovered = all(r['delivered']=='READ' and r['first_rejected']=='1'
                    for r in recovery if r['arm']=='count_filter')
    ok = recovered and boot[4874]<=5 and not any(s[k] for k in
        'queue err_on err_off output uncounted known_loss'.split())
    return dict(arms=stats, placement_pp=effect, placement_supported=effect>=25,
                paired_us=[round(v,5) for v in (median(delta),boot[125],boot[4874])],
                drift_loss_pct=mix, recovery=recovered,
                decision='CONDITIONAL' if ok else 'REJECT')


def chart(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="610" viewBox="0 0 1080 610">',
           '<rect width="1080" height="610" fill="#112338"/>',
           '<g font-family="sans-serif" fill="#f1f6fa">']
    def label(x,y,msg,size=20,color='#edf5fb'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{msg}</text>')
    label(44,61,'Where did the private marker appear?',38)
    label(44,102,'CPython 3.12  /  Synthetic records  /  Counts within each column',21,'#a6bed4')
    for x,title in zip([44,300,560,810],['Configuration','Queue  /  96','stderr  /  48','Uncounted  /  120']):
        label(x,172,title,20,'#7ee7cd')
    for j,(arm,s) in enumerate(data['arms'].items()):
        y=220+48*j
        label(44,y,arm)
        for x,k,den in zip([300,560,810],['queue','err_on','uncounted'],[96,48,120]):
            v=s[k]
            for w,c in [(138,'#304860'),(138*v/den,'#ffa77f')]:
                svg.append(f'<rect x="{x}" y="{y-14}" width="{w}" height="12" rx="4" fill="{c}"/>')
            label(x+150,y,str(v))
    label(44,520,'Queue counts cover accepted private events. stderr covers rejected private events',19)
    label(44,549,'with diagnostics enabled. The last column counts drops without a counter increment.',19)
    label(44,582,'No final output contained a marker.' if not any(s['output'] for s in data['arms'].values()) else 'Inspect output exposures.',18,'#7ee7cd')
    return '\n'.join(svg+['</g></svg>'])+'\n'


if __name__=='__main__':
    path = Path(sys.argv[1])
    data = analyze(path)
    for name,content in [('summary.json',json.dumps(data,indent=2)+'\n'),('paths.svg',chart(data))]:
        if '--verify' in sys.argv:
            assert (path/name).read_text()==content, name
        else:
            (path/name).write_text(content)
    print(data['decision'],data['placement_pp'],data['paired_us'])

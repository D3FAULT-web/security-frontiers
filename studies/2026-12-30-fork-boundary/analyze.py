"""Rebuild the decision from the raw trace. No third-party modules."""
import csv
import io
import itertools
import random
import sys
from pathlib import Path
from statistics import median

root = Path(sys.argv[1])
check = sys.argv[2:] == ['--check']
policies = ('wipe','drop','clear','omit')
controls = ('plain','undo')
orders = ('early','late')
sizes = (1,1024)
workloads = ('full','sparse','dense')
data = {}

def emit(name, content):
    path = root / name
    if check:
        if path.read_bytes() != content.encode():
            raise ValueError('Mismatch in ' + name)
    else:
        path.write_text(content)

def table(name, rows):
    s = io.StringIO()
    csv.writer(s,lineterminator='\n').writerows(rows)
    emit(name,s.getvalue())

with (root / 'raw.csv').open() as f:
    reader = csv.reader(f)
    assert next(reader) == 'work order pages block policy callback entry copy writes changed ns minflt'.split()
    for work, order, pages, block, policy, *values in reader:
        key = work, order, int(pages), int(block), policy
        assert key not in data
        data[key] = tuple(map(int,values))
assert len(data) == 1112
outcomes = [['work','order','pages','policy','trials','nonzero_callback','denied','nonzero_entry','copy_seen','write_fail','parent_changed']]
costs = [['work','order','pages','policy','median_us','p95_us','median_minor_faults','paired_us_vs_drop','lo95','hi95']]
rng = random.Random(301227)
passing = []
points = []
failure = False
dominates = True
for work,order,pages in itertools.product(workloads,orders,sizes):
    full = work == 'full'
    n = 5 if full else 31
    for policy in policies + (controls if full else ()):
        rows = [data[work,order,pages,b,policy] for b in range(n)]
        expected = pages*4096 if full else 1
        for cb,entry,copy,writes,changed,ns,faults in rows:
            assert -1 <= cb <= expected and 0 <= entry <= expected and ns > 0 and faults >= 0
            assert copy == 1 and writes == (pages if work=='dense' else 1) and changed == 0
            if policy in controls:
                assert cb == entry == expected
        exposed = sum(r[0]>0 for r in rows)
        denied = sum(r[0]==-1 for r in rows)
        residual = sum(r[1]>0 for r in rows)
        outcomes.append([work,order,pages,policy,n,exposed,denied,residual,n,0,0])
        if policy == 'wipe':
            failure |= bool(exposed or denied or residual)
        elif full and order == 'early' and policy in policies:
            dominates &= max(exposed,denied) == n
        if full:
            continue
        times = [r[5] for r in rows]
        diff = [t-data[work,order,pages,b,'drop'][5] for b,t in enumerate(times)]
        boot = sorted(median(rng.choices(diff,k=n)) for _ in range(2000))
        lo,hi = boot[49],boot[1949]
        costs.append([work,order,pages,policy,median(times)/1000,sorted(times)[29]/1000,
                      median(r[6] for r in rows),median(diff)/1000,lo/1000,hi/1000])
        if policy == 'wipe':
            points.append((work,order,pages,median(diff)/1000,lo/1000,hi/1000))
            if hi <= 250000:
                passing.append(f'{work}/{order}/{pages}')
table('outcomes.csv',outcomes)
table('cost.csv',costs)
verdict = 'CONDITIONAL' if not failure and dominates and passing else 'REJECT'
summary = f'{verdict}\nPassing cost cells ({len(passing)}/8) in work/order/pages format\n'+'\n'.join(passing)+'\n'
emit('decision.txt',summary)
print(summary,end='')
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="650" viewBox="0 0 1100 650">',
       '<rect width="1100" height="650" fill="#101e33"/>',
       '<g font-family="DejaVu Sans, sans-serif" fill="#f2f6fa">']
def label(x,y,s,size=18,color='#f2f6fa',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}">{s}</text>')
def line(x,y,x2,y2,color,width=2):
    svg.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>')
label(42,54,'Does resetting before callbacks cost more?',33)
label(42,91,'WIPEONFORK minus child DONTNEED  /  paired launch time, microseconds',20,'#bfd6ec')
scale = max(350,max(abs(v) for p in points for v in p[3:]))
def X(v):
    return round(530+245*v/scale,1)
line(530,143,530,559,'#a4bbd3')
line(X(250),143,X(250),559,'#ffbd75')
label(530,131,'0',15,anchor='middle')
label(X(250),131,'+250',15,'#ffbd75','middle')
label(42,131,'Writes / observer / size',16)
label(811,131,'Median [95% interval]',16)
for i,(work,order,pages,m,l,h) in enumerate(points):
    y = 174+51*i
    color = '#62e1c0' if h <= 250 else '#ffbd75'
    label(42,y+6,f'{work} / {order} / '+('4 KiB' if pages==1 else '4 MiB'))
    line(X(l),y,X(h),y,color,4)
    svg.append(f'<circle cx="{X(m)}" cy="{y}" r="7" fill="{color}"/>')
    label(811,y+6,f'{m:+.1f} [{l:+.1f}, {h:+.1f}]',17,color)
label(42,597,'Left of zero favors WIPEONFORK. Orange intervals exceed the pilot budget.',17,'#bfd6ec')
label(42,625,'31 pairs per row   /   2,000 bootstrap draws   /   synthetic data on one Linux host',16,'#a4bbd3')
emit('cost.svg','\n'.join(svg+['</g></svg>'])+'\n')

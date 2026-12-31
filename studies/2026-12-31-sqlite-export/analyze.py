"""Recompute the decision from the archived trace, without importing the exporter."""
import csv
from itertools import product
from pathlib import Path
from statistics import median
import sys

D = Path(sys.argv[1])
methods = ['compact','refresh','stream','attach']
worlds = ['base','repeat','small','bulk','spike']
layouts = ['00','01','10','11']
sizes = [128,8192]
data = {}
with (D/'raw.csv').open() as f:
    for row in csv.DictReader(f):
        for k in ('n','block','valid','marker','diff','ns','seq','size'):
            row[k] = int(row[k])
        key = row['n'],row['auto']+row['stats'],row['block'],row['world'],row['method']
        assert key not in data and row['ns'] > 0 and row['size'] > 0
        assert len(bytes.fromhex(row['digest'])) == 32
        data[key] = row
assert set(data) == set(product(sizes,layouts,range(8),worlds,methods))
for (n,l,b,w,m),r in data.items():
    assert r['diff'] == (r['digest'] != data[n,l,b,'base',m]['digest'])


def save(file, lines):
    content = '\n'.join(lines)+'\n'
    if '--check' in sys.argv:
        assert (D/file).read_text() == content, file
    else:
        (D/file).write_text(content)


counts = {}
grid = ['layout,method,pairs,unequal,sequence_changes,stat_changes,control_changes']
controls = 0
for l,m in product(layouts,methods):
    pairs = [(data[n,l,b,w,m],data[n,l,b,'base',m])
             for n,b,w in product(sizes,range(8),worlds[2:])]
    totals = [sum(r['diff'] for r,_ in pairs)]
    totals.extend(sum(r[k]!=ref[k] for r,ref in pairs) for k in ('seq','stat'))
    ctrl = sum(data[n,l,b,'repeat',m]['diff'] for n,b in product(sizes,range(8)))
    controls += ctrl
    counts[l,m] = totals[0]
    grid.append(','.join(map(str,[l,m,len(pairs),*totals,ctrl])))
save('pairs.csv',grid)

cost = ['rows,world,method,min_ms,median_ms,max_ms,median_bytes,attach_faster_of_8']
gates = ['rows,world,attach_over_stream,attach_over_refresh,size_over_stream,passes']
passed = 0
for n,w in product(sizes,worlds):
    times = {m:[data[n,'11',b,w,m]['ns']/1e6 for b in range(8)] for m in methods}
    med = {m:median(t) for m,t in times.items()}
    size = {m:median(data[n,'11',b,w,m]['size'] for b in range(8)) for m in methods}
    for m,t in times.items():
        wins = sum(x<y for x,y in zip(times['attach'],t)) if m!='attach' else ''
        cost.append(f'{n},{w},{m},{min(t):.6f},{med[m]:.6f},{max(t):.6f},{size[m]:.0f},{wins}')
    a = med['attach']/med['stream']
    v = med['attach']/med['refresh']
    s = size['attach']/size['stream']
    ok = a<=1.5 and med['attach']<=100 and s<=1.1
    passed += ok
    gates.append(f'{n},{w},{a:.5f},{v:.5f},{s:.5f},{int(ok)}')
save('cost.csv',cost)
save('gates.csv',gates)
invalid = sum(1-r['valid'] for r in data.values())
markers = sum(r['marker'] for r in data.values())
bad = sum(1-r['valid'] for r in data.values() if r['method']=='attach')
effect = (counts['11','refresh']-counts['11','attach'])/48
reject = bad or any(counts[l,'attach'] for l in layouts) or not passed
decision = ('INCONCLUSIVE' if controls else 'REJECT' if reject else
            'CONDITIONAL' if effect>=.25 else 'INCONCLUSIVE')
report = [decision,f'exports={len(data)} invalid={invalid} marker_hits={markers}',
          f'controls_changed={controls}/256 proposal_invalid={bad}/320',
          f'dual_reduction_pp={100*effect:.2f} eligible_cells={passed}/10']
save('decision.txt',report)
print(*report,sep='\n')

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="600" viewBox="0 0 1160 600">',
       '<rect width="1160" height="600" fill="#f7f7f2"/>',
       '<g font-family="DejaVu Sans" fill="#172c41">']


def label(x,y,string,size=20,weight=400,color='#172c41',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
               f'fill="{color}" text-anchor="{anchor}">{string}</text>')


label(48,52,'SQLITE   /   TENANT EXPORTS',17,700,'#036a62')
label(48,111,'Same approved rows. Different files?',41,700)
label(48,155,'Unequal file pairs out of 48 per cell when only excluded history changed',23)
for i,name in enumerate(['Neither','Statistics','Auto ID','Both']):
    label(430+i*188,217,name,19,700,anchor='middle')
for j,name in enumerate(['Filter + compact','+ refresh statistics','Stream to new file','SQL to new file']):
    y = 230+j*68
    label(48,y+39,name,22,700 if j==3 else 400)
    for i,l in enumerate(layouts):
        value = counts[l,methods[j]]
        fill = '#d4eee7' if not value else '#ffdbb6' if value<48 else '#923c2d'
        svg.append(f'<rect x="{340+i*188}" y="{y}" width="180" height="60" rx="6" fill="{fill}"/>')
        label(430+i*188,y+40,value,28,700,'#ffffff' if value==48 else '#172c41','middle')
label(48,545,f'Independent repeat controls changed in {controls} of 256 pairs. Synthetic data, two retained sizes.',19)
label(48,576,'Columns describe the source schema and planner state. Counts are paired comparisons, not risk rates.',17)
save('pairs.svg',svg+['</g></svg>'])
if controls or bad or invalid or decision != 'CONDITIONAL':
    raise SystemExit('Review changed evidence before release')

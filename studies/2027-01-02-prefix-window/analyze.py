"""Rebuild the decision from the stored observations without rerunning SQLite."""
import csv
import statistics as st
import sys
from pathlib import Path
from pack import expand
from run import CASES, CLOCK, POLICIES, blocks, order


def require(ok):
    if not ok:
        raise ValueError('evidence failed validation')


def read(root, name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.reader(f))[1:]


def analyze(root):
    records = iter(read(root, 'traces'))
    metrics = {}
    lines = ['policy,case,first_denied,missing_0,missing_1,missing_302,duplicate_effects']
    for policy in POLICIES:
        for case in CASES:
            completed = set()
            denied = duplicates = 0
            missing = []
            for t in CLOCK:
                p,c,time,codes,deltas,total = next(records)
                require((p,c,time) == (policy,case,str(t)))
                ids = order(c)
                if t == 302:
                    ids.sort()
                for s,code,delta in zip(ids,codes,deltas,strict=True):
                    require(code in 'ADSX' and delta == str(int(code == 'A')))
                    if delta == '1':
                        duplicates += s in completed
                        completed.add(s)
                    elif t == 0:
                        denied += 1
                require(len(completed)+duplicates == int(total))
                if case == 'd0' and t <= 1:
                    require(len(completed) == 96 and not duplicates)
                missing.append(len(ids)-len(completed))
            metrics[p,c] = (denied,*missing,duplicates)
            lines.append(','.join(map(str,[p,c,*metrics[p,c]])))
    require(next(records,None) is None)
    exits = read(root,'exits')
    expected = {(p,f) for p in POLICIES for f in ['before','after']} | {('exact','split')}
    require(len(exits)==9 and {(r[0],r[1]) for r in exits} == expected)
    safe = True
    for p,f,code,old,retry,final,check in exits:
        require(check=='ok' and code==dict(before='72',after='73',split='71')[f])
        if f == 'split':
            require((old,retry,final)==('1','apply','2'))
        else:
            ok = (old,retry,final)==(('0','apply','1') if f=='before' else ('1','seen','1'))
            if p=='prefix':
                safe &= ok
            else:
                require(ok)
    report = []
    for policy in ('prefix','trailing'):
        rows = [(int(d),int(m)) for p,w,d,m in expand(root/'finite.txt') if p==policy]
        require(len(rows)==15625 and all(0<=d<=10 and 0<=m<=5 for d,m in rows))
        repeated = sum(d for d,m in rows)
        incomplete = sum(m>0 for d,m in rows)
        report.append(f'{policy} finite repeats={repeated} incomplete={incomplete}/15625')
        if policy=='prefix':
            safe &= repeated==incomplete==0
    ns, size = {}, {}
    for (i,p),row in zip(blocks(), read(root,'timing'),strict=True):
        b,name,time,length,count,total = row
        require((b,name,total)==(str(i),p,'2048') and int(time)>0 and
                int(count)==(2049 if p in ('ttl','exact') else 1) and int(length)>0)
        ns[i,p],size[i,p] = int(time),int(length)
    for p in POLICIES:
        us = [ns[i,p]/2048000 for i in range(7)]
        report.append(f'{p} median_us={st.median(us):.3f} range={min(us):.3f}..{max(us):.3f} bytes={max(size[i,p] for i in range(7))}')
    ratios = [ns[i,'prefix']/ns[i,'exact'] for i in range(7)]
    savings = min(1-size[i,'prefix']/size[i,'exact'] for i in range(7))
    gain = metrics['trailing','d32'][3]-metrics['prefix','d32'][3]
    safe &= all(not metrics['prefix',c][-1] and (c=='hole' or not metrics['prefix',c][3]) for c in CASES)
    safe &= all(metrics['prefix',c][0]==0 for c in ('d0','d31'))
    require(all(metrics['exact',c]==(0,0,0,0,0) for c in CASES))
    passed = safe and gain>=1 and savings>=0.5 and st.median(ratios)<=1.30 and max(size.values())<=1048576
    verdict = ('CONDITIONAL' if metrics['prefix','hole'][3] else 'ADOPT') if passed else 'REJECT'
    report += [f'paired={st.median(ratios):.4f} range={min(ratios):.4f}..{max(ratios):.4f}',
               f'min_savings={savings:.2%} gain={gain}',verdict]
    return {'outcomes.csv':'\n'.join(lines)+'\n','summary.txt':'\n'.join(report)+'\n',
            'recovery.svg':chart(metrics)}


def chart(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="488" viewBox="0 0 920 488">',
           '<rect width="920" height="488" fill="#f5f8fa"/><g font-family="sans-serif" fill="#132e45">']
    def label(x,y,s,n=17):
        out.append(f'<text x="{x}" y="{y}" font-size="{n}">{s}</text>')
    label(35,48,'The cost of waiting for sequence 1',32)
    label(35,82,'Distinct delivered IDs still missing after sorted retry  /  SQLite, 32 positions',18)
    for j,(case,title) in enumerate([('d32','32 successors arrive first'),('hole','Sequence 1 never arrives')]):
        y=130+j*155
        label(35,y,title,21)
        for i,(p,color) in enumerate([('trailing','#b45224'),('prefix','#00766c')]):
            top=y+20+i*43
            v=data[p,case][3]
            denom=len(order(case))
            label(35,top+20,p.capitalize())
            out.append(f'<rect x="164" y="{top}" width="600" height="25" fill="#dae4eb"/>')
            out.append(f'<rect x="164" y="{top}" width="{600*v/denom:.2f}" height="25" fill="{color}"/>')
            label(782,top+20,f'{v} / {denom}',19)
    label(35,436,'A permanent receipt per ID completed both cases without duplicate effects.',17)
    label(35,465,'Synthetic, single stream. Missing work excludes IDs never delivered.',15)
    return '\n'.join(out+['</g></svg>',''])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    outputs = analyze(root)
    for name, content in outputs.items():
        if sys.argv[2:] == ['--write']:
            (root/name).write_text(content)
        else:
            require((root/name).read_text()==content)
    print(outputs['summary.txt'])

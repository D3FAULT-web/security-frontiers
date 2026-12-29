"""Each subprocess installs its own callback order."""
import itertools
import random
import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
rng = random.Random(301226)
with (out / 'raw.csv').open('w') as f:
    print('work,order,pages,block,policy,callback,entry,copy,writes,changed,ns,minflt', file=f)
    for work, order, pages in itertools.product(('full','sparse','dense'), ('early','late'), ('1','1024')):
        for block in range(5 if work == 'full' else 31):
            policies = ['wipe','drop','clear','omit']
            if work == 'full':
                policies += ['plain','undo']
            rng.shuffle(policies)
            for policy in policies:
                row = subprocess.check_output([sys.argv[2],policy,order,pages,work], timeout=5, text=True)
                print(work, order, pages, block, policy, row.strip(), sep=',', file=f)

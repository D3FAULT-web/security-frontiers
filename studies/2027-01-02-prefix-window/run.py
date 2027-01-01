"""Deterministic synthetic workloads. Run only on disposable databases."""
import csv
import itertools
import os
import platform
import random
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from receiver import POLICIES, connect, deliver, step, total

CASES = ['d0','d31','d32','d33','d63','d95','reverse','hole']
CLOCK = [0, 1, 302]
CODES = {'apply':'A','defer':'D','seen':'S','stale':'X'}


def order(case):
    ids = list(range(2, 97))
    if case == 'reverse':
        return ids[::-1]+[1]
    if case != 'hole':
        ids.insert(int(case[1:]), 1)
    return ids


def blocks():
    rng = random.Random(270102)
    for i in range(7):
        for p in rng.sample(POLICIES, 4):
            yield i, p


def traces(root):
    for p in POLICIES:
        for case in CASES:
            db = connect(root/(p+case), p)
            for t in CLOCK:
                ids = order(case)
                if t == 302:
                    ids.sort()
                decisions, effects = [], []
                for s in ids:
                    before = total(db)
                    decisions.append(CODES[deliver(db, s, t)])
                    effects.append(str(total(db)-before))
                yield p, case, t, ''.join(decisions), ''.join(effects), total(db)
            db.close()


def exits(root):
    for p in POLICIES:
        for name, expected in [('before',72),('after',73),('split',71)]:
            if name == 'split' and p != 'exact':
                continue
            path = root/(p+name)
            connect(path, p).close()
            pid = os.fork()
            if not pid:
                deliver(connect(path, p), 1, 0, name)
                os._exit(1)
            code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
            if code != expected:
                raise RuntimeError(code)
            db = connect(path, p)
            old = total(db)
            status = deliver(db, 1, 1)
            yield p, name, code, old, status, total(db), db.execute('PRAGMA integrity_check').fetchone()[0]
            db.close()


def finite():
    for p in ('prefix','trailing'):
        for word in itertools.product(range(1,6), repeat=6):
            a = b = 0
            done = set()
            repeats = 0
            for s in word + (1,2,3,4,5):
                code, a, b = step(p, a, b, s, 3)
                if code == 'apply':
                    repeats += int(s in done)
                    done.add(s)
            yield p, ''.join(map(str,word)), repeats, 5-len(done)


def timing(root):
    for i,p in blocks():
        path = root/(p+str(i))
        db = connect(path, p)
        start = time.perf_counter_ns()
        for s in range(1,2049):
            deliver(db, s, 0)
        elapsed = time.perf_counter_ns()-start
        rows = 1
        if p in ('ttl','exact'):
            rows += db.execute('SELECT count(*) FROM receipt').fetchone()[0]
        count = total(db)
        db.close()
        yield i,p,elapsed,path.stat().st_size,rows,count


def measure(out):
    out.mkdir(exist_ok=False)
    (out/'runtime.txt').write_text(
        f'{platform.system()} {platform.machine()}\nCPython {platform.python_version()}\n'
        f'SQLite {sqlite3.sqlite_version}\n{sqlite3.connect(":memory:").execute("select sqlite_source_id()").fetchone()[0]}\n')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, headers, rows in [
            ('traces','policy case second response delta total',traces(root)),
            ('exits','policy fault exit reopened retry final integrity',exits(root)),
            ('finite','policy word duplicates missing',finite()),
            ('timing','block policy ns bytes rows total',timing(root))]:
            with (out/(name+'.csv')).open('w', newline='') as f:
                w = csv.writer(f, lineterminator='\n')
                w.writerow(headers.split())
                w.writerows(rows)


if __name__ == '__main__':
    measure(Path(sys.argv[1]))
    from pack import pack
    pack(Path(sys.argv[1]))

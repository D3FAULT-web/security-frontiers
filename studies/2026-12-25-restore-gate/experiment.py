"""Run offline against disposable SQLite snapshots. No external inputs."""
import csv
import itertools
import random
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from time import perf_counter_ns as clock

ARMS = ('replay', 'view', 'gate')
FIELDS = 'rows percent seed fault arm high received released decision_ns first_ns eight_ns routed_bad routed_lost direct_bad direct_lost'.split()


def fixture(db, n, events):
    db.executescript("""
        PRAGMA journal_mode=DELETE;
        PRAGMA synchronous=FULL;
        CREATE TABLE records(id INTEGER PRIMARY KEY, payload BLOB NOT NULL);
        CREATE TABLE log(seq INTEGER PRIMARY KEY, id INTEGER UNIQUE NOT NULL);
    """)
    with db:
        db.executemany('INSERT INTO records VALUES (?,zeroblob(96))',
                       ((i,) for i in range(n)))
        db.executemany('INSERT INTO log VALUES (?,?)', events)


def release(db, arm, high, interrupt=False):
    if arm not in ARMS:
        raise ValueError(arm)
    with db:
        db.execute('BEGIN IMMEDIATE')
        if arm != 'replay':
            observed = db.execute('SELECT count(*),min(seq),max(seq) FROM log').fetchone()
            expected = (high, 1, high) if high else (0, None, None)
            if high is None or observed != expected:
                db.rollback()
                return False
        if arm == 'view':
            db.execute('CREATE VIEW visible AS SELECT id,payload FROM records '
                       'WHERE id NOT IN (SELECT id FROM log)')
        else:
            db.execute('DELETE FROM records WHERE id IN (SELECT id FROM log)')
        if interrupt:
            raise InterruptedError
    return True


def trial(db, arm, high, allowed):
    start = clock()
    ok = release(db, arm, high)
    decision = clock() - start
    if not ok:
        return [0, decision] + [''] * 6
    query = 'SELECT id FROM visible' if arm == 'view' else 'SELECT id FROM records'
    start = clock()
    scans = [db.execute(query).fetchall()]
    first = clock() - start
    for _ in range(7):
        scans.append(db.execute(query).fetchall())
    eight = clock() - start
    routed = {i for i, in scans[0]}
    assert all({i for i, in s} == routed for s in scans)
    direct = {i for i, in db.execute('SELECT id FROM records')}
    return [1, decision, first, eight, len(routed - allowed), len(allowed - routed),
            len(direct - allowed), len(allowed - direct)]


def runs(folder):
    source, target = folder / 'snapshot', folder / 'restored'
    cells = list(itertools.product((2000, 20000), (0, 1, 50), range(2500, 2512)))
    order = random.Random(1729)
    order.shuffle(cells)
    for n, pct, seed in cells:
        k = n * pct // 100
        deleted = random.Random(seed).sample(range(n), k)
        allowed = set(range(n)).difference(deleted)
        full = list(enumerate(deleted, 1))
        cases = [('complete', full, k)]
        if k:
            cases += [('tail', full[:-1], k), ('gap', full[:k//2] + full[k//2+1:], k),
                      ('stale', full[:-1], k-1)]
        for fault, events, high in cases:
            source.unlink(missing_ok=True)
            with closing(sqlite3.connect(source)) as db:
                fixture(db, n, events)
            for arm in order.sample(ARMS, 3):
                shutil.copyfile(source, target)
                with closing(sqlite3.connect(target)) as db:
                    db.execute('PRAGMA synchronous=FULL')
                    result = trial(db, arm, high, allowed)
                yield [n, pct, seed, fault, arm, high, len(events), *result]


class Controls(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        fixture(self.db, 5, [(1, 2), (2, 4)])

    def test_interrupt(self):
        with self.assertRaises(InterruptedError):
            release(self.db, 'gate', 2, True)
        self.assertEqual(self.db.execute('SELECT count(*) FROM records').fetchone()[0], 5)
        self.assertTrue(release(self.db, 'gate', 2))
        self.assertEqual(sorted(self.db.execute('SELECT id FROM records')), [(0,), (1,), (3,)])

    def test_duplicate(self):
        for row in [(2, 3), (3, 2)]:
            with self.assertRaises(sqlite3.IntegrityError):
                self.db.execute('INSERT INTO log VALUES (?,?)', row)
            self.db.rollback()

    def test_missing_checkpoint(self):
        self.assertFalse(release(self.db, 'gate', None))

    def test_empty(self):
        with self.db:
            self.db.execute('DELETE FROM log')
        self.assertEqual(trial(self.db, 'gate', 0, set(range(5)))[4:], [0]*4)

    def test_shifted(self):
        with self.db:
            self.db.execute('UPDATE log SET seq=3 WHERE seq=1')
        self.assertFalse(release(self.db, 'gate', 2))

    def test_stale_checkpoint(self):
        self.assertEqual(trial(self.db, 'gate', 2, {0, 1})[4:], [1, 0, 1, 0])


if __name__ == '__main__':
    import sys
    import analysis
    if not __debug__:
        raise RuntimeError('Assertions required')
    if not unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls)).wasSuccessful():
        sys.exit(1)
    out = Path('rerun')
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, (out / 'raw.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(runs(Path(tmp)))
    print(sys.version, sqlite3.sqlite_version)
    analysis.report(out)

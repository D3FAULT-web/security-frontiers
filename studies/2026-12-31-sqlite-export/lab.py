"""Offline paired SQLite release experiment. Synthetic fixtures only."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import csv
import json
import platform
import sqlite3
import sys

METHODS = ('compact', 'refresh', 'stream', 'attach')
WORLDS = dict(base=0, repeat=0, small=8, bulk=4096, spike=0)
INDEX = 'CREATE INDEX lookup ON events(tenant,id)'
SELECT = 'SELECT id,tenant,body FROM {}events WHERE tenant=? ORDER BY id'
MARK = 'EXCLUDED_SYNTHETIC'
SEED = 311226


def connection(path):
    db = sqlite3.connect(path, uri=True)
    db.execute('PRAGMA page_size=4096')
    db.execute('PRAGMA secure_delete=ON')
    db.execute('PRAGMA synchronous=FULL')
    return db


def ddl(auto):
    key = ' AUTOINCREMENT' if auto else ''
    return f'CREATE TABLE events(id INTEGER PRIMARY KEY{key}, tenant INTEGER NOT NULL, body TEXT)'


def approved(n):
    return [(i, 1, f'public-{i:08d}' + 'x'*64) for i in range(1, n+1)]


def fixture(path, auto, stats, n, world):
    with closing(connection(path)) as db, db:
        assert db.execute('PRAGMA journal_mode').fetchone()[0] == 'delete'
        db.execute(ddl(auto))
        db.execute(INDEX)
        db.executemany('INSERT INTO events VALUES(?,?,?)', approved(n))
        db.executemany('INSERT INTO events VALUES(?,?,?)',
                       ((n+i+1, 2, MARK+'y'*61) for i in range(WORLDS[world])))
        if world == 'spike':
            db.execute('INSERT INTO events VALUES(1000000,2,?)', (MARK,))
            db.execute('DELETE FROM events WHERE tenant=2')
        if stats:
            db.execute('ANALYZE')


def export(src, out, auto, method):
    """Only use with an immutable lab input and a fresh private destination."""
    if out.exists() or method not in METHODS:
        raise ValueError('invalid export request')
    uri = src.resolve().as_uri() + '?mode=ro'
    if method in ('compact', 'refresh'):
        with closing(connection(uri)) as source, closing(connection(':memory:')) as stage:
            source.backup(stage)
            with stage:
                stage.execute('DELETE FROM events WHERE tenant<>?', (1,))
                if method == 'refresh':
                    stage.execute('ANALYZE')
            stage.execute('VACUUM INTO ?', (str(out),))
    else:
        with closing(connection(out)) as dest, dest:
            if method == 'attach':
                dest.execute('ATTACH DATABASE ? AS src', (uri,))
            dest.execute('BEGIN')
            dest.execute(ddl(auto))
            if method == 'attach':
                dest.execute('INSERT INTO main.events ' + SELECT.format('src.'), (1,))
            else:
                with closing(connection(uri)) as source:
                    dest.executemany('INSERT INTO events VALUES(?,?,?)',
                                     source.execute(SELECT.format(''), (1,)))
            dest.execute(INDEX)


def audit(path, n):
    data = path.read_bytes()
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True)) as db:
        tables = {r[0] for r in db.execute('SELECT name FROM sqlite_schema')}
        rows = db.execute('SELECT * FROM events ORDER BY id').fetchall()
        idx = [r[2] for r in db.execute('PRAGMA index_info(lookup)')]
        ok = (rows == approved(n) and idx == ['tenant', 'id']
              and db.execute('PRAGMA integrity_check').fetchall() == [('ok',)])
        query = "SELECT seq FROM sqlite_sequence WHERE name='events'"
        seq = db.execute(query).fetchone()[0] if 'sqlite_sequence' in tables else -1
        stat = db.execute("SELECT stat FROM sqlite_stat1 WHERE idx='lookup'").fetchone()[0] if 'sqlite_stat1' in tables else ''
    marker = MARK.encode() in data
    return dict(valid=int(ok and not marker), marker=int(marker), seq=seq, stat=stat,
                size=len(data), digest=sha256(data).hexdigest()), data


def measure(root):
    rng = Random(SEED)
    for n in (128, 8192):
        for auto in (0, 1):
            for stats in (0, 1):
                for block in range(8):
                    trials = []
                    files = {}
                    for world in rng.sample(list(WORLDS), len(WORLDS)):
                        src = root / 'source.db'
                        fixture(src, auto, stats, n, world)
                        for method in rng.sample(METHODS, len(METHODS)):
                            out = root / 'result.db'
                            start = perf_counter_ns()
                            export(src, out, auto, method)
                            ns = perf_counter_ns() - start
                            fields, files[method, world] = audit(out, n)
                            trials.append(dict(n=n, auto=auto, stats=stats, block=block,
                                               world=world, method=method, ns=ns, **fields))
                            out.unlink()
                        src.unlink()
                    for row in trials:
                        m = row['method']
                        row['diff'] = int(files[m,row['world']] != files[m,'base'])
                        yield row


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)
    with closing(connection(':memory:')) as db:
        env = dict(python=platform.python_version(), os=platform.system(),
                   arch=platform.machine(), sqlite=sqlite3.sqlite_version, seed=SEED,
                   source=db.execute('SELECT sqlite_source_id()').fetchone()[0],
                   options=[x[0] for x in db.execute('PRAGMA compile_options')])
    (folder/'env.json').write_text(json.dumps(env, indent=2)+'\n')
    with TemporaryDirectory() as tmp, (folder/'raw.csv').open('x', newline='') as f:
        for i, row in enumerate(measure(Path(tmp))):
            if not i:
                writer = csv.DictWriter(f, row.keys(), lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)

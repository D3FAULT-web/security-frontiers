"""Local synthetic CPython logging experiment. No network or external inputs."""
import contextlib
import csv
import inspect
import io
import itertools
import json
import logging
from logging.handlers import QueueHandler
import platform
from pathlib import Path
from queue import Queue
import random
import sys
import time

ARMS = ('sink', 'prepare', 'filter', 'count_prepare', 'count_filter', 'source')
KNOWN = ('READ', 'WRITE', 'DENY')
ROUTES = KNOWN + ('EXPORT',)
PLACES = ('clean', 'text', 'argument', 'extra', 'exception')
MARK = 'fixture-' + '7319-private'
GRID = (ARMS, PLACES, ROUTES, range(2), range(2), range(3))
N = 400


def code(route):
    return route if type(route) is str and route in KNOWN else 'UNKNOWN'


def safe(route):
    value = code(route)
    event = logging.LogRecord('audit', logging.INFO, '', 0, value, (), None)
    event.route = value
    return event


def project(record):
    return safe(getattr(record, 'route', None))


class Prepared(QueueHandler):
    def prepare(self, record):
        return super().prepare(project(record))


class Counter:
    drops = 0

    def handleError(self, record):
        # Counts all emit failures. Never render the original record.
        self.drops += 1


class CountPrepared(Counter, Prepared):
    pass


class Counted(Counter, QueueHandler):
    pass


def handler(arm, q):
    cls = dict(sink=QueueHandler, prepare=Prepared, filter=QueueHandler,
               count_prepare=CountPrepared, count_filter=Counted, source=Counted)[arm]
    h = cls(q)
    if arm.endswith('filter'):
        h.addFilter(project)
    return h


def event(arm, place, route):
    if arm == 'source':
        return safe(route)
    msg, args, exc = 'routine', (), None
    if place == 'text':
        msg = MARK
    elif place == 'argument':
        msg, args = 'item %s', (MARK,)
    elif place == 'exception':
        try:
            raise ValueError(MARK)
        except ValueError:
            exc = sys.exc_info()
    r = logging.LogRecord('service', logging.INFO, '', 0, msg, args, exc)
    r.route = route
    if place == 'extra':
        r.context = {'note': MARK}
    return r


def probe(arm, place, route, full, diag, rep):
    q = Queue(1)
    h = handler(arm, q)
    if full:
        q.put_nowait(None)
    old = logging.raiseExceptions
    try:
        logging.raiseExceptions = bool(diag)
        with contextlib.redirect_stderr(io.StringIO()) as stream:
            h.handle(event(arm, place, route))
        err = stream.getvalue()
        item = q.get_nowait()
        out = code(item.route) if item else ''
        return [arm, place, route, full, diag, rep, int(item is not None),
                getattr(h, 'drops', 0), int(MARK in repr(vars(item)) if item else False),
                int(MARK in err), int(MARK in out), int(bool(err)), out]
    finally:
        h.close()
        logging.raiseExceptions = old


def batch(arm, full):
    q = Queue(1)
    if full:
        q.put_nowait(None)
    h = handler(arm, q)
    start = time.perf_counter_ns()
    for _ in range(N):
        h.handle(event(arm, 'argument', 'READ'))
        if not full:
            code(q.get_nowait().route)
    elapsed = time.perf_counter_ns() - start
    h.close()
    return elapsed


def run(folder):
    assert sys.implementation.name == 'cpython' and sys.version_info[:2] == (3, 12)
    # Record behavior predicates, never stack traces or host paths.
    src = inspect.getsource(QueueHandler.emit)
    meta = dict(runtime=platform.python_version(), os=platform.system(),
                arch=platform.machine(), clock='perf_counter_ns', synthetic=True,
                prepared_enqueue='self.enqueue(self.prepare(record))' in src,
                original_on_error='self.handleError(record)' in src)
    (folder/'env.json').write_text(json.dumps(meta, indent=2)+'\n')
    with (folder/'raw.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('arm place route full diag rep accepted counted queued stderr sink diagnostic output'.split())
        for args in itertools.product(*GRID):
            w.writerow(probe(*args))
    rng = random.Random(2718)
    old = logging.raiseExceptions
    try:
        logging.raiseExceptions = False
        with (folder/'time.csv').open('w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['block','arm','full','n','ns'])
            for block in range(-1, 21):
                pairs = list(itertools.product(ARMS, range(2)))
                rng.shuffle(pairs)
                for arm, full in pairs:
                    ns = batch(arm, full)
                    if block >= 0:
                        w.writerow([block, arm, full, N, ns])
    finally:
        logging.raiseExceptions = old


if __name__ == '__main__':
    run(Path(sys.argv[1]))

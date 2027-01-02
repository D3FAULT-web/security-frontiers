"""Synthetic asyncio dispatch study. No external services."""
import asyncio
import contextvars as cv
import csv
import itertools
import platform
import random
import sys
import time
from pathlib import Path

trace, principal, plugin, locale = [cv.ContextVar(k, default=None)
                                     for k in ('trace', 'principal', 'plugin', 'locale')]
ORIGINAL = False
POLICIES = ('default', 'scrub', 'explicit', 'task_only', 'shared', 'pair')
ENV = ('clean', 'known', 'plugin', 'write', 'combined')
OUT = ('ok', 'error', 'cancel')
WHEN = ('early_A', 'early_B', 'late_B')


def project(ticket, language=None):
    ctx = cv.Context()
    ctx.run(trace.set, ticket)
    if language is not None:
        ctx.run(locale.set, language)
    return ctx


def context(policy, ticket, first=None):
    if policy == 'default' or (policy == 'task_only' and first is not None):
        return None
    if policy == 'explicit':
        return cv.Context()
    if policy == 'scrub':
        ctx = cv.copy_context()
        ctx.run(principal.set, None)
        return ctx
    if policy == 'shared' and first is not None:
        return first
    return project(ticket, 'en' if policy == 'extended' else None)


def observe(argument):
    return (principal.get(), plugin.get(), argument if argument is not None else trace.get(),
            locale.get())


async def job(policy, env, outcome, when, i):
    ticket = 'A-' + str(i)
    argument = ticket if policy == 'explicit' else None
    loop = asyncio.get_running_loop()
    entered, receipt = loop.create_future(), loop.create_future()

    async def worker(arg):
        entered.set_result(observe(arg))
        if env in ('write', 'combined'):
            principal.set('worker')
        if outcome == 'cancel':
            await loop.create_future()
        await asyncio.sleep(0)
        if outcome == 'error':
            raise ValueError('synthetic')

    def done(future, arg=argument):
        receipt.set_result(observe(arg))

    def bind(owner):
        values = [owner + '-' + str(i),
                  owner if env in ('known', 'plugin', 'combined') else None,
                  owner if env in ('plugin', 'combined') else None,
                  'en' if owner == 'A' else 'fr']
        return [(v, v.set(x)) for v, x in zip((trace, principal, plugin, locale), values)]

    def clear(tokens):
        for var, token in reversed(tokens):
            var.reset(token)

    def register():
        tokens = bind(when[-1])
        try:
            target = context(policy, ticket, first)
            if target is None and not ORIGINAL:
                task.add_done_callback(done)
            else:
                task.add_done_callback(done, context=target)
        finally:
            clear(tokens)

    tokens = bind('A')
    try:
        first = context(policy, ticket)
        task = asyncio.create_task(worker(argument), context=first)
    finally:
        clear(tokens)
    if when != 'late_B':
        register()
    start = await entered
    if outcome == 'cancel':
        task.cancel()
    try:
        await task
        actual = 'ok'
    except asyncio.CancelledError:
        actual = 'cancel'
    except ValueError as exc:
        if str(exc) != 'synthetic':
            raise
        actual = 'error'
    assert actual == outcome
    if when == 'late_B':
        register()
    finish = await receipt
    assert observe(None) == (None,) * 4
    # Store origins and exact equality bits only, never identifiers.
    def encode(row):
        p, extra, t, lang = row
        return (p or '-') + (extra or '-') + str(int(t == ticket)) + str(int(lang == 'en'))
    return encode(start), encode(finish)


async def batch(*args):
    return await asyncio.gather(*(job(*args, i) for i in range(32)))


async def measure(path):
    path.mkdir(parents=True, exist_ok=True)
    (path / 'runtime.txt').write_text(' '.join((platform.python_implementation(),
        platform.python_version(), platform.system(), platform.release(), platform.machine())) + '\n')
    with (path / 'edges.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['policy', 'environment', 'outcome', 'registration', 'work', 'completion'])
        for cell in itertools.product(POLICIES, ENV, OUT, WHEN):
            rows = await batch(*cell)
            w.writerow([*cell, *(' '.join(col) for col in zip(*rows))])
    rng = random.Random(103)
    with (path / 'time.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['block', 'order', 'policy', 'jobs', 'elapsed_ns'])
        args = ('combined', 'ok', 'early_A')
        for policy in POLICIES:
            await batch(policy, *args)
        for b in range(25):
            for j, policy in enumerate(rng.sample(POLICIES, len(POLICIES))):
                start = time.perf_counter_ns()
                for _ in range(16):
                    await batch(policy, *args)
                elapsed = time.perf_counter_ns() - start
                w.writerow([b, j, policy, 512, elapsed])


if __name__ == '__main__':
    ORIGINAL = sys.argv[2:] == ["original"]
    asyncio.run(measure(Path(sys.argv[1])))

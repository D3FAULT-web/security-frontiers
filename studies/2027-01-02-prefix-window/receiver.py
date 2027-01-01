"""One trusted stream per file. A defer response requires durable redelivery."""
import os
import sqlite3

POLICIES = ('exact', 'ttl', 'trailing', 'prefix')


def step(policy, anchor, bits, seq, width):
    if not (1 <= width <= 62 and 1 <= seq < 2**63):
        raise ValueError('invalid window or sequence')
    if policy == 'prefix':
        offset = seq - anchor - 1
        if offset < 0:
            return 'seen', anchor, bits
        if offset >= width:
            return 'defer', anchor, bits
        if bits & (1 << offset):
            return 'seen', anchor, bits
        bits |= 1 << offset
        while bits & 1:
            anchor += 1
            bits >>= 1
        return 'apply', anchor, bits
    if policy != 'trailing':
        raise ValueError(policy)
    if seq > anchor:
        shift = min(width, seq - anchor)
        bits = (bits << shift) & ((1 << width) - 1)
        anchor = seq
    age = anchor - seq
    if age >= width:
        return 'stale', anchor, bits
    if bits & (1 << age):
        return 'seen', anchor, bits
    return 'apply', anchor, bits | (1 << age)


def connect(path, policy):
    if policy not in POLICIES:
        raise ValueError(policy)
    db = sqlite3.connect(path, isolation_level=None)
    db.execute('PRAGMA page_size=4096')
    if db.execute('PRAGMA journal_mode=DELETE').fetchone()[0] != 'delete':
        raise RuntimeError('file journal required')
    db.execute('PRAGMA synchronous=FULL')
    if db.execute('PRAGMA synchronous').fetchone()[0] != 2:
        raise RuntimeError('FULL required')
    db.execute('CREATE TABLE IF NOT EXISTS state(k INTEGER PRIMARY KEY CHECK(k=1),'
               'policy TEXT, total INTEGER, anchor INTEGER, bits INTEGER)')
    db.execute('INSERT OR IGNORE INTO state VALUES(1,?,0,0,0)', (policy,))
    if db.execute('SELECT policy FROM state').fetchone()[0] != policy:
        db.close()
        raise ValueError('cannot switch policy in place')
    if policy in ('exact', 'ttl'):
        db.execute('CREATE TABLE IF NOT EXISTS receipt(id INTEGER PRIMARY KEY, t INTEGER)')
    return db


def total(db):
    return db.execute('SELECT total FROM state').fetchone()[0]


def deliver(db, seq, now, fault=None):
    if type(seq) is not int or not 1 <= seq < 2**63:
        raise ValueError(seq)
    db.execute('BEGIN IMMEDIATE')
    try:
        policy, a, b = db.execute('SELECT policy,anchor,bits FROM state').fetchone()
        if fault == 'split':
            # Deliberately incorrect positive control, confined to disposable data.
            db.execute('UPDATE state SET total=total+1')
            db.commit()
            os._exit(71)
        if policy in ('exact', 'ttl'):
            if policy == 'ttl':
                db.execute('DELETE FROM receipt WHERE t<=?', (now-300,))
            changed = db.execute('INSERT OR IGNORE INTO receipt VALUES(?,?)',
                                 (seq, now)).rowcount
            status = 'apply' if changed else 'seen'
        else:
            status, a, b = step(policy, a, b, seq, 32)
        if status == 'apply':
            db.execute('UPDATE state SET total=total+1, anchor=?, bits=?', (a, b))
        if fault == 'before':
            os._exit(72)
        db.commit()
        if fault == 'after':
            os._exit(73)
        return status
    except BaseException:
        db.rollback()
        raise

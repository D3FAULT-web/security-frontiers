"""Offline handoff experiment. Only the harness generates file paths and faults."""
import csv
import fcntl
import hashlib
import os
import platform
import random
import tempfile
import time
import zlib
from pathlib import Path

METHODS = ('pin', 'reader', 'private', 'copy', 'sealed')
SIZES = (4096, 1048576)
READERS = (1, 2, 4, 8, 16)
EVENTS = ('clean', 'identical', 'replace', 'overwrite', 'write', 'shrink', 'grow', 'bad')
# Linux x86-64 UAPI constants for Python builds lacking the symbolic names.
ADD = getattr(fcntl, 'F_ADD_SEALS', 1033)
GET = getattr(fcntl, 'F_GET_SEALS', 1034)
MASK = 0x000f  # SEAL, SHRINK, GROW, WRITE


def stage(data, freeze=True):
    fd = os.memfd_create('fixture', os.MFD_ALLOW_SEALING | os.MFD_CLOEXEC)
    try:
        if os.write(fd, data) != len(data):
            raise OSError('incomplete staging')
        if freeze:
            fcntl.fcntl(fd, ADD, MASK)
            if fcntl.fcntl(fd, GET) & MASK != MASK:
                raise OSError('missing seal')
        return fd
    except BaseException:
        os.close(fd)
        raise


def disturb(path, staged, event, good):
    n = len(good)
    if event in ('identical', 'replace'):
        tmp = path.with_suffix('.next')
        tmp.write_bytes(good if event == 'identical' else b'B' * n)
        tmp.replace(path)
    elif event == 'overwrite':
        with path.open('r+b') as f:
            f.write(b'B')
    elif event in ('write', 'grow', 'shrink'):
        if staged is None:
            return 'na'
        try:
            if event == 'write':
                assert_write = os.pwrite(staged, b'B', 0)
                if assert_write != 1:
                    raise OSError('short fault write')
            else:
                os.ftruncate(staged, n + (1 if event == 'grow' else -1))
        except PermissionError as exc:
            return f'errno{exc.errno}'
        return 'changed'
    return 'done'


def batch(path, method, count, n, digest, event=None, oracle=None):
    if method not in METHODS or not 0 < n <= max(SIZES):
        raise ValueError('outside experiment')
    src = os.open(path, os.O_RDONLY)
    staged = None
    wrong = denied = checksum = 0
    outcome = 'none'
    try:
        if method != 'reader':
            data = os.pread(src, n + 1, 0)
            if method in ('copy', 'sealed'):
                staged = stage(data, method == 'sealed')
                del data
                data = os.pread(staged, n + 1, 0)
            if len(data) != n or hashlib.sha256(data).digest() != digest:
                return 'reject', 0, count, 0
            if method == 'private':
                frozen = data
            del data
        if event:
            outcome = disturb(path, staged, event, oracle)
        for _ in range(count):
            buf = frozen if method == 'private' else os.pread(
                src if staged is None else staged, n + 1, 0)
            if method == 'reader' and (len(buf) != n or hashlib.sha256(buf).digest() != digest):
                denied += 1
                del buf
                continue
            if oracle is not None:
                wrong += buf != oracle
            checksum = zlib.crc32(buf, checksum)
            del buf
        return outcome, wrong, denied, checksum
    finally:
        if staged is not None:
            os.close(staged)
        os.close(src)


def measure(out):
    out.mkdir(exist_ok=True)
    rng = random.Random(2912)
    (out/'runtime.txt').write_text(' '.join((platform.system(), platform.release(),
        platform.machine(), platform.python_implementation(), platform.python_version(),
        'zlib', zlib.ZLIB_RUNTIME_VERSION)) + '\n')
    with tempfile.TemporaryDirectory() as tmp, (out/'faults.csv').open('w') as f, (out/'times.csv').open('w') as t:
        path = Path(tmp)/'artifact'
        faults, times = (csv.writer(fp, lineterminator='\n') for fp in (f, t))
        faults.writerow(['size', 'readers', 'event', 'method', 'operation', 'wrong', 'denied'])
        times.writerow(['size', 'readers', 'block', 'order', *METHODS])
        for n in SIZES:
            good = b'A' * n
            digest = hashlib.sha256(good).digest()
            for count in READERS:
                for event in EVENTS:
                    for method in METHODS:
                        path.write_bytes(b'B' * n if event == 'bad' else good)
                        result = batch(path, method, count, n, digest, event, good)
                        faults.writerow([n, count, event, method, *result[:3]])
                path.write_bytes(good)
                expected = 0
                for _ in range(count):
                    expected = zlib.crc32(good, expected)
                for block in range(-2, 31):
                    order = rng.sample(range(len(METHODS)), len(METHODS))
                    duration = {}
                    for i in order:
                        start = time.perf_counter_ns()
                        result = batch(path, METHODS[i], count, n, digest)
                        duration[i] = time.perf_counter_ns() - start
                        if result[1:] != (0, 0, expected):
                            raise ValueError('clean trial failed')
                    if block >= 0:
                        times.writerow([n, count, block, ''.join(map(str, order)),
                                        *(duration[i] for i in range(len(METHODS)))])


if __name__ == '__main__':
    import sys
    measure(Path(sys.argv[1]))

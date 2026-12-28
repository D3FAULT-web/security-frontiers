import hashlib
import mmap
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import analyze
import lab


class Tests(unittest.TestCase):
    def test_child(self):
        fd = lab.stage(b'fixed')
        try:
            subprocess.run([sys.executable, '-I', '-c', """
import errno, os, sys
fd = int(sys.argv[1])
assert os.pread(fd, 8, 0) == b'fixed'
for change in (lambda: os.pwrite(fd,b'x',0), lambda: os.ftruncate(fd,0), lambda: os.ftruncate(fd,6)):
    try:
        change()
    except OSError as error:
        assert error.errno == errno.EPERM
    else:
        raise RuntimeError('mutation succeeded')
assert os.pread(fd, 8, 0) == b'fixed'
""", str(fd)], pass_fds=(fd,), check=True)
        finally:
            os.close(fd)

    def test_mapping(self):
        fd = lab.stage(b'fixed')
        try:
            with self.assertRaises(PermissionError):
                mmap.mmap(fd, 5, access=mmap.ACCESS_WRITE)
        finally:
            os.close(fd)

    def test_missing_seals(self):
        with patch.object(lab.fcntl, 'fcntl', return_value=0):
            with self.assertRaises(OSError):
                lab.stage(b'fixed')

    def test_bad_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'file'
            for data in (b'', b'A'*9):
                p.write_bytes(data)
                for m in lab.METHODS:
                    self.assertEqual(lab.batch(p, m, 2, 8, hashlib.sha256(b'A'*8).digest())[2], 2)

    def test_transition_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'file'
            for m in lab.METHODS:
                for e in lab.EVENTS:
                    p.write_bytes(b'fail' if e == 'bad' else b'good')
                    op, w, d, _ = lab.batch(p, m, 3, 4, hashlib.sha256(b'good').digest(), e, b'good')
                    staged = e in ('write', 'grow', 'shrink')
                    self.assertEqual(w, 3 * ((staged and m == 'copy') or (m == 'pin' and e == 'overwrite')))
                    self.assertEqual(d, 3 * (e == 'bad' or (m == 'reader' and e == 'overwrite')))
                    if staged and m == 'sealed':
                        self.assertEqual(op, 'errno1')

    def test_injected_failure(self):
        rows = analyze.records(Path('results/faults.csv'))
        next(r for r in rows if r['method'] == 'sealed')['wrong'] = '1'
        self.assertEqual(analyze.assess(rows)[0], 'REJECT')

    def test_missing_observation(self):
        with self.assertRaises(ValueError):
            analyze.assess(analyze.records(Path('results/faults.csv'))[:-1])


if __name__ == '__main__':
    unittest.main(verbosity=2)

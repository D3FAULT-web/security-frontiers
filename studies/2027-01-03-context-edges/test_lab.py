import asyncio
import itertools
import tempfile
import unittest
from pathlib import Path
import lab
import analyze


class Contracts(unittest.IsolatedAsyncioTestCase):
    async def test_negative(self):
        for p in lab.POLICIES:
            for edge in await lab.job(p, 'clean', 'ok', 'early_A', 0):
                self.assertTrue(edge.startswith('--1'))

    async def test_worker_write(self):
        for p in ('pair', 'shared'):
            a, b = await lab.job(p, 'write', 'error', 'early_A', 1)
            self.assertEqual(a, '--10')
            self.assertEqual(b, 'worker-10' if p == 'shared' else '--10')

    async def test_registration(self):
        for r in ('early_B', 'late_B'):
            self.assertEqual(await lab.job('task_only', 'combined', 'cancel', r, 2),
                             ('--10', 'BB00'))

    async def test_scrub(self):
        self.assertEqual(await lab.job('scrub', 'plugin', 'ok', 'early_A', 3),
                         ('-A11', '-A11'))

    async def test_extension(self):
        for cell in itertools.product(lab.ENV, lab.OUT, lab.WHEN):
            self.assertEqual(await lab.job('extended', *cell, 4), ('--11', '--11'))

    async def test_trace_only(self):
        for p in ('pair', 'explicit'):
            for cell in itertools.product(lab.ENV, lab.OUT, lab.WHEN):
                self.assertEqual(await lab.job(p, *cell, 5), ('--10', '--10'))

    def test_gate(self):
        for args, expected in [((1,32,0,0,1),'REJECT'), ((0,15,0,0,1),'REJECT'),
                               ((0,32,0,4,6),'INCONCLUSIVE'), ((0,32,0,6,7),'REJECT'),
                               ((0,16,1,1,5),'CONDITIONAL'), ((0,16,0,1,5),'ADOPT')]:
            self.assertEqual(analyze.decision(*args), expected)

    def test_invalid_record(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'edges.csv').write_text('header\npair,clean,ok,early_A,1*--11,1*--11\n')
            with self.assertRaises(AssertionError):
                analyze.compute(Path(d))


if __name__ == '__main__':
    unittest.main()

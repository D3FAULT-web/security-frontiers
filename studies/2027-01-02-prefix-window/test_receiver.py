import tempfile
import unittest
from pathlib import Path
from receiver import connect, deliver, step, total
from run import order


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/'db'

    def open(self, p='prefix'):
        db = connect(self.path,p)
        self.addCleanup(db.close)
        return db

    def test_prefix_gap(self):
        db = self.open()
        for i in range(2,33):
            self.assertEqual(deliver(db,i,0),'apply')
        self.assertEqual(deliver(db,33,0),'defer')
        self.assertEqual(deliver(db,1,1),'apply')
        self.assertEqual(deliver(db,33,2),'apply')
        self.assertEqual(deliver(db,2,999),'seen')
        self.assertEqual(total(db),33)

    def test_boundary(self):
        for d in (31,32,33):
            a = b = 0
            for i in range(2,d+2):
                _,a,b = step('trailing',a,b,i,32)
            self.assertEqual(step('trailing',a,b,1,32)[0],'apply' if d==31 else 'stale')

    def test_expiry(self):
        db = self.open('ttl')
        self.assertEqual([deliver(db,1,t) for t in [0,299,300]],['apply','seen','apply'])

    def test_restart_sparse(self):
        db = self.open()
        deliver(db,3,0)
        db.close()
        self.assertEqual(deliver(self.open(),3,80),'seen')

    def test_policy_change(self):
        self.open().close()
        with self.assertRaises(ValueError):
            self.open('exact')

    def test_domains(self):
        db = self.open()
        for i in [True,0,-1,2**63,'7']:
            with self.assertRaises(ValueError):
                deliver(db,i,0)
        self.assertEqual(deliver(db,2**63-1,1),'defer')

    def test_sweep(self):
        for w in (1,2,3,8,32,62):
            for d in range(96):
                a = b = 0
                done = set()
                for i in order('d'+str(d))+list(range(1,97)):
                    status,a,b = step('prefix',a,b,i,w)
                    if status=='apply':
                        self.assertNotIn(i,done)
                        done.add(i)
                    self.assertEqual(done,set(range(1,a+1)) | {
                        a+1+j for j in range(w) if b & (1<<j)})
                self.assertEqual((a,b),(96,0))

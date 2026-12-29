import subprocess
import sys
import unittest

probe = sys.argv.pop()

class Mechanism(unittest.TestCase):
    def test_setup_denied(self):
        r = subprocess.run([probe,'invalid','early','1','full'], capture_output=True, timeout=5)
        self.assertEqual((r.returncode,r.stdout),(42,b''))

    def test_reject_bad_size(self):
        self.assertEqual(subprocess.call([probe,'wipe','late','-1','full'], timeout=5),2)

    def test_boundaries(self):
        for mode, early, entry in [('wipe',0,0), ('omit',-1,0), ('drop',4096,0),
                                   ('clear',4096,0), ('plain',4096,4096), ('undo',4096,4096)]:
            for order in ('early','late'):
                with self.subTest(mode=mode, order=order):
                    row = subprocess.check_output([probe,mode,order,'1','full'], text=True, timeout=5)
                    self.assertEqual(list(map(int,row.split(',')[:5])),
                                     [early if order=='early' else entry,entry,1,1,0])

if __name__ == '__main__':
    unittest.main()

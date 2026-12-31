import logging
from queue import Queue
import unittest
from lab import ARMS, MARK, code, event, handler, probe
from recovery import sequence


class Tests(unittest.TestCase):
    def test_placement(self):
        for place in ('text','argument','extra','exception'):
            for arm in ARMS:
                with self.subTest(arm=arm,place=place):
                    self.assertEqual(probe(arm,place,'READ',1,1,0)[9],
                                     arm in ('prepare','sink') and place in ('text','argument'))

    def test_no_mutation(self):
        q = Queue(1)
        h = handler('count_filter',q)
        r = event('filter','argument','WRITE')
        h.handle(r)
        self.assertIn(MARK,r.getMessage())
        self.assertNotIn(MARK,repr(vars(q.get_nowait())))
        h.close()

    def test_drift(self):
        for route in ([],None,42,'EXPORT','read'):
            self.assertEqual(code(route),'UNKNOWN')

    def test_suppression(self):
        self.assertEqual(probe('prepare','text','DENY',1,0,0)[6:12],[0]*6)

    def test_control(self):
        for arm in ARMS:
            self.assertEqual(probe(arm,'clean','READ',0,1,0)[8:11],[0]*3)

    def test_recovery(self):
        for a in ARMS:
            self.assertEqual(sequence(a),[a,1,'READ',int(a.startswith('count') or a=='source')])

    def test_logger_integration(self):
        q = Queue(1)
        h = handler('count_filter',q)
        logger = logging.Logger('fixture')
        logger.addHandler(h)
        for _ in range(2):
            logger.warning('item %s',MARK,extra={'route':'DENY'})
        self.assertEqual(h.drops,1)
        self.assertEqual(q.get_nowait().getMessage(),'DENY')
        h.close()

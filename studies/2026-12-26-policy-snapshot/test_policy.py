import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from experiment import stage, trial, publish, read_part


class Controls(unittest.TestCase):
    def check_case(self, case, mode, load="single", k=1):
        with TemporaryDirectory() as d:
            root = Path(d)
            stage(root, case, 2)
            return trial(root, case, 2, k, load, mode)

    def test_before_start(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            stage(root, "revoke", 1)
            publish(root, 1)
            self.assertEqual(read_part(root, "a0", None), [1, []])

    def test_quiet(self):
        for mode in ("live", "pin", "retry"):
            self.assertEqual(self.check_case("permit", mode, "quiet", 0)["permits"], 2)

    def test_between_pairs(self):
        self.assertEqual(self.check_case("deny", "live", k=2)["permits"], 0)

    def test_cross_pair(self):
        self.assertEqual(self.check_case("deny", "live")["permits"], 1)

    def test_held(self):
        self.assertEqual(self.check_case("deny", "pin")["generations"], "0000")

    def test_cleanup(self):
        self.assertEqual(self.check_case("permit", "pin", "purge")["status"], "missing")

    def test_bounded(self):
        self.assertEqual(self.check_case("permit", "retry", "double")["status"], "exhausted")

    def test_fresh(self):
        self.assertEqual(self.check_case("revoke", "retry")["permits"], 0)

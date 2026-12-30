import unittest
from lab import TemporaryDirectory, Path, fixture, audit, export, connection, closing, METHODS


class Release(unittest.TestCase):
    def setUp(self):
        area = TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.src = Path(area.name)/'src'
        self.out = Path(area.name)/'out'
        fixture(self.src, 1, 1, 128, 'spike')

    def test_read_only_limit(self):
        original = self.src.read_bytes()
        for method in METHODS:
            export(self.src, self.out, 1, method)
            self.assertEqual(audit(self.out, 128)[0]['valid'], 1)
            with closing(connection(self.out)) as db, db:
                new = db.execute("INSERT INTO events(tenant,body) VALUES(1,'next')").lastrowid
                self.assertEqual(new, 129 if method in ('stream','attach') else 1000001)
            self.out.unlink()
        self.assertEqual(original, self.src.read_bytes())

    def test_wrong_output(self):
        export(self.src, self.out, 1, 'attach')
        with closing(connection(self.out)) as db, db:
            db.execute("UPDATE events SET tenant=2 WHERE id=1")
        self.assertFalse(audit(self.out, 128)[0]['valid'])

    def test_missing_index(self):
        export(self.src, self.out, 1, 'attach')
        with closing(connection(self.out)) as db, db:
            db.execute('DROP INDEX lookup')
        self.assertFalse(audit(self.out, 128)[0]['valid'])

    def test_no_overwrite(self):
        with self.assertRaises(ValueError):
            export(self.src, self.src, 1, 'attach')

    def test_stale_count(self):
        fixture(self.out, 0, 1, 128, 'bulk')
        for method, expected in [('compact','4224'), ('refresh','128')]:
            target = self.src.parent / method
            export(self.out, target, 0, method)
            self.assertEqual(audit(target,128)[0]['stat'].split()[0], expected)


if __name__ == '__main__':
    unittest.main()

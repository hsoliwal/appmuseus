import json
import unittest
from pathlib import Path
from project_text import project, MAX_BYTES

class ProjectionTest(unittest.TestCase):
    def setUp(self):
        self.raw = Path(__file__).with_name("fixture.json").read_bytes()
        self.rows = json.loads(self.raw)
    def test_equivalence(self):
        out = project(self.raw, "en")
        self.assertEqual(["fixture-book", "fixture-tea"], [r["id"] for r in json.loads(out)])
        self.assertEqual(out, project(json.dumps(self.rows[::-1]).encode(), "en"))
        self.assertEqual(set(json.loads(out)[0]), {"id", "title", "description"})
    def test_refusals(self):
        for raw, locale in [
            (b"", "en"), (b"x" * (MAX_BYTES+1), "en"), (b"[\xff]", "en"),
            (self.raw, "ca"), (self.raw, "zz"), (b"[]", "en"),
            (self.raw + b"{}", "en"),
            (b'[{"id":"fixture-a","id":"fixture-b","idioma":"en","titol":"x","descripcio":"y"}]', "en"),
            (json.dumps(self.rows * 2).encode(), "en"),
            (json.dumps([dict(self.rows[0], extra="x")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], id="not-fixture")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], titol=" ")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], descripcio="x"*4097)]).encode(), "en"),
            (json.dumps([dict(self.rows[0], descripcio="\x00")]).encode(), "en"),
            (json.dumps([dict(self.rows[0], titol=12)]).encode(), "en"),
            (json.dumps([dict(self.rows[0], titol="\ud800")]).encode(), "en"),
        ]:
            with self.subTest(locale=locale, size=len(raw)), self.assertRaises((ValueError, UnicodeError)):
                project(raw, locale)
if __name__ == "__main__":
    unittest.main(verbosity=2)

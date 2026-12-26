import tempfile
import unittest
from pathlib import Path

from alex import ROOT, catalog, search


class CatalogTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.include = self.root / "include.txt"
        self.include.write_text("review-patch\n")
        self.path = self.root / "skills/review-patch/SKILL.md"
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes((ROOT / "skills/review-patch/SKILL.md").read_bytes())

    def test_ignore_unlisted(self):
        (self.path.parent.parent / "other").mkdir()
        self.assertEqual(list(catalog(self.root)), ["review-patch"])

    def test_invalid_list(self):
        for value in ("../data", "", "review-patch\nreview-patch", "missing"):
            self.include.write_text(value)
            self.assertRaises(ValueError, catalog, self.root)

    def test_link(self):
        self.path.unlink()
        self.path.symlink_to(self.include)
        self.assertRaises(ValueError, catalog, self.root)

    def test_header(self):
        self.path.write_text("# No metadata")
        self.assertRaises(ValueError, catalog, self.root)

    def test_body_change(self):
        before = catalog(self.root)
        with self.path.open("a") as stream:
            stream.write("Check a second boundary.")
        self.assertNotEqual(before, catalog(self.root))

    def test_search(self):
        self.assertEqual(search(catalog(self.root), "PATCH"), ["review-patch"])
        self.assertEqual(search(catalog(self.root), "weather"), [])

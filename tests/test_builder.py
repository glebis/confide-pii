import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from confide_pii_build import sources
from confide_pii_build.__main__ import main
from confide_pii_build.build import build
from confide_pii_build.morphology import normalized
from confide_pii_build.names import extract
from confide_pii_build.tables import SeparateClasses, Table, read_tables
from confide_pii_build import _lexicons


class Builder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.example = {
            "name": "fixture",
            "url": "https://raw.githubusercontent.com/example",
            "sha256": sha256(b"sample").hexdigest(),
        }

    def test_sources(self):
        lock = sources.LOCK
        urls = {r["url"] for r in lock["sources"]}
        self.assertEqual(len(urls), 18)
        self.assertEqual(
            {r["name"] for r in lock["blocked"]},
            {"faker 37.12.0", "carltonnorthern/nicknames"},
        )
        for row in lock["sources"] + lock["blocked"]:
            self.assertRegex(row["sha256"], "^[a-f0-9]{64}$")
            self.assertTrue(row["terms"])
        self.assertTrue(all(r["url"] not in urls for r in lock["blocked"]))
        self.assertTrue(all("vesum" not in u.lower() for u in urls))
        self.assertEqual(set(lock["index"]), set(lock["expected"]) - {"classes"})

    @patch("urllib.request.build_opener")
    def test_integrity_and_cache(self, opener):
        opener.return_value.open.return_value = io.BytesIO(b"sample")
        path = sources.fetch_one(self.root, self.example)
        self.assertEqual(path.read_bytes(), b"sample")
        sources.fetch_one(self.root, self.example)
        self.assertEqual(opener.call_count, 1)
        path.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            sources.fetch_one(self.root, self.example)
        self.assertEqual(opener.call_count, 1)

    @patch("urllib.request.build_opener")
    def test_tamper_leaves_no_input(self, opener):
        opener.return_value.open.return_value = io.BytesIO(b"mismatch")
        with self.assertRaises(ValueError):
            sources.fetch_one(self.root, self.example)
        self.assertFalse(list(self.root.iterdir()))

    def test_bad_origin(self):
        for kwargs in [
            {"url": "http://www.mozilla.org/"},
            {"url": "https://example.invalid/"},
            {"name": "../escape"},
        ]:
            with self.assertRaises(ValueError):
                sources.fetch_one(self.root, {**self.example, **kwargs})
        with self.assertRaises(ValueError):
            sources.Direct().redirect_request(
                None, None, None, None, None, "https://example.invalid/"
            )

    def test_no_partial_build(self):
        with self.assertRaises(ValueError):
            build(self.root, self.root / "new")
        self.assertFalse(list(self.root.iterdir()))
        with self.assertRaises(ValueError):
            build(self.root, self.root)

    def test_release_disabled(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["release-check"]), 2)
            self.assertEqual(main(["check-scanner", str(self.root / "missing")]), 1)
        self.assertIn("Release blocked", err.getvalue())

    def test_names(self):
        row = {
            "name": "Té-st",
            "short_forms": ["Té", "Té"],
            "international_forms": ["TÉST"],
        }
        self.assertEqual(
            json.loads(extract([row, row])),
            {"spellings": ["tést"], "aliases": [["tést", "té"]]},
        )

    def test_morphology(self):
        rows = b"word\twords\tN;PL\nword\twords\tN;PL\n"
        self.assertEqual(
            list(normalized("eng", rows)), list(normalized("eng", rows.splitlines()[0]))
        )
        self.assertEqual(len(list(normalized("eng", rows))), 1)

    def test_split(self):
        # One two-character path per alphabet with a distinct terminal flag.
        def tiny(alphabet, n):
            data = [n << 6, 1, 2 << 26, 1, (1 << 26) | 1]
            return Table(b"".join(x.to_bytes(4, "little") for x in data), alphabet, 3)

        t = SeparateClasses(tiny("ab", 4), tiny("аб", 8))
        self.assertEqual(
            [t.get(k) for k in ("ab", "аб", "aб", "", "abx")], [4, 8, 0, 0, 0]
        )

    def test_context_cache(self):
        from contextvars import ContextVar

        ctx = ContextVar("readings", default=None)
        table = Table(bytes(4), "ab", 0, ctx)
        token = ctx.set({})
        try:
            self.assertEqual(table.get("ab"), 0)
            self.assertEqual(ctx.get(), {(table, "ab"): 0})
            ctx.set({n: 0 for n in range(4096)})
            table.get("ba")
            self.assertEqual(len(ctx.get()), 4096)
        finally:
            ctx.reset(token)
        self.assertIsNone(ctx.get())
        self.assertEqual(table.get("ab"), 0)

    def test_packer(self):
        with patch.object(_lexicons, "RAW", self.root):
            form = [("xy", 2), ("xy", 4), ("xyz", 8)]
            a = _lexicons.write_table("test", form, "xyz")
            b = _lexicons.write_table("test", reversed(form), "xyz")
            self.assertEqual(a, b)
            self.assertEqual(a["forms"], 2)
            self.assertEqual((self.root / "test.tsv").read_text(), "xy\t6\nxyz\t8\n")

    def test_loader_rejects_corrupt_array(self):
        key, meta = next(iter(sources.LOCK["index"].items()))
        root = self.root / meta["group"]
        root.mkdir()
        (root / (key + ".bin")).write_bytes(b"invalid")
        with self.assertRaises(ValueError):
            read_tables(self.root)

"""Offline fictional tests for the wide-only contract and integrity checks."""

import hashlib
import inspect
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from confide_pii_build.integrity import checked
from confide_pii_build.notice import WARNING
from confide_pii_wide import Review


class Preview(TestCase):
    def test_no_narrow_switch(self):
        for fn in (Review.spans, Review.draft):
            self.assertEqual(list(inspect.signature(fn).parameters), ["self", "text"])
        for evidence in ("6119/6480", "404/6480", "28/30", "29/30", "nickname"):
            self.assertIn(evidence, WARNING)

    def test_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "proof"
            pins = {"proof": [3, hashlib.sha256(b"yes").hexdigest()]}
            with patch("confide_pii_build.integrity.PINS", pins):
                with self.assertRaises(ValueError):
                    checked(folder)
                path.write_bytes(b"yes")
                self.assertEqual(checked(folder, True), {"proof": b"yes"})
                path.write_bytes(b"bad")
                with self.assertRaises(ValueError):
                    checked(folder)

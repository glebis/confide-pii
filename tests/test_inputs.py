"""Small fictional input cases. No upstream data or network access required."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from confide_pii_build import inputs, sources


class LocalPreparation(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)

    def test_stopword_projection(self):
        data = dict(en=["A-B", "ab", "..."], ru=["Ёж", "еж"], uk=["Їж!", "їж"])
        self.assertEqual(
            inputs.stopwords(json.dumps(data)), dict(en=["ab"], ru=["еж"], uk=["їж"])
        )

    def test_static_person_fields_only(self):
        wheel = self.folder / "example.whl"
        with ZipFile(wheel, "w") as z:
            z.writestr("mimesis/__init__.py", "raise RuntimeError()")
            z.writestr("mimesis-18.0.0.dist-info/LICENSE", "sample notice")
            z.writestr(
                "mimesis/datasets/en/person.json",
                json.dumps(
                    {
                        "names": {"a": ["Øra", "Ora", "Q"]},
                        "surnames": ["Ora"],
                        "ignored": ["Other"],
                    }
                ),
            )
            z.writestr(
                "mimesis/datasets/xx/person.json", json.dumps({"names": ["Ёж", "Aж"]})
            )
        data, notice = inputs.provider_data(wheel)
        self.assertEqual(notice, b"sample notice")
        self.assertEqual(
            data, dict(given=["ora", "øra"], family=["ora"], flags={"ora": 3, "еж": 1})
        )

    def test_rank_ties_and_layout(self):
        book = self.folder / "example.xlsx"
        with ZipFile(book, "w") as z:
            z.writestr(
                "xl/sharedStrings.xml",
                "<sst><si><t>AX</t></si><si><t>BRIX</t></si><si><t>CROX</t></si></sst>",
            )
            z.writestr(
                "xl/worksheets/sheet1.xml",
                "".join(
                    f'<c r="A{i+4}" t="s"><v>{i}</v></c><c r="B{i+4}"><v>{rank}</v></c>'
                    for i, rank in enumerate([1, 1, 3])
                ),
            )
        self.assertEqual(
            inputs.census_column(book, 3, 1), (["brix", "crox"], ["ax", "brix"])
        )
        with self.assertRaises(ValueError):
            inputs.census_column(book, 4, 1)

    @patch.object(inputs, "derive", return_value=[("stopwords/LICENSE", b"tamper")])
    def test_notice_mismatch(self, derive):
        with self.assertRaises(ValueError):
            inputs.write_inputs(self.folder, self.folder, sources.LOCK["local_outputs"])

    @patch.object(sources, "fetch_one")
    @patch("builtins.print")
    def test_excluded_sources_never_requested(self, _print, get):
        sources.fetch(self.folder / "cache")
        self.assertEqual(
            [call.args[1]["url"] for call in get.call_args_list],
            [item["url"] for item in sources.LOCK["sources"]],
        )

"""Small fictional checks for scorer semantics, independent of detector behavior."""

import unittest

from evaluate import measure, split_labels


class Metrics(unittest.TestCase):
    def test_offsets_and_repeat(self):
        text, gold = split_labels("Ей, [Люся]! [Люся]?")
        self.assertEqual([text[a:b] for a, b, _ in gold], ["Люся", "Люся"])
        result = measure(text, gold, [(4, 8, "PERSON", "test")])
        self.assertEqual(
            (result["protected"], result["covered"], result["miss"]), (0, 1, 1)
        )

    def test_inexact_coverage_and_type(self):
        text, gold = split_labels("[Mi Lu]!")
        result = measure(
            text, gold, [(0, 2, "PERSON", "test"), (3, 6, "OTHER", "test")]
        )
        self.assertEqual(
            (result["protected"], result["exact"], result["extra"]), (1, 0, 1)
        )

    def test_partial(self):
        text, gold = split_labels("[Jo] called.")
        result = measure(text, gold, [(0, 1, "PERSON", "test")])
        self.assertEqual(
            (result["protected"], result["partial"], result["visible"]), (0, 1, 1)
        )

    def test_control(self):
        result = measure(
            "A pen", [], [(0, 1, "PERSON", "test"), (2, 5, "PERSON", "test")]
        )
        self.assertEqual(
            (result["controls"], result["alerts"], result["extra_neg"]), (1, 1, 4)
        )


if __name__ == "__main__":
    unittest.main()

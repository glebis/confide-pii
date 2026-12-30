"""Read immutable little-endian arrays without executing generated Python."""

from array import array
from bisect import bisect_right
from pathlib import Path
import hashlib
import sys

from .sources import LOCK


class Table:
    def __init__(self, payload, alphabet, head, readings=None):
        self.readings = readings
        values = array("I")
        if values.itemsize != 4:
            raise ValueError("32-bit unsigned ints required")
        values.frombytes(payload)
        if sys.byteorder != "little":
            values.byteswap()
        self.data = memoryview(values).toreadonly()
        self.alphabet = {c: i << 26 for i, c in enumerate(alphabet, 1)}
        self.start = head

    def get(self, word):
        if not 2 <= len(word) <= 40:
            return 0
        cache = self.readings.get() if self.readings is not None else None
        if cache is None:
            return self._lookup(word)
        key = self, word
        if key in cache:
            return cache[key]
        result = self._lookup(word)
        if len(cache) < 4096:
            cache[key] = result
        return result

    def _lookup(self, word):
        pos = self.start
        for letter in word:
            code = self.alphabet.get(letter)
            if code is None:
                return 0
            end = pos + 1 + (self.data[pos] & 63)
            i = bisect_right(self.data, code - 1, pos + 1, end)
            if i == end or self.data[i] >> 26 != code >> 26:
                return 0
            pos = self.data[i] & 0x3FFFFFF
        return self.data[pos] >> 6


class SeparateClasses:
    """The two historical alphabets are disjoint."""

    def __init__(self, en, uk):
        self.en, self.uk = en, uk

    def get(self, word):
        return (self.en if word.isascii() else self.uk).get(word)


def read_tables(folder, readings=None):
    tables = {}
    for name, meta in LOCK["index"].items():
        path = Path(folder) / meta["group"] / (name + ".bin")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != LOCK["expected"][name]:
            raise ValueError(f"Corrupt dictionary {name}")
        tables[name] = Table(data, meta["alphabet"], meta["head"], readings)
    tables["classes"] = SeparateClasses(tables["classes_en"], tables["classes_uk"])
    return tables

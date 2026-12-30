"""Select noun classes from a verified WordNet archive without retaining glosses."""

import json
import re
import zipfile
from functools import lru_cache

# Root noun offsets are build parameters for WordNet 3.0 only.
ROOTS = {
    "NX_TINT": (4956594, 14984973),
    "NX_CLOTH": (3051540,),
    "NX_INSTRUMENT": (3800933,),
    "NX_GARDEN": (17222, 11669335),
    "NX_MENU": (21265, 7555863, 7809096, 7881800, 13134947),
    "NX_FAUNA": (15388,),
    "NX_QUALITY": (26192, 4723816, 4847298, 4847482),
    "NX_TIME": (15113229,),
    "NX_TERRAIN": (8574314, 8578706, 9225146, 9287968, 9366317, 2913152),
    "NX_OBJECT": (21939,),
    "NX_TEXT": (6349220, 2870092, 6410904, 7037465),
    "CX_MINERAL": (14662574, 14699752, 14625458, 14696793, 14586769, 13371489),
    "CX_TIMBER": (15098161, 13103136),
    "CX_AIR": (11425580, 11524662),
    "CX_BIRD": (1503061,),
    "CX_MEASURE": (13583724,),
}


def records(z, pos):
    for line in z.open("wordnet/data." + pos):
        if not line[:1].isdigit():
            continue
        fields = line.partition(b"|")[0].decode("ascii").split()
        end = 4 + 2 * int(fields[3], 16)
        links = [
            int(fields[i + 1])
            for i in range(end + 1, end + 1 + 4 * int(fields[end]), 4)
            if fields[i] in ("@", "@i") and fields[i + 2] == "n"
        ]
        yield int(fields[0]), fields[4:end:2], links


def categories(path):
    with zipfile.ZipFile(path) as z:
        entries = {i: (words, links) for i, words, links in records(z, "noun")}

    @lru_cache(None)
    def ancestry(i):
        return {i}.union(*(ancestry(parent) for parent in entries[i][1]))

    groups = {}
    for key, heads in ROOTS.items():
        groups[key] = sorted(
            {
                w
                for i, (words, _) in entries.items()
                if not ancestry(i).isdisjoint(heads)
                for w in words
                if re.fullmatch("[a-z]{3,24}", w)
            }
        )
    groups["DR_EN_MWE"] = compounds(path)
    ancestry.cache_clear()
    return json.dumps(groups, sort_keys=True, separators=(",", ":")).encode("ascii")


def compounds(path):
    """Keep only two-part nouns with exclusively concrete readings."""
    concrete = {5, 6, 8, 13, 17, 19, 20, 21, 23, 27}
    months = set(
        "January February March April May June July August September October November December".split()
    )
    nouns = {}
    with zipfile.ZipFile(path) as z:
        for line in z.open("wordnet/data.noun"):
            if not line[:1].isdigit():
                continue
            fields = line.partition(b"|")[0].decode("ascii").split()
            for word in fields[4 : 4 + 2 * int(fields[3], 16) : 2]:
                if re.fullmatch("[a-zA-Z]{2,18}_[a-zA-Z]{2,18}", word):
                    first, last = word.split("_")
                    ok = last.islower() and (first.islower() or first in months)
                    nouns.setdefault(word.lower(), set()).add(
                        int(fields[1]) if ok else -1
                    )
    return sorted(k for k, v in nouns.items() if v <= concrete)

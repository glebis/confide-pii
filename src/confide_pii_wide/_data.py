"""Construct in-memory views from verified bytes. Never import from the data folder."""

from collections import defaultdict
import json

from confide_pii_build.integrity import checked
from confide_pii_build.tables import Table, SeparateClasses


class _Flags(dict):
    def get(self, word, default=0):
        return super().get(word, default)


def pages(blob):
    rows = blob.split(b"\n")
    entries = tuple(
        (rows[i].split(b" ")[0].decode(), b"\n".join(rows[i : i + 256]))
        for i in range(0, len(rows), 256)
    )
    return tuple(key for key, _ in entries), entries


class Bundle:
    def __init__(self, folder):
        self.raw = checked(folder, retain=True)
        self.words = {
            "FUNCTION_" + lang.upper(): frozenset(words)
            for lang, words in self.json("stopwords/sets.json").items()
        }
        self.words.update(
            {
                name: frozenset(words)
                for name, words in self.json("wordnet/categories.json").items()
            }
        )
        self.morphology = tuple(
            pages(self.raw["unimorph/" + lang + ".txt"])
            for lang in ("rus", "ukr", "eng")
        )

    def json(self, name):
        return json.loads(self.raw[name])

    def tables(self, cache):
        entries = {}
        for name, row in self.json("sources.json")["index"].items():
            payload = self.raw[row["group"] + "/" + name + ".bin"]
            entries[name] = Table(payload, row["alphabet"], row["head"], cache)
        entries["classes"] = SeparateClasses(
            entries["classes_en"], entries["classes_uk"]
        )
        return entries

    def names(self, local_forms):
        names = self.json("mimesis/spellings.json")
        census = self.json("census/spellings.json")
        short = self.json("nen/aliases.json")
        pat = frozenset(self.json("mimesis/patronymics.json"))
        given = frozenset(names["given"]) | frozenset(census["given"])
        family = frozenset(names["family"]) | frozenset(census["family"])
        pairs = defaultdict(set)
        for a, b in short["aliases"]:
            pairs[a].add(b)
        extra = (
            frozenset(
                census["extra"]
                + short["spellings"]
                + [s for pair in short["aliases"] for s in pair]
            )
            - given
        )
        links = (
            "\n"
            + "\n".join(" ".join([a] + sorted(pairs[a])) for a in sorted(pairs))
            + "\n"
        )
        first = given | extra | frozenset(local_forms.split())
        flags = _Flags()
        for field, omit, bit in (("first", first, 1), ("last", family, 2)):
            for word in census[field]:
                if word not in omit:
                    flags[word] = flags.get(word) | bit
        if tuple(map(len, (given, extra, family, pat, names["flags"], flags))) != (
            6708,
            20553,
            48420,
            1300,
            50783,
            143107,
        ):
            raise ValueError("Inconsistent wide preview data")
        return given, extra, family, pat, links, _Flags(names["flags"]), flags

"""Independent CC BY 4.0 input. No name records or demographics are retained."""

import json
import re
import unicodedata


def clean(value):
    value = unicodedata.normalize("NFKC", value).casefold().replace("ё", "е")
    value = re.sub("['’ʼ-]", "", value)
    return value if re.fullmatch("[a-zа-яіїєґà-öø-ÿā-ž]{2,40}", value) else ""


def extract(rows):
    spellings, links = set(), set()
    for row in rows:
        name = clean(row["name"])
        if not name:
            continue
        spellings.add(name)
        for alias in row["short_forms"] + row["international_forms"]:
            other = clean(alias)
            if other and other != name:
                links.add((name, other))
    return json.dumps(
        {"spellings": sorted(spellings), "aliases": sorted(links)},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")

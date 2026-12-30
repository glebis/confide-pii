"""Local, spelling-only derivations. Source archives are never imported."""

import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from .names import clean
from .sources import verify

INPUT_GROUPS = ("stopwords", "mimesis", "census")
WORKBOOKS = (
    ("Names2020_FirstNames_Sex.xlsx", 53615, 18000),
    ("Names2020_LastNames_RaceHispanic.xlsx", 156621, 45000),
)


def canonical(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")


def stopwords(raw):
    words = json.loads(raw)
    result = {}
    for lang in ("en", "ru", "uk"):
        items = {
            re.sub("[^a-zа-яёіїєґ]", "", w.lower()).replace("ё", "е")
            for w in words[lang]
        }
        result[lang] = sorted(items - {""})
    return result


def fold(value):
    name = unicodedata.normalize("NFC", value).strip().casefold()
    if not name.isalpha() or not 2 <= len(name) <= 28:
        return ""
    if re.fullmatch("[а-яёіїєґ]+", name):
        return name.replace("ё", "е")
    if not all("LATIN" in unicodedata.name(c, "") for c in name):
        return ""
    name = name.translate(
        str.maketrans(
            {
                "ł": "l",
                "ø": "o",
                "đ": "d",
                "ı": "i",
                "æ": "ae",
                "œ": "oe",
                "ð": "d",
                "þ": "th",
            }
        )
    )
    name = "".join(
        c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c)
    )
    return name if name.isascii() and name.isalpha() and len(name) >= 2 else ""


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in (value.values() if isinstance(value, dict) else value):
            yield from strings(item)


def provider_data(wheel):
    core = {"given": set(), "family": set()}
    flags = {}
    with ZipFile(wheel) as z:
        for member in sorted(z.namelist()):
            match = re.fullmatch("mimesis/datasets/([^/]+)/person[.]json", member)
            if not match:
                continue
            data = json.loads(z.read(member))
            for field, bucket, bit in [
                ("names", "given", 1),
                ("surnames", "family", 2),
            ]:
                for value in strings(data.get(field)):
                    form = fold(value)
                    if form:
                        flags[form] = flags.get(form, 0) | bit
                    if match[1] in {"en", "en-gb", "ru", "uk"} and clean(value):
                        core[bucket].add(clean(value))
        license_text = z.read("mimesis-18.0.0.dist-info/LICENSE")
    return {
        "given": sorted(core["given"]),
        "family": sorted(core["family"]),
        "flags": flags,
    }, license_text


def census_column(path, count, cutoff):
    """Read only the first two cells of each row in the pinned single-sheet layout."""
    with ZipFile(path) as z:
        values = [
            "".join(el.itertext())
            for el in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        sheet = z.read("xl/worksheets/sheet1.xml")
    # The pin fixes cell ordering and string indexes. Require contiguous row numbers.
    rows = re.finditer(
        rb'<c r="A(\d+)"[^>]*><v>(\d+)</v></c><c r="B\1"[^>]*><v>(\d+)</v>', sheet
    )
    eligible = set()
    ranked = []
    n = 0
    for match in rows:
        row, idx, rank = map(int, match.groups())
        if row < 4:
            continue
        if row != n + 4:
            raise ValueError("Unexpected Census worksheet layout")
        n += 1
        spelling = values[idx].lower()
        if re.fullmatch("[a-z]{3,40}", spelling):
            eligible.add(spelling)
        if row <= 60004 and rank <= cutoff:
            ranked.append(spelling)
    if n != count:
        raise ValueError("Unexpected Census row count")
    return sorted(eligible), ranked


def census(raw):
    (first, selected), (last, family) = [
        census_column(raw / f, n, cutoff) for f, n, cutoff in WORKBOOKS
    ]

    def normalized(items):
        return sorted({clean(v) for v in items} - {""})

    return {
        "first": first,
        "last": last,
        "given": normalized(selected[:3000]),
        "extra": normalized(selected),
        "family": normalized(family),
    }


def derive(raw):
    yield "stopwords/sets.json", canonical(
        stopwords((raw / "stopwords-iso.json").read_bytes())
    )
    yield "stopwords/LICENSE", (raw / "stopwords-LICENSE").read_bytes()
    yield "stopwords/CREDITS.md", (raw / "stopwords-CREDITS.md").read_bytes()
    data, license_text = provider_data(raw / "mimesis.whl")
    yield "mimesis/spellings.json", canonical(data)
    yield "mimesis/LICENSE", license_text
    yield "census/spellings.json", canonical(census(raw))


def write_inputs(raw, stage, expected):
    for group in INPUT_GROUPS:
        (stage / group).mkdir()
    written = set()
    for name, blob in derive(raw):
        path = stage / name
        path.write_bytes(blob)
        verify(path, expected[name])
        written.add(name)
    if written != set(expected):
        raise ValueError("Incomplete local inputs")

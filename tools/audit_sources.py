"""Offline audit of separately held upstream originals. Emit only aggregate evidence.

Run from the repository with the builder installed. This script does not fetch
inputs, import provider code, export dictionary contents or assemble a scanner.
"""

import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from confide_pii_build.inputs import fold, strings, stopwords, census_column, WORKBOOKS
from confide_pii_build.names import clean, extract
from confide_pii_build.sources import LOCK, verify

PINS = {
    "en": "ccc8898188850d8fb019d5f69c14a6635c3bd115",
    "ru": "e1779aae6fb351669a978d41e51939a57e7ef2a6",
    "uk": "83b24b92ff9f8af0bbad349522c783f9d5a28b88",
}


def literals(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        yield node.value
    elif isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        for value in node.elts:
            yield from literals(value)
    elif isinstance(node, ast.Dict):
        for value in node.keys:
            yield from literals(value)
    elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "OrderedDict":
        for value in node.args:
            yield from literals(value)


def fields(member, blob):
    if member.endswith(".json"):
        data = json.loads(blob)
        for key, flag in (("names", 1), ("surnames", 2)):
            for value in strings(data.get(key)):
                yield value, flag
        return
    for node in ast.walk(ast.parse(blob)):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        for field in (node.targets if isinstance(node, ast.Assign) else [node.target]):
            match = re.fullmatch(
                r"(first|last)_(?:romanized_)?names(?:_(?:female|male|nonbinary|common))?",
                getattr(field, "id", ""),
            )
            if match:
                for item in literals(node.value):
                    yield item, 1 if match[1] == "first" else 2


def core_counts(blob):
    """Core provider path uses separate field selection and less aggressive folding."""
    buckets = {key: set() for key in ("first", "last", "middle")}
    for node in ast.walk(ast.parse(blob)):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        target = node.target if isinstance(node, ast.AnnAssign) else node.targets[0]
        label = getattr(target, "id", "")
        if not label.startswith(("first_names", "last_names", "middle_names")):
            continue
        v = node.value
        if isinstance(v, (ast.List, ast.Tuple)):
            values = ast.literal_eval(v)
        elif (
            isinstance(v, ast.Call)
            and getattr(v.func, "id", "") == "OrderedDict"
            and v.args
            and isinstance(v.args[0], (ast.List, ast.Tuple))
        ):
            values = [item[0] for item in ast.literal_eval(v.args[0])]
        else:
            continue
        buckets[label.split("_")[0]].update(clean(item) for item in values)
    return {k: len(v - {""}) for k, v in buckets.items()}


def provider_report(faker, mimesis):
    groups = {}
    rows = {}
    for archive in [faker, mimesis]:
        with ZipFile(archive) as z:
            for name in sorted(z.namelist()):
                if not re.fullmatch(
                    "faker/providers/person/[^/]+/__init__.py|mimesis/datasets/[^/]+/person[.]json",
                    name,
                ):
                    continue
                data = z.read(name)
                bits = [
                    (key, flag)
                    for word, flag in fields(name, data)
                    if (key := fold(word))
                ]
                groups[name] = set(bits)
                refs = [
                    i
                    for i, t in enumerate(data.decode().splitlines(), 1)
                    if re.search(r"https?://|\w+[.]wikipedia[.]org/", t)
                ]
                rows[name] = dict(
                    sha256=hashlib.sha256(data).hexdigest(),
                    rows=len(bits),
                    distinct=len(groups[name]),
                    url_lines=refs,
                )

                if name.startswith("faker/") and name.split("/")[3] in {
                    "en_GB",
                    "en_IE",
                    "en_IN",
                    "en_US",
                    "ru_RU",
                    "uk_UA",
                }:
                    rows[name]["core"] = core_counts(data)

    def loss(selected):
        other = set().union(*(v for k, v in groups.items() if k not in selected))
        missing = set().union(*(groups[k] for k in selected)) - other
        return [len(missing), len({k for k, b in missing})]

    for k, r in rows.items():
        r["exclusive"] = loss({k})[0]
    losses = {}
    for code in ("en_NG ig_NG sw", "de_LU", "en_KE", "all"):
        losses[code] = loss(
            {
                n
                for n in groups
                if n.startswith("faker/")
                and (code == "all" or n.split("/")[3] in code.split())
            }
        )
    return rows, losses


def raw_alignment(data, tree):
    checks = {}
    for lang, pin in PINS.items():
        repo = tree / ("stopwords-" + lang)
        words = json.loads((repo / ("stopwords-" + lang + ".json")).read_bytes())
        if words != data[lang]:
            raise ValueError("Language release differs from the aggregate")
        files = {}
        for file in sorted((repo / "raw").glob("*.txt")):
            content = file.read_bytes()
            seen = set(words) & {
                w.strip().lower()
                for w in content.decode("utf-8-sig", errors="replace").splitlines()
            }
            files[file.name] = (seen, hashlib.sha256(content).hexdigest())
        if set(words) != set().union(*(v for v, h in files.values())):
            raise ValueError("Incomplete raw coverage")
        checks[lang] = {
            k: dict(
                matches=len(v),
                exclusive=len(
                    v - set().union(*(t for a, (t, _) in files.items() if a != k))
                ),
                sha256=h,
            )
            for k, (v, h) in files.items()
        }
    return checks


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path, help="Verified builder cache")
    cli.add_argument(
        "evidence",
        type=Path,
        help="Separate local folder with the pinned Faker wheel and names.csv",
    )
    cli.add_argument(
        "--trees",
        type=Path,
        help="Optional local stopwords-en, stopwords-ru and stopwords-uk source trees",
    )
    args = cli.parse_args()
    for row in LOCK["sources"]:
        if row["name"] in {
            "mimesis.whl",
            "nen.json",
            "stopwords-iso.json",
            *(n for n, _, _ in WORKBOOKS),
        }:
            verify(args.cache / row["name"], row["sha256"])
    evidence = {
        r["name"]: verify(args.evidence / r["url"].split("/")[-1], r["sha256"])
        for r in LOCK["blocked"]
    }
    providers, loss = provider_report(
        evidence["faker 37.12.0"], args.cache / "mimesis.whl"
    )
    alias = json.loads(extract(json.loads((args.cache / "nen.json").read_bytes())))
    with evidence["carltonnorthern/nicknames"].open(encoding="utf-8", newline="") as f:
        pairs = {
            (a, b)
            for r in csv.DictReader(f)
            if (a := clean(r["name1"])) and (b := clean(r["name2"])) and a != b
        }
    workbooks = {}
    for n, count, limit in WORKBOOKS:
        file = args.cache / n
        eligible, selected = census_column(file, count, limit)
        with ZipFile(file) as z:
            organization = ET.fromstring(z.read("docProps/app.xml")).findtext(
                "{*}Company"
            )
        workbooks[n] = dict(
            company=organization, eligible=len(eligible), selected=len(selected)
        )
    raw = (args.cache / "stopwords-iso.json").read_bytes()
    result = dict(
        providers=providers,
        loss=loss,
        workbooks=workbooks,
        links_added=len(pairs - {tuple(row) for row in alias["aliases"]}),
        stopwords={k: len(v) for k, v in stopwords(raw).items()},
    )
    if args.trees:
        result["raw"] = raw_alignment(json.loads(raw), args.trees)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

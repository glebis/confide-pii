"""Derive the uncompressed UniMorph tables from the plain Wiktionary files."""

import collections, re, unicodedata


def normalize(x):
    return (
        unicodedata.normalize("NFC", x.casefold().replace("\u0301", ""))
        .replace("ё", "е")
        .replace("'", "")
        .replace("’", "")
        .replace("ʼ", "")
        .replace("-", "")
    )


def normalized(lang, data):
    idx = collections.defaultdict(dict)
    pattern = re.compile(r"[a-z]{2,28}" if lang == "eng" else r"[а-яїієґ]{2,32}")
    for row in data.decode().splitlines():
        cols = row.split("\t")
        if len(cols) != 3:
            continue
        lemma, w, t = cols
        if not lemma.islower() or not w.islower():
            continue
        lemma, w = normalize(lemma), normalize(w)
        if not pattern.fullmatch(lemma) or not pattern.fullmatch(w):
            continue
        if (
            w
            in {
                "countable",
                "uncountable",
                "comparable",
                "comparative",
                "plural",
                "singular",
                "invariable",
            }
            and w != lemma
        ):
            continue
        pos, *tags = t.split(";")
        if pos not in ("ADJ", "N", "V", "V.PTCP", "V.CVB"):
            continue
        code = {"ADJ": 1, "N": 2, "V": 4, "V.PTCP": 8, "V.CVB": 8}[pos]
        if "V.PTCP" in tags:
            code = 8
        for i, tag in enumerate(
            (
                "NOM",
                "ACC",
                "GEN",
                "DAT",
                "INS",
                "ESS",
                "VOC",
                "SG",
                "PL",
                "FEM",
                "MASC",
                "NEUT",
                "PST",
                "PRS",
                "FUT",
                "IMP",
                "NFIN",
                "3",
            )
        ):
            if tag in tags:
                code |= 1 << (4 + i)
        if lang == "eng" and (pos in ("N", "ADJ") and len(w) > 15):
            continue
        idx[w][lemma] = idx[w].get(lemma, 0) | code
        if pos == "V":
            idx[lemma][lemma] = idx[lemma].get(lemma, 0) | 4 | (1 << 20)
    items = sorted(idx.items())
    for i in range(0, len(items), 256):
        chunk = items[i : i + 256]
        text = "\n".join(
            " ".join(
                [w]
                + [
                    (lemma if lemma != w else "") + ":" + format(bits, "x")
                    for lemma, bits in sorted(defs.items())
                ]
            )
            for w, defs in chunk
        )
        yield text.encode("utf-8")

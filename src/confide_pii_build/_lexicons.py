"""Deterministic dictionary transformations, executed in an isolated scratch directory."""

import collections, hashlib, itertools, json, re, string, struct, sys, time, zipfile
from array import array
from pathlib import Path

RAW = Path("raw")
R = RAW / "russian"

# Orthographic lexical features. Bits on a word are all the readings
# attested in the dictionary. No frequencies or probabilities are used.
(
    LX_NOUN,
    LX_ANIMATE,
    LX_INANIMATE,
    LX_ADJ,
    LX_VERB,
    LX_ADVERB,
    LX_CLOSED,
    LX_IMPERATIVE,
    LX_INFINITIVE,
    LX_PARTICIPLE,
    LX_MASC,
    LX_FEM,
    LX_NEUT,
    LX_NOM,
    LX_ACC,
    LX_GEN,
    LX_DAT,
    LX_INS,
    LX_LOC,
    LX_VOC,
    LX_PROPER,
    LX_GIVEN,
    LX_FAMILY,
    LX_PATRONYMIC,
    LX_PLURAL,
    LX_SINGULAR,
) = (1 << i for i in range(26))
(
    EW_NOUN,
    EW_PERSON,
    EW_ARTIFACT,
    EW_ANIMAL,
    EW_PLANT,
    EW_FOOD,
    EW_TIME,
    EW_ABSTRACT,
    EW_QUANTITY,
    EW_COMM,
    EW_LOCATION,
    EW_STATE,
    EW_MATERIAL,
    EW_EVENT,
    EW_ACT,
    EW_BODY,
    EW_GROUP,
    EW_ADJ,
    EW_ADVERB,
    EW_VERB,
    EW_SPEAK,
    EW_MOTION,
    EW_TRANSFER,
    EW_PERCEIVE,
    EW_SOCIAL,
    EW_COPULA,
) = (1 << i for i in range(26))
KEYS = "first second third past_male past_female past_neuter plural command transitive gerund short_adjective infinitive given_male given_female name_acc name_gen name_dat name_ins name_loc name_plural family_nom family_gen family_dat family_plural vocative family_ins".split()
(
    P1,
    P2,
    P3,
    VM,
    VF,
    VN,
    PL,
    IMP,
    DIRECT,
    GRND,
    SHORT,
    INF,
    GM,
    GF,
    ACC,
    GEN,
    DAT,
    INS,
    LOC,
    GN,
    FN,
    FG,
    FD,
    FP,
    VOC,
    FI,
) = [1 << i for i in range(len(KEYS))]
ALPHA = "".join(sorted(set("абвгдежзийклмнопрстуфхцчшщъыьэюяґіїє")))
RUS = re.compile(r"[а-я]{2,36}").fullmatch
UKR = re.compile(r"[а-яіїєґ]{2,36}").fullmatch
FLAGS = set("YZ{vPLM]^")


def uk_mask(word, group, replaced, added):
    # Approximate mood, agreement and tense only inside a verb paradigm.
    # A spelling affix is never by itself evidence for a name.
    w = word.removesuffix("ся").removesuffix("сь")
    old = replaced.removesuffix("ся").removesuffix("сь")
    new = added.removesuffix("ся").removesuffix("сь")
    if group in "vP" or new.endswith("ши") and (len(new) > 2 or old in ("ти", "нути")):
        return GRND
    if (
        group in "LM"
        or new.endswith(("й", "іть", "імо", "ім", "йте", "ьте", "ймо"))
        or new == "те"
    ):
        return IMP
    if w.endswith(("ла", "ло", "ли", "в")):
        return (
            VF
            if w.endswith("ла")
            else VN if w.endswith("ло") else PL if w.endswith("ли") else VM
        )
    if w.endswith(("ють", "уть", "ять", "ать", "мо", "те", "тем", "мем", "єм")):
        return PL
    if w.endswith(("у", "ю")):
        return P1
    if w.endswith(("ш", "си")):
        return P2
    if w.endswith(("е", "є", "ить", "їть", "сть")):
        return P3
    if w.endswith("и"):
        return IMP
    return 0


def verbs():
    rules = collections.defaultdict(list)
    for line in (RAW / "uk_UA.aff").read_text().splitlines():
        terms = line.split()
        if len(terms) < 5 or terms[0] != "SFX" or terms[1] not in FLAGS:
            continue
        _, flag, strip, add, end = terms[:5]
        assert "/" not in add
        rules[flag].append(
            (
                "" if strip == "0" else strip,
                "" if add == "0" else add,
                re.compile("(?:" + end + ")$").search,
            )
        )
    for line in (RAW / "uk_UA.dic").read_text().splitlines()[1:]:
        raw, _, flags = line.partition("/")
        if (
            not raw.islower()
            or not raw.endswith(("ти", "тися", "тись"))
            or not set(flags) & FLAGS
        ):
            continue
        stem = raw.replace("'", "")
        if not UKR(stem):
            continue
        yield stem, INF
        for flag in flags:
            for strip, add, accept in rules[flag]:
                if not raw.endswith(strip) or not accept(raw):
                    continue
                w = (raw[: len(raw) - len(strip)] + add).replace("'", "")
                v = uk_mask(w, flag, strip, add)
                if v and UKR(w):
                    yield w, v


def ukrainian():
    valid = re.compile(r"[а-яіїєґ]{2,36}").fullmatch
    rules = collections.defaultdict(list)
    for line in (RAW / "uk_UA.aff").read_text().splitlines():
        terms = line.split()
        if not terms or terms[0] != "SFX" or len(terms) < 5:
            continue
        _, flag, strip, add, end = terms[:5]
        if "/" in add:
            raise ValueError("Unexpected chained suffix")
        rules[flag].append(
            (
                "" if strip == "0" else strip,
                "" if add == "0" else add,
                re.compile("(?:" + end + ")$").search,
            )
        )
    for line in (RAW / "uk_UA.dic").read_text().splitlines()[1:]:
        raw, _, flags = line.partition("/")
        if not raw.istitle() or not valid(raw.lower().replace("'", "")):
            continue
        stem = raw.lower()
        # Separate flags for given-like, family-like and place-like declensions.
        # Keep *all* readings rather than resolving collisions in the dictionary.
        bits = 0
        if (
            "<" in flags
            or "=" in flags
            or flags.startswith("2:%")
            or stem.endswith(("івна", "ович", "ївна", "евич"))
        ):
            bits |= 1
        if (
            flags.startswith("2:")
            or flags in {"D", "Ff" + chr(96), "4a", "5$", "2%", "2%S"}
            or stem.endswith(
                (
                    "енко",
                    "чук",
                    "щук",
                    "юк",
                    "ський",
                    "ська",
                    "цький",
                    "цька",
                    "овський",
                    "ович",
                    "евич",
                    "івна",
                    "ївна",
                )
            )
        ):
            bits |= 2
        if flags in {"&j", "0w7", "3@|", "p", "r", "q", "E!", "2z"} or stem.endswith(
            ("ськ", "щина", "івка", "град", "піль", "бург")
        ):
            bits |= 4
        if not bits:
            continue
        yield stem.replace("'", ""), bits | 64
        for flag in flags:
            for strip, add, accept in rules[flag]:
                if not raw.endswith(strip) or not accept(raw):
                    continue
                value = (raw[: len(raw) - len(strip)] + add).lower().replace("'", "")
                if valid(value):
                    yield value, bits


def english():
    with zipfile.ZipFile(RAW / "wordnet.zip") as z:
        for record in z.open("wordnet/data.noun"):
            if not record[:1].isdigit():
                continue
            data = record.partition(b"|")[0].decode("ascii").split()
            # Proper places, groups or objects, excluding the noun.person class.
            bit = {15: 8, 14: 16, 6: 32}.get(int(data[1]))
            if not bit:
                continue
            for w in data[4 : 4 + 2 * int(data[3], 16) : 2]:
                if re.fullmatch(r"[A-Z][a-z]{2,29}", w):
                    yield w.lower(), bit


def write_table(label, forms, alphabet):
    combined = collections.defaultdict(int)
    for key, bits in forms:
        combined[key] |= bits
    with (RAW / (label + ".tsv")).open("w") as stream:
        for key in sorted(combined):
            stream.write(f"{key}\t{combined[key]:x}\n")
    return pack(label, alphabet)


def rows(name):
    with (RAW / (name + ".tsv")).open() as f:
        for i, chunk in itertools.groupby(f, key=lambda s: s[0]):
            block = {}
            for r in chunk:
                w, x = r.strip().split("\t")
                if len(w) > 1:
                    block[w] = block.get(w, 0) | int(x, 16)
            yield from sorted(block.items())


def pack(name, alph):
    reg = {}
    out = array("I")
    code = {c: i << 26 for i, c in enumerate(alph, 1)}

    def merge(node):
        k = tuple(node)
        if k not in reg:
            reg[k] = len(out)
            assert len(out) < 1 << 26 and node[0] < 1 << 26 and len(node) < 64
            out.append((node[0] << 6) + len(node) - 1)
            out.extend(node[1:])
        return reg[k]

    prev = ""
    path = [[0]]
    n = 0
    bad = 0

    def close(at):
        for j in range(len(prev) - 1, at - 1, -1):
            value = code[prev[j]] | merge(path.pop())
            path[-1].append(value)

    for w, x in rows(name):
        if not all(c in code for c in w):
            bad += 1
            continue
        assert prev < w, (prev, w)
        shared = 0
        for c, d in zip(w, prev):
            if c != d:
                break
            shared += 1
        close(shared)
        for _ in w[shared:]:
            path.append([0])
        path[-1][0] = x
        prev = w
        n += 1
    close(0)
    head = merge(path[0])
    if sys.byteorder != "little":
        out.byteswap()
    data = out.tobytes()
    digest = hashlib.sha256(data).hexdigest()

    fields = dict(alphabet=alph, forms=n, head=head, sha256=digest)
    target = {
        "rus": "opencorpora",
        "conjugation_ru": "opencorpora",
        "ukr": "hunspell",
        "conjugation_uk": "hunspell",
        "classes_uk": "hunspell",
        "eng": "wordnet",
        "classes_en": "wordnet",
    }
    if name in target:
        (Path(target[name]) / (name + ".bin")).write_bytes(data)
    return fields


def ru_mask(t):
    x = set(t.replace(",", " ").split())
    if x & {"Abbr", "Init"}:
        return 0
    if "Name" in x:
        if "plur" in x:
            return GN
        if "nomn" in x:
            return (GM if "masc" in x else 0) | (GF if "femn" in x else 0)
        return sum(
            b
            for k, b in {
                "gent": GEN,
                "gen2": GEN,
                "datv": DAT,
                "ablt": INS,
                "accs": ACC,
                "loct": LOC,
                "voct": VOC,
            }.items()
            if k in x
        )
    if "Surn" in x:
        if "plur" in x:
            return FP
        return sum(
            b
            for k, b in {"nomn": FN, "gent": FG, "datv": FD, "ablt": FI}.items()
            if k in x
        )
    if "ADJS" in x:
        return SHORT
    if not x & {"INFN", "GRND", "VERB"}:
        return 0
    bits = DIRECT if "tran" in x else 0
    if "GRND" in x:
        return bits | GRND
    if "INFN" in x:
        return bits | INF
    if "impr" in x:
        return bits | IMP
    if "indc" not in x:
        return 0
    if "plur" in x:
        return bits | PL
    return bits | sum(
        b
        for k, b in {
            "1per": P1,
            "2per": P2,
            "3per": P3,
            "masc": VM,
            "femn": VF,
            "neut": VN,
        }.items()
        if k in x
    )


def russian():
    tags = [
        ru_mask(t)
        for t in json.loads((R / "gramtab-opencorpora-int.json").read_bytes())
    ]
    slots = []
    with open(R / "paradigms.array", "rb") as f:
        n = struct.unpack("<H", f.read(2))[0]
        for _ in range(n):
            size = struct.unpack("<H", f.read(2))[0]
            a = array("H")
            a.fromfile(f, size)
            if sys.byteorder != "little":
                a.byteswap()
            assert size % 3 == 0
            slots.append([tags[k] for k in a[size // 3 : 2 * size // 3]])
        assert not f.read(1)
    lex = dawg_python.RecordDAWG(">HH").load(str(R / "words.dawg"))
    for letter in "абвгдеёжзийклмнопрстуфхцчшщъыьэюя":
        for word, (p, i) in lex.iteritems(letter):
            v = slots[p][i]
            if not v:
                continue
            w = word.replace("ё", "е")
            if RUS(w):
                yield w, v


def spelling_uk():
    raw = RAW
    groups = collections.defaultdict(list)
    valid = re.compile(r"[а-яіїєґ']{2,40}").fullmatch
    for line in (raw / "uk_UA.aff").read_text().splitlines():
        xs = line.split()
        if not xs:
            continue
        assert xs[0] != "PFX"
        if xs[0] == "SFX" and len(xs) > 4:
            _, flag, strip, add, condition = xs[:5]
            assert "/" not in add
            strip = "" if strip == "0" else strip
            groups[flag].append(
                (
                    strip,
                    "" if add == "0" else add,
                    re.compile("(?:" + condition + ")$").search,
                )
            )
    raws = collections.defaultdict(list)
    for row in (raw / "uk_UA.dic").read_text().splitlines()[1:]:
        w, _, fs = row.partition("/")
        if not valid(w.lower()) or w.isupper() or w[1:] != w[1:].lower():
            continue
        raws[w[0].lower()].append((w, fs))

    def mask(word, base, bits, flag):
        if bits & LX_PROPER:
            return LX_PROPER
        if bits & LX_VERB:
            f = word.removesuffix("ся").removesuffix("сь")
            if f.endswith(("ти", "ть")) and word == base:
                return LX_VERB | LX_INFINITIVE
            if (
                f.endswith(
                    ("й", "йте", "джи", "жи", "жи", "ніть", "аймо", "уйте", "те", "и")
                )
                and word != base
            ):
                bits |= LX_IMPERATIVE
            if f.endswith(("но", "ена", "ено", "ано", "яно", "чи", "вши")):
                bits |= LX_PARTICIPLE
            if f.endswith(("ла", "в", "ло", "ли")):
                bits |= (
                    LX_FEM
                    if f.endswith("ла")
                    else (
                        LX_MASC
                        if f.endswith("в")
                        else LX_NEUT if f.endswith("ло") else LX_PLURAL
                    )
                )
            return bits
        if bits & LX_NOUN:
            if base.endswith(("а", "я", "ість", "ка")) and not base.endswith(
                ("ння", "ття", "жжя")
            ):
                bits |= LX_FEM
            elif base.endswith(("о", "е", "ння", "ття", "жжя")):
                bits |= LX_NEUT
            else:
                bits |= LX_MASC
            if word == base:
                return bits | LX_NOM
            if word.endswith(("ою", "ею", "єю", "ом", "ем", "єм", "ами", "ями", "ю")):
                bits |= LX_INS
            if word.endswith(("и", "ї", "і", "у", "ю", "а", "я", "ів", "ей")):
                bits |= LX_GEN
            if word.endswith(("у", "ю", "а", "я", "ів", "ей")):
                bits |= LX_ACC
            if word.endswith(("ові", "еві", "єві", "ам", "ям", "і", "ї", "у", "ю")):
                bits |= LX_DAT
            if word.endswith(("ові", "еві", "єві", "ах", "ях", "і", "ї", "у", "ю")):
                bits |= LX_LOC
            if word.endswith(("у", "ю", "е", "є", "о")):
                bits |= LX_VOC
            if word.endswith(("ами", "ями", "ів", "ей", "ам", "ям", "ах", "ях")):
                bits |= LX_PLURAL
        if bits & LX_ADJ:
            if word.endswith(("а", "я", "ої", "ьої", "ею", "ою", "ій", "у", "ю")):
                bits |= LX_FEM
            if word.endswith(("ий", "ій", "ого", "ього", "ому", "им", "ім")):
                bits |= LX_MASC
            if word.endswith(("е", "є", "ого", "ому", "ім", "им")):
                bits |= LX_NEUT
            if word.endswith(("і", "ї", "ими", "их", "іх", "ім", "им")):
                bits |= LX_PLURAL
        return bits

    counts = collections.Counter()
    started = time.monotonic()
    n = 0
    with (raw / "ukr.tsv").open("w") as fout:
        for c, lemmas in sorted(raws.items()):
            emitted = {}
            for w, flags in lemmas:
                if w[0].isupper():
                    bits = LX_PROPER
                elif w.endswith(("ти", "тися", "тись")) and (
                    set(flags) & set("YZADO{LPQMN>]*^v(") or not flags
                ):
                    bits = LX_VERB
                elif "l" in flags or w.endswith(("ий", "ій")) and "," in flags:
                    bits = LX_ADJ
                elif flags:
                    bits = LX_NOUN
                elif w.endswith(
                    (
                        "сь",
                        "ся",
                        "вши",
                        "вшись",
                        "єш",
                        "ють",
                        "ять",
                        "еш",
                        "емо",
                        "ємо",
                        "иш",
                        "ить",
                        "іть",
                        "ати",
                        "ити",
                    )
                ):
                    bits = LX_VERB
                elif w.endswith(
                    (
                        "но",
                        "ки",
                        "ло",
                        "ово",
                        "ньо",
                        "чи",
                        "ше",
                        "ом",
                        "ку",
                        "чі",
                        "ко",
                        "во",
                        "ато",
                        "то",
                    )
                ):
                    bits = LX_ADVERB
                else:
                    bits = LX_CLOSED
                counts[bits] += 1
                base = w.lower()
                key = base.replace("'", "")
                emitted[key] = emitted.get(key, 0) | mask(base, base, bits, None)
                for flag in flags:
                    for strip, add, accept in groups[flag]:
                        if not w.endswith(strip) or not accept(w):
                            continue
                        new = (w[: len(w) - len(strip)] + add).lower().replace("'", "")
                        if not valid(new):
                            continue
                        emitted[new] = emitted.get(new, 0) | mask(new, key, bits, flag)
            for word, m in sorted(emitted.items()):
                fout.write(f"{word}\t{m:x}\n")
            n += len(emitted)
            print(c, n, round(time.monotonic() - started, 1), flush=True)
    print(n, counts)
    # Some irregular suffix rules replace the entire lemma, including its initial
    # letter. Sort by UTF-8 bytes after expansion so identical forms coalesce.
    import subprocess, os

    with open(raw / "ukr.sorted", "wb") as out:
        subprocess.run(
            ["sort", str(raw / "ukr.tsv")],
            stdout=out,
            env={**os.environ, "LC_ALL": "C"},
            check=True,
        )
    (raw / "ukr.sorted").replace(raw / "ukr.tsv")
    return pack("ukr", "".join(sorted(set("абвгдеёжзийклмнопрстуфхцчшщъыьэюяґіїє"))))


def spelling_en():
    raw = RAW
    categories = {
        0: EW_ADJ,
        1: EW_ADJ,
        2: EW_ADVERB,
        3: 0,
        4: EW_ACT,
        5: EW_ANIMAL,
        6: EW_ARTIFACT,
        7: EW_ABSTRACT,
        8: EW_BODY,
        9: EW_ABSTRACT,
        10: EW_COMM,
        11: EW_EVENT,
        12: EW_ABSTRACT,
        13: EW_FOOD,
        14: EW_GROUP,
        15: EW_LOCATION,
        16: EW_ABSTRACT,
        17: EW_MATERIAL,
        18: EW_PERSON,
        19: EW_EVENT,
        20: EW_PLANT,
        21: EW_MATERIAL,
        22: EW_ACT,
        23: EW_QUANTITY,
        24: EW_ABSTRACT,
        25: EW_ABSTRACT,
        26: EW_STATE,
        27: EW_MATERIAL,
        28: EW_TIME,
        29: EW_SOCIAL,
        30: 0,
        31: EW_PERCEIVE,
        32: EW_SPEAK,
        33: EW_SOCIAL,
        34: 0,
        35: 0,
        36: 0,
        37: EW_PERCEIVE,
        38: EW_MOTION,
        39: EW_PERCEIVE,
        40: EW_TRANSFER,
        41: EW_SOCIAL,
        42: EW_COPULA,
        43: 0,
        44: EW_ADJ,
    }
    ok = re.compile("[a-z]{2,36}").fullmatch
    forms = collections.defaultdict(int)
    sources = 0
    with zipfile.ZipFile(raw / "wordnet.zip") as f:
        for pos in ("noun", "adv", "adj", "verb"):
            bit = {"noun": EW_NOUN, "adj": EW_ADJ, "adv": EW_ADVERB, "verb": EW_VERB}[
                pos
            ]
            for row in f.open("wordnet/data." + pos):
                if not row[:1].isdigit():
                    continue
                data = row.partition(b"|")[0].decode("ascii").split()
                klass = int(data[1])
                count = int(data[3], 16)
                flags = bit | categories[klass]
                for w in data[4 : 4 + 2 * count : 2]:
                    w = w.partition("(")[0]
                    if w[0].isupper() and klass != 28:
                        continue
                    if ok(w.lower()):
                        forms[w.lower()] |= flags
                        sources += 1
            for line in f.open("wordnet/" + pos + ".exc"):
                parts = line.decode("ascii").split()
                if parts and ok(parts[0]):
                    for lemma in parts[1:]:
                        if lemma in forms and forms[lemma] & bit:
                            forms[parts[0]] |= bit
        (raw / "wordnet-LICENSE").write_bytes(f.read("wordnet/LICENSE"))
    with (raw / "eng.tsv").open("w") as f:
        for w, flags in sorted(forms.items()):
            f.write(f"{w}\t{flags:x}\n")
    return pack("eng", string.ascii_lowercase)


def spelling_ru():
    folder = R
    raw = RAW
    grammar = json.loads((folder / "gramtab-opencorpora-int.json").read_text())
    with open(folder / "paradigms.array", "rb") as f:
        count = struct.unpack("<H", f.read(2))[0]
        pars = []
        for i in range(count):
            size = struct.unpack("<H", f.read(2))[0]
            p = array("H")
            p.fromfile(f, size)
            if sys.byteorder != "little":
                p.byteswap()
            pars.append(p[size // 3 : 2 * size // 3])
        assert not f.read(1)

    def flags(t):
        bits = 0
        tokens = set(t.replace(",", " ").split())
        prop = {
            "Name": LX_GIVEN,
            "Surn": LX_FAMILY,
            "Patr": LX_PATRONYMIC,
            "Geox": LX_PROPER,
            "Orgn": LX_PROPER,
            "Trad": LX_PROPER,
        }
        for k, v in prop.items():
            if k in tokens:
                bits |= v
        if bits:
            return bits
        if "Abbr" in tokens or "Init" in tokens:
            return 0
        for k, v in {
            "NOUN": LX_NOUN,
            "anim": LX_ANIMATE,
            "inan": LX_INANIMATE,
            "ADJF": LX_ADJ,
            "ADJS": LX_ADJ,
            "COMP": LX_ADJ,
            "VERB": LX_VERB,
            "INFN": LX_INFINITIVE | LX_VERB,
            "GRND": LX_VERB | LX_PARTICIPLE,
            "ADVB": LX_ADVERB,
            "PRED": LX_ADVERB,
            "NUMR": LX_CLOSED,
            "NPRO": LX_CLOSED,
            "PREP": LX_CLOSED,
            "CONJ": LX_CLOSED,
            "PRCL": LX_CLOSED,
            "INTJ": LX_CLOSED,
            "impr": LX_IMPERATIVE,
            "PRTF": LX_PARTICIPLE | LX_ADJ,
            "PRTS": LX_PARTICIPLE | LX_ADJ,
            "masc": LX_MASC,
            "femn": LX_FEM,
            "neut": LX_NEUT,
            "nomn": LX_NOM,
            "accs": LX_ACC,
            "gent": LX_GEN,
            "datv": LX_DAT,
            "ablt": LX_INS,
            "loct": LX_LOC,
            "voct": LX_VOC,
            "loc2": LX_LOC,
            "gen2": LX_GEN,
            "plur": LX_PLURAL,
            "sing": LX_SINGULAR,
        }.items():
            if k in tokens:
                bits |= v
        return bits

    masks = [flags(t) for t in grammar]
    tags = [[masks[i] for i in p] for p in pars]
    lex = dawg_python.RecordDAWG(">HH").load(str(folder / "words.dawg"))
    valid = re.compile(r"[а-я]{2,36}").fullmatch
    n = 0
    t = time.monotonic()
    forms = 0
    with open(raw / "rus.tsv", "w") as fout:
        for letter in "абвгдеёжзийклмнопрстуфхцчшщъыьэюя":
            emitted = {}
            for word, (para, idx) in lex.iteritems(letter):
                v = tags[para][idx]
                if not v:
                    continue
                w = word.replace("ё", "е")
                if valid(w):
                    emitted[w] = emitted.get(w, 0) | v
                n += 1
            for w in sorted(emitted):
                fout.write(f"{w}\t{emitted[w]:x}\n")
            forms += len(emitted)
            print(letter, forms, n, round(time.monotonic() - t, 1), flush=True)
    return pack("rus", "".join(sorted(set("абвгдеёжзийклмнопрстуфхцчшщъыьэюяґіїє"))))


def generate():
    global dawg_python
    sys.path.insert(0, str(RAW.resolve() / "reader.whl"))
    import dawg_python

    yield "eng", spelling_en()
    yield "classes_en", write_table("classes_en", english(), string.ascii_lowercase)
    yield "classes_uk", write_table("classes_uk", ukrainian(), ALPHA)
    # Reconstruct the historical joint digest only. Keep its sources separate.
    yield "classes", write_table(
        "classes",
        itertools.chain(ukrainian(), english()),
        string.ascii_lowercase + ALPHA,
    )
    yield "conjugation_uk", write_table("conjugation_uk", verbs(), ALPHA)
    yield "ukr", spelling_uk()
    yield "conjugation_ru", write_table("conjugation_ru", russian(), ALPHA)
    yield "rus", spelling_ru()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use normal Python without -O")
    for name, info in generate():
        print(name, info, flush=True)
        Path(name + ".json").write_text(
            json.dumps(info, sort_keys=True), encoding="utf-8"
        )

"""Reproduce the fictional name evaluations. Only the installed API sees text."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
SEED = 5987
CALLS = "abcc63a899db65b9846fc623bb6579ace8d7ca133b59b08292c9a31192127a10"
LABELS = "4dea4de95be67d73dba32db359f1fbd2a2fbc9c3f1454af6f413b2b89cd409aa"
STRESS = "19fb0b31bfb1c280816dc063615e9d0b83221041a0487910b37974e9b6e47282"


def split_labels(line):
    text = ""
    spans = []
    for piece in re.split(r"(\[[^\[\]]+\])", line):
        if piece.startswith("[") and piece.endswith("]"):
            piece = piece[1:-1]
            spans.append([len(text), len(text) + len(piece), "PERSON"])
        if "[" in piece or "]" in piece:
            raise ValueError("Malformed label")
        text += piece
    return text, spans


def generate():
    rng = random.Random(SEED)
    frames = json.loads((HERE / "frames.json").read_bytes())
    calls, labels = [], {}
    for lang in ("en", "ru", "uk"):
        f = frames[lang]
        names = f["names"]
        for j, pair in enumerate(f["pairs"]):
            # Keep the control draw and its order, even for a one-person frame.
            for positive, frame in enumerate(reversed(pair)):
                for k in range(120):
                    i = k % 36
                    other = (i + 1 + rng.randrange(35)) % 36
                    terms = (
                        names[i],
                        names[other],
                        (f["genitive"] or names)[i],
                        (f["dative"] or names)[i],
                    )
                    marked = frame.format(
                        **{key: "[" + s + "]" for key, s in zip("abgd", terms)}
                    )
                    marked = re.sub(r"\bx\b", f["controls"][i], marked)
                    if lang == "en":
                        marked = re.sub(r"\b([Aa]) ([aeiou])", r"\1n \2", marked)
                    lead = f["leads"][(k // 36 + j + 7 * i) % 12]
                    marked = lead + " — " + marked.replace("/", "\n")
                    if (i + k // 36) % 2:
                        marked = re.sub("[?.,…—]", "", marked.lower()).replace(
                            "  ", " "
                        )
                    text, spans = split_labels(marked)
                    digest = sha256(text.encode()).hexdigest()
                    key = digest[:20]
                    if key in labels or bool(spans) != bool(positive):
                        raise ValueError("Duplicate or mislabeled case")
                    labels[key] = dict(spans=spans, frame=j)
                    calls.append(dict(doc_id=key, sha256=digest, lang=lang, text=text))
    rng.shuffle(calls)
    raw = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in calls).encode()
    gold = json.dumps(labels).encode()
    if sha256(raw).hexdigest() != CALLS or sha256(gold).hexdigest() != LABELS:
        raise ValueError("Fictional inputs or labels differ from the reference")
    return raw, gold


def stress():
    raw = (HERE / "stress.txt").read_bytes()
    if sha256(raw).hexdigest() != STRESS:
        raise ValueError("Stress file differs from the reference")
    for line in raw.decode().splitlines():
        lang, group, marked = line.split("|", 2)
        text, spans = split_labels(marked.replace(" / ", "\n"))
        if bool(spans) == (group == "clean"):
            raise ValueError("Invalid stress labels")
        yield lang, text, spans


def measure(text, gold, predictions):
    def positions(a, b):
        if not 0 <= a < b <= len(text):
            raise ValueError("Invalid span")
        return {i for i in range(a, b) if not text[i].isspace()}

    targets = [positions(a, b) for a, b, _ in gold]
    target = set().union(*targets)
    mask = set().union(*(positions(a, b) for a, b, *_ in predictions))
    typed = {(a, b, kind) for a, b, kind, *_ in predictions}
    hits = sum(t <= mask for t in targets)
    missed = sum(t.isdisjoint(mask) for t in targets)
    excess = len(mask - target)
    return Counter(
        n=1,
        names=len(gold),
        covered=hits,
        partial=len(gold) - hits - missed,
        miss=missed,
        visible=len(target - mask),
        extra=excess,
        target_chars=len(target),
        spans=len(predictions),
        exact=sum(tuple(s) in typed for s in gold),
        positive=int(bool(gold)),
        controls=int(not gold),
        protected=int(bool(gold) and hits == len(gold)),
        alerts=int(not gold and bool(predictions)),
        extra_pos=excess if gold else 0,
        extra_neg=0 if gold else excess,
    )


def score(scanner, rows):
    totals = {k: Counter() for k in ("en", "ru", "uk", "all")}
    for lang, text, spans in rows:
        predictions = scanner.spans(text)
        delta = measure(text, spans, predictions)
        totals[lang].update(delta)
        totals["all"].update(delta)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data", type=Path, help="Verified dictionary folder for scoring"
    )
    parser.add_argument(
        "--generate", type=Path, help="New folder for fictional calls and labels only"
    )
    args = parser.parse_args()
    if not args.generate and not args.data:
        parser.error("Supply --data or --generate")
    raw, gold = generate()
    if args.generate:
        args.generate.mkdir(mode=0o700)
        (args.generate / "calls.jsonl").write_bytes(raw)
        (args.generate / "gold.json").write_bytes(gold)
    if not args.data:
        return
    if version("confide-pii-wide") != "0.2.0a1":
        raise SystemExit("Use the v0.2.0a1 release wheel")
    from confide_pii_wide import Review

    scanner = Review(args.data)
    labels = json.loads(gold)
    rows = (
        (r["lang"], r["text"], labels[r["doc_id"]]["spans"])
        for r in map(json.loads, raw.splitlines())
    )
    results = {"short": score(scanner, rows), "stress": score(scanner, stress())}
    print(json.dumps(results, sort_keys=True, indent=2))
    if results != json.loads((HERE / "expected.json").read_bytes()):
        sys.exit("Aggregate mismatch. See the counts above.")


if __name__ == "__main__":
    main()

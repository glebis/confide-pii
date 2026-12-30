"""Local-only builds. The complete scanner is intentionally unavailable."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from .morphology import normalized
from .wordnet import categories
from .names import extract
from .sources import LOCK, verify
from .inputs import INPUT_GROUPS, write_inputs
from .patronymics import candidates
from .integrity import checked

GROUPS = {
    "opencorpora": ("rus", "conjugation_ru"),
    "wordnet": ("eng", "classes_en"),
    "hunspell": ("ukr", "conjugation_uk", "classes_uk"),
}


def prepare(cache, stage):
    raw = stage / "raw"
    raw.mkdir()
    for row in LOCK["sources"]:
        name = row["name"]
        shutil.copyfile(verify(cache / name, row["sha256"]), raw / name)
        verify(raw / name, row["sha256"])
    write_inputs(raw, stage, LOCK["local_outputs"])
    (stage / "mimesis/patronymics.json").write_bytes(candidates(raw / "mimesis.whl"))
    for name in [*GROUPS, "unimorph", "nen"]:
        (stage / name).mkdir()
    shutil.copyfile(raw / "nen-LICENSE", stage / "nen/LICENSE")
    names = stage / "nen/aliases.json"
    names.write_bytes(extract(json.loads((raw / "nen.json").read_bytes())))
    verify(names, LOCK["nen_output"])
    russian = raw / "russian"
    russian.mkdir()
    with zipfile.ZipFile(raw / "opencorpora.whl") as z:
        for f, digest in LOCK["russian_files"].items():
            (russian / f).write_bytes(z.read("pymorphy3_dicts_ru/data/" + f))
            verify(russian / f, digest)
    with zipfile.ZipFile(raw / "wordnet.zip") as z:
        license_file = stage / "wordnet/LICENSE"
        license_file.write_bytes(z.read("wordnet/LICENSE"))
        verify(license_file, LOCK["wordnet_license"])
    for note in ("MPL-1.1.txt", "README_uk_UA.txt"):
        shutil.copyfile(raw / note, stage / "hunspell" / note)
    with zipfile.ZipFile(raw / "reader.whl") as z:
        (stage / "opencorpora/READER-LICENSE").write_bytes(
            z.read("dawg2_python-0.9.0.dist-info/LICENSE")
        )


def generate(stage):
    subprocess.run(
        [
            sys.executable,
            "-ISB",
            "-X",
            "utf8",
            str(Path(__file__).with_name("_lexicons.py").resolve()),
        ],
        cwd=stage,
        check=True,
    )
    groups = stage / "wordnet/categories.json"
    groups.write_bytes(categories(stage / "raw/wordnet.zip"))
    verify(groups, LOCK["wordnet_groups"])
    manifest = {}
    for group, names in GROUPS.items():
        for n in names:
            meta = json.loads((stage / (n + ".json")).read_text(encoding="utf-8"))
            digest = LOCK["expected"][n]
            verify(stage / group / (n + ".bin"), digest)
            index = LOCK["index"][n]
            if (
                meta["sha256"] != digest
                or index["group"] != group
                or any(meta[k] != index[k] for k in ("alphabet", "head", "forms"))
            ):
                raise ValueError(f"Inconsistent table metadata for {n}")
            manifest[n] = meta
    joint = json.loads((stage / "classes.json").read_text(encoding="utf-8"))
    if joint["sha256"] != LOCK["expected"]["classes"]:
        raise ValueError("Historical class digest mismatch")
    for lang, digest in LOCK["unimorph"].items():
        data = (stage / "raw" / lang).read_bytes()
        table = stage / "unimorph" / (lang + ".txt")
        table.write_bytes(b"\n".join(normalized(lang, data)))
        verify(table, digest)
        print("Verified morphology", lang, digest, flush=True)
    return manifest


def build(cache, dest):
    if dest.exists() or dest.is_symlink():
        raise ValueError("Choose a new output path")
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp)
        prepare(cache, stage)
        manifest = generate(stage)
        final = stage / "verified"
        final.mkdir(mode=0o700)
        for folder in [*INPUT_GROUPS, *GROUPS, "unimorph", "nen"]:
            (stage / folder).rename(final / folder)
        (final / "tables.json").write_text(
            json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
        )
        shutil.copyfile(
            Path(__file__).with_name("sources.json"), final / "sources.json"
        )
        shutil.copyfile(Path(__file__).with_name("NOTICES.md"), final / "NOTICES.md")
        checked(final)
        final.rename(dest)

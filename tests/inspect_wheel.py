"""Allow only builder source, notices, the input manifest and normal wheel metadata."""

from pathlib import Path
import sys
from zipfile import ZipFile

files = {
    "__init__.py",
    "__main__.py",
    "_lexicons.py",
    "build.py",
    "morphology.py",
    "names.py",
    "inputs.py",
    "wordnet.py",
    "sources.py",
    "tables.py",
    "sources.json",
    "NOTICES.md",
}
meta = {"METADATA", "WHEEL", "entry_points.txt", "top_level.txt", "RECORD"}
with ZipFile(sys.argv[1]) as z:
    prefix = "confide_pii_build/"
    info = "confide_pii_build-0.1.0.dev1.dist-info/"
    expected = {prefix + n for n in files} | {info + n for n in meta}
    actual = set(z.namelist())
    if (
        len(actual) != len(z.namelist())
        or actual - expected not in ({info + "LICENSE"}, {info + "licenses/LICENSE"})
        or expected - actual
        or z.testzip()
    ):
        raise ValueError(f"Unexpected package members {actual ^ expected}")
    for n in files:
        if z.read(prefix + n) != (Path("src") / prefix / n).read_bytes():
            raise ValueError(n)
    if z.read(next(iter(actual - expected))) != Path("LICENSE").read_bytes():
        raise ValueError("License mismatch")
    print("Verified builder-only wheel", len(actual), "members")

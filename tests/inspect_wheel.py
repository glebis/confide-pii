"""Allow only wide preview source, notices, the input manifest and normal wheel metadata."""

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
    "notice.py",
    "integrity.py",
    "patronymics.py",
    "preview.json",
    "wordnet.py",
    "sources.py",
    "tables.py",
    "sources.json",
    "NOTICES.md",
}
meta = {"METADATA", "WHEEL", "entry_points.txt", "top_level.txt", "RECORD"}
with ZipFile(sys.argv[1]) as z:
    prefix = "confide_pii_build/"
    info = "confide_pii_wide-0.2.0a1.dist-info/"
    expected = {prefix + n for n in files} | {info + n for n in meta}
    wide = {
        "confide_pii_wide/" + n
        for n in ("__init__.py", "__main__.py", "_data.py", "_grammar.py")
    }
    expected.update(wide)
    for n in wide:
        if z.read(n) != (Path("src") / n).read_bytes():
            raise ValueError(n)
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
    print("Verified wide preview wheel", len(actual), "members")

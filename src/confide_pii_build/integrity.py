"""Trust only the packaged digest inventory. Never load code from a data folder."""
import hashlib
import json
from pathlib import Path

PINS = json.loads(Path(__file__).with_name("preview.json").read_bytes())


def checked(folder, retain=False):
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Missing or linked data directory")
    result = {}
    for name, (length, digest) in PINS.items():
        path = folder / name
        if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
            raise ValueError("Required local data or notice missing")
        with path.open("rb") as stream:
            data = stream.read(length + 1)
        if len(data) != length or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Data or notice failed integrity check")
        if retain:
            result[name] = data
    return result

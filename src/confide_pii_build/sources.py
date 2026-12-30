"""Pin exact upstream inputs and never install a download."""

import hashlib
import json
import os
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

LOCK = json.loads(Path(__file__).with_name("sources.json").read_text(encoding="utf-8"))
HOSTS = {
    "raw.githubusercontent.com",
    "www.mozilla.org",
    "files.pythonhosted.org",
    "www2.census.gov",
}
MAX_BYTES = 64 * 1024 * 1024


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(path, expected):
    if path.is_symlink() or not path.is_file() or sha(path) != expected:
        raise ValueError(
            f"Missing or incorrect SHA-256 for {path.name}. Use the exact pinned original."
        )
    return path


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Upstream redirect refused. Review the pinned URL.")


def fetch_one(folder, row):
    url = urlsplit(row["url"])
    name = row["name"]
    if (
        url.scheme != "https"
        or url.netloc not in HOSTS
        or url.query
        or url.fragment
        or name != Path(name).name
        or name in {"", ".", ".."}
    ):
        raise ValueError("Untrusted source or filename")
    dest = folder / name
    if dest.exists() or dest.is_symlink():
        return verify(dest, row["sha256"])
    opener = urllib.request.build_opener(Direct())
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        part = Path(tmp) / "download"
        with opener.open(row["url"], timeout=60) as response, part.open("xb") as out:
            while True:
                chunk = response.read(1048576)
                if not chunk:
                    break
                if out.tell() + len(chunk) > MAX_BYTES:
                    raise ValueError("Download limit exceeded")
                out.write(chunk)
        verify(part, row["sha256"])
        os.link(part, dest)
    return dest


def fetch(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    failures = []
    for row in LOCK["sources"]:
        try:
            print("Verified", fetch_one(folder, row).name, flush=True)
        except (ValueError, OSError) as exc:
            failures.append(f"{row['name']} ({exc})")
    if failures:
        raise ValueError("Source verification failed. " + ", ".join(failures))

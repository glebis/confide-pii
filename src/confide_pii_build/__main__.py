"""Prepare local dictionaries. Installing this package fetches nothing."""

import argparse
import subprocess
import sys
from pathlib import Path

from .build import build
from .notice import WARNING
from .sources import LOCK, fetch, verify


def main(argv=None):
    print(WARNING, file=sys.stderr)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fetch", help="Download verified inputs only").add_argument(
        "cache", type=Path
    )
    tables = sub.add_parser(
        "tables", help="Build supported tables offline into a fresh folder"
    )
    tables.add_argument("cache", type=Path)
    tables.add_argument("out", type=Path)
    sub.add_parser(
        "check-scanner", help="Verify a local frozen file without importing it"
    ).add_argument("file", type=Path)
    sub.add_parser("release-check", help="Report unresolved sources and exit nonzero")
    args = parser.parse_args(argv)
    try:
        if args.command == "release-check":
            for row in LOCK["blocked"]:
                print(row["name"], "—", row["reason"], file=sys.stderr)
            print(
                "Release blocked. The exact legacy product remains withheld. This private preview uses a distinct data recipe.",
                file=sys.stderr,
            )
            return 2
        if args.command == "fetch":
            fetch(args.cache)
        elif args.command == "tables":
            build(args.cache.resolve(), args.out.absolute())
            print(
                "Verified wide preview data. Keep the original cache and output private."
            )
        elif args.command == "check-scanner":
            verify(args.file, LOCK["frozen_scanner"])
            print(
                "Verified frozen v5.9 scanner SHA-256. Distribution clearance remains separate."
            )
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print("Stopped.", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

"""One local review draft on stdin. No files, network or telemetry."""

import argparse
import json
import sys

from . import Review, WARNING


def main(argv=None):
    print(WARNING, file=sys.stderr, flush=True)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--data", required=True, help="verified local data directory")
    parser.add_argument(
        "--spans",
        action="store_true",
        help="wide offsets and reasons instead of the masked draft",
    )
    args = parser.parse_args(argv)
    try:
        scanner = Review(args.data)
        text = sys.stdin.buffer.read().decode("utf-8")
        if args.spans:
            output = (
                json.dumps(
                    [s._asdict() for s in scanner.spans(text)], ensure_ascii=False
                )
                + "\n"
            )
        else:
            output = scanner.draft(text)
        sys.stdout.buffer.write(output.encode("utf-8"))
        return 0
    except Exception:
        print(
            "Stopped. Verify the installation, local data, notices and UTF-8 input. No diagnostic text is logged.",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    sys.exit(main())

"""Command line equivalent of the notebook's two library calls."""

import argparse
import csv
import json
import sys

from .core import CurationError, curate, verify


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="operation", required=True)
    build = modes.add_parser("curate", help="Create a local development candidate")
    build.add_argument("--profile", required=True)
    build.add_argument("--output", required=True)
    build.add_argument("--source-root")
    check = modes.add_parser("verify", help="Verify a preserved corpus")
    check.add_argument("corpus")
    check.add_argument("--manifest-sha256")
    args = parser.parse_args(argv)
    try:
        if args.operation == "curate":
            result = curate(args.profile, args.output, source_root=args.source_root)
            result = {key: result[key] for key in ("counts", "reason_counts")}
        else:
            result = verify(args.corpus, expected_manifest_sha256=args.manifest_sha256)
    except (CurationError, OSError, ValueError, KeyError, csv.Error) as error:
        # Avoid printing source text or tracebacks in routine execution.
        code = str(error) if isinstance(error, CurationError) else "CURATION_INPUT_OR_IO_ERROR"
        print(json.dumps({"status": "failed", "reason": code}), file=sys.stderr)
        return 1
    print(json.dumps({"status": "ok", **result}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

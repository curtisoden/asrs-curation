"""Command line equivalent of the notebook's two library calls."""

import argparse
import csv
import json
import sys

from . import CurationError, curate, download_asrs, verify


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="operation", required=True)
    download = modes.add_parser("download", help="Acquire a date range by HTTP with automatic window splitting")
    download.add_argument("--start", required=True, metavar="YYYY-MM")
    download.add_argument("--end", required=True, metavar="YYYY-MM")
    download.add_argument("--output", required=True)
    download.add_argument("--timeout", type=float, default=30)
    build = modes.add_parser("curate", help="Create a local development candidate")
    build.add_argument("--profile", required=True)
    build.add_argument("--output", required=True)
    build.add_argument("--source-root")
    check = modes.add_parser("verify", help="Verify a preserved corpus")
    check.add_argument("corpus")
    check.add_argument("--manifest-sha256")
    args = parser.parse_args(argv)
    try:
        if args.operation == "download":
            manifest = download_asrs(args.start, args.end, args.output, timeout=args.timeout)
            result = {"query": manifest["query"], "source_records": manifest["source"]["source_records"], "source_files": len(manifest["sources"])}
        elif args.operation == "curate":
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

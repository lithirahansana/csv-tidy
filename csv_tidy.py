"""Clean CSV files while preserving the original input."""
import argparse
import csv
import json
import os
from pathlib import Path
import sys
import tempfile


def clean(source, destination, *, deduplicate=False, overwrite=False):
    """Clean a CSV into a new file and return row statistics."""
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output must be different files")
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Output already exists: {destination}")
    stats = {"rows_read": 0, "rows_written": 0, "duplicates_removed": 0}
    temporary = None
    try:
        with source.open(encoding="utf-8-sig", newline="") as incoming:
            reader = csv.reader(incoming, strict=True)
            header = next(reader, None)
            if not header:
                raise ValueError("CSV must have a header")
            header = [field.strip() for field in header]
            if any(not field for field in header) or len(set(header)) != len(header):
                raise ValueError("Headers must be nonempty and unique after trimming")
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                    dir=destination.parent, delete=False) as outgoing:
                temporary = Path(outgoing.name)
                writer = csv.writer(outgoing)
                writer.writerow(header)
                seen = set()
                for row in reader:
                    if len(row) != len(header):
                        raise ValueError(f"Wrong number of fields near line {reader.line_num}")
                    stats["rows_read"] += 1
                    values = tuple(field.strip() for field in row)
                    if deduplicate and values in seen:
                        stats["duplicates_removed"] += 1
                        continue
                    if deduplicate:
                        seen.add(values)
                    writer.writerow(values)
                    stats["rows_written"] += 1
        if overwrite:
            os.replace(temporary, destination)
        else:
            # Exclusive creation also protects against an output created mid-run.
            os.link(temporary, destination)
        return stats
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--deduplicate", action="store_true", help="Remove identical trimmed rows")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output")
    args = parser.parse_args(argv)
    try:
        stats = clean(args.input, args.output, deduplicate=args.deduplicate, overwrite=args.overwrite)
    except (OSError, ValueError, csv.Error, UnicodeError) as exc:
        print(f"csv-tidy: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(stats))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

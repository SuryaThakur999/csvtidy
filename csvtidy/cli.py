"""Command-line interface for csvtidy.

Subcommands:
    clean   INPUT OUTPUT [--keep-dupes] [--keep-empty] [--raw-header]
    merge   OUTPUT INPUT [INPUT ...]
    filter  INPUT OUTPUT --column COL --equals VALUE
    stats   INPUT
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, core


def _cmd_clean(args: argparse.Namespace) -> int:
    table = core.read_csv(Path(args.input))
    cleaned = core.clean_rows(
        table,
        normalize_header=not args.raw_header,
        drop_empty=not args.keep_empty,
        dedupe=not args.keep_dupes,
    )
    core.write_csv(Path(args.output), cleaned)
    before = len(table[1])
    after = len(cleaned[1])
    print(f"cleaned {before} -> {after} rows, wrote {args.output}")
    return 0


def _cmd_merge(args: argparse.Namespace) -> int:
    tables = [core.read_csv(Path(p)) for p in args.inputs]
    merged = core.merge_tables(tables)
    core.write_csv(Path(args.output), merged)
    print(f"merged {len(args.inputs)} files -> {len(merged[1])} rows, wrote {args.output}")
    return 0


def _cmd_filter(args: argparse.Namespace) -> int:
    table = core.read_csv(Path(args.input))
    kept = core.filter_rows(table, args.column, args.equals)
    core.write_csv(Path(args.output), kept)
    print(f"kept {len(kept[1])} of {len(table[1])} rows, wrote {args.output}")
    return 0


def _cmd_stats(args: argparse.Namespace) -> int:
    table = core.read_csv(Path(args.input))
    print(json.dumps(core.summarize(table), indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="csvtidy", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("clean", help="trim, dedupe, drop empty rows, tidy headers")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--keep-dupes", action="store_true")
    p.add_argument("--keep-empty", action="store_true")
    p.add_argument("--raw-header", action="store_true", help="do not normalize headers")
    p.set_defaults(func=_cmd_clean)

    p = sub.add_parser("merge", help="stack CSVs under the union of their columns")
    p.add_argument("output")
    p.add_argument("inputs", nargs="+")
    p.set_defaults(func=_cmd_merge)

    p = sub.add_parser("filter", help="keep rows where a column equals a value")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--column", required=True)
    p.add_argument("--equals", required=True)
    p.set_defaults(func=_cmd_filter)

    p = sub.add_parser("stats", help="print row/column counts and empty-cell counts")
    p.add_argument("input")
    p.set_defaults(func=_cmd_stats)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except core.CsvTidyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

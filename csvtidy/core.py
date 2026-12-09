"""Pure CSV transforms. Standard library only, no pandas.

A "table" here is (header, rows): header is a list of column names, rows is a
list of lists of strings, one inner list per record, aligned to the header.
Keeping transforms pure (table in, table out) means every one of them can be
tested without touching the filesystem.
"""

from __future__ import annotations

import csv
from pathlib import Path

Table = tuple[list[str], list[list[str]]]


class CsvTidyError(Exception):
    """Raised for bad input: missing file, unknown column, ragged rows."""


def read_csv(path: Path) -> Table:
    """Read a CSV into (header, rows). The first line is treated as the header."""
    path = Path(path)
    if not path.is_file():
        raise CsvTidyError(f"file not found: {path}")
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        all_rows = list(reader)
    if not all_rows:
        return [], []
    header, *rows = all_rows
    return header, rows


def write_csv(path: Path, table: Table) -> None:
    """Write (header, rows) to a CSV, creating parent directories as needed."""
    header, rows = table
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if header:
            writer.writerow(header)
        writer.writerows(rows)


def _normalize_header(header: list[str]) -> list[str]:
    """Lowercase, trim, and collapse inner whitespace to single underscores."""
    return ["_".join(col.strip().lower().split()) for col in header]


def clean_rows(
    table: Table,
    *,
    normalize_header: bool = True,
    strip_cells: bool = True,
    drop_empty: bool = True,
    dedupe: bool = True,
) -> Table:
    """Apply common cleaning steps. Each step is independently toggleable.

    - normalize_header: tidy column names (see _normalize_header)
    - strip_cells: trim leading/trailing whitespace in every cell
    - drop_empty: remove rows where every cell is empty after stripping
    - dedupe: remove exact duplicate rows, keeping first occurrence
    """
    header, rows = table
    if normalize_header:
        header = _normalize_header(header)

    out: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for row in rows:
        cells = [c.strip() for c in row] if strip_cells else list(row)
        if drop_empty and all(c == "" for c in cells):
            continue
        if dedupe:
            key = tuple(cells)
            if key in seen:
                continue
            seen.add(key)
        out.append(cells)
    return header, out


def _column_index(header: list[str], column: str) -> int:
    try:
        return header.index(column)
    except ValueError:
        raise CsvTidyError(
            f"column {column!r} not in header {header}"
        ) from None


def filter_rows(table: Table, column: str, equals: str) -> Table:
    """Keep only rows whose `column` cell equals `equals` (after stripping)."""
    header, rows = table
    idx = _column_index(header, column)
    kept = [row for row in rows if idx < len(row) and row[idx].strip() == equals]
    return header, kept


def merge_tables(tables: list[Table]) -> Table:
    """Stack multiple tables under the union of their columns.

    Missing columns in any one table are filled with empty strings, so merging
    sheets that drifted apart (an extra column here, a renamed one there) does
    not silently drop data or misalign it.
    """
    if not tables:
        return [], []
    union: list[str] = []
    for header, _ in tables:
        for col in header:
            if col not in union:
                union.append(col)

    merged: list[list[str]] = []
    for header, rows in tables:
        index_map = {col: header.index(col) for col in header}
        for row in rows:
            new_row = []
            for col in union:
                i = index_map.get(col)
                new_row.append(row[i] if i is not None and i < len(row) else "")
            merged.append(new_row)
    return union, merged


def summarize(table: Table) -> dict:
    """Return row/column counts and per-column empty-cell counts."""
    header, rows = table
    empties = {col: 0 for col in header}
    for row in rows:
        for i, col in enumerate(header):
            if i >= len(row) or row[i].strip() == "":
                empties[col] += 1
    return {
        "columns": len(header),
        "rows": len(rows),
        "empty_cells_by_column": empties,
    }

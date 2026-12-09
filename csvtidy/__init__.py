"""csvtidy: clean, merge, filter, and summarize CSV files from the command line."""

__version__ = "0.1.0"

from .core import (
    CsvTidyError,
    clean_rows,
    filter_rows,
    merge_tables,
    read_csv,
    summarize,
    write_csv,
)

__all__ = [
    "CsvTidyError",
    "clean_rows",
    "filter_rows",
    "merge_tables",
    "read_csv",
    "summarize",
    "write_csv",
    "__version__",
]

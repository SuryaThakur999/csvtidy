# csvtidy

Clean, merge, filter, and summarize CSV files from the command line. Built for
the spreadsheet chores that eat an afternoon: stray spaces, duplicate rows,
blank lines, messy headers, and exports from different systems that never quite
line up.

No pandas, no third-party dependencies. Python 3.9+. Windows, macOS, Linux.

## Install

```bash
git clone https://github.com/<your-username>/csvtidy.git
cd csvtidy
pip install -e .
```

Or run without installing: `python -m csvtidy.cli ...`

## Usage

```bash
# Trim spaces, drop blank rows, remove duplicates, tidy headers
csvtidy clean contacts.csv contacts_clean.csv

# Stack several exports, even if their columns differ
csvtidy merge all_orders.csv jan.csv feb.csv mar.csv

# Keep only the rows you care about
csvtidy filter contacts_clean.csv berlin.csv --column city --equals Berlin

# Quick health check: row count and empty cells per column
csvtidy stats contacts_clean.csv
```

## What each step does

- **clean** strips whitespace from every cell, drops rows that are entirely
  empty, removes exact duplicates (keeping the first), and turns headers like
  `"  First Name "` into `first_name`. Each step can be switched off:
  `--keep-dupes`, `--keep-empty`, `--raw-header`.
- **merge** lines files up under the union of all their columns. A column
  missing from one file is filled with blanks instead of shifting data into
  the wrong place.
- **filter** keeps rows where one column matches a value exactly.
- **stats** prints counts as JSON so you can spot gaps before sending a file on.

Files are read as UTF-8 and a leading Excel byte-order mark is ignored, so
exports from Excel open cleanly.

## Tests

```bash
python -m unittest discover -s tests -v
```

Eight tests cover cleaning and its toggles, filtering, merging mismatched
columns, summaries, and a read/write round trip.

## License

MIT. See [LICENSE](LICENSE).

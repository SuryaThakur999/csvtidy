"""Unit tests for csvtidy.core. Run: python -m unittest discover -s tests -v"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from csvtidy import core


class CsvTidyTests(unittest.TestCase):
    def test_clean_strips_dedupes_drops_empty_and_tidies_header(self):
        header = ["  First Name ", "Email"]
        rows = [["  Ann ", "a@x.com"], ["Ann", "a@x.com"], ["", ""], ["Bob", "b@x.com"]]
        out_header, out_rows = core.clean_rows((header, rows))
        self.assertEqual(out_header, ["first_name", "email"])
        self.assertEqual(out_rows, [["Ann", "a@x.com"], ["Bob", "b@x.com"]])

    def test_clean_toggles_respected(self):
        table = (["a"], [["1"], ["1"], [""]])
        _, rows = core.clean_rows(table, dedupe=False, drop_empty=False)
        self.assertEqual(rows, [["1"], ["1"], [""]])

    def test_filter_keeps_matching_rows(self):
        table = (["name", "city"], [["Ann", "NYC"], ["Bob", "LA"], ["Cal", "NYC"]])
        _, rows = core.filter_rows(table, "city", "NYC")
        self.assertEqual(rows, [["Ann", "NYC"], ["Cal", "NYC"]])

    def test_filter_unknown_column_errors(self):
        with self.assertRaises(core.CsvTidyError):
            core.filter_rows((["a"], []), "missing", "x")

    def test_merge_unions_columns_and_fills_gaps(self):
        t1 = (["name", "age"], [["Ann", "30"]])
        t2 = (["name", "city"], [["Bob", "LA"]])
        header, rows = core.merge_tables([t1, t2])
        self.assertEqual(header, ["name", "age", "city"])
        self.assertEqual(rows, [["Ann", "30", ""], ["Bob", "", "LA"]])

    def test_summarize_counts_empties(self):
        table = (["a", "b"], [["1", ""], ["", ""], ["3", "y"]])
        summary = core.summarize(table)
        self.assertEqual(summary["rows"], 3)
        self.assertEqual(summary["columns"], 2)
        self.assertEqual(summary["empty_cells_by_column"], {"a": 1, "b": 2})

    def test_read_write_roundtrip(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "x.csv"
            core.write_csv(path, (["a", "b"], [["1", "2"], ["3", "4"]]))
            header, rows = core.read_csv(path)
            self.assertEqual(header, ["a", "b"])
            self.assertEqual(rows, [["1", "2"], ["3", "4"]])

    def test_read_missing_file_errors(self):
        with self.assertRaises(core.CsvTidyError):
            core.read_csv(Path("/no/such/file.csv"))


if __name__ == "__main__":
    unittest.main()

import csv
from pathlib import Path
import tempfile
import unittest
from csv_tidy import clean


class CleanTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.source = Path(self.directory.name) / "input.csv"
        self.output = Path(self.directory.name) / "output.csv"

    def test_trim_and_deduplicate(self):
        self.source.write_text(" name , city \n Alice , Rome \nAlice,Rome\nBob,Paris\n", encoding="utf-8")
        stats = clean(self.source, self.output, deduplicate=True)
        self.assertEqual(stats, {"rows_read": 3, "rows_written": 2, "duplicates_removed": 1})
        with self.output.open(newline="", encoding="utf-8") as result:
            self.assertEqual(list(csv.reader(result)), [["name", "city"], ["Alice", "Rome"], ["Bob", "Paris"]])

    def test_quoted_fields(self):
        self.source.write_text('name,note\nAlice," hello, world "\n', encoding="utf-8")
        clean(self.source, self.output)
        with self.output.open(newline="", encoding="utf-8") as result:
            self.assertEqual(list(csv.reader(result))[1], ["Alice", "hello, world"])

    def test_invalid_input_leaves_output_untouched(self):
        self.source.write_text("a,b\n1,2\n3\n", encoding="utf-8")
        self.output.write_text("original", encoding="utf-8")
        with self.assertRaises(ValueError):
            clean(self.source, self.output, overwrite=True)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "original")

    def test_duplicate_headers(self):
        self.source.write_text("a, a\n1,2\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            clean(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_protect_existing_files(self):
        self.source.write_text("a\n1\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            clean(self.source, self.source, overwrite=True)
        self.output.write_text("original", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            clean(self.source, self.output)


if __name__ == "__main__":
    unittest.main()

# CSV Tidy

A dependency-free Python command-line tool for trimming whitespace and optionally removing duplicate CSV rows. It preserves the input file and reports row counts as JSON.

## Quick start

Requires Python 3.10 or newer. From the project directory:

    python csv_tidy.py examples/input.csv cleaned.csv --deduplicate

To install the command locally, run `python -m pip install .`, then use `csv-tidy input.csv output.csv`.

## Behavior

- Reads UTF-8 CSV with a header, including files with a UTF-8 BOM.
- Trims surrounding whitespace from headers and fields.
- Rejects empty or duplicate headers and rows with an incorrect field count.
- `--deduplicate` removes identical rows after trimming, keeping the first occurrence.
- Existing output files are protected unless `--overwrite` is supplied. Input and output must differ.
- Errors go to stderr with a nonzero exit status. Successful runs print JSON statistics.

The tool uses the standard comma-delimited CSV dialect. Deduplication keeps row values in memory, so very large files may need another approach.

## Development

Run tests with `python -m unittest discover -s tests -v`. Contributions that include a reproducible example and a test are welcome.

## License

MIT. See LICENSE.

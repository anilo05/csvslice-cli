# csvslice-cli

A small CSV projection utility for equality filters. It reads a CSV file, keeps rows whose named columns equal the supplied values, and writes only the requested columns to standard output.

    python -m csvslice data.csv --where status=active --columns id,name

Tests use the standard library unittest runner:

    python -m unittest discover -s tests

Exit status is 0 on success and 2 on invalid input.

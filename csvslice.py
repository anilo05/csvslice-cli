'''Filter CSV rows by equality predicates and project selected columns.'''
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Iterable, Iterator, Sequence, TextIO

Predicate = tuple[str, str]


class CsvSliceError(Exception):
    '''Raised when the request cannot be applied to the input.'''


def parse_assignment(text: str) -> Predicate:
    '''Parse a COLUMN=VALUE predicate, preserving equals signs in the value.'''
    if '=' not in text:
        raise CsvSliceError(f'predicate must be COLUMN=VALUE: {text!r}')
    column, value = text.split('=', 1)
    column = column.strip()
    if not column:
        raise CsvSliceError('predicate column must not be empty')
    return column, value


def parse_columns(text: str) -> list[str]:
    '''Parse a comma-separated column list and remove duplicates.'''
    columns = [part.strip() for part in text.split(',')]
    if not columns or any(not column for column in columns):
        raise CsvSliceError('columns must be a comma-separated list')
    seen: set[str] = set()
    ordered: list[str] = []
    for column in columns:
        if column not in seen:
            seen.add(column)
            ordered.append(column)
    return ordered


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    '''Read a CSV file with a header row into dictionaries.'''
    with path.open(newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise CsvSliceError('input must contain a header row')
        fieldnames = list(reader.fieldnames)
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def matching_rows(
    rows: Iterable[dict[str, str]], predicates: Sequence[Predicate]
) -> Iterator[dict[str, str]]:
    '''Yield rows that satisfy every equality predicate.'''
    for row in rows:
        if all(row.get(column) == value for column, value in predicates):
            yield row


def project_row(row: dict[str, str], columns: Sequence[str]) -> dict[str, str]:
    '''Return only the requested columns, using an empty cell for missing data.'''
    return {column: row.get(column, '') for column in columns}


def write_csv(
    rows: Iterable[dict[str, str]], columns: Sequence[str], output: TextIO
) -> None:
    '''Write projected rows with a stable header and Unix line endings.'''
    writer = csv.DictWriter(
        output,
        fieldnames=list(columns),
        extrasaction='ignore',
        lineterminator='\n',
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(project_row(row, columns))


def validate_request(
    fieldnames: Sequence[str],
    predicates: Sequence[Predicate],
    columns: Sequence[str],
) -> None:
    '''Fail before writing output when a requested name is absent.'''
    missing_columns = [column for column in columns if column not in fieldnames]
    if missing_columns:
        raise CsvSliceError('unknown column(s): ' + ', '.join(missing_columns))
    missing_predicates = [
        column for column, _ in predicates if column not in fieldnames
    ]
    if missing_predicates:
        raise CsvSliceError(
            'unknown predicate column(s): ' + ', '.join(missing_predicates)
        )


def slice_csv(
    input_path: Path,
    output: TextIO,
    predicates: Sequence[Predicate],
    columns: Sequence[str],
) -> None:
    '''Read input_path, filter rows, and write the projection to output.'''
    fieldnames, rows = read_csv(input_path)
    validate_request(fieldnames, predicates, columns)
    write_csv(matching_rows(rows, predicates), columns, output)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    '''Build the command-line parser and parse arguments.'''
    parser = argparse.ArgumentParser(
        prog='csvslice',
        description='Filter CSV rows by equality predicates and project columns.',
    )
    parser.add_argument('input', type=Path, help='CSV file to read')
    parser.add_argument(
        '--where',
        action='append',
        default=[],
        metavar='COLUMN=VALUE',
        help='equality predicate; repeat to require multiple matches',
    )
    parser.add_argument(
        '--columns',
        required=True,
        metavar='COL1,COL2',
        help='columns to keep, in output order',
    )
    parser.add_argument(
        '--output',
        type=Path,
        help='write to this path instead of standard output',
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    '''Run the command-line interface and return a process exit code.'''
    args = parse_args(argv)
    try:
        predicates = [parse_assignment(item) for item in args.where]
        columns = parse_columns(args.columns)
        if args.output is None:
            slice_csv(args.input, sys.stdout, predicates, columns)
        else:
            with args.output.open('w', newline='', encoding='utf-8') as handle:
                slice_csv(args.input, handle, predicates, columns)
    except (CsvSliceError, OSError) as exc:
        print(f'csvslice: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

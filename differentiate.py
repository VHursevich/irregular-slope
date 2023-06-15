"""Read a timestamp and value column from CSV. Send derivative estimates to stdout."""

import argparse
import csv
import sys
from dataclasses import astuple, fields

from series import Estimate, estimate


def read(stream, timestamp, value):
    csv_rows = csv.DictReader(stream)
    for name in (timestamp, value):
        if not csv_rows.fieldnames or csv_rows.fieldnames.count(name) != 1:
            raise ValueError(f"expected exactly one {name!r} column")
    for row in csv_rows:
        try:
            yield float(row[timestamp]), float(row[value])
        except (ValueError, TypeError) as error:
            raise ValueError(f"invalid reading on line {csv_rows.line_num}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time", default="time")
    parser.add_argument("--value", default="value")
    parser.add_argument("--window", type=int, default=9)
    parser.add_argument("--degree", type=int, default=2)
    parser.add_argument("--robust", type=int, default=0, metavar="ITERATIONS")
    parser.add_argument("--max-gap", type=float)
    a = parser.parse_args()
    try:
        rows = estimate(
            read(sys.stdin, a.time, a.value),
            window=a.window,
            degree=a.degree,
            iterations=a.robust,
            max_gap=a.max_gap,
        )
        writer = csv.writer(sys.stdout)
        writer.writerow([f.name for f in fields(Estimate)])
        writer.writerows(map(astuple, rows))
    except (ValueError, ArithmeticError, csv.Error) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()

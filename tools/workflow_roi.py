#!/usr/bin/env python3
"""Estimate potential time savings from automating recurring tasks.

This is a planning aid, not a guarantee of realized savings. All inputs are
assumptions supplied by the user; validate them against measured outcomes.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

REQUIRED_COLUMNS = (
    "task",
    "frequency_per_week",
    "minutes_per_run",
    "automatable_percent",
    "implementation_hours",
)


@dataclass(frozen=True)
class Estimate:
    task: str
    hours_saved_per_week: float
    break_even_weeks: float | None


def _number(value: str, column: str, line_number: int) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Line {line_number}: '{column}' must be a number; got {value!r}."
        ) from exc

    if not math.isfinite(parsed):
        raise ValueError(f"Line {line_number}: '{column}' must be finite.")
    return parsed


def estimate_row(row: dict[str, str], line_number: int) -> Estimate:
    """Validate one input row and return its estimated time savings."""
    task = (row.get("task") or "").strip()
    if not task:
        raise ValueError(f"Line {line_number}: 'task' must not be empty.")

    frequency = _number(row.get("frequency_per_week", ""), "frequency_per_week", line_number)
    minutes = _number(row.get("minutes_per_run", ""), "minutes_per_run", line_number)
    percentage = _number(row.get("automatable_percent", ""), "automatable_percent", line_number)
    effort = _number(row.get("implementation_hours", ""), "implementation_hours", line_number)

    if frequency < 0:
        raise ValueError(f"Line {line_number}: 'frequency_per_week' cannot be negative.")
    if minutes <= 0:
        raise ValueError(f"Line {line_number}: 'minutes_per_run' must be greater than zero.")
    if not 0 <= percentage <= 100:
        raise ValueError(f"Line {line_number}: 'automatable_percent' must be between 0 and 100.")
    if effort < 0:
        raise ValueError(f"Line {line_number}: 'implementation_hours' cannot be negative.")

    weekly_hours = frequency * minutes / 60 * percentage / 100
    break_even = effort / weekly_hours if weekly_hours > 0 else None
    return Estimate(task, weekly_hours, break_even)


def read_estimates(input_file: TextIO) -> list[Estimate]:
    """Read and validate estimates from a CSV stream."""
    reader = csv.DictReader(input_file)
    if reader.fieldnames is None:
        raise ValueError("The CSV file is empty or has no header row.")

    missing = [column for column in REQUIRED_COLUMNS if column not in reader.fieldnames]
    if missing:
        raise ValueError("Missing required CSV column(s): " + ", ".join(missing))

    estimates: list[Estimate] = []
    for line_number, row in enumerate(reader, start=2):
        if not row or not any((value or "").strip() for value in row.values()):
            continue
        estimates.append(estimate_row(row, line_number))

    return sorted(estimates, key=lambda item: item.hours_saved_per_week, reverse=True)


def write_estimates(estimates: list[Estimate], output_file: TextIO) -> None:
    """Write results in a stable CSV format."""
    writer = csv.writer(output_file)
    writer.writerow(
        ("task", "estimated_hours_saved_per_week", "estimated_break_even_weeks")
    )
    for item in estimates:
        break_even = (
            f"{item.break_even_weeks:.2f}"
            if item.break_even_weeks is not None
            else "not_applicable"
        )
        writer.writerow((item.task, f"{item.hours_saved_per_week:.2f}", break_even))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Estimate potential weekly time savings from workflow automation."
    )
    parser.add_argument("input", type=Path, help="Path to an input CSV file.")
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional output CSV path. Defaults to standard output.",
    )
    args = parser.parse_args()

    try:
        with args.input.open("r", encoding="utf-8-sig", newline="") as source:
            estimates = read_estimates(source)

        if args.output:
            with args.output.open("w", encoding="utf-8", newline="") as destination:
                write_estimates(estimates, destination)
        else:
            write_estimates(estimates, sys.stdout)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

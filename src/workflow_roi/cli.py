"""Command-line interface."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence, TextIO

from .calculator import calculate_workflow, summarize_portfolio
from .io import read_csv, read_json, write_csv, write_json, write_text
from .models import PortfolioSummary, WorkflowResult


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="workflow-roi",
        description=(
            "Estimate time and cost implications of recurring workflow "
            "automation from explicit CSV or JSON assumptions."
        ),
        epilog=(
            "Results are planning estimates, not guaranteed savings or "
            "financial advice. Review the methodology before relying on them."
        ),
    )
    parser.add_argument("input", type=Path, help="Input CSV or JSON file.")
    parser.add_argument(
        "--input-format", choices=("csv", "json"),
        help="Input format. Defaults to the file extension.",
    )
    parser.add_argument(
        "--format", choices=("text", "csv", "json"), default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--output", type=Path,
        help="Write output to this file instead of standard output.",
    )
    return parser


def _write(
    format_name: str,
    results: list[WorkflowResult],
    summary: PortfolioSummary,
    destination: TextIO,
) -> None:
    if format_name == "json":
        write_json(results, summary, destination)
    elif format_name == "csv":
        write_csv(results, destination)
    else:
        write_text(results, summary, destination)


def run(
    args: argparse.Namespace,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    input_format = args.input_format or args.input.suffix.lower().lstrip(".")
    if input_format not in ("csv", "json"):
        print(
            "Error: input must use a .csv or .json extension, or specify "
            "--input-format.",
            file=stderr,
        )
        return 2
    try:
        with args.input.open("r", encoding="utf-8-sig", newline="") as source:
            workflows = read_csv(source) if input_format == "csv" else read_json(source)
        results = [calculate_workflow(item) for item in workflows]
        results.sort(key=lambda item: item.net_hours_saved_per_week, reverse=True)
        summary = summarize_portfolio(results)
        if args.output:
            with args.output.open("w", encoding="utf-8", newline="") as destination:
                _write(args.format, results, summary, destination)
        else:
            _write(args.format, results, summary, stdout)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=stderr)
        return 2
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    return run(build_parser().parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())

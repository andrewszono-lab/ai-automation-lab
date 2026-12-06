"""CSV/JSON input and text/CSV/JSON output helpers."""
from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, fields
from typing import Any, TextIO

from .models import PortfolioSummary, WorkflowInput, WorkflowResult

REQUIRED_COLUMNS = tuple(item.name for item in fields(WorkflowInput))
DISCLAIMER = (
    "Estimates are based on user-supplied assumptions. They are not measured "
    "outcomes, guarantees, accounting advice, or financial advice."
)


def _as_number(value: Any, field_name: str, row_number: int) -> float:
    if isinstance(value, bool):
        raise ValueError(
            f"Row {row_number}: '{field_name}' must be numeric, not boolean."
        )
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Row {row_number}: '{field_name}' must be numeric; got {value!r}."
        ) from exc
    if not math.isfinite(number):
        raise ValueError(f"Row {row_number}: '{field_name}' must be finite.")
    return number


def workflow_from_mapping(
    row: dict[str, Any], row_number: int = 1
) -> WorkflowInput:
    task = row.get("task")
    if not isinstance(task, str) or not task.strip():
        raise ValueError(f"Row {row_number}: 'task' must not be empty.")
    values = {
        name: _as_number(row.get(name), name, row_number)
        for name in REQUIRED_COLUMNS if name != "task"
    }
    try:
        return WorkflowInput(task=task, **values)
    except ValueError as exc:
        raise ValueError(f"Row {row_number}: {exc}") from exc


def read_csv(source: TextIO) -> list[WorkflowInput]:
    reader = csv.DictReader(source)
    if reader.fieldnames is None:
        raise ValueError("CSV input is empty or has no header row.")
    missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
    if missing:
        raise ValueError("Missing required CSV columns: " + ", ".join(missing))
    workflows: list[WorkflowInput] = []
    for row_number, row in enumerate(reader, start=2):
        if not row or not any((value or "").strip() for value in row.values()):
            continue
        workflows.append(workflow_from_mapping(row, row_number))
    if not workflows:
        raise ValueError("Input contains no workflow rows.")
    return workflows


def read_json(source: TextIO) -> list[WorkflowInput]:
    try:
        payload = json.load(source)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON: {exc.msg} at line {exc.lineno}, column {exc.colno}."
        ) from exc
    if not isinstance(payload, list):
        raise ValueError("JSON input must be an array of workflow objects.")
    workflows: list[WorkflowInput] = []
    for row_number, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Row {row_number}: each JSON item must be an object.")
        workflows.append(workflow_from_mapping(item, row_number))
    if not workflows:
        raise ValueError("Input contains no workflow rows.")
    return workflows


def write_json(
    results: list[WorkflowResult],
    summary: PortfolioSummary,
    destination: TextIO,
) -> None:
    json.dump(
        {
            "disclaimer": DISCLAIMER,
            "results": [asdict(item) for item in results],
            "portfolio": asdict(summary),
        },
        destination,
        indent=2,
        ensure_ascii=False,
        allow_nan=False,
    )
    destination.write("\n")


def write_csv(results: list[WorkflowResult], destination: TextIO) -> None:
    columns = [item.name for item in fields(WorkflowResult)]
    writer = csv.DictWriter(destination, fieldnames=columns)
    writer.writeheader()
    for result in results:
        row = asdict(result)
        writer.writerow({key: "" if value is None else value for key, value in row.items()})


def write_text(
    results: list[WorkflowResult],
    summary: PortfolioSummary,
    destination: TextIO,
) -> None:
    destination.write("WORKFLOW AUTOMATION ESTIMATE\n")
    destination.write("=" * 29 + "\n")
    for item in results:
        payback = (
            f"{item.payback_months:.2f} months"
            if item.payback_months is not None
            else "not reached under current assumptions"
        )
        roi = (
            f"{item.first_year_roi_percent:.1f}%"
            if item.first_year_roi_percent is not None
            else "not applicable"
        )
        destination.write(
            f"\n{item.task}\n"
            f"  Baseline workload:       {item.baseline_hours_per_week:.2f} h/week\n"
            f"  Net time saved:          {item.net_hours_saved_per_week:.2f} h/week\n"
            f"  Gross value/month:       {item.gross_value_per_month:.2f}\n"
            f"  Recurring cost/month:    {item.recurring_cost_per_month:.2f}\n"
            f"  Net benefit/month:       {item.net_benefit_per_month:.2f}\n"
            f"  One-time setup cost:     {item.setup_cost:.2f}\n"
            f"  Payback:                 {payback}\n"
            f"  First-year ROI:          {roi}\n"
        )
    destination.write("\nPORTFOLIO\n")
    destination.write("-" * 29 + "\n")
    destination.write(f"Workflows:                 {summary.workflow_count}\n")
    destination.write(
        f"Net time saved:            {summary.net_hours_saved_per_week:.2f} h/week\n"
    )
    destination.write(
        f"Net benefit/month:         {summary.net_benefit_per_month:.2f}\n"
    )
    destination.write(
        f"First-year net benefit:    {summary.first_year_net_benefit:.2f}\n"
    )
    destination.write("\n" + DISCLAIMER + "\n")

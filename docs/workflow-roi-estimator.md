# Workflow ROI Estimator

## Purpose

The Workflow ROI Estimator is a small command-line planning tool. It helps compare recurring tasks by estimating how much time might be saved if a portion of each task were automated.

It is intentionally simple, dependency-free, and transparent about its assumptions.

## Input format

Provide a UTF-8 CSV with these columns:

| Column | Meaning | Constraint |
|---|---|---|
| `task` | Short task name | Required, non-empty |
| `frequency_per_week` | Number of times the task occurs per week | 0 or greater |
| `minutes_per_run` | Minutes spent each time | Greater than 0 |
| `automatable_percent` | Estimated share of task time that could be automated | 0–100 |
| `implementation_hours` | Estimated one-time implementation effort | 0 or greater |

A sample input file is available at [examples/workflows.csv](../examples/workflows.csv).

## Calculations

For each task:

`estimated_hours_saved_per_week = frequency_per_week × minutes_per_run ÷ 60 × automatable_percent ÷ 100`

`estimated_break_even_weeks = implementation_hours ÷ estimated_hours_saved_per_week`

If estimated weekly savings are zero, break-even is reported as `not_applicable`.

Results are sorted by estimated weekly time savings, from highest to lowest.

## Run it

```bash
python tools/workflow_roi.py examples/workflows.csv
```

Write results to a file:

```bash
python tools/workflow_roi.py examples/workflows.csv --output results.csv
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Assumptions and limitations

- Inputs are estimates supplied by the user, not measured performance data.
- Frequency and time per run are assumed to remain stable over time.
- The automatable percentage is a hypothesis that should be validated with a small pilot.
- The model does not include maintenance, monitoring, exception handling, licensing, infrastructure, or operational risk costs.
- Break-even is a simple time-only estimate; it is not a financial ROI calculation.
- The tool does not recommend automating a task where doing so would create unacceptable safety, privacy, compliance, or quality risks.

Use the output to decide what to investigate, not as a promise of realized savings.

# Workflow ROI Toolkit: user guide

## Installation

Requires Python 3.10 or newer. From a local checkout:

```bash
python -m pip install -e .
```

The runtime has no third-party dependencies.

## Commands

```bash
workflow-roi examples/workflows.csv
workflow-roi examples/workflows.csv --format json --output estimate.json
workflow-roi examples/workflows.csv --format csv --output estimate.csv
workflow-roi examples/workflows.json --format text
```

You can also run without installing the console command:

```bash
PYTHONPATH=src python -m workflow_roi examples/workflows.csv
```

Input format is inferred from a `.csv` or `.json` extension unless `--input-format` is supplied. Output defaults to readable text; CSV and JSON are supported for further analysis.

## Required input fields

Every CSV row or JSON object must contain:

| Field | Meaning |
|---|---|
| `task` | Non-empty workflow name |
| `frequency_per_week` | Occurrences per week, zero or greater |
| `minutes_per_run` | Current manual minutes per occurrence, greater than zero |
| `hourly_rate` | Assumed value of one hour of labour |
| `automatable_percent` | Share of task time targeted for automation, from 0 to 100 |
| `success_rate_percent` | Automated work completed without manual fallback, from 0 to 100 |
| `review_minutes_per_run` | Human review time per occurrence |
| `implementation_hours` | One-time implementation effort |
| `software_cost_per_month` | Recurring software cost |
| `maintenance_hours_per_month` | Ongoing monthly maintenance effort |

A JSON Schema is provided at [schemas/workflows.schema.json](../schemas/workflows.schema.json). The CLI validates input values itself and does not require a JSON Schema validator at runtime.

The hourly rate and software cost must use the same currency unit. The tool does not infer or convert currencies. The bundled example values are synthetic.

## Output fields

The report includes baseline workload, net time saved, gross monthly labour value, recurring costs, setup cost, monthly net benefit, simple payback, first-year net benefit, and first-year ROI.

Payback is shown only when monthly net benefit is positive. First-year ROI is undefined where the modelled first-year investment is zero.

## Validation and errors

Missing, malformed, boolean, non-finite, negative, or out-of-range numeric values are rejected. Errors identify the relevant row where possible. Empty inputs and unsupported file extensions return a command-line error rather than a traceback.

## Limitations

The tool is a transparent planning model, not an accounting system or a forecast. It omits taxes, discount rates, opportunity cost, downtime, training, change management, incident costs, and benefits other than time. Its results depend entirely on user-supplied assumptions. Validate assumptions with a small pilot before making purchasing or staffing decisions.

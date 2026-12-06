# Architecture

## Overview

Workflow ROI Toolkit is a local-first Python command-line application with deterministic calculations and no runtime network access.

## Data flow

1. The CLI selects CSV or JSON input based on an explicit flag or file extension.
2. The input layer converts each row/object into a validated `WorkflowInput`.
3. The calculator maps each input to a `WorkflowResult` using pure functions.
4. The portfolio calculator aggregates cash flows before deriving portfolio-level ratios.
5. The output layer serializes the results to text, CSV, or JSON.

## Modules

| Module | Responsibility |
|---|---|
| `models.py` | Immutable input, result, and portfolio data models; domain validation |
| `calculator.py` | Deterministic per-workflow and portfolio arithmetic |
| `io.py` | CSV/JSON parsing and text/CSV/JSON serialization |
| `cli.py` | Argument parsing, file handling, error reporting, and orchestration |
| `__main__.py` | Python module entry point |

## Design decisions

- **Local-first:** user input files remain on the user's machine.
- **Standard-library runtime:** no third-party package is needed to execute the application.
- **Pure calculation layer:** formulas can be tested without filesystem or network access.
- **Immutable data models:** validated assumptions and calculated outputs cannot be mutated accidentally.
- **Explicit failure behavior:** invalid inputs produce actionable errors; negative net savings are retained.
- **Portable interfaces:** CSV and JSON inputs/outputs support spreadsheet workflows and other tools.

## Boundaries

The toolkit does not execute automations, connect to SaaS accounts, store customer records, or make decisions on behalf of a user. Integrations may be explored in the future only with explicit scope, least-privilege access, human oversight, and documented data handling.

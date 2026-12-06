# AI & Automation Lab

**A practical open-source workbench for evaluating workflow automation with transparent assumptions.**

[![Quality checks](https://github.com/andrewszono-lab/ai-automation-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/andrewszono-lab/ai-automation-lab/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue.svg)](pyproject.toml)

AI & Automation Lab explores how AI and automation can be turned into dependable, measurable workflows. Its first maintained tool, **Workflow ROI Toolkit**, helps individuals and small teams compare recurring tasks before investing in automation.

> **Project maturity: Alpha.** This repository contains an installable Python package, a working command-line tool, automated tests, and public documentation. It does not currently claim production adoption, customer results, package downloads, or external contributors.

## The problem

Time-only automation estimates can be misleading. A process may require human review, fail and fall back to manual work, incur implementation effort, or create recurring software and maintenance costs. Ignoring these factors can make an automation opportunity look better than it is.

Workflow ROI Toolkit makes those assumptions explicit and reproducible. It is designed to help prioritize small experiments—not to make an investment or staffing decision automatically.

## What the toolkit does

- Estimates baseline workload and net time saved per week and month.
- Includes automation scope, successful completion rate, and human review effort.
- Includes one-time implementation effort, recurring software cost, and maintenance effort.
- Calculates gross monthly labour value, monthly net benefit, simple payback, and first-year net benefit and ROI.
- Aggregates multiple workflows using combined cash flows.
- Reads CSV or JSON and writes text, CSV, or JSON.
- Runs locally with Python's standard library; input files are not sent to a remote service.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/andrewszono-lab/ai-automation-lab.git
cd ai-automation-lab
python -m pip install -e .
workflow-roi examples/workflows.csv
```

Use the bundled JSON input:

```bash
workflow-roi examples/workflows.json --format json
```

Export machine-readable output:

```bash
workflow-roi examples/workflows.csv --format json --output estimate.json
workflow-roi examples/workflows.csv --format csv --output estimate.csv
```

Run without installing the console command:

```bash
PYTHONPATH=src python -m workflow_roi examples/workflows.csv
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

## Example data and schema

The sample CSV and JSON files use synthetic values and do not represent a customer or measured deployment. The JSON input contract is documented in [schemas/workflows.schema.json](schemas/workflows.schema.json).

## Calculation model

A simplified per-occurrence calculation is:

`net minutes saved = manual minutes × automation share × success rate − human review minutes`

The full model includes frequency, implementation effort, software cost, maintenance effort, and portfolio-level calculations. See [the methodology](docs/METHODOLOGY.md) and [user guide](docs/workflow-roi-estimator.md) before relying on estimates.

## Repository map

```text
src/workflow_roi/       Package, calculations, input/output, and CLI
tests/                  Unit and command-line tests
examples/               Synthetic CSV and JSON inputs
schemas/                Machine-readable JSON input schema
docs/                   User guide, methodology, architecture, validation
.github/workflows/      Multi-version continuous integration
```

## Responsible use

This tool is a planning aid, not accounting software, financial advice, or a forecast. Results depend on assumptions supplied by the user. Validate them with a controlled pilot. Negative time savings remain visible rather than being hidden. Review [the automation readiness checklist](docs/automation-readiness-checklist.md), especially for workflows involving sensitive data or consequential actions.

## Project status and impact

The project is in alpha and is building its first public utility. Its current, verifiable contribution is an installable local tool with documented formulas, input validation, automated tests, and a reproducible CI workflow.

Reach and practical impact will be reported only when evidence exists. Views, stars, clones, downloads, active users, external contributors, and measured time savings are distinct metrics and will not be conflated. See [measurement policy](docs/MEASUREMENT.md).

## Contributing

Issues and focused pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) first. Bug reports should include a minimal example with synthetic data and the Python version.

## Security

The current tool runs locally and does not transmit input files. Do not commit credentials or private operational data. See [SECURITY.md](SECURITY.md).

## Roadmap and changes

- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Pilot validation plan](docs/validation-plan.md)

## License

MIT. See [LICENSE](LICENSE).

import io
import json
import tempfile
import unittest
from pathlib import Path

from workflow_roi.calculator import calculate_workflow, summarize_portfolio
from workflow_roi.cli import build_parser, run
from workflow_roi.io import read_csv, read_json, write_json
from workflow_roi.models import WorkflowInput

HEADER = (
    "task,frequency_per_week,minutes_per_run,hourly_rate,"
    "automatable_percent,success_rate_percent,review_minutes_per_run,"
    "implementation_hours,software_cost_per_month,maintenance_hours_per_month\n"
)


def sample_workflow(**overrides):
    values = {
        "task": "Weekly report",
        "frequency_per_week": 5,
        "minutes_per_run": 30,
        "hourly_rate": 30,
        "automatable_percent": 80,
        "success_rate_percent": 90,
        "review_minutes_per_run": 3,
        "implementation_hours": 4,
        "software_cost_per_month": 20,
        "maintenance_hours_per_month": 1,
    }
    values.update(overrides)
    return WorkflowInput(**values)


class ModelTests(unittest.TestCase):
    def test_rejects_empty_task(self):
        with self.assertRaisesRegex(ValueError, "task"):
            sample_workflow(task=" ")

    def test_rejects_boolean_numeric_value(self):
        with self.assertRaisesRegex(ValueError, "not boolean"):
            sample_workflow(frequency_per_week=True)

    def test_rejects_non_finite_value(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            sample_workflow(hourly_rate=float("inf"))

    def test_rejects_percentage_outside_range(self):
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            sample_workflow(success_rate_percent=101)

    def test_rejects_negative_cost(self):
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            sample_workflow(software_cost_per_month=-1)

    def test_rejects_zero_run_duration(self):
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            sample_workflow(minutes_per_run=0)


class CalculatorTests(unittest.TestCase):
    def test_accounts_for_success_and_human_review(self):
        result = calculate_workflow(sample_workflow())
        self.assertAlmostEqual(result.baseline_hours_per_week, 2.5)
        self.assertAlmostEqual(result.net_hours_saved_per_week, 1.55)
        self.assertAlmostEqual(result.net_hours_saved_per_month, 1.55 * 52 / 12)
        self.assertAlmostEqual(result.gross_value_per_month, 1.55 * 52 / 12 * 30)
        self.assertAlmostEqual(result.recurring_cost_per_month, 50)
        self.assertAlmostEqual(result.setup_cost, 120)
        self.assertAlmostEqual(result.net_benefit_per_month, 1.55 * 52 / 12 * 30 - 50)
        self.assertIsNotNone(result.payback_months)

    def test_review_overhead_can_make_savings_negative(self):
        result = calculate_workflow(sample_workflow(review_minutes_per_run=40))
        self.assertLess(result.net_hours_saved_per_week, 0)
        self.assertLess(result.net_benefit_per_month, 0)
        self.assertIsNone(result.payback_months)

    def test_zero_automation_success_has_no_savings(self):
        result = calculate_workflow(sample_workflow(success_rate_percent=0))
        self.assertLess(result.net_hours_saved_per_week, 0)

    def test_zero_setup_cost_has_zero_payback_when_profitable(self):
        result = calculate_workflow(sample_workflow(
            implementation_hours=0,
            software_cost_per_month=0,
            maintenance_hours_per_month=0,
        ))
        self.assertEqual(result.payback_months, 0)

    def test_portfolio_combines_cash_flows_before_ratios(self):
        first = calculate_workflow(sample_workflow())
        second = calculate_workflow(sample_workflow(task="Email", frequency_per_week=2))
        summary = summarize_portfolio([first, second])
        self.assertEqual(summary.workflow_count, 2)
        self.assertAlmostEqual(
            summary.net_hours_saved_per_week,
            first.net_hours_saved_per_week + second.net_hours_saved_per_week,
        )
        self.assertAlmostEqual(
            summary.net_benefit_per_month,
            first.net_benefit_per_month + second.net_benefit_per_month,
        )

    def test_empty_portfolio_is_defined(self):
        summary = summarize_portfolio([])
        self.assertEqual(summary.workflow_count, 0)
        self.assertIsNone(summary.payback_months)
        self.assertIsNone(summary.first_year_roi_percent)


class InputOutputTests(unittest.TestCase):
    def test_reads_csv(self):
        workflows = read_csv(io.StringIO(HEADER + "Report,5,30,30,80,90,3,4,20,1\n"))
        self.assertEqual(len(workflows), 1)
        self.assertEqual(workflows[0].task, "Report")

    def test_rejects_missing_csv_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing required"):
            read_csv(io.StringIO("task,frequency_per_week\nTask,1\n"))

    def test_reports_bad_csv_row(self):
        with self.assertRaisesRegex(ValueError, "Row 2"):
            read_csv(io.StringIO(HEADER + "Report,nope,30,30,80,90,3,4,20,1\n"))

    def test_reads_json_array(self):
        payload = [{
            "task": "Report", "frequency_per_week": 5, "minutes_per_run": 30,
            "hourly_rate": 30, "automatable_percent": 80,
            "success_rate_percent": 90, "review_minutes_per_run": 3,
            "implementation_hours": 4, "software_cost_per_month": 20,
            "maintenance_hours_per_month": 1,
        }]
        self.assertEqual(len(read_json(io.StringIO(json.dumps(payload)))), 1)

    def test_rejects_non_array_json(self):
        with self.assertRaisesRegex(ValueError, "array"):
            read_json(io.StringIO('{"task":"Report"}'))

    def test_json_output_includes_disclaimer_and_portfolio(self):
        result = calculate_workflow(sample_workflow())
        summary = summarize_portfolio([result])
        output = io.StringIO()
        write_json([result], summary, output)
        payload = json.loads(output.getvalue())
        self.assertIn("disclaimer", payload)
        self.assertEqual(payload["portfolio"]["workflow_count"], 1)

    def test_cli_writes_json_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "workflows.csv"
            output = Path(directory) / "estimate.json"
            source.write_text(HEADER + "Report,5,30,30,80,90,3,4,20,1\n", encoding="utf-8")
            args = build_parser().parse_args([
                str(source), "--format", "json", "--output", str(output)
            ])
            self.assertEqual(run(args), 0)
            self.assertEqual(
                json.loads(output.read_text(encoding="utf-8"))["portfolio"]["workflow_count"],
                1,
            )

    def test_cli_returns_clean_error_for_missing_file(self):
        stderr = io.StringIO()
        args = build_parser().parse_args(["/no/such/file.csv"])
        self.assertEqual(run(args, io.StringIO(), stderr), 2)
        self.assertIn("Error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

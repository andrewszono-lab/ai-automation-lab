import io
import unittest

from tools.workflow_roi import estimate_row, read_estimates, write_estimates


class EstimateRowTests(unittest.TestCase):
    def test_calculates_weekly_savings_and_break_even(self):
        result = estimate_row(
            {
                "task": "Weekly report",
                "frequency_per_week": "5",
                "minutes_per_run": "30",
                "automatable_percent": "80",
                "implementation_hours": "4",
            },
            2,
        )
        self.assertEqual(result.task, "Weekly report")
        self.assertAlmostEqual(result.hours_saved_per_week, 2.0)
        self.assertAlmostEqual(result.break_even_weeks, 2.0)

    def test_zero_automatable_percentage_has_no_break_even(self):
        result = estimate_row(
            {
                "task": "Manual review",
                "frequency_per_week": "2",
                "minutes_per_run": "15",
                "automatable_percent": "0",
                "implementation_hours": "3",
            },
            2,
        )
        self.assertEqual(result.hours_saved_per_week, 0)
        self.assertIsNone(result.break_even_weeks)

    def test_rejects_invalid_percentage(self):
        row = {
            "task": "Task",
            "frequency_per_week": "1",
            "minutes_per_run": "10",
            "automatable_percent": "120",
            "implementation_hours": "1",
        }
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            estimate_row(row, 2)

    def test_rejects_negative_frequency(self):
        row = {
            "task": "Task",
            "frequency_per_week": "-1",
            "minutes_per_run": "10",
            "automatable_percent": "50",
            "implementation_hours": "1",
        }
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            estimate_row(row, 2)

    def test_rejects_non_finite_values(self):
        row = {
            "task": "Task",
            "frequency_per_week": "nan",
            "minutes_per_run": "10",
            "automatable_percent": "50",
            "implementation_hours": "1",
        }
        with self.assertRaisesRegex(ValueError, "must be finite"):
            estimate_row(row, 2)


class CsvTests(unittest.TestCase):
    def test_reads_sorts_and_writes_csv(self):
        source = io.StringIO(
            "task,frequency_per_week,minutes_per_run,automatable_percent,implementation_hours\n"
            "Email triage,5,12,50,2\n"
            "Weekly report,2,60,75,3\n"
        )
        estimates = read_estimates(source)
        self.assertEqual(estimates[0].task, "Weekly report")

        output = io.StringIO()
        write_estimates(estimates, output)
        self.assertIn("estimated_hours_saved_per_week", output.getvalue())
        self.assertIn("Weekly report,1.50,2.00", output.getvalue())

    def test_rejects_missing_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing required"):
            read_estimates(io.StringIO("task,frequency_per_week\nTask,1\n"))


if __name__ == "__main__":
    unittest.main()

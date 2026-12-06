"""Pure calculation functions; no network or filesystem side effects."""
from __future__ import annotations

from collections.abc import Iterable
from .models import PortfolioSummary, WorkflowInput, WorkflowResult

WEEKS_PER_MONTH = 52.0 / 12.0
MONTHS_PER_YEAR = 12.0


def calculate_workflow(workflow: WorkflowInput) -> WorkflowResult:
    """Estimate time and cost outcomes from user-supplied assumptions.

    Failed automated runs are assumed to require the original manual effort.
    Review time is incurred on every run. Negative savings remain visible.
    """
    automated_share = workflow.automatable_percent / 100.0
    success_rate = workflow.success_rate_percent / 100.0
    saved_minutes_per_run = (
        workflow.minutes_per_run * automated_share * success_rate
        - workflow.review_minutes_per_run
    )
    net_hours_week = workflow.frequency_per_week * saved_minutes_per_run / 60.0
    baseline_hours_week = (
        workflow.frequency_per_week * workflow.minutes_per_run / 60.0
    )
    net_hours_month = net_hours_week * WEEKS_PER_MONTH
    gross_value = net_hours_month * workflow.hourly_rate
    maintenance_cost = (
        workflow.maintenance_hours_per_month * workflow.hourly_rate
    )
    recurring_cost = workflow.software_cost_per_month + maintenance_cost
    setup_cost = workflow.implementation_hours * workflow.hourly_rate
    net_monthly = gross_value - recurring_cost
    first_year_net = net_monthly * MONTHS_PER_YEAR - setup_cost
    first_year_investment = setup_cost + recurring_cost * MONTHS_PER_YEAR
    roi = (
        first_year_net / first_year_investment * 100.0
        if first_year_investment > 0 else None
    )
    payback = (
        setup_cost / net_monthly if setup_cost > 0 else 0.0
    ) if net_monthly > 0 else None

    return WorkflowResult(
        task=workflow.task.strip(),
        baseline_hours_per_week=baseline_hours_week,
        net_hours_saved_per_week=net_hours_week,
        net_hours_saved_per_month=net_hours_month,
        gross_value_per_month=gross_value,
        recurring_cost_per_month=recurring_cost,
        setup_cost=setup_cost,
        net_benefit_per_month=net_monthly,
        payback_months=payback,
        first_year_net_benefit=first_year_net,
        first_year_roi_percent=roi,
    )


def summarize_portfolio(
    results: Iterable[WorkflowResult],
) -> PortfolioSummary:
    """Aggregate cash flows before calculating portfolio payback and ROI."""
    items = tuple(results)
    baseline = sum(item.baseline_hours_per_week for item in items)
    saved = sum(item.net_hours_saved_per_week for item in items)
    gross = sum(item.gross_value_per_month for item in items)
    recurring = sum(item.recurring_cost_per_month for item in items)
    setup = sum(item.setup_cost for item in items)
    net_monthly = gross - recurring
    first_year_net = net_monthly * MONTHS_PER_YEAR - setup
    investment = setup + recurring * MONTHS_PER_YEAR
    roi = first_year_net / investment * 100.0 if investment > 0 else None
    payback = (setup / net_monthly if setup > 0 else 0.0) if net_monthly > 0 else None
    return PortfolioSummary(
        workflow_count=len(items),
        baseline_hours_per_week=baseline,
        net_hours_saved_per_week=saved,
        gross_value_per_month=gross,
        recurring_cost_per_month=recurring,
        setup_cost=setup,
        net_benefit_per_month=net_monthly,
        payback_months=payback,
        first_year_net_benefit=first_year_net,
        first_year_roi_percent=roi,
    )

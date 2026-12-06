"""Validated domain models."""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WorkflowInput:
    """Explicit assumptions for one recurring workflow.

    Hourly rate and software cost must use the same currency unit.
    Percentages are expressed from 0 to 100.
    """
    task: str
    frequency_per_week: float
    minutes_per_run: float
    hourly_rate: float
    automatable_percent: float
    success_rate_percent: float
    review_minutes_per_run: float
    implementation_hours: float
    software_cost_per_month: float
    maintenance_hours_per_month: float

    def __post_init__(self) -> None:
        if not isinstance(self.task, str) or not self.task.strip():
            raise ValueError("task must be a non-empty string")
        numeric_fields = (
            "frequency_per_week", "minutes_per_run", "hourly_rate",
            "automatable_percent", "success_rate_percent",
            "review_minutes_per_run", "implementation_hours",
            "software_cost_per_month", "maintenance_hours_per_month",
        )
        for name in numeric_fields:
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be numeric, not boolean")
            if not math.isfinite(float(value)):
                raise ValueError(f"{name} must be finite")
            if value < 0:
                raise ValueError(f"{name} cannot be negative")
        if self.minutes_per_run <= 0:
            raise ValueError("minutes_per_run must be greater than zero")
        for name in ("automatable_percent", "success_rate_percent"):
            if not 0 <= getattr(self, name) <= 100:
                raise ValueError(f"{name} must be between 0 and 100")


@dataclass(frozen=True, slots=True)
class WorkflowResult:
    task: str
    baseline_hours_per_week: float
    net_hours_saved_per_week: float
    net_hours_saved_per_month: float
    gross_value_per_month: float
    recurring_cost_per_month: float
    setup_cost: float
    net_benefit_per_month: float
    payback_months: float | None
    first_year_net_benefit: float
    first_year_roi_percent: float | None


@dataclass(frozen=True, slots=True)
class PortfolioSummary:
    workflow_count: int
    baseline_hours_per_week: float
    net_hours_saved_per_week: float
    gross_value_per_month: float
    recurring_cost_per_month: float
    setup_cost: float
    net_benefit_per_month: float
    payback_months: float | None
    first_year_net_benefit: float
    first_year_roi_percent: float | None

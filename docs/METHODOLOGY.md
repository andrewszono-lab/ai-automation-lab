# Calculation methodology

## Purpose

The toolkit screens recurring tasks for automation opportunities by making assumptions explicit. It is an early-stage planning aid, not an accounting system, investment recommendation, or guarantee of savings.

## Per-occurrence model

Let:
- (M) = baseline manual minutes per occurrence
- (A) = share of task time targeted for automation
- (S) = successful completion rate of the automated portion
- (R) = human review minutes per occurrence

Estimated net minutes saved:

`saved_minutes = M × A × S − R`

An unsuccessful automated run is assumed to require the original manual effort. Human review is charged on every occurrence. Review overhead can therefore produce negative net time savings; negative results are deliberately retained.

## Time calculations

`baseline_hours_per_week = frequency_per_week × M ÷ 60`

`net_hours_saved_per_week = frequency_per_week × saved_minutes ÷ 60`

Monthly values use an average of 52/12 weeks per month.

## Financial calculations

Let (W) be net hours saved per month, (H) the assumed hourly labour value, (C_s) the monthly software cost, (C_m) the maintenance effort in hours multiplied by the hourly rate, and (I) the implementation effort in hours multiplied by that rate.

`gross_value_per_month = W × H`

`recurring_cost_per_month = C_s + C_m`

`net_benefit_per_month = gross_value_per_month − recurring_cost_per_month`

`setup_cost = I`

`first_year_net_benefit = 12 × net_benefit_per_month − setup_cost`

`first_year_investment = setup_cost + 12 × recurring_cost_per_month`

`first_year_roi_percent = first_year_net_benefit ÷ first_year_investment × 100`

First-year ROI is undefined when first-year investment is zero. Payback is shown only when monthly net benefit is positive. Zero setup effort has zero-month payback under a positive net benefit.

The hourly rate and software cost must use the same currency unit. No currency is inferred or converted.

## Portfolio aggregation

Portfolio payback and ROI are calculated from combined cash flows. The tool does not average workflow-level ratios.

## Required validation

Frequency and manual duration should be measured over a representative period. Automation scope, success rate, fallback handling, review time, implementation effort, software charges, and maintenance effort should be checked in a controlled pilot.

## Exclusions

Taxes, discount rates, inflation, ramp-up, seasonality, downtime, training, governance, incident handling, integration risk, switching costs, opportunity cost, and non-time benefits are outside the model. Workflow independence is assumed.

## Recommended evaluation

1. Record a baseline.
2. Define the automation boundary and exception policy.
3. Measure successful runs, fallback runs, and review time.
4. Include setup, subscription, and maintenance effort.
5. Compare observed outcomes with the original estimates.
6. Publish negative or inconclusive findings as well as positive ones.

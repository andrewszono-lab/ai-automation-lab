# Automation readiness checklist

Use this checklist before implementing an automation. A high estimated time saving does not override safety, privacy, or operational constraints.

## Process clarity
- [ ] The process has a named owner.
- [ ] Inputs, outputs, decision points, and exceptions are documented.
- [ ] Baseline volume and handling time have been measured.
- [ ] The process is stable enough to test.

## Data and access
- [ ] Data classification and permitted use are understood.
- [ ] Credentials are stored in an approved secret manager, never in source control.
- [ ] Access follows least-privilege principles.
- [ ] Personal or customer data is minimized.

## Risk and oversight
- [ ] Failure modes and their consequences are documented.
- [ ] Human approval exists for consequential or irreversible actions.
- [ ] A rollback or manual fallback is available.
- [ ] Logs avoid sensitive payloads and support investigation.
- [ ] Monitoring and escalation ownership are defined.

## Pilot design
- [ ] Success, failure, and exception rates are measured separately.
- [ ] Human review time is included in evaluation.
- [ ] Pilot scope and stop conditions are agreed in advance.
- [ ] Results are compared with baseline using the same method.
- [ ] Findings and limitations are documented before wider rollout.

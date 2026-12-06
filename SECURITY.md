# Security Policy

## Scope

This repository is an early-stage collection of documentation and small prototypes. Security practices will evolve as the project adds features and dependencies.

## Reporting a concern

Please do not publish credentials, access tokens, private keys, personal data, or exploitable details in a public issue.

Use GitHub's private vulnerability reporting feature for this repository when available. If it is not enabled, contact the repository owner through the contact information on the GitHub profile and share only the minimum information needed to begin a private discussion.

## Current safeguards

- The initial workflow estimator runs locally and uses only Python's standard library.
- The estimator does not transmit input data to a remote service.
- Sample data is synthetic and contains no personal or customer information.
- Secrets and local environment files are excluded through the repository's ignore rules.

## Supported versions

Only the current default branch is maintained at this stage. No production deployment or service-level security guarantee is claimed.

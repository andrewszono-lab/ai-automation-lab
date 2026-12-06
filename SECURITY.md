# Security policy

## Scope

This repository contains a local command-line estimation tool. It does not currently connect to external services or transmit input files.

## Reporting

Do not publish credentials, private keys, personal data, customer records, or exploitable details in a public issue. Use GitHub's private vulnerability reporting feature if enabled. Otherwise contact the repository owner through the public GitHub profile and share only the minimum information needed for private review.

## Current safeguards
- The runtime has no third-party dependencies.
- Sample data is illustrative and contains no customer information.
- Input files are processed locally.
- CI uses read-only repository contents permissions.
- Secrets and local environment files are excluded by .gitignore.

## Supported versions

Only the current default branch is maintained while the project is in alpha. No hosted service or production deployment is offered.

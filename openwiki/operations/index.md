# Files

- [CI and automation](ci-and-automation.md) - GitHub Actions in this repo: the psd-ci reusable pipeline (lint plus the test-command list, including the enrollment pytest run), the SHA-pin enforcement scripts, security scan, the @claude and Claude review workflows, the weekly OpenWiki update at the v1.24.0 reusable pin, dependency-bump automation, and the release tags.
- [Cloud routines (triage, lfg, pr-fix)](cloud-routines.md) - How the three autonomous Claude Code cloud routines work: the shared psd-automation environment, in-session bootstrap that materializes plugin agents and skills, each routine's cadence, label state machines, protected-path rules and the manual copy-to-cloud update process.

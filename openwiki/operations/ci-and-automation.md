---
type: Operations
title: CI and automation
description: "GitHub Actions in this repo: the psd-ci reusable pipeline (lint plus the test-command list, including the enrollment pytest run), the SHA-pin enforcement scripts, security scan, the @claude and Claude review workflows, the weekly OpenWiki update at the v1.24.0 reusable pin, dependency-bump automation, and the release tags."
tags: [ci, github-actions, testing, security-scan, release, openwiki, gitleaks, dependabot]
openwiki:
  roles: [delivery, testing, operations]
  change_kinds: [ci, release, test-command]
  source_paths:
    - .github/workflows/psd-ci.yml
    - .github/workflows/security-scan.yml
    - .github/workflows/claude-code-review.yml
    - .github/workflows/claude.yml
    - .github/workflows/openwiki-update.yml
    - .github/workflows/dependabot-auto-merge.yml
    - .github/workflows/parentsquare-cli-release.yml
    - .github/workflows/classintercom-cli-release.yml
    - .github/dependabot.yml
    - .gitleaksignore
    - ci/check-workflow-pins.js
    - ci/check-marketplace-pins.js
  test_paths:
    - plugins/psd-productivity/skills/parentsquare/cli
    - plugins/psd-productivity/skills/class-intercom/cli
    - plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js
    - plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py
    - plugins/psd-productivity/skills/enrollment/tests
    - ci/check-marketplace-pins.test.js
    - ci/check-workflow-pins.test.js
  invariants:
    - psd-ci test-command runs six test invocations (two Go suites, the atrium bun suite, bun test ci/, the brand pytest suite and the enrollment pytest suite) plus the two pin checks; plugins/collab/test is deliberately not run in CI.
    - Object-typed third-party marketplace sources must be SHA-pinned; ci/check-marketplace-pins.js exits 1 and names each unpinned entry.
    - Every GitHub Actions uses: ref in .github/workflows must be a full 40-character lowercase commit SHA (org reusable workflows included); ci/check-workflow-pins.js exits 1 and names each file:line that is not.
    - gitleaks findings not fingerprinted in .gitleaksignore fail the security scan.
    - The claude.yml @claude job runs only for comment, review or issue authors with author_association OWNER, MEMBER or COLLABORATOR.
  validation_commands:
    - "bun ci/check-workflow-pins.js"
    - "shellcheck --severity=error $(git ls-files '*.sh')"
    - "claude plugin validate ."
    - "bun test ci/"
verified:
  - by: openwiki/0.9.0
    at: 2026-12-14T08:02:02.378Z
sources:
  - id: openwiki-source-79b37831c9c81206da1d88ec
    resource: repo://.github/dependabot.yml
  - id: openwiki-source-be5cf73d76241cd97cfddc1d
    resource: repo://.github/workflows/claude-code-review.yml
  - id: openwiki-source-13781be5db8178fdbc9f2f9b
    resource: repo://.github/workflows/claude.yml
  - id: openwiki-source-0767dcdcf3570ba72e794f9b
    resource: repo://.github/workflows/dependabot-auto-merge.yml
  - id: openwiki-source-6d4b4e707b8d60b6ccfa3425
    resource: repo://.github/workflows/openwiki-update.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-2ec11422580d5c42b11b6396
    resource: repo://.github/workflows/security-scan.yml
  - id: openwiki-source-b2a5d2c3a1de1c425c34e169
    resource: repo://.gitleaksignore
  - id: openwiki-source-8037e2358a2c4f9b2c722a11
    resource: repo://AGENTS.md
  - id: openwiki-source-01a5c5081c3faa596f9b20f2
    resource: repo://ci/check-marketplace-pins.js
  - id: openwiki-source-aaeec37dfc5350e77fd1f552
    resource: repo://ci/check-workflow-pins.js
  - id: openwiki-source-41a7d58cc66848ab115080bc
    resource: repo://ci/check-workflow-pins.test.js
generated: { by: "openwiki/0.9.0", at: "2026-12-14T08:02:02.378Z" }
---

# CI and automation

Most workflows are thin callers of PSD401 org reusable workflows (`PSD401/.github/.github/workflows/reusable-*.yml`). Every `uses:` ref is pinned to a full commit SHA, with the release tag kept as a trailing comment. The psd-ci, openwiki-update and claude-review callers pin the reusable at `35a8234be2dc3e8908785380f1d0ddd45b9f848d` (`# v1.24.0`); the security-scan caller pins a different reusable release (v1.22.4), and dependabot-auto-merge pins v1.23.0. GitHub-owned actions such as `actions/checkout` and `actions/setup-go` and third-party actions such as `anthropics/claude-code-action` are SHA-pinned the same way.

## Workflow map

| Workflow | Trigger | What it does |
|---|---|---|
| `psd-ci.yml` | `pull_request` only | Calls the org `reusable-psd-ci.yml` with repo-specific install, lint and test commands (see below). It does not re-run on push to `main`, because a check does not re-run after the merge. |
| `security-scan.yml` | PR, push to `main`, Mondays 09:00 UTC, manual | Calls the org `reusable-security-scan.yml` (v1.22.4). `.gitleaksignore` is a reviewed baseline of historical false positives; new findings still fail. |
<!-- openwiki: broken internal link [../workflows/plan-lfg-evolve.md#lfg-phases] heading anchor "lfg-phases" does not exist in "../workflows/plan-lfg-evolve.md". Fix the href or restore the target, then delete this comment. -->
| `claude-code-review.yml` | PR opened, synchronize, ready for review, reopened; skipped for `dependabot[bot]` | Calls the org `reusable-claude-review.yml` (v1.24.0) with `BEDROCK_API_KEY`, granting `id-token: write`. Dependabot is excluded because it cannot receive that permission (the reusable fails at startup). This is one of the AI reviewers [`/lfg` waits for](../workflows/plan-lfg-evolve.md#lfg-phases). |
| `claude.yml` | `@claude` mentions in issue comments, review comments, review bodies, and issues opened or assigned | Runs `anthropics/claude-code-action` (v1.0.294). The job-level `if:` admits only `OWNER`, `MEMBER` or `COLLABORATOR` authors (see [@claude gate](#the-claude-gate)). |
| `dependabot-auto-merge.yml` | `pull_request` from `dependabot[bot]` | Calls the org `reusable-dependabot-auto-merge.yml` (v1.23.0) with squash merging. Only the narrow update classes described under [Dependency-bump automation](#dependency-bump-automation) merge without a person. |
| `openwiki-update.yml` | `workflow_dispatch` and Mondays 08:00 UTC; no push trigger | Calls the org `reusable-openwiki.yml` (v1.24.0) to regenerate `openwiki/`. See [OpenWiki update](#openwiki-update-schedule). |
| `parentsquare-cli-release.yml`, `classintercom-cli-release.yml` | tag `parentsquare-cli-v*` / `classintercom-cli-v*`, or manual | Cross-build and publish gz binaries; see [Go CLI skills](../integrations/go-cli-skills.md). |

## Action pinning

The rule is enforced by `ci/check-workflow-pins.js`. It runs in two places: as a step of `psd-ci.yml`'s `test-command` (`bun ci/check-workflow-pins.js`), and inside `bun test ci/`, where the test "this repo's workflows are all pinned" fails if any file in `.github/workflows` has an unpinned ref. The script scans every `.github/workflows/*.yml` `uses:` line and fails on:

- any ref whose `@` suffix is not `[0-9a-f]{40}`. Tags such as `@v7`, branches such as `@main`, short SHAs and uppercase SHAs all fail;
- a `uses:` with no ref at all;
- `docker://` images without an `@sha256:` digest.

Local `./` refs are exempt, and commented-out `uses:` lines are ignored. The older `@main` plus `zizmor: ignore[unpinned-uses]` pattern is gone. Dependabot's `github-actions` ecosystem (`.github/dependabot.yml`, weekly) watches these refs for updates.

Third-party marketplace entries follow the same rule through `ci/check-marketplace-pins.js`. For each `plugins[]` entry in `.claude-plugin/marketplace.json` whose `source` is an object of type `github`, `url` or `git-subdir`, the script requires a `sha` that is a full 40-character lowercase commit SHA, and exits 1 naming each unpinned entry. Relative-path sources such as `./plugins/psd-productivity` are this repo's own plugins and are exempt. The current catalog uses only relative-path sources, so the check passes on it today. The rule matches `psd-dev-standards` standards/06.

## What CI runs (`psd-ci.yml`)

Install: `uv` 0.12.17 via `pipx`, `bun` 1.4.2 via npm, and Go from the runner. The root has no lockfile, so the reusable installs no runtime automatically. Go fetches the toolchain declared in each CLI's `go.mod` (`toolchain go1.27.4`) itself.

- **Lint:** `gofmt -l` must print nothing and `go vet ./...` must pass in both Go CLI directories (`parentsquare/cli` and `class-intercom/cli`); `shellcheck --severity=error` runs over every tracked `*.sh`.
- **Tests (`test-command`, in order):**
  1. `go test ./...` in `plugins/psd-productivity/skills/parentsquare/cli`;
  2. `go test ./...` in `plugins/psd-productivity/skills/class-intercom/cli`;
  3. `bun test plugins/psd-productivity/skills/psd-atrium/`;
  4. `bun test ci/`;
  5. `bun ci/check-marketplace-pins.js`;
  6. `bun ci/check-workflow-pins.js`;
  7. `uv run --with pytest pytest -q test_brand.py` in `plugins/psd-productivity/skills/psd-brand-guidelines`;
  8. `uv run --with pytest --with markdown pytest -q tests/` in `plugins/psd-productivity/skills/enrollment`, which runs the enrollment cycle's Python tests (see [P223 enrollment cycle](../workflows/p223-enrollment-cycle.md)).

- **Not run:** `plugins/collab/test` is deliberately excluded. It needs the `claude-code/testing` runtime and is owned upstream (see [collab plugin](../integrations/collab-plugin.md)). `psd-coding-system` is markdown and shell only and has no suite. Other suites in the repo are not in `test-command` either. For the full suite map, see [Test suites](../testing/test-suites.md).

Adding a new test suite means adding it to `test-command`; otherwise it never gates a PR.

## The @claude gate

`claude.yml` is triggered by four events: `issue_comment` (created), `pull_request_review_comment` (created), `issues` (opened, assigned) and `pull_request_review` (submitted). The repo is public, so the job's `if:` is the first gate. It runs only when the mention is in the body of a comment, review or issue, or in the title of an issue, and the author's `author_association` is `OWNER`, `MEMBER` or `COLLABORATOR`. Non-trusted users never reach the job, so it never receives the OAuth token (`CLAUDE_CODE_OAUTH_TOKEN`) or OIDC (`id-token: write`).

If a PSD member's `@claude` is silently skipped, check the run's `author_association` first; some repos report private org members as `NONE`. Do not widen the list to `CONTRIBUTOR` or `NONE`. The `issue_comment` trigger carries an accepted zizmor `dangerous-triggers` ignore for this reason. The checkout uses `persist-credentials: false`, and the job grants `actions: read` so Claude can read CI results on PRs.

## OpenWiki update schedule

`openwiki-update.yml` runs on `workflow_dispatch` and on the cron `0 8 * * 1` (Mondays 08:00 UTC). It deliberately has no push trigger: since PSD401/.github v1.2.1 the reusable skips push runs unless the caller passes `run_on_push: true`, so the Monday run is what rebuilds the wiki. The caller sets `base_branch: main`, passes only `BEDROCK_API_KEY` and `PSD_AUTOMATION_APP_PRIVATE_KEY`, and grants `contents: write` and `pull-requests: write`, because the org default token is read-only.

A concurrency group named `openwiki` with `cancel-in-progress: true` ensures that a manual run started during another run replaces it instead of queuing a second full regeneration. The reusable is pinned at v1.24.0. Its output is a regenerated `openwiki/` tree delivered as a docs-only PR. Do not hand-edit generated wiki pages. `AGENTS.md` tells agents the same: refresh generated pages through the maintenance process and update source or docs instead.

## Dependency-bump automation

Dependency bumps arrive through three automated paths:

- **Dependabot version updates** for the `github-actions` ecosystem, weekly, which propose bumps of the SHA-pinned action and reusable refs.
- **Dependabot auto-merge:** `dependabot-auto-merge.yml` enables squash auto-merge on Dependabot PRs. Per its header, only a patch update to a development dependency, or a patch or minor bump of the shared PSD401/.github workflows, merges without a person; every other PR waits for review. GitHub merges it once required checks pass.
- **Org reusable bumps:** the reusable refs (`v1.24.0`, `v1.23.0`, `v1.22.4`) move by changing the full SHA and keeping the release tag as a comment.

Individual bumps are not listed here; check the pull request history for specifics.

## Security scan

`security-scan.yml` runs on PRs, pushes to `main`, Mondays 09:00 UTC and manually. It has read-only `contents` permission. `.gitleaksignore` holds one fingerprint per line for reviewed historical false positives (a Freshservice curl placeholder in `commands/triage.md` and JWT-shape test fixtures). Findings not listed there still fail the scan.

## Release ritual

Marketplace releases are driven by `/bump-version` (the `psd-coding-system` skill; see [version tracks](../architecture/marketplace-structure.md#version-tracks-never-mix)): branch from up-to-date `main`, bump the tracks that changed, run `claude plugin validate .`, merge through a PR (0 approvals but required), then tag the merge commit with plain `git tag -a vX.Y.Z`. Do not use `claude plugin tag`, which takes a plugin path. CLI binary releases are separate tag-driven jobs and must keep `VERSION` in each `ensure-binary.sh` in sync.

## Change navigation

- New runnable test or lint: add to `psd-ci.yml` `lint-command` or `test-command`; confirm tool install is covered by `install-command`.
- Marketplace pin rule failing on a `marketplace.json` change: an object-typed `source` lacks a 40-character lowercase `sha`. Pin it to a full commit SHA; the check's tests live in `ci/check-marketplace-pins.test.js`.
- Workflow pin rule failing on a `.github/workflows` change: a `uses:` ref is a tag, branch, short or uppercase SHA, or missing a ref. Replace it with the full 40-character commit SHA and keep the tag as a trailing comment, as the existing refs do. `ci/check-workflow-pins.js` names each `file:line`; the rule is tested in `ci/check-workflow-pins.test.js`. Local `./` refs need no pin.
- Narrow local checks: the per-suite commands above; shellcheck on just the touched scripts.
- `@claude` bot silently skipped for a PSD member: see [The @claude gate](#the-claude-gate).
- Security-scan failure on a genuine false positive: add the fingerprint line to `.gitleaksignore` with a justification comment; never to hide real secrets.
- Workflow files are protected paths for [cloud routines](./cloud-routines.md#protected-paths), so routine-authored fixes cannot touch them.

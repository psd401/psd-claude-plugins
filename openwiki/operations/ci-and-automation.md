---
type: Operations
title: CI and automation
description: "GitHub Actions and repo automation: the psd-ci pull-request suite (lint, five test suites, pin checks), security scan with the gitleaks baseline, Claude review and the @claude author gate, the Monday OpenWiki update, Dependabot config and auto-merge, Go CLI release tags, and SHA-pinning enforcement for every uses: ref."
tags: [ci, github-actions, testing, security-scan, release, openwiki, gitleaks, dependabot, action-pinning]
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
    - ci/check-marketplace-pins.test.js
    - ci/check-workflow-pins.test.js
  invariants:
    - CI runs exactly five test suites; plugins/collab/test is deliberately not run here.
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
    at: 2026-11-30T08:01:48.026Z
sources:
  - id: openwiki-source-79b37831c9c81206da1d88ec
    resource: repo://.github/dependabot.yml
  - id: openwiki-source-2da8525bad71927a9355d316
    resource: repo://.github/workflows/classintercom-cli-release.yml
  - id: openwiki-source-be5cf73d76241cd97cfddc1d
    resource: repo://.github/workflows/claude-code-review.yml
  - id: openwiki-source-13781be5db8178fdbc9f2f9b
    resource: repo://.github/workflows/claude.yml
  - id: openwiki-source-0767dcdcf3570ba72e794f9b
    resource: repo://.github/workflows/dependabot-auto-merge.yml
  - id: openwiki-source-6d4b4e707b8d60b6ccfa3425
    resource: repo://.github/workflows/openwiki-update.yml
  - id: openwiki-source-f8cffe8370a6f1fe0dc9ba8f
    resource: repo://.github/workflows/parentsquare-cli-release.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-2ec11422580d5c42b11b6396
    resource: repo://.github/workflows/security-scan.yml
  - id: openwiki-source-b2a5d2c3a1de1c425c34e169
    resource: repo://.gitleaksignore
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-01a5c5081c3faa596f9b20f2
    resource: repo://ci/check-marketplace-pins.js
  - id: openwiki-source-aaeec37dfc5350e77fd1f552
    resource: repo://ci/check-workflow-pins.js
  - id: openwiki-source-41a7d58cc66848ab115080bc
    resource: repo://ci/check-workflow-pins.test.js
  - id: openwiki-source-b9a01502550812966b8b8cd7
    resource: repo://plugins/psd-coding-system/skills/bump-version/SKILL.md
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# CI and automation

Most workflows in `.github/workflows/` are thin callers of PSD401 organization reusable workflows (`PSD401/.github/.github/workflows/reusable-*.yml`). The repo keeps the logic that is specific to it (install, lint and test commands, trigger rules, permissions and secrets) in its own files, and every `uses:` ref is pinned to a full commit SHA, including the org reusables and GitHub-owned actions such as `actions/checkout` and `actions/setup-go`.

## Workflow inventory

| Workflow | Trigger | What it does |
|---|---|---|
| `psd-ci.yml` | `pull_request` only | Calls the org `reusable-psd-ci` with repo-specific install, lint and test commands (see [What CI runs](#what-ci-runs-psd-ciyml)). |
| `security-scan.yml` | `pull_request`, push to `main`, Mondays 09:00 UTC, manual | Calls the org `reusable-security-scan` (gitleaks). `.gitleaksignore` is a reviewed baseline; new findings still fail. |
| `claude-code-review.yml` | PR `opened`, `synchronize`, `ready_for_review`, `reopened` | Calls the org `reusable-claude-review`; skipped for `dependabot[bot]`. One of the AI reviewers [`/lfg` waits for](../workflows/plan-lfg-evolve.md#lfg-phases). |
| `claude.yml` | `@claude` mentions on issue comments, PR review comments, PR reviews, and issues (`opened`, `assigned`) | Runs `anthropics/claude-code-action`, behind an author-association gate (see [The @claude author gate](#the-claude-author-gate)). |
| `openwiki-update.yml` | Mondays 08:00 UTC, manual (`workflow_dispatch`); no push trigger | Calls the org `reusable-openwiki` against `main` to regenerate `openwiki/` (see [OpenWiki update](#openwiki-update)). |
| `dependabot-auto-merge.yml` | `pull_request`, only when the author is `dependabot[bot]` | Calls the org `reusable-dependabot-auto-merge` to turn on squash auto-merge for qualifying Dependabot PRs (see [Dependabot](#dependabot)). |
| `parentsquare-cli-release.yml` | tag `parentsquare-cli-v*`, or manual with a `tag` input | Cross-builds and publishes `parentsquare-pp-cli` binaries as a GitHub Release (see [CLI release workflows](#cli-release-workflows)). |
| `classintercom-cli-release.yml` | tag `classintercom-cli-v*`, or manual with a `tag` input | Same release pattern for `classintercom-pp-cli`. |

Workflow-level `permissions` are set per file: `psd-ci.yml`, `security-scan.yml` and the CLI release jobs have `contents: read` or `contents: write` as needed, and `dependabot-auto-merge.yml` sets `permissions: {}` at the top with write scopes granted only to its job.

## Action pinning

The rule is enforced by `ci/check-workflow-pins.js`, which `psd-ci.yml` runs from its `test-command` (`bun ci/check-workflow-pins.js`). It scans every `.github/workflows/*.yml` file for `uses:` lines and fails on:

- any action or reusable ref whose `@` suffix is not `[0-9a-f]{40}`: tags such as `@v7`, branches such as `@main`, short SHAs and uppercase SHAs all fail;
- a `uses:` with no ref at all;
- `docker://` images without an `@sha256:` digest.

Local `./` refs are exempt, and commented-out `uses:` lines are ignored. The keep-the-tag-as-comment convention is used throughout (for example `uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`). The check's own tests (`ci/check-workflow-pins.test.js`) include a "this repo's workflows are all pinned" test, so a new unpinned workflow also fails `bun test ci/`. The older `@main` plus `zizmor: ignore[unpinned-uses]` pattern is gone. The rule matches `psd-dev-standards` standards/06, which requires it for every repo (see the Unreleased/Security entry in `CHANGELOG.md`).

The current reusable pins are:

- `reusable-psd-ci`, `reusable-security-scan`, `reusable-claude-review` and `reusable-openwiki` all point at `PSD401/.github` commit `bf041d7e251023502d143a5af3b19bdf449ac65c` with the comment `# v1.22.4`.
- `reusable-dependabot-auto-merge` points at `fee7c33b6f3f1d4cb522d9a1241862da643d3874` with the comment `# v1.23.0`.

Because each org pin carries a release-tag comment, Dependabot's weekly `github-actions` updates can move the SHA and the comment together when a newer `PSD401/.github` release is cut (the CHANGELOG records this intent for the earlier `v1.0.0` pins).

Third-party Claude Code plugin sources have a parallel rule. `ci/check-marketplace-pins.js` reads `.claude-plugin/marketplace.json` and, for each plugin whose `source` is an object of type `github`, `url` or `git-subdir`, requires a 40-character lowercase `sha`. Relative-path string sources (PSD's own plugins) are exempt. The check runs from `psd-ci.yml` as `bun ci/check-marketplace-pins.js`; see [marketplace structure](../architecture/marketplace-structure.md#invariants) for the catalog itself.

## What CI runs (`psd-ci.yml`)

`psd-ci.yml` runs on `pull_request` only. The workflow comment explains why: a check does not re-run after merge, which saves runner minutes. Its `contents: read` permission is the only scope it grants.

- **Install:** `pipx install uv==0.12.17` and `npm install -g bun@1.4.2`. There is no root lockfile, so the reusable detects `none` and installs no runtime. Go comes from the runner and fetches the `go.mod` toolchain (go1.26.5) itself.
- **Lint:** `gofmt -l .` must be empty and `go vet ./...` must pass in both Go CLI directories (`parentsquare/cli`, `class-intercom/cli`); `shellcheck --severity=error` runs over every tracked `*.sh`.
- **Tests:** `go test ./...` in both Go CLI directories; `bun test plugins/psd-productivity/skills/psd-atrium/`; `bun test ci/` followed by `bun ci/check-marketplace-pins.js`; `bun ci/check-workflow-pins.js`; and `uv run --with pytest pytest -q test_brand.py` in `psd-brand-guidelines`. Together these are the five runnable suites.
- **Not run:** `plugins/collab/test` (it needs the `claude-code/testing` runtime and is owned upstream; see [collab plugin](../integrations/collab-plugin.md)), the enrollment Python scripts, `scripts/test_pipeline.js`, and everything in `psd-coding-system` (markdown and shell with no suites). A new test suite gates PRs only once it is added to `test-command`.

## Security scan

`security-scan.yml` runs on pull requests, on pushes to `main`, every Monday at 09:00 UTC, and on manual dispatch. It calls the org security-scan reusable with `contents: read`. The repo-level `.gitleaksignore` holds the reviewed baseline. Each line is a gitleaks fingerprint (`commit:file:rule:line`) with a comment header. The current entries cover historical false positives: two JWT-shape test fixtures in the ParentSquare and Class Intercom CLIs, and a Freshservice curl placeholder in `plugins/psd-claude-coding-system/commands/triage.md`. Any finding not listed still fails the scan.

When a scan fails on a genuine false positive, add the fingerprint with a justification comment. Never use the baseline to hide real secrets.

## The @claude author gate

`claude.yml` runs `anthropics/claude-code-action` in response to `@claude` mentions on issue comments, pull request review comments, pull request reviews, and issues (`opened` or `assigned`). The repository is public, so anyone can write a comment. The job-level `if:` is therefore the first gate: it checks both the trigger body (or issue title) for `@claude` and the author's `author_association`, and admits only `OWNER`, `MEMBER` or `COLLABORATOR`. Because the gate runs before the job starts, the job never receives the OAuth token or OIDC credentials for other users. The `issue_comment` trigger carries an accepted zizmor `dangerous-triggers` ignore for this reason.

```mermaid
flowchart TD
  A["Comment review or issue event"] --> B{"Body or title contains @claude?"}
  B -->|no| X["Job skipped"]
  B -->|yes| C{"author_association is OWNER, MEMBER or COLLABORATOR?"}
  C -->|no| X
  C -->|yes| D["claude-code-action runs with CLAUDE_CODE_OAUTH_TOKEN and OIDC"]
```

The gate decides which accounts reach the action. Only the trigger and association check matter here; `claude-code-action` still applies its own write-access check. The diagram shows the gate as implemented in the `if:` expression.

Within the job, checkout uses `persist-credentials: false` because claude-code-action sets up its own git auth. The job adds `actions: read` so Claude can read CI results on PRs.

Two operational notes follow from the gate. If a PSD member's `@claude` is silently skipped, check the run's `author_association` first: some private-org members appear as `NONE`. Do not widen the list to `CONTRIBUTOR` or `NONE` to fix this.

## Claude review on pull requests

`claude-code-review.yml` runs on PR `opened`, `synchronize`, `ready_for_review` and `reopened`. It is skipped for `dependabot[bot]` because Dependabot cannot be granted `id-token: write` for the reusable, which would produce a `startup_failure`. The job passes only `BEDROCK_API_KEY`.

## OpenWiki update

`openwiki-update.yml` is the scheduled wiki regeneration. It runs on a Monday cron at 08:00 UTC and on manual dispatch. It has no push trigger: since `PSD401/.github` v1.2.1 the reusable skips push runs unless the caller passes `run_on_push: true`, so the Monday run is what rebuilds the wiki.

- The job calls `reusable-openwiki` at `bf041d7…` (`# v1.22.4`) with `base_branch: main`.
- The caller grants `contents: write` and `pull-requests: write`, because the org default token is read-only.
- It passes only `BEDROCK_API_KEY` and `PSD_AUTOMATION_APP_PRIVATE_KEY` as secrets.
- A concurrency group named `openwiki` uses `cancel-in-progress: true`. A manual run that starts while another is in progress cancels the older one, because only the last run's output survives anyway.

The reusable regenerates `openwiki/` and opens a docs-only pull request. Do not hand-edit generated wiki pages; change source or docs and let the next run regenerate them.

## Dependabot

`.github/dependabot.yml` configures one update source: the `github-actions` ecosystem at `/`, on a weekly schedule. It keeps the SHA-pinned action and reusable refs current (see [Action pinning](#action-pinning)).

`dependabot-auto-merge.yml` runs on every `pull_request` but its job runs only when the PR author is `dependabot[bot]`. It calls `reusable-dependabot-auto-merge` with `merge_method: squash` and `psd_reusable_pins: true`. The workflow comment defines which PRs qualify: every update must be a patch to a development dependency, or a patch or minor bump of the shared workflows in `PSD401/.github` (`standards/04-security.md` rule 4). GitHub merges a qualifying PR once its required checks pass. All other Dependabot PRs wait for a person. The job's `merge_method` must stay one the repository allows (`merge`, `squash` or `rebase`).

## CLI release workflows

`parentsquare-cli-release.yml` and `classintercom-cli-release.yml` publish the prebuilt Go CLI binaries that the skills' `ensure-binary.sh` scripts download on first run, so binaries are never committed to the repo.

- **Triggers:** a tag push matching `parentsquare-cli-v*` (or `classintercom-cli-v*`), or `workflow_dispatch` with a required `tag` input. The `VERSION` constant in each skill's `scripts/ensure-binary.sh` must match the tag.
- **Build:** the job runs in the CLI directory with `actions/setup-go` at `go-version: '1.26.x'` and `cache: false`, so a poisoned dependency cache cannot reach published binaries. It cross-builds with `CGO_ENABLED=0` and `-ldflags "-s -w"` for `darwin/arm64`, `linux/amd64` and `windows/amd64`, then gzips each binary.
- **Publish:** `gh release create` attaches the `.gz` assets to the tag, authenticated with `GH_TOKEN` set to `GITHUB_TOKEN`. The checkout uses `persist-credentials: false` because nothing pushes with git.

See [Go CLI skills](../integrations/go-cli-skills.md) for how the skills consume these releases.

## Release ritual

Marketplace releases are driven by `/bump-version` (see [version tracks](../architecture/marketplace-structure.md#version-tracks-never-mix)). The command branches from an up-to-date `main`, bumps only the tracks that changed, runs `claude plugin validate .`, and lands the change through a pull request that `main` requires. It then tags the merge commit with plain `git tag -a vX.Y.Z` rather than `claude plugin tag`. CLI binary releases are separate tag-driven jobs (above) and must keep `VERSION` in each `ensure-binary.sh` in sync.

## Change navigation

- **New runnable test or lint:** add it to `psd-ci.yml`'s `lint-command` or `test-command`, and confirm `install-command` installs its tooling.
- **Marketplace pin failure on a `marketplace.json` change:** an object-typed `source` lacks a 40-character lowercase `sha`. Pin it to a full commit SHA. The check's tests live in `ci/check-marketplace-pins.test.js`.
- **Workflow pin failure on a `.github/workflows` change:** a `uses:` ref is a tag, a branch, a short or uppercase SHA, or has no ref. Replace it with the full 40-character commit SHA and keep the tag as a trailing comment. `ci/check-workflow-pins.js` names each `file:line`. Local `./` refs need no pin.
- **Narrow local checks:** run the per-suite commands above, and shellcheck on just the touched scripts.
- **`@claude` silently skipped for a PSD member:** see [The @claude author gate](#the-claude-author-gate).
- **Security-scan failure on a genuine false positive:** add the fingerprint line to `.gitleaksignore` with a justification comment.
- **Workflow files are protected paths** for [cloud routines](./cloud-routines.md), so routine-authored changes cannot touch them.

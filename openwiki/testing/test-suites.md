---
type: Reference
title: Testing and validation map
description: Map of every runnable test suite in psd-claude-plugins (Go CLI tests, bun tests for ci/, psd-atrium and the WorktreeCreate hook, Python tests for brand guidelines and enrollment), the exact commands psd-ci.yml runs, the excluded suites (plugins/collab/test, browser-driven enrollment steps, cloud routines), and the narrowest proof for each kind of change.
tags: [testing, ci, validation, go, bun, pytest, enrollment, marketplace, pin-check, worktree]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-be5cf73d76241cd97cfddc1d
    resource: repo://.github/workflows/claude-code-review.yml
  - id: openwiki-source-0767dcdcf3570ba72e794f9b
    resource: repo://.github/workflows/dependabot-auto-merge.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-2ec11422580d5c42b11b6396
    resource: repo://.github/workflows/security-scan.yml
  - id: openwiki-source-01a5c5081c3faa596f9b20f2
    resource: repo://ci/check-marketplace-pins.js
  - id: openwiki-source-c5b515cac23d02401e06d09c
    resource: repo://ci/check-marketplace-pins.test.js
  - id: openwiki-source-aaeec37dfc5350e77fd1f552
    resource: repo://ci/check-workflow-pins.js
  - id: openwiki-source-41a7d58cc66848ab115080bc
    resource: repo://ci/check-workflow-pins.test.js
  - id: openwiki-source-6ed50e3e3e4fc09e36e911dd
    resource: repo://plugins/collab/test/poll.test.ts
  - id: openwiki-source-e8bcad172ad38441cff0528f
    resource: repo://plugins/psd-productivity/scripts/test_pipeline.js
  - id: openwiki-source-4237a989a766b8ef30dbae30
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/create_draft.go
  - id: openwiki-source-3fba25b12fb06492c74cf546
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_consec_abs.py
  - id: openwiki-source-05b01c8e9bb2cab00cd821e0
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_test_mode.py
  - id: openwiki-source-b3f44b161cd0747b6d3f3f0d
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/post_create_draft.go
  - id: openwiki-source-17a926edc876a817ee84dfa1
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/root_test.go
  - id: openwiki-source-9effc8c2badf92060b3fca5f
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/client/client_verify_short_circuit_test.go
  - id: openwiki-source-01af960592696c5290e6107f
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/client/tls_verify_test.go
  - id: openwiki-source-efbc0e5df672cdedd976628f
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/cobratree/shellout_test.go
  - id: openwiki-source-70e5d1bbef8d0e33377e4740
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/tools_test.go
  - id: openwiki-source-7379f8064f6587bd1fd3df15
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/store/schema_version_test.go
  - id: openwiki-source-d6c1b756c8d8c01ed8886e73
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/Makefile
  - id: openwiki-source-d2841545b536295cd211811d
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js
  - id: openwiki-source-34a3ef6178a2bf02245956ed
    resource: repo://plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# Testing and validation map

This repository has no root build and no root test runner. [`psd-ci.yml`](../../.github/workflows/psd-ci.yml) is the only workflow that runs test suites on pull requests. It calls the PSD401 org reusable CI with repository-specific `install-command`, `lint-command` and `test-command` blocks. It runs on `pull_request` only, so a check does not re-run after the merge. A suite that is not in `test-command` never gates a pull request. Other workflows that also trigger on `pull_request` (`security-scan.yml`, `claude-code-review.yml`, `dependabot-auto-merge.yml`) run a security scan, a review and an auto-merge step, and none of them runs a repository test suite. Read [CI and automation](../operations/ci-and-automation.md) for the other workflows and the release ritual.

## What CI runs

```mermaid
flowchart LR
  PR["pull_request"] --> INST["install-command: uv 0.12.17, bun 1.4.2, go version"]
  INST --> LINT["lint-command: gofmt and go vet per Go CLI, shellcheck severity error"]
  LINT --> TEST["test-command: nine commands, in order"]
  TEST --> OK["PR check passes"]
```

The reusable CI runs install, lint and test in sequence for each pull request. Only the test step runs test suites.

**Install.** `uv` 0.12.17 and `bun` 1.4.2 are installed explicitly. Go comes from the runner, and `go` fetches the toolchain declared in each `go.mod`. There is no root lockfile, so the reusable workflow installs no project runtime. The install step does not install `jq`.

**Lint.** The lint job is not a test suite, but it fails PRs:

- In both Go CLI directories, `gofmt -l .` must print nothing and `go vet ./...` must pass.
- `shellcheck --severity=error $(git ls-files '*.sh')` runs across every tracked shell script in CI. Only error-severity findings fail the job, and this covers every tracked `*.sh`, not only the files a PR touches.

**Test.** `test-command` runs these nine commands, in this order:

| # | Command as `psd-ci.yml` runs it | Suite |
|---|---|---|
| 1 | `(cd plugins/psd-productivity/skills/parentsquare/cli && go test ./...)` | ParentSquare CLI Go tests |
| 2 | `(cd plugins/psd-productivity/skills/class-intercom/cli && go test ./...)` | Class Intercom CLI Go tests |
| 3 | `bun test plugins/psd-productivity/skills/psd-atrium/` | psd-atrium helper tests |
| 4 | `bun test plugins/psd-coding-system/scripts/` | WorktreeCreate hook stdout contract |
| 5 | `bun test ci/` | Unit tests for the two pin checks, including the "this repo passes" cases |
| 6 | `bun ci/check-marketplace-pins.js` | Marketplace third-party SHA-pin gate |
| 7 | `bun ci/check-workflow-pins.js` | GitHub Actions `uses:` SHA-pin gate |
| 8 | `(cd plugins/psd-productivity/skills/psd-brand-guidelines && uv run --with pytest pytest -q test_brand.py)` | Brand guidelines pytest |
| 9 | `(cd plugins/psd-productivity/skills/enrollment && uv run --with pytest --with markdown pytest -q tests/)` | Enrollment pytest |

Steps 5 to 7 are the pin gates. Steps 6 and 7 run the check scripts against this repository. Step 5 unit-tests the same rules, and it also asserts that this repository's `marketplace.json` and workflow files pass, so a new unpinned reference fails step 5 as well.

## Suites

### Go CLI tests (ParentSquare, Class Intercom)

Each vendored CLI has 16 `_test.go` files under `internal/`. The two suites share the same layout: `cli`, `cliutil`, `client`, `store`, and `mcp/cobratree`. The tests that matter most:

- Usage errors from Cobra and pflag exit with code 2, and prose errors are not misclassified ([root_test.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/cli/root_test.go)).
- With verification mode on, mutating HTTP verbs never reach the transport ([client_verify_short_circuit_test.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/client/client_verify_short_circuit_test.go)).
- The HTTP client rejects an untrusted TLS certificate ([tls_verify_test.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/client/tls_verify_test.go)).
- The ParentSquare MCP tool layer validates read-only SQL and bounds list responses ([tools_test.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/tools_test.go)). The shell-out layer rejects flag-like arguments ([shellout_test.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/cobratree/shellout_test.go)).
- The store refuses a newer schema and runs its migrations, including the concurrent fresh-database case ([schema_version_test.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/store/schema_version_test.go)).

The gap is draft creation. No `_test.go` file in either CLI mentions drafts. The draft-only behavior of `create-draft` lives in [create_draft.go](../../plugins/psd-productivity/skills/class-intercom/cli/internal/cli/create_draft.go) and [post_create_draft.go](../../plugins/psd-productivity/skills/parentsquare/cli/internal/cli/post_create_draft.go), and it is verified only by reading the code. Add a unit test before changing it.

The CLIs' `Makefile` `test` target is `go test ./...`. Its `lint` target runs `golangci-lint`, which CI does not run.

### psd-atrium helper tests (bun)

[`common.test.js`](../../plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js) covers the pure helpers in `common.js` where a silent mistake would show up as a confusing server rejection. It checks the WAF-inert base64 body encoding (no literal `<script` or `<style` in the wire body) and the no-op for metadata-only creates. It also covers the base64url digest, magic-byte image type detection, presigned PUT headers, the argument, list and grant parsers, and the idempotency key. The tests do not call the live Atrium API.

### WorktreeCreate hook contract (bun test, psd-coding-system)

Step 4 runs [`worktree-create.test.js`](../../plugins/psd-coding-system/scripts/worktree-create.test.js) against [`worktree-create.sh`](../../plugins/psd-coding-system/scripts/worktree-create.sh). A WorktreeCreate hook replaces Claude Code's own worktree creation, so the script must print the absolute worktree path on stdout and nothing else, and Claude Code reads that stdout as the path. The test spawns the script with `bash`, feeds it JSON input, and runs it in throwaway git repositories. It checks:

- A new worktree is created on branch `worktree-<name>`, only its path is printed, and a `.env` in the main checkout is symlinked into it.
- Calling it again for the same name reuses the worktree. Calling it from inside a linked worktree nests the new one under the main checkout, including when the git directory is separate.
- A plain folder, or an unrelated clone, at the target path is refused with a non-zero exit and empty stdout.
- Unsafe names (empty, `.`, `..`, names with `..` segments, absolute paths) are rejected with empty stdout, and so is a call made outside any git repository.

The script exits 1 when `jq` is missing, and the install step does not install `jq`, so this suite depends on the runner image providing it. For what the hook does at runtime, see the worktree creation workflow page. That page is not yet in the wiki: `/openwiki/workflows/worktree-creation.md` does not exist, so this reference is not a link. The only worktree entry, under `/openwiki/architecture/`, is an intentional placeholder with no content.

### Pin-check tests (bun test ci/)

- [`check-marketplace-pins.test.js`](../../ci/check-marketplace-pins.test.js) checks that a `github`, `url` or `git-subdir` source without a full 40-character lowercase `sha` fails and is named. Relative `./` sources pass. Short, uppercase and ref-like SHAs fail. It also asserts that the repository's own marketplace passes.
- [`check-workflow-pins.test.js`](../../ci/check-workflow-pins.test.js) checks that tag, branch, short, uppercase and missing refs fail with `file:line`. Local `./` refs are exempt, `docker://` images need an `@sha256:` digest, and commented `uses:` lines are ignored. It also asserts that every workflow in `.github/workflows` passes.

### Brand guidelines (pytest)

[`test_brand.py`](../../plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py) imports `brand.py` from the same directory, which is why the CI command changes into that directory. It checks the color table, logo path selection (every logo file must exist), the typography entries, and the application config lookup. It also checks `validate_prompt`, which blocks requests to generate a PSD, district or school logo or emblem and allows ordinary text such as "design decisions" and the district name.

### Enrollment (pytest)

`tests/` in the enrollment skill holds 27 cases: 22 in [`test_consec_abs.py`](../../plugins/psd-productivity/skills/enrollment/tests/test_consec_abs.py) and 5 in [`test_test_mode.py`](../../plugins/psd-productivity/skills/enrollment/tests/test_test_mode.py). Every school, student and number in them is invented, and the docstrings say so.

- `test_consec_abs.py` imports `scripts/consec_abs.py` and tests the 20-day absence list. A student who returned is dropped. A student who misses only some classes is `partial` and not listed. A student with no readable schedule stays listed but unverified. A counted student missing from an incomplete schedule is not called withdrawn. The command-line run writes `consec_abs.json` without student names.
- `test_test_mode.py` imports `drive_layout` and runs `findings_doc.py` as a subprocess. A `--test` run, or a `TEST_RUN` marker file, writes `building_followups.TEST.json` and no real follow-up file, marks the findings document as a test, and leaves the tracking sheet alone. A test run never shares Drive folders. The file also parses `SKILL.md` to confirm that the documented marker command creates `TEST_RUN` and that at least four commands that post to the notifications webhook start with the guard.

Only `consec_abs.py`, `findings_doc.py` and `drive_layout.py` are imported by a test. The other scripts in `enrollment/scripts/` have no behavior test (see the change table below).

### Excluded: plugins/collab/test

`plugins/collab/test` holds 10 TypeScript test files, such as `poll.test.ts`, `listen.test.ts` and `pane.test.ts`. They import `claude-code/testing`, a runtime this repository does not provide, and there is no `package.json` under `plugins/collab`. `psd-ci.yml` says the suite is owned upstream by `psd401/psd-collab-mcp` and is not run. **It is not run in CI and not run in this repository.** Run it in the upstream repository. The [collab plugin](../integrations/collab-plugin.md) page covers what the tests protect.

### Not a CI gate: test_pipeline.js

[`plugins/psd-productivity/scripts/test_pipeline.js`](../../plugins/psd-productivity/scripts/test_pipeline.js) is an offline Bun harness for the pdf-builder, Documenso and n8n pipeline. It has four suites: `manifest`, `documenso`, `n8n` and `snapshot`, and it makes no live API calls. `psd-ci.yml` does not run it. Run it by hand with the usage in its header. Its `manifest` suite runs the pdf-builder skill's `generate_pdf.py` to produce test PDFs and validates their field manifests.

## Change-to-proof table

Start with the narrowest proof that covers the change. Run the CI step that matches it before you open the PR.

| Change | Narrowest proof | What CI gates |
|---|---|---|
| Enrollment script with a test (`consec_abs.py`, `findings_doc.py`, `drive_layout.py`) | `cd plugins/psd-productivity/skills/enrollment && uv run --with pytest --with markdown pytest -q tests/test_consec_abs.py` (or `tests/test_test_mode.py`) | Step 9 |
| Enrollment script without a test (for example `fte_calculator.py`, `split_p223.py`, `enrollment_validator.py`) | `python3 -m py_compile <file.py>`. No automated behavior proof exists. | Step 9 runs only the tests |
| Enrollment `SKILL.md` marker command or `TEST_RUN` guard lines | `uv run --with pytest --with markdown pytest -q tests/test_test_mode.py` (it parses `SKILL.md`) | Step 9 |
| Go CLI code in `cli/` (`internal/cli`, `client`, `cliutil`, `store`, `mcp`) | `cd <cli> && gofmt -l . && go vet ./... && go test ./internal/<pkg>/...` | Lint for `gofmt` and `go vet`; steps 1 and 2 for `go test` |
| `create-draft` / `post_create_draft` behavior | No test exists. Add one first, then run the CLI's `go test`. | Steps 1 and 2 (nothing covers draft-only) |
| `psd-coding-system/scripts/worktree-create.sh` | `bun test plugins/psd-coding-system/scripts/` | Step 4 |
| Other `psd-coding-system` hooks and scripts (`verify-gate.sh`, `post-edit-validate.sh`, `security-detector.sh`, and the rest) | `shellcheck --severity=error <file>` | Lint only (shellcheck); no behavior test |
| A `uses:` ref in `.github/workflows/*.yml` | `bun test ci/` and `bun ci/check-workflow-pins.js` | Steps 5 and 7 |
| A third-party `source` (object type `github`, `url` or `git-subdir`) in `.claude-plugin/marketplace.json` | `bun test ci/` and `bun ci/check-marketplace-pins.js` | Steps 5 and 6 |
| Other `marketplace.json` edits (names, versions, relative sources) | `bun ci/check-marketplace-pins.js` checks source pins only. Run `claude plugin validate .` locally; CI does not run it. | Step 6 covers source pins only. No version-agreement check runs in CI. |
| `psd-atrium/scripts/common.js` or `run.js` | `bun test plugins/psd-productivity/skills/psd-atrium/` | Step 3 |
| `psd-brand-guidelines/brand.py` | `cd plugins/psd-productivity/skills/psd-brand-guidelines && uv run --with pytest pytest -q test_brand.py` | Step 8 |
| Any tracked `*.sh` | `shellcheck --severity=error <file>` | Lint, over every tracked `*.sh` |
| The pin scripts themselves (`ci/check-*.js`) | `bun test ci/` | Step 5 |
| Productivity scripts without tests (for example `secrets.py`, `api_client.js`, `test_pipeline.js`) | `python3 -m py_compile <file.py>` or `bun build --no-bundle <file.js> > /dev/null` | None |
| The collab plugin | Run the suites in `psd401/psd-collab-mcp`. Local checks are listed on the [collab plugin](../integrations/collab-plugin.md) page. | Not run |
| Cloud routines and browser-driven enrollment steps | Follow the first-run checklists in the routine README, or run the steps in a scratch environment | None |

## Not covered by CI

A script that no suite covers has no CI proof. Its only automated check, if any, is the shellcheck lint for `.sh` files. The following need manual verification:

- The browser-driven enrollment steps (PowerSchool collection and similar browser work). The enrollment tests cover only the offline Python scripts you saw above.
- Productivity-plugin scripts that no suite imports or runs, such as `secrets.js`, `secrets.py`, `api_client.js`, the writer extractors, and `test_pipeline.js`, listed on the [productivity plugin](../architecture/productivity-plugin.md) page. CI runs no syntax check on them, because only `.sh` files get a CI check, and only shellcheck at error severity. Productivity helpers that do have a suite are the psd-atrium `common.js` helpers, the brand guidelines `brand.py`, and the enrollment scripts named above.
- The cloud routines under `routines/`. These are covered by the [cloud routines](../operations/cloud-routines.md) page's first-run checklists.
- `plugins/collab/test`, as described above.
- The `psd-coding-system` plugin is only partly covered. Its WorktreeCreate hook has a CI suite (step 4). Its other hooks and scripts (`verify-gate.sh`, `post-edit-validate.sh`, `security-detector.sh`, `redact-secrets.sh`, `pre-compact-context.sh`, `language-detector.sh`, `verify-gate-stop-hook.sh`) have no behavior test and get only the shellcheck lint.
- Tools that the repository documents but CI does not run: `golangci-lint` (the CLIs' `make lint`), `claude plugin validate .`, and `go test -race`.

## Quick reference: commands to run locally

Install the same tools CI uses (`uv` 0.12.17, `bun` 1.4.2, and a Go toolchain that satisfies each CLI's `go.mod`). The WorktreeCreate suite also needs `jq` on `PATH`. Run every command from the repository root unless a `cd` is shown.

Use the narrowest command from the change-to-proof table first. Then run the full `test-command` steps if the change crosses suites, because the PR gate is `psd-ci.yml`, not your local run. The enrollment test data is invented, and the psd-atrium tests cover offline helpers only. Check the test file before you assume that a suite needs no credentials.

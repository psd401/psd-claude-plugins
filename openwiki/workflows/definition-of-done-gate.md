---
type: Workflow
title: Definition-of-Done verify gate and Stop hook
description: "How .psd/verify.json, verify-gate.sh, the .psd/finalizing sentinel, the .psd/last-gate-result cache and the Stop hook enforce a machine-checkable Definition of Done; covers gate execution order, exit codes, strictness semantics, state-file lifecycle, known gaps and a test matrix for changing the gate."
tags: [verify-gate, definition-of-done, stop-hook, lfg, setup]
openwiki:
  roles: [workflow, testing]
  change_kinds: [lifecycle, hook, config-schema]
  source_paths:
    - plugins/psd-coding-system/scripts/verify-gate.sh
    - plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh
    - plugins/psd-coding-system/hooks/hooks.json
    - plugins/psd-coding-system/docs/patterns/definition-of-done.md
    - plugins/psd-coding-system/skills/setup/SKILL.md
  symbols: [run_step, write_result, block]
  invariants:
    - No .psd/verify.json means the gate and Stop hook are inert.
    - The Stop hook never re-runs the suite; it trusts .psd/last-gate-result only if GREEN, at the current HEAD, with a clean tree.
    - The Stop hook only acts when .psd/finalizing exists, and clears sentinels older than 30 minutes.
  validation_commands:
    - "shellcheck --severity=error plugins/psd-coding-system/scripts/verify-gate.sh plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh"
verified:
  - by: openwiki/0.9.0
    at: 2026-11-30T08:01:48.026Z
sources:
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-ea70eb6c045047448e446296
    resource: repo://.gitignore
  - id: openwiki-source-0df305bc0f3a9bb2c2b1604a
    resource: repo://plugins/psd-coding-system/agents/quality/runtime-verifier.md
  - id: openwiki-source-cbeb24d658486e41cf0f7418
    resource: repo://plugins/psd-coding-system/docs/patterns/definition-of-done.md
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-0d251fcfbb9503172cb352d4
    resource: repo://plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh
  - id: openwiki-source-5c086cdf5393570b1c18963c
    resource: repo://plugins/psd-coding-system/scripts/verify-gate.sh
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-d57515d1c7ba094a67b155f0
    resource: repo://plugins/psd-coding-system/skills/setup/SKILL.md
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# Definition-of-Done verify gate

"Done" for the [coding-system](../architecture/coding-system.md) means the gate is green for the **whole app**, not just touched files. The contract is `plugins/psd-coding-system/docs/patterns/definition-of-done.md`; the issue-side input is the DoD block in the [issue contract](./plan-lfg-evolve.md#issue-contract). This page describes what the scripts actually do; where the contract prose says something different, the scripts are the behavior and the differences are listed under [Known gaps](#known-gaps-between-the-contract-and-the-scripts).

## Pieces

- **`.psd/verify.json`**: per-project config written by `/setup` (`plugins/psd-coding-system/skills/setup/SKILL.md`, with `show` and `reset` arguments). `reset` deletes the file and returns the gate to inert. Top-level keys: `commands{build,lint,typecheck,test,e2e}`, `e2e_required`, `e2e_flows`, `strictness` (`block` or `warn`), `reviewers`, `commit_learnings`, `auto_worktree`, `screenshot_dir`, `baseline.allow_preexisting_failures`, and `review_agents{alwaysOn,languageReviewers,contextTriggered}`. `/setup` auto-detects commands from `package.json`, `pyproject.toml`/`pytest.ini`, `Cargo.toml` and `go.mod`, and proposes zero-warning lint forms.
- **`scripts/verify-gate.sh`**: the deterministic gate. It reads the config and runs the configured commands in order through `run_step`, then writes the result cache through `write_result`.
- **`scripts/verify-gate-stop-hook.sh`**: the Stop-hook backstop, registered in `hooks/hooks.json` as a `Stop` command with no matcher and a 30 s timeout. Its `block` helper prints the reason to stderr and exits 2.
- **`.psd/last-gate-result`**: the result cache. It holds three shell-style lines, `STATUS`, `HEAD` and `DIRTY`, and is written after every gate run that reaches the summary.
- **`.psd/finalizing`**: the sentinel. `/lfg` Phase 9 creates it (`mkdir -p .psd && touch .psd/finalizing`) to arm the Stop hook.

Environment overrides: `PSD_VERIFY_CONFIG` replaces the config path in both scripts. The sentinel and result paths are hard-coded relative to the working directory and cannot be overridden.

## Gate execution

`verify-gate.sh` runs in this order:

1. If the config file is missing, it prints `verify-gate: no .psd/verify.json — gate inert`, exits 0 and writes no result.
2. If `jq` is missing, it prints a warning to stderr, exits 0 and writes no result. Because the config exists in this case, a later Stop hook run with the sentinel present will block (see [Failure modes](#failure-modes-and-invariants)).
3. It reads `strictness` (default `block`) and `e2e_required` (default `false`).
4. It calls `run_step` for `build`, `lint`, `typecheck` and `test` as required steps, then `e2e` as required only when `e2e_required` is exactly `true`, and optional otherwise.

`run_step` reads `.commands.<name>` with `jq`. An empty or absent command prints `(not configured — skipped)` and returns success, even for a required step. A configured command is passed to `eval`. Success prints `✓`. A failure in a required step adds the name to `FAILED_STEPS`. A failure in an optional step adds it to `WARNED_STEPS` and does not fail the gate.

The gate never short-circuits. Every configured step runs, and the summary names all failed required steps. Lint's "zero warnings" property comes entirely from the configured command (for example `eslint --max-warnings 0`). The script adds no flags.

Because commands come from a committed JSON file and are passed to `eval`, the config is a trusted input: whoever can change `.psd/verify.json` can run arbitrary shell in the repository at gate time.

## Strictness and optional steps

- `strictness` is read only for the RED branch. The value `warn` makes the script exit 0 after writing RED. Any other value, including a typo, behaves as `block` and exits 1.
- `e2e_required` true with `e2e` configured: a failure is a required failure and makes the result RED.
- `e2e_required` true with `e2e` unset: the step is skipped and does not fail the gate. This differs from the contract prose.
- `e2e_required` false with `e2e` configured: the step still runs. A failure is a warning, and the summary can still be GREEN with `(non-blocking warnings: e2e)`.

`strictness` affects only the gate's exit code. The Stop hook never reads it (see [Known gaps](#known-gaps-between-the-contract-and-the-scripts)).

## Exit codes and states

| Component | Condition | Result |
|---|---|---|
| `verify-gate.sh` | No config, or `jq` missing | exit 0, no result written |
| `verify-gate.sh` | All required steps pass | exit 0, `STATUS=GREEN` |
| `verify-gate.sh` | A required step fails, `strictness=warn` | exit 0, `STATUS=RED` |
| `verify-gate.sh` | A required step fails, `strictness` other than `warn` | exit 1, `STATUS=RED` |
| Stop hook | No sentinel, or no config | exit 0 |
| Stop hook | Sentinel older than 30 minutes | sentinel deleted, exit 0 |
| Stop hook | Result missing, `STATUS` not `GREEN`, `HEAD` differs, or tree dirty | exit 2 with reason on stderr |
| Stop hook | Sentinel fresh and cache GREEN at current HEAD with clean tree | sentinel deleted, exit 0 |

```mermaid
flowchart TD
  A["Model tries to stop"] --> B{".psd/finalizing exists?"}
  B -- no --> ALLOW["exit 0: stop allowed"]
  B -- yes --> C{".psd/verify.json exists?"}
  C -- no --> ALLOW
  C -- yes --> D{"sentinel older than 30 min?"}
  D -- yes --> DEL["delete sentinel"] --> ALLOW
  D -- no --> E{".psd/last-gate-result exists?"}
  E -- no --> B1["exit 2: no gate result on record"]
  E -- yes --> F{"STATUS is GREEN?"}
  F -- no --> B2["exit 2: last gate run was RED"]
  F -- yes --> G{"HEAD equals current HEAD?"}
  G -- no --> B3["exit 2: HEAD moved"]
  G -- yes --> H{"git status --porcelain empty?"}
  H -- no --> B4["exit 2: uncommitted changes"]
  H -- yes --> OK["delete sentinel"] --> ALLOW
```

```mermaid
sequenceDiagram
  participant L as lfg skill
  participant RV as runtime-verifier agent
  participant G as verify-gate.sh
  participant S as Stop hook
  L->>RV: Phase 5 dispatch (MODE=gate)
  RV->>G: run gate script when present and config exists
  G-->>RV: summary, writes .psd/last-gate-result
  L->>L: Phases 6 to 8: review, PR, watch CI and reviewers
  L->>G: Phase 9 refresh gate at final HEAD (exit status ignored)
  L->>L: touch .psd/finalizing
  L->>S: model tries to stop
  S-->>L: exit 0 or exit 2 per the decision flow above
```

*The Stop hook is a cheap verifier of a cached result. It is armed only at finalize, so it cannot fight mid-implementation turns or the PR polling waits. It runs on every Stop event in every session but exits immediately when no sentinel exists.*

## State files and lifecycle

**`.psd/finalizing`** is created by `/lfg` Phase 9 after a refresh of the gate. The refresh is `bash "$GATE" || true`, so the sentinel is created even if the refresh was RED. Enforcement therefore rests entirely on the Stop hook. The sentinel's age is measured by its modification time. Once it is older than 30 minutes, the hook deletes it and allows the stop, regardless of what the cache says. The hook also deletes it on a successful pass. A blocked stop leaves it in place so the agent can re-run the gate.

**`.psd/last-gate-result`** is written only by `verify-gate.sh`, and only when the gate reaches its summary (GREEN or RED). The write is wrapped in `2>/dev/null || true`, so a failed write is silent and leaves the hook with no result. `DIRTY` is recorded but the hook ignores it. The hook recomputes the working-tree state live, so the cache is trusted only for `STATUS` and `HEAD`.

A direct run of the commands, without `verify-gate.sh`, writes no cache. `runtime-verifier` falls back to this path when the gate script cannot be found, so its results do not satisfy the hook.

**Operational requirement:** the hook treats any `git status --porcelain` output as dirty and does not exclude `.psd/`. This plugin's own `.gitignore` has no `.psd` entry, and `/setup` does not add one. A consuming repository must ignore `.psd/finalizing` and `.psd/last-gate-result` (or the whole `.psd/` state), or the untracked sentinel and cache will block every finalize until the sentinel ages out.

## Configuration readers

| Reader | Keys or files it reads |
|---|---|
| `verify-gate.sh` | `commands.*`, `strictness`, `e2e_required`; `PSD_VERIFY_CONFIG` |
| Stop hook | only the config file's existence; `PSD_VERIFY_CONFIG` |
| `/lfg` | `auto_worktree`, `commit_learnings`, `screenshot_dir`, `reviewers`, `review_agents` |
| `runtime-verifier` | `screenshot_dir`, `e2e_required`, `e2e_flows` |

`baseline.allow_preexisting_failures` is written by `/setup` and described in the contract doc, but no script or skill in this repository reads it. The gate does not compare against a base branch, so pre-existing failures count as red. Use `strictness: warn` or `/setup reset` as the only documented escape hatches.

## Failure modes and invariants

- **Warn does not release finalize.** With `strictness: warn`, a failing gate exits 0 but still writes `STATUS=RED`. The Stop hook blocks on any non-GREEN cache regardless of strictness. Finalize stays blocked until a green run, a stale sentinel, or `/setup reset`.
- **Missing jq with a config present.** The gate exits 0 without writing a result. A sentinel armed in that state makes the hook block with "No gate result on record". The hook itself does not use `jq`.
- **Result cache from a GREEN run is bound to HEAD and tree state.** Any new commit, or any uncommitted change after the run, blocks the stop until the gate is re-run.
- **Path and config invariants.** The hook and the gate share the `PSD_VERIFY_CONFIG` override for the config path only. Both scripts use `.psd/` paths relative to the working directory.
- **Trust boundary.** Commands in `verify.json` are executed with `eval`. Review changes to that file as you would review code.

## Known gaps between the contract and the scripts

The contract prose in `docs/patterns/definition-of-done.md` and the README's Stop-hook description differ from the scripts in these places:

- The contract says the gate exits "on the first hard failure". The script runs every step and reports all failed required steps.
- The contract says the gate fails when the E2E command is missing while `e2e_required` is true. The script skips the step and does not fail.
- The README and `/setup` describe the Stop hook as blocking only when `strictness: block`. The hook does not read `strictness`.
- The contract lists `baseline.allow_preexisting_failures` as a feature. No reader exists in the repository.

Treat the scripts as authoritative when changing behavior, and update the contract prose alongside any change.

## Validation

No automated tests exist for the gate or the hook. CI runs `shellcheck --severity=error` over all tracked `*.sh` files in `psd-ci.yml`, which catches syntax and quoting errors but not behavior (see [CI and automation](../operations/ci-and-automation.md)). Behavior changes must be verified manually in a scratch repository using the matrix below.

## Behavioural test matrix (no automated tests exist; verify manually in a scratch repo)

| Case | Expected |
|---|---|
| No `.psd/verify.json` | gate prints "inert", exit 0, no result file; Stop hook exit 0 |
| `jq` missing, config present | gate exit 0, no result file; with sentinel present, Stop hook exit 2 "No gate result" |
| Sentinel absent | Stop hook exit 0 regardless of result file |
| Config absent, sentinel present | Stop hook exit 0 |
| Sentinel older than 30 min | hook deletes it, exit 0 regardless of result |
| No result file / `STATUS=RED` | exit 2 with reason |
| `strictness=warn`, failing required step | gate exit 0, summary RED, `STATUS=RED` written; Stop hook still exit 2 |
| `strictness=block` (or any non-`warn` value), failing required step | gate exit 1, `STATUS=RED`; Stop hook exit 2 |
| New commit or edit after green gate | exit 2 ("HEAD moved" / "Uncommitted changes") |
| Untracked `.psd/` files, no ignore rule | exit 2 ("Uncommitted changes") after a green gate |
| All steps green, fresh sentinel | gate exit 0, `STATUS=GREEN`; Stop hook exit 0 and sentinel removed |
| `e2e_required=true`, `e2e` not configured | step reported as skipped; gate can still be GREEN |
| Optional e2e failing, `e2e_required` false | warning only, summary GREEN with non-blocking warnings |
| `PSD_VERIFY_CONFIG` pointing elsewhere | both scripts read that config |

## Change navigation

- **Add a config key:** update the schema table in `docs/patterns/definition-of-done.md`, the JSON template in `skills/setup/SKILL.md`, and the reader (`jq` in `verify-gate.sh`, or the consumer such as `/lfg`, which reads `auto_worktree`, `commit_learnings`, `screenshot_dir`, `reviewers`, `review_agents`). Update the reader table above.
- **Add a gate step:** add a `run_step` call in order, decide whether it is required or optional, and mention it in the DoD doc and `runtime-verifier` agent.
- **Change exit-code or cache semantics:** re-run the matrix above in a scratch repo, including the Stop-hook cases, and update the exit-code table on this page.
- **Keep it deterministic:** do not make the Stop hook run tests (it would hang the UI); do not add TS per-edit checks to `post-edit-validate.sh`, because the gate owns typechecking.
- Related: [/lfg loop](./plan-lfg-evolve.md), the PostToolUse and Stop hooks in [coding-system](../architecture/coding-system.md#hooks), and [CI and automation](../operations/ci-and-automation.md).

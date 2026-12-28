---
type: Workflow
title: Definition-of-Done verify gate and Stop hook
description: "How .psd/verify.json, verify-gate.sh, the .psd/finalizing sentinel, the .psd/last-gate-result cache and the Stop hook enforce a machine-checkable Definition of Done for /lfg; covers opt-in behaviour, exit codes, strictness semantics, failure modes and a behavioural test matrix."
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
    - The Stop hook only acts when .psd/finalizing exists; a sentinel older than 30 minutes is removed and the stop is allowed.
  validation_commands:
    - "shellcheck --severity=error plugins/psd-coding-system/scripts/verify-gate.sh plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh"
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-0df305bc0f3a9bb2c2b1604a
    resource: repo://plugins/psd-coding-system/agents/quality/runtime-verifier.md
  - id: openwiki-source-cbeb24d658486e41cf0f7418
    resource: repo://plugins/psd-coding-system/docs/patterns/definition-of-done.md
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-be3b01c068e196a55af77cab
    resource: repo://plugins/psd-coding-system/scripts/post-edit-validate.sh
  - id: openwiki-source-0d251fcfbb9503172cb352d4
    resource: repo://plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh
  - id: openwiki-source-5c086cdf5393570b1c18963c
    resource: repo://plugins/psd-coding-system/scripts/verify-gate.sh
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-d57515d1c7ba094a67b155f0
    resource: repo://plugins/psd-coding-system/skills/setup/SKILL.md
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# Definition-of-Done verify gate

"Done" for the [coding-system](../architecture/coding-system.md) means the configured verify gate is green for the **whole app**, not just the touched files. The written contract is `plugins/psd-coding-system/docs/patterns/definition-of-done.md`; the issue-side input is the DoD block described in the [issue contract](./plan-lfg-evolve.md#issue-contract).

The gate is **opt-in**. It is meaningful only in repositories that have a `.psd/verify.json` and a configured `typecheck` command, which is the envelope `/setup` aims for. Repositories outside that envelope get no local enforcement from this mechanism and rely on CI and PR review. The mechanism is a local, per-turn-finalize check; it does not replace the CI workflows described in [CI and automation](../operations/ci-and-automation.md).

## Pieces

- **`.psd/verify.json`** — the per-project config. It is written by `/setup` (`plugins/psd-coding-system/skills/setup/SKILL.md`), which also provides `show` and `reset` arguments. `reset` deletes the file, returning the repository to inert.
- **`scripts/verify-gate.sh`** — the deterministic gate. It reads the config, runs the configured steps in order, prints a summary and writes the result cache.
- **`.psd/last-gate-result`** — the result cache, a three-line file with `STATUS`, `HEAD` and `DIRTY`. It is written by `write_result` after a gate run that reached the summary.
- **`.psd/finalizing`** — the finalize sentinel. It is created only by the `/lfg` Phase 9 finalize step, the only place in the current skill set that arms the Stop hook.
- **`scripts/verify-gate-stop-hook.sh`** — the Stop-hook backstop. It reads the cache and sentinel; it never runs the suite.
- **`hooks/hooks.json`** — registers the Stop hook (30 s timeout, no matcher). It also registers the per-edit PostToolUse validation, which is deliberately limited (see below).
- **Consumers** — `/lfg` (Phases 5, 8 and 9), the `runtime-verifier` agent (`MODE=gate`), and the Stop hook. `/lfg` also reads other `.psd/verify.json` keys directly (`auto_worktree`, `commit_learnings`, `screenshot_dir`, `reviewers`, `review_agents`).

## Configuration

`.psd/verify.json` is read with `jq`. The path defaults to `.psd/verify.json` relative to the working directory and can be overridden with `PSD_VERIFY_CONFIG`; both `verify-gate.sh` and `verify-gate-stop-hook.sh` honour that variable. The variable relocates only the config. The cache (`.psd/last-gate-result`) and sentinel (`.psd/finalizing`) paths are fixed relative paths in both scripts.

| Key | Gate behaviour (as implemented) |
|---|---|
| `commands.{build,lint,typecheck,test,e2e}` | Shell strings passed to `eval`. A missing or empty command is skipped, not assumed. |
| `e2e_required` | Default `false`. When `true`, `e2e` is a required step; when `false` it is optional and only warns on failure. |
| `strictness` | Default `block`. Controls only the exit code of `verify-gate.sh` (see the strictness table). |
| `e2e_flows` | Not read by the gate. Read by the `runtime-verifier` agent, which runs the named Playwright flows. |
| `reviewers` | Not read by the gate. Read by `/lfg` when it waits for AI reviewers. |
| `review_agents` | Not read by the gate. Read by `/lfg` for the internal self-review. |
| `commit_learnings`, `auto_worktree`, `screenshot_dir` | Read by `/lfg`, not by the gate. |
| `baseline.allow_preexisting_failures` | Written by `/setup` and documented in the DoD pattern as "fail only on regressions", but no script or skill reads it. It has no effect today. |

`/setup` auto-detects commands from `package.json` scripts, `pyproject.toml`/`pytest.ini`, `Cargo.toml` and `go.mod`, and proposes zero-warning lint forms (for example `eslint --max-warnings 0`, `ruff check`, `cargo clippy -- -D warnings`). The gate itself does not verify that lint is zero-warning; that property is whatever the configured command enforces. The template written by `/setup` also includes a `review_agents` block that the gate ignores.

## Gate execution

`verify-gate.sh` runs in this order: `build`, `lint`, `typecheck`, `test`, then `e2e`. Each step goes through `run_step`:

- A step with no configured command prints `(not configured — skipped)` and counts as success. This applies to `e2e` even when `e2e_required` is `true`, so a required E2E step with no command does not turn the gate red.
- A configured command runs through `eval`. A non-zero exit is a failure. The step is a hard failure (added to `FAILED_STEPS`) when required, and a warning (added to `WARNED_STEPS`) when optional.
- The script does not stop at the first failure. Every configured step runs, and the summary lists all failing steps. The `set -uo pipefail` setting omits `-e`, so one failing step does not abort the run. The DoD pattern document's sentence that the script exits "on the first hard failure" is stale; the script runs every step before it decides the exit code.

After the steps, the summary is printed. If no required step failed, the gate writes `STATUS=GREEN` and exits 0; optional warnings are listed but do not change the status. If any required step failed, it writes `STATUS=RED`, then exits 1 for `strictness=block` or 0 for `strictness=warn`.

The cache is written with `HEAD` from `git rev-parse HEAD` (or `nogit`) and `DIRTY` from `git status --porcelain` at the moment the gate finishes. Commands that modify tracked files therefore leave `DIRTY=1` in the cache.

### Exit codes and strictness

| Situation | `verify-gate.sh` exit | Cache written |
|---|---|---|
| No config file | 0 (prints "gate inert") | no |
| `jq` not installed | 0 (treated as inert, warning on stderr) | no |
| All required steps pass | 0, `STATUS=GREEN` | yes |
| Required step fails, `strictness=block` (default) | 1, `STATUS=RED` | yes |
| Required step fails, `strictness=warn` | 0, `STATUS=RED` | yes |
| Only optional steps fail | 0, `STATUS=GREEN` with warnings | yes |

`strictness=warn` changes only the gate's exit code. The Stop hook never reads `strictness`; it reads `STATUS` from the cache. A `warn` run that is red therefore still blocks finalize. The DoD pattern and the plugin README describe `warn` as "does not block", and the README describes the Stop hook as applying only when `strictness: block`. Those statements do not match the scripts. Treat `warn` as "the gate command does not fail, but finalize stays blocked until the cache is GREEN".

## Stop hook and finalize sentinel

The Stop hook (`verify-gate-stop-hook.sh`) is armed only at finalize. In `/lfg` Phase 9 the skill first refreshes the gate at the final HEAD (`bash "$GATE" || true`, so the refresh's own exit code is ignored), dispatches the learning writer, optionally commits learnings, and then runs `mkdir -p .psd && touch .psd/finalizing`. Because the sentinel is created only there, mid-implementation turns and the PR watch-loop polling waits are never gated.

The order inside Phase 9 matters. The gate is refreshed before the learnings commit, and the learnings commit (made when `commit_learnings` is not `false`) moves `HEAD` after the cache was written. The Stop hook then finds a cached `HEAD` that differs from the current one and blocks with "HEAD moved". The skill text does not re-run the gate after that commit, so the finalize step must run `verify-gate.sh` again after any commit it makes before the turn can end.

```mermaid
sequenceDiagram
  participant L as lfg skill
  participant RV as runtime-verifier agent
  participant G as verify-gate.sh
  participant S as Stop hook
  L->>RV: Phase 5 dispatch (MODE=gate)
  RV->>G: run build, lint, typecheck, test, e2e
  G-->>RV: summary and .psd/last-gate-result
  L->>L: Phases 6 to 8 review, PR, watch CI and reviewers
  L->>G: Phase 9 refresh gate at final HEAD
  L->>L: touch .psd/finalizing
  L->>S: model tries to stop
  S->>S: decide per the decision order below
  alt cached GREEN at current HEAD with clean tree
    S-->>L: remove sentinel, exit 0
  else anything else
    S-->>L: exit 2 with reason, model keeps working
  end
```

*Caption: the finalize path from `/lfg` through the gate cache to the Stop hook decision.*

The hook's decision order is fixed. The first matching rule wins:

```mermaid
flowchart TD
  A["Stop event"] --> B{"sentinel and config both present"}
  B -- no --> C["exit 0, stop allowed"]
  B -- yes --> D{"sentinel older than 30 minutes"}
  D -- yes --> E["remove sentinel, exit 0"]
  D -- no --> F{"cache file present"}
  F -- no --> G["exit 2, no gate result on record"]
  F -- yes --> H{"STATUS is GREEN"}
  H -- no --> I["exit 2, last gate run was RED"]
  H -- yes --> J{"cached HEAD equals current HEAD"}
  J -- no --> K["exit 2, HEAD moved"]
  J -- yes --> L{"git status porcelain empty"}
  L -- no --> M["exit 2, uncommitted changes"]
  L -- yes --> N["remove sentinel, exit 0"]
```

*Caption: the Stop hook decision order in `verify-gate-stop-hook.sh`; any exit 2 prints a reason and a re-run instruction to stderr.*

The hook never runs tests, because that would hang the UI for minutes. It trusts the cache only when it says GREEN, the HEAD matches and the tree is clean. Two consequences follow from the code:

- **Stale sentinels fail open.** A sentinel whose modification time is more than 30 minutes old is deleted and the stop is allowed, even if the last cached result is RED. The sentinel is not refreshed by later gate runs.
- **Any porcelain output counts as dirty.** `git status --porcelain` reports untracked files too. The sentinel and the cache live under `.psd/`. A consuming repository that does not ignore `.psd/` will see its own finalize artifacts as uncommitted changes. The Stop hook then blocks with "Uncommitted changes present" until the sentinel goes stale or the repository ignores those files.

## Per-edit validation boundary

The only PostToolUse hook on `Edit|Write` is `post-edit-validate.sh`, filtered by `hooks.json` to `.py` and `.json` paths. It runs `python3 -m py_compile` for Python and `jq .` for JSON, and emits feedback with `continueOnBlock: true` on failure. It has no TypeScript branch: a per-edit `tsc --noEmit` is a whole-project typecheck, and the gate already covers typechecking. Keep per-edit checks to single-file, sub-second syntax checks; add typecheck and test coverage to the gate's commands instead. The detailed hook table is in [coding-system](../architecture/coding-system.md#hooks).

## Verification and tests

No automated test covers `verify-gate.sh`, `verify-gate-stop-hook.sh` or the hook wiring. CI runs `shellcheck --severity=error` over every tracked `*.sh` file (see [CI and automation](../operations/ci-and-automation.md)), which validates syntax only. Behavioural checks are manual and should be run in a scratch repository:

| Case | Expected |
|---|---|
| No `.psd/verify.json` | gate prints "inert", exit 0; Stop hook exit 0 |
| `PSD_VERIFY_CONFIG` points at a missing file | gate inert, exit 0 |
| Sentinel absent | Stop hook exit 0 regardless of cache |
| Sentinel older than 30 min | hook removes it, exit 0 |
| No cache file, sentinel present | Stop hook exit 2 ("No gate result on record") |
| `STATUS=RED` cached, sentinel present | Stop hook exit 2 ("Last gate run was RED") |
| New commit after green gate | Stop hook exit 2 ("HEAD moved") |
| Edit or untracked file after green gate | Stop hook exit 2 ("Uncommitted changes present") |
| `strictness=warn`, required step failing | gate exits 0, cache `STATUS=RED`; Stop hook still exit 2 |
| Optional `e2e` failing, `e2e_required` false | warning only, summary GREEN |
| `e2e_required=true`, `e2e` command absent | step reported skipped, summary GREEN |

Run the gate end-to-end in a scratch repository only when changing exit-code, cache or sentinel semantics.

## Change navigation

- **Add a config key:** update the schema table in `docs/patterns/definition-of-done.md`, the JSON template in `skills/setup/SKILL.md`, and the reader (the `jq` call in `verify-gate.sh` or the consumer, such as `/lfg` or the `runtime-verifier` agent). If the gate must enforce it, the logic belongs in `verify-gate.sh`, not in the Stop hook.
- **Add a gate step:** add a `run_step` call in order, decide whether it is required or optional, and update the DoD pattern and the `runtime-verifier` agent.
- **Change strictness or fail-open behaviour:** remember that `strictness` affects only the gate exit code today, and that the Stop hook reads the cache alone. Keep the DoD pattern, README and this page in agreement.
- **Keep the hook deterministic:** do not make the Stop hook run tests, and do not add typecheck to `post-edit-validate.sh`.
- Related: [/lfg loop](./plan-lfg-evolve.md) for the phases that call the gate, and [coding-system](../architecture/coding-system.md#scripts-and-the-definition-of-done-gate) for the component summary.

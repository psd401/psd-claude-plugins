---
type: Architecture
title: psd-coding-system plugin architecture
description: "Architecture of the psd-coding-system plugin (v3.8.13): its nine skills and their model/effort pinning, the 44 agents by category and how skills dispatch them, the hook set (syntax check, secret redaction, Stop gate, PreCompact, worktree) and the scripts behind them. Use before changing skills, agents or hooks."
tags: [psd-coding-system, skills, agents, hooks, claude-code]
openwiki:
  roles: [architecture]
  change_kinds: [skill, agent, hook]
  source_paths:
    - plugins/psd-coding-system/.claude-plugin/plugin.json
    - plugins/psd-coding-system/hooks/hooks.json
    - plugins/psd-coding-system/scripts/
    - plugins/psd-coding-system/skills/
    - plugins/psd-coding-system/agents/
    - plugins/psd-coding-system/docs/agent-manifest.md
  invariants:
    - Hooks are wrapped in a hooks array per event; script hooks use the command bash plus args exec form.
    - The post-edit hook only fires for .py and .json files and never undoes an edit.
    - Skills dispatch work to agents through Task; no skill lists a Skill tool in its allowed-tools.
  validation_commands:
    - "claude plugin validate ."
    - "shellcheck --severity=error plugins/psd-coding-system/scripts/*.sh"
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-2c2ab561ca444c951dcddcdd
    resource: repo://plugins/psd-coding-system/.claude-plugin/plugin.json
  - id: openwiki-source-b0fa5248fd59659984b8d5b9
    resource: repo://plugins/psd-coding-system/agents/domain/architect-specialist.md
  - id: openwiki-source-113a0b104941c47a214098ae
    resource: repo://plugins/psd-coding-system/agents/meta/meta-reviewer.md
  - id: openwiki-source-0df305bc0f3a9bb2c2b1604a
    resource: repo://plugins/psd-coding-system/agents/quality/runtime-verifier.md
  - id: openwiki-source-cb077eb54d0ae078d166be38
    resource: repo://plugins/psd-coding-system/agents/quality/test-specialist.md
  - id: openwiki-source-d8cb76948740bfc666030479
    resource: repo://plugins/psd-coding-system/agents/research/learnings-researcher.md
  - id: openwiki-source-73181487f41a5a260ec2178e
    resource: repo://plugins/psd-coding-system/agents/review/security-reviewer.md
  - id: openwiki-source-48193c09d00c32656abe6db1
    resource: repo://plugins/psd-coding-system/agents/validation/plan-validator.md
  - id: openwiki-source-45adc7cdd5b01ae477ce54ee
    resource: repo://plugins/psd-coding-system/agents/workflow/learning-writer.md
  - id: openwiki-source-7069673fc765599f86eae3f2
    resource: repo://plugins/psd-coding-system/agents/workflow/work-researcher.md
  - id: openwiki-source-32db997106b116151ec03d0c
    resource: repo://plugins/psd-coding-system/agents/workflow/work-validator.md
  - id: openwiki-source-b3c9c62af726276c14be8e16
    resource: repo://plugins/psd-coding-system/docs/agent-manifest.md
  - id: openwiki-source-cbeb24d658486e41cf0f7418
    resource: repo://plugins/psd-coding-system/docs/patterns/definition-of-done.md
  - id: openwiki-source-027e84bd1d5186f462bdf43d
    resource: repo://plugins/psd-coding-system/docs/patterns/worktrees-explained.md
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-8702ebf844a2a6893b44efc1
    resource: repo://plugins/psd-coding-system/README.md
  - id: openwiki-source-73ec3e0009e8f5ced40aa89e
    resource: repo://plugins/psd-coding-system/scripts/language-detector.sh
  - id: openwiki-source-be3b01c068e196a55af77cab
    resource: repo://plugins/psd-coding-system/scripts/post-edit-validate.sh
  - id: openwiki-source-2b3931d2960ca4fab170a669
    resource: repo://plugins/psd-coding-system/scripts/pre-compact-context.sh
  - id: openwiki-source-a55da894547675df2406d2f4
    resource: repo://plugins/psd-coding-system/scripts/redact-secrets.sh
  - id: openwiki-source-0d251fcfbb9503172cb352d4
    resource: repo://plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh
  - id: openwiki-source-5c086cdf5393570b1c18963c
    resource: repo://plugins/psd-coding-system/scripts/verify-gate.sh
  - id: openwiki-source-9aab8f54ad8e572967d63d2d
    resource: repo://plugins/psd-coding-system/scripts/worktree-create.sh
  - id: openwiki-source-ecf465667b4adfd2049c93ad
    resource: repo://plugins/psd-coding-system/scripts/worktree-create.test.js
  - id: openwiki-source-d78319a46351c7f503c4af7e
    resource: repo://plugins/psd-coding-system/skills/chad-review/SKILL.md
  - id: openwiki-source-d20e63bb94ed8f60c411b379
    resource: repo://plugins/psd-coding-system/skills/evolve/SKILL.md
  - id: openwiki-source-ac999a45691bd543bcbd09ef
    resource: repo://plugins/psd-coding-system/skills/hallmark/SKILL.md
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-a395d8eec7ecfe43f253af34
    resource: repo://plugins/psd-coding-system/skills/plan/SKILL.md
  - id: openwiki-source-d57515d1c7ba094a67b155f0
    resource: repo://plugins/psd-coding-system/skills/setup/SKILL.md
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# psd-coding-system plugin architecture

Version 3.8.13 (`.claude-plugin/plugin.json`). v3.0.0 consolidated 21 overlapping skills into **three disciplined surfaces** (`/plan`, `/lfg`, `/evolve`) plus utilities. "Done" is a machine-checkable [Definition of Done](../workflows/definition-of-done-gate.md), not agent goodwill, and the Stop hook is the enforcement backstop for it. The end-to-end loop is in [plan → lfg → evolve](../workflows/plan-lfg-evolve.md). Registration and versioning rules are in [marketplace structure](./marketplace-structure.md).

## Layout and counts

```
plugins/psd-coding-system/
  .claude-plugin/{plugin.json,settings.json}   # Context7 MCP (http); allow-listed gh/git commands
  skills/<name>/SKILL.md                       # 9 skills
  agents/<category>/<name>.md                  # 44 agents, 8 category dirs
  hooks/hooks.json   scripts/*.sh              # hook wiring and implementations
  scripts/worktree-create.test.js              # bun test for the WorktreeCreate stdout contract
  workflows/chad-review.js                     # vendored workflow-tool script
  docs/{patterns,agent-manifest.md,how-to-use.md}
  tests/fixtures/                              # meta-compound-analyze-fixture.json only
```

Agent categories and counts: review 15, domain 7, quality 4, research 6, workflow 4, external 2, meta 1, validation 5 (total 44).

## Skills and model/effort pinning

Each skill's frontmatter pins `model:` and `effort:` explicitly. The current pins are:

| Skill | Role | `model` | `effort` |
|---|---|---|---|
| `/plan` | clarify → parallel research → design → tasks + DoD, optionally files contract issues | `claude-fable-5-1` | `xhigh` |
| `/lfg` | implement → verify gate → self-review → PR with evidence → watch CI/reviewers to clean; arms the Stop gate | `claude-opus-5-5` | `medium` |
| `/evolve` | zero-argument; picks one of six priorities, then compounds and prunes | `claude-opus-5-5` | `xhigh` |
| `/setup` | writes `.psd/verify.json` (the per-repo opt-in for the gate) | `claude-opus-5-5` | `high` |
| `/worktree` | create/list/remove/prune/`clean` worktrees and merged branches (`docs/patterns/worktrees-explained.md`) | `claude-opus-5-5` | `high` |
| `/bump-version` | release ritual ([version tracks](./marketplace-structure.md#version-tracks-never-mix)) | `claude-opus-5-5` | `high` |
| `/psd-sign` | sign/notarize/package macOS `.app` → `.pkg` for Jamf Self Service (macOS only) | `claude-opus-5-5` | `high` |
| `/chad-review` | Chad ↔ defender review loop on a clone; runs `workflows/chad-review.js` | `claude-opus-5-5` | `high` |
| `/hallmark` | anti-AI-slop visual design (design / `audit` / `redesign` / `study`); 21 OKLCH themes | `claude-opus-5-5` | `high` |

Pinning rules a change must keep:

- `/plan` is the only skill on `claude-fable-5-1`; all other skills are on `claude-opus-5-5`.
- `/lfg` runs at `medium` effort, `/plan` and `/evolve` at `xhigh`, and the remaining skills at `high`.
- `/chad-review` and `/hallmark` are vendored: `chad-review.js` is run unmodified, and `hallmark` keeps upstream `LICENSE.upstream` and `references/tokens.css`. Record any divergence in the file header before editing in place.

`/chad-review` and `/hallmark` are vendored from upstream projects (`nityeshaga/claude-code-essentials` v0.5.0 and `nutlope/hallmark` v1.1.0). Removed in v3.0.0 (do not resurrect without reason): work, test, debug, optimize, review-pr, security-audit, architect, brainstorm, scope, product-manager, deepen-plan, issue, changelog, clean-branch, swarm, triage (intake now lives only in the [cloud routine](../operations/cloud-routines.md)).

## Agents (44)

Agent frontmatter `name:` is the dispatch identity, not the filename. For example `external/gpt-5-codex.md` registers as `gpt-5`, so its full subagent type is `psd-coding-system:external:gpt-5`.

**Model and effort pinning.** Forty agents pin `model: claude-sonnet-5` (bare alias, no date suffix). Four heavy agents pin `model: claude-opus-5-5`: `architect-specialist` (domain), `runtime-verifier` (quality), `plan-validator` (validation) and `meta-reviewer` (meta). Only those four agents declare an `effort:` field: `meta-reviewer` at `xhigh`, and `architect-specialist`, `runtime-verifier` and `plan-validator` at `high`. Six agents carry `memory: project`: `runtime-verifier`, `test-specialist`, `learnings-researcher`, `work-researcher`, `learning-writer` and `meta-reviewer`.

**Who dispatches whom, per the current skills and agents:**

- `/plan` dispatches, in parallel via Task, `learnings-researcher`, `repo-research-analyst`, `best-practices-researcher`, `framework-docs-researcher` and `spec-flow-analyzer`. It dispatches `architect-specialist` only for large work, and it may run `plan-validator` before emitting the plan.
- `/lfg` Phase 3 dispatches `work-researcher`, which fans out to `learnings-researcher`, `test-specialist`, `security-reviewer`, `ux-specialist`, `repo-research-analyst`, `best-practices-researcher`, `git-history-analyzer` and the detected `*-specialist` domain agent. It calls `scripts/security-detector.sh` for the security context.
- `/lfg` Phase 5 dispatches `runtime-verifier`. It runs the gate and the named Playwright flows, captures screenshots, and writes `.psd/last-gate-result`.
- `/lfg` Phase 6 dispatches, in parallel, the reviewers listed in `.psd/verify.json` `review_agents`. The always-on set is `security-reviewer`, `correctness-reviewer`, `adversarial-reviewer`, `code-simplicity-reviewer`, `architecture-strategist` and `pattern-recognition-specialist`. Language and context-triggered reviewers are added per changed files.
- `/lfg` Phase 9 dispatches `learning-writer`.
- `/evolve` Priority 1 dispatches `meta-reviewer` when at least 8 learnings are unanalyzed. `learning-writer` is also dispatched from `/evolve`.
- `work-validator` has an agent file, but no current skill dispatches it. Its own description says it orchestrates `/work`, a skill removed in v3.0.0. Treat it as unwired, even though `/lfg` Phase 6 prose still refers to "Work-validator" running a language/deployment subset.
- `gpt-5-codex` and `gemini-3-pro` are referenced by no skill. They run only as ad-hoc second opinions.

`plugins/psd-coding-system/docs/agent-manifest.md` is the dispatch map, but parts of it are stale. Its "Orphans" table lists agents that the current wiring does reach. `/lfg` Phase 6 and the `review_agents` block written by `/setup` enable `data-integrity-guardian`, `agent-native-reviewer`, `performance-optimizer`, `documentation-writer`, `configuration-validator`, `breaking-change-validator`, `document-validator`, `telemetry-data-specialist` and `bug-reproduction-validator` as context-triggered reviewers. The manifest also still names `/lfg` as the dispatcher of `work-validator`. Check the skill text and `review_agents` before treating any agent as orphaned.

Review agents are read-only and return structured P1/P2/P3 findings; they never post comments.

## Hooks

Defined in `hooks/hooks.json`. Script hooks use the exec form `"command": "bash", "args": ["${CLAUDE_PLUGIN_ROOT}/scripts/..."]`, so no shell tokenization is involved. Only `WorktreeRemove` uses inline shell.

| Event | Matcher / filter | Script | Behaviour | Timeout |
|---|---|---|---|---|
| PostToolUse | `Edit\|Write`, `if` path matches `.py` or `.json` | `post-edit-validate.sh` | Syntax check; `continueOnBlock: true` | 10 s |
| PostToolUse | `Bash` | `redact-secrets.sh` | `outputReplace: true`; redacts secrets in output | 5 s |
| Stop | none | `verify-gate-stop-hook.sh` | Blocks finishing only while the `.psd/finalizing` sentinel is present and the cached gate is not GREEN at HEAD with a clean tree | 30 s |
| PreCompact | none | `pre-compact-context.sh` | Prints a branch/changes snapshot into the compacted context | 10 s |
| WorktreeCreate | none | `worktree-create.sh` | Replaces Claude Code's built-in worktree creation: creates the worktree at `.claude/worktrees/<name>` on branch `worktree-<name>`, symlinks `.env`, and prints exactly the worktree path on stdout | 60 s |
| WorktreeRemove | none | inline shell | Echoes the removed worktree path; does not delete anything | 5 s |

```mermaid
flowchart TD
  Edit["Edit or Write tool call"] --> Ext{"file ends in .py or .json"}
  Ext -- yes --> PostEdit["post-edit-validate.sh"]
  Ext -- no --> NoOp["no validation runs"]
  PostEdit -- "syntax error, exit 2" --> Feedback["reason fed back in same turn, edit kept"]
  PostEdit -- valid --> Pass["edit accepted"]
  BashCall["Bash tool call"] --> Redact["redact-secrets.sh replaces output"]
  StopEv["Stop event"] --> Sentinel{"finalizing sentinel and verify.json present"}
  Sentinel -- no --> Allow["stop allowed"]
  Sentinel -- yes --> Cache{"last-gate-result GREEN at HEAD with clean tree"}
  Cache -- yes --> Clear["sentinel removed, stop allowed"]
  Cache -- no --> BlockStop["exit 2, stop blocked"]
  Compact["PreCompact event"] --> Snap["pre-compact-context.sh prints snapshot"]
  Create["WorktreeCreate event"] --> WtCreate["worktree-create.sh"]
  WtCreate --> WtPath["stdout is only the worktree path"]
  Remove["WorktreeRemove event"] --> WtRemove["echo removed path"]
```

*Caption: the hook events and their decision points, as wired in `hooks/hooks.json` and implemented by the scripts.*

**Post-edit syntax validation.** `post-edit-validate.sh` reads `tool_input.file_path` from the payload. It runs `python3 -m py_compile` for `.py` and `jq .` for `.json`, and exits cleanly for any other extension. On failure it emits `{"decision":"block"}` and exits 2. Because `continueOnBlock: true` is set, the reason reaches the model as same-turn feedback. The edit is not undone and execution is not halted, so the hook is feedback-based rather than blocking. Malformed stdin exits 0, so the hook never fails the tool call. The script deliberately has no `.ts`/`.tsx` branch: a per-edit `tsc --noEmit` is a whole-project typecheck, and the DoD gate already covers it (issue #77, removed in v3.3.1). Keep this hook to single-file, sub-second checks.

**Secret redaction.** `redact-secrets.sh` reads the tool output and applies perl substitutions for `sk-`, `xoxb-`/`xoxp-`, `ghp_`/`ghu_`/`ghs_`, `AKIA`, `Bearer` tokens, `AIza` Google keys, and `password=`/`secret=`/`token=`/`api_key=`-style assignments. Because `outputReplace: true` makes the stdout replace the tool output, the script always echoes the redacted text, even when nothing matched, so valid output is never blanked.

**Stop gate.** `verify-gate-stop-hook.sh` is a backstop, not a test runner. It exits immediately (allowing the stop) unless two files exist: the `.psd/finalizing` sentinel and `.psd/verify.json`. A sentinel older than 30 minutes is removed as stale and the stop is allowed. Otherwise the hook reads `.psd/last-gate-result` and blocks unless `STATUS=GREEN`, `HEAD` equals the current commit, and the working tree is clean. On success it removes the sentinel and allows the stop. The hook never re-runs the suite, which would hang the UI. In the current skill set only the `/lfg` finalize step (Phase 9) creates the sentinel, so mid-implementation turns and PR watch-loop polling are never gated.

**PreCompact snapshot.** `pre-compact-context.sh` prints the current branch, the count of uncommitted files with the first 15 entries, up to 10 commits since the default branch, and the issue number when the branch matches `feature/NNN`. Outside a git worktree it prints a skip message and exits 0.

**Worktree hooks.** `WorktreeCreate` is the plugin's replacement for Claude Code's built-in worktree creation, so its output contract is strict. Claude Code passes a JSON payload on stdin with `name` and `cwd`. `worktree-create.sh` resolves the main checkout (even when called from inside a linked worktree), then creates `<main checkout>/.claude/worktrees/<name>` on branch `worktree-<name>` from HEAD. If the branch already exists it is reused. An existing folder is reused only when it is already a worktree of this same repository; any other folder is refused. Names that are absolute or contain `.` or `..` segments are rejected. The hook symlinks the main checkout's `.env` into the worktree when both exist, and warns if the link fails. It requires `jq`.

<!-- openwiki: broken internal link [../workflows/worktree-creation.md] file "../workflows/worktree-creation.md" does not exist. Fix the href or restore the target, then delete this comment. -->
The output contract is the important invariant. On success, stdout must be exactly the absolute worktree path followed by a newline, and every diagnostic goes to stderr. Empty stdout fails with "hook succeeded but returned no worktree path", and any other stdout is read as the path, so stray output breaks the session. On failure the script exits non-zero with empty stdout. The contract is pinned by `scripts/worktree-create.test.js`, which covers the path-only stdout, reuse, nested calls from a linked worktree, a non-`.git` git dir, refusal of plain folders and unrelated clones, and unsafe names. The end-to-end worktree behaviour is documented in [worktree creation](../workflows/worktree-creation.md).

`WorktreeRemove` only echoes `=== Worktree removed: ... ===`; it does not delete the worktree. `/lfg` Phase 2 relies on the create hook for `.env`. `docs/patterns/worktrees-explained.md` describes worktrees under `.worktrees/`, but the hook places them under `.claude/worktrees/`; trust the script and the `/worktree clean` coverage of both paths.

## Scripts and the Definition of Done gate

- `verify-gate.sh` is the deterministic gate. It is inert (exit 0) without `.psd/verify.json`. When configured, it runs the `build`, `lint`, `typecheck`, `test` and `e2e` commands in order. `e2e` is required only when `e2e_required` is true; otherwise it is reported as optional. It writes `STATUS`, `HEAD` and `DIRTY` to `.psd/last-gate-result`. It exits 1 on a red result when `strictness` is `block`, and exits 0 for `warn`.
- `verify-gate-stop-hook.sh` reads only the cached result. It does not read `strictness`. A `warn` gate that is red still records `RED`, so the Stop hook still blocks until the gate is green. The README wording that the Stop hook applies only when `strictness: block` does not match the scripts.
- `/setup` writes `.psd/verify.json`. Until that file exists, both the gate and the Stop hook are inert, so repositories that have not opted in are not disturbed.
- `security-detector.sh` is invoked by `work-researcher` for the security context. `language-detector.sh` is documented in the README as a manual helper; neither a hook nor a skill calls it.

## Change navigation

- **Add or modify a skill or agent:** edit `skills/<name>/SKILL.md` or `agents/<category>/<name>.md`. Keep explicit `model:` and `effort:` on skills, and keep agent model pins on `claude-sonnet-5` unless the agent is one of the four heavy opus agents. Update counts in `CLAUDE.md`, both READMEs, `plugin.json` and the marketplace entry, and update `docs/agent-manifest.md` if dispatch changes. Bump the version per [version tracks](./marketplace-structure.md#version-tracks-never-mix).
- **Add a hook:** keep per-edit checks single-file and sub-second. Add the entry to `hooks.json` in the nested `hooks` array shape. Shellcheck the script; CI lints all tracked `*.sh` with `--severity=error`.
- **Validation:** `claude plugin validate .` runs locally when structure or frontmatter changes. CI does not run it. CI shellchecks every tracked `*.sh` file at `--severity=error` and runs `bun test plugins/psd-coding-system/scripts/`, which exercises the WorktreeCreate contract in `worktree-create.test.js` (see [CI and automation](../operations/ci-and-automation.md)). No CI step exercises the other hooks (post-edit validation, redaction, Stop gate, PreCompact) or `verify-gate.sh`. `tests/fixtures/` holds only `meta-compound-analyze-fixture.json`.
- **Do not** edit vendored `chad-review.js` or hallmark upstream files in place without recording the divergence.

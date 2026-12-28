---
type: Workflow
title: "/plan → /lfg → /evolve development loop, issue contract and learnings"
description: "End-to-end coding workflow of psd-coding-system: /plan emits a contract-compliant issue with a Definition of Done, /lfg builds and watches the PR until clean, /evolve compounds and prunes learnings. Covers the issue contract, /lfg phases, sub-agent dispatch, worktree isolation and learning storage."
tags: [plan, lfg, evolve, issue-contract, learnings, worktree]
openwiki:
  roles: [workflow]
  change_kinds: [skill, lifecycle, contract]
  source_paths:
    - plugins/psd-coding-system/skills/plan/SKILL.md
    - plugins/psd-coding-system/skills/lfg/SKILL.md
    - plugins/psd-coding-system/skills/evolve/SKILL.md
    - plugins/psd-coding-system/skills/setup/SKILL.md
    - plugins/psd-coding-system/docs/patterns/issue-contract.md
    - plugins/psd-coding-system/docs/patterns/definition-of-done.md
    - plugins/psd-coding-system/docs/patterns/worktrees-explained.md
    - plugins/psd-coding-system/docs/agent-manifest.md
    - docs/learnings/
  invariants:
    - Issues meant for autonomous pickup carry a dod:start/dod:end block and the lfg-ready label.
    - /lfg does not defer findings and does not stop until DoD is green and the PR is clean, or it escalates after 10 watch rounds.
    - Learnings live in repo-root docs/learnings/{category}/{date}-{slug}.md and are pruned after compounding.
  validation_commands:
    - "claude plugin validate ."
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-ea70eb6c045047448e446296
    resource: repo://.gitignore
  - id: openwiki-source-a2371d6362e5db4bc834ad03
    resource: repo://CLAUDE.md
  - id: openwiki-source-0df305bc0f3a9bb2c2b1604a
    resource: repo://plugins/psd-coding-system/agents/quality/runtime-verifier.md
  - id: openwiki-source-45adc7cdd5b01ae477ce54ee
    resource: repo://plugins/psd-coding-system/agents/workflow/learning-writer.md
  - id: openwiki-source-32db997106b116151ec03d0c
    resource: repo://plugins/psd-coding-system/agents/workflow/work-validator.md
  - id: openwiki-source-b3c9c62af726276c14be8e16
    resource: repo://plugins/psd-coding-system/docs/agent-manifest.md
  - id: openwiki-source-cbeb24d658486e41cf0f7418
    resource: repo://plugins/psd-coding-system/docs/patterns/definition-of-done.md
  - id: openwiki-source-6ebdb83a7ec1fc8d78541a79
    resource: repo://plugins/psd-coding-system/docs/patterns/issue-contract.md
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-0d251fcfbb9503172cb352d4
    resource: repo://plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh
  - id: openwiki-source-9aab8f54ad8e572967d63d2d
    resource: repo://plugins/psd-coding-system/scripts/worktree-create.sh
  - id: openwiki-source-d20e63bb94ed8f60c411b379
    resource: repo://plugins/psd-coding-system/skills/evolve/SKILL.md
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-a395d8eec7ecfe43f253af34
    resource: repo://plugins/psd-coding-system/skills/plan/SKILL.md
  - id: openwiki-source-d57515d1c7ba094a67b155f0
    resource: repo://plugins/psd-coding-system/skills/setup/SKILL.md
  - id: openwiki-source-f384de09f44d4700da3c3bba
    resource: repo://routines/lfg/routine-prompt.md
  - id: openwiki-source-47a594f1b096770dd2be049e
    resource: repo://routines/pr-fix/routine-prompt.md
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# `/plan` → `/lfg` → `/evolve`

Three skills of the [coding-system](../architecture/coding-system.md) form a loop: **plan** the work and define "done", **build** it autonomously to a clean PR, then **compound** what was learned back into durable docs. Each skill runs as a forked `general-purpose` agent and delegates the specialist work to named sub-agents through Task dispatch.

```mermaid
sequenceDiagram
  participant User
  participant Plan as /plan
  participant Triage as Triage routine
  participant Tracker as GitHub issue
  participant Lfg as /lfg
  participant Agents as Sub-agents
  participant Docs as docs/learnings
  participant Evolve as /evolve
  User->>Plan: idea or issue number
  Plan->>Agents: Phase 3 research in parallel
  Agents-->>Plan: research briefs
  Plan->>Tracker: file issue with dod block and lfg-ready
  Triage->>Tracker: file issue with the same contract
  Tracker->>Lfg: /lfg issue number
  Lfg->>Lfg: Phase 1-2 load DoD, enter isolated worktree
  Lfg->>Agents: Phase 3 work-researcher
  Lfg->>Lfg: Phase 4 implement, atomic commits
  Lfg->>Agents: Phase 5 runtime-verifier MODE=gate
  Agents-->>Lfg: PASS or FAIL
  Lfg->>Agents: Phase 6 review_agents in parallel
  Lfg->>Tracker: Phase 7 open PR with evidence
  loop Phase 8 up to 10 watch rounds
    Lfg->>Tracker: wait for CI and reviewers, fix, re-run gate
  end
  Lfg->>Agents: Phase 9 learning-writer, always
  Agents->>Docs: write learning file
  Lfg->>Lfg: touch .psd/finalizing arms Stop hook
  Docs->>Evolve: 8 or more unanalyzed learnings
  Evolve->>Agents: Phase 3A meta-reviewer
  Evolve->>Docs: compound into CLAUDE.md, patterns, agents, then git rm
```

*The issue contract is the interface between planning surfaces and the build loop; learnings are the interface between the build loop and `/evolve`. Phase numbers refer to `/plan`, `/lfg` and `/evolve` skill sections.*

## Sub-agent dispatch map

The skills do not do the specialist work inline; they dispatch named agents. This table reflects what each skill's `SKILL.md` names directly.

| Skill | Phase | Dispatched agent(s) | Mode |
|-------|-------|---------------------|------|
| `/plan` | 3 Research | `learnings-researcher`, `repo-research-analyst`, `best-practices-researcher`, `framework-docs-researcher`, `spec-flow-analyzer`; `architect-specialist` only for large work | parallel Task |
| `/plan` | 4 Design | `plan-validator` (optional pressure test) | single Task |
| `/lfg` | 3 Research | `work-researcher`, which fans out further | Task |
| `/lfg` | 5 Verify | `runtime-verifier` with `MODE=gate` | repeated until PASS |
| `/lfg` | 6 Self-review | reviewers named in `.psd/verify.json` `review_agents` | one parallel round |
| `/lfg` | 9 Finalize | `learning-writer` | Task, every run |
| `/evolve` | 3A Analysis | `meta-reviewer` | Task, only when ≥8 unanalyzed learnings |

`/evolve` does not name `learning-writer` as a dispatch target; its only mention is a health-check message. The agent manifest disagrees (see [Orphans and wiring](#orphans-and-wiring) below).

## /plan

`/plan` is the single planning surface. It runs forked as `general-purpose` on `claude-fable-5-1` at `xhigh` effort (see `plugins/psd-coding-system/skills/plan/SKILL.md`).

Its phases are:

1. **Clarify.** Ask only the design-changing questions. If `$ARGUMENTS` is an existing issue number, read it with `gh issue view N --comments` and refine rather than restart.
2. **Size.** Small (contained fix: tight DoD and short task list), medium (feature: research, design, DoD, tasks) or large (multi-surface: add architecture and a short PRD section, then decompose into several contract-compliant issues). The chosen size is stated with its reason.
3. **Research.** Dispatch the research agents in parallel, as listed in the map above. The skill says to reuse existing implementations rather than propose new code.
4. **Design and DoD.** One recommended approach, a task breakdown with file paths and verification steps, a binary Definition of Done mapped to the verify gate, named E2E flows, and out-of-scope, risks and rollback.
5. **Emit.** Either file GitHub issues with `gh issue create ... --label lfg-ready` using the issue contract verbatim, or hand off by telling the user to run `/lfg <issue|description>`. Parallel work across several issues points to the worktree pattern.

## Issue contract

Canonical: `plugins/psd-coding-system/docs/patterns/issue-contract.md`. The contract is the input side of the [Definition of Done](./definition-of-done-gate.md): the issue's DoD block is exactly what the verify gate checks.

- **Body sections:** Summary, **Definition of Done** wrapped in `<!-- dod:start -->` and `<!-- dod:end -->`, Acceptance tests / E2E flows, Affected areas, Out of scope, and Risk and rollback.
- **Rules:** each DoD item is binary; the dod markers are mandatory and must not be reformatted; named E2E flows must correspond to a Playwright spec; labels carry state (`lfg-ready` for autonomous pickup, `lfg-skip` for never-touch); empty placeholders are omitted rather than shipped.
- **Producers:** `/plan` (Phase 5) and the [triage routine](../operations/cloud-routines.md#triage). `/evolve` Phase 4.5 also writes this shape for concrete project-specific fixes.
- **Consumer:** `/lfg` Phase 1 extracts the DoD block verbatim as its loop-exit condition and uses the E2E flows as Playwright targets.

When an issue has no DoD block (a quick fix or a non-contract issue), `/lfg` generates one from the canonical list in the DoD pattern plus `.psd/verify.json`.

## /lfg

`/lfg` drives one unit of work to a clean PR. It runs forked as `general-purpose` on `claude-opus-5-5` at `medium` effort. Its contract is "you do not stop at ready for review; you stop when the PR is 100% clean" (`plugins/psd-coding-system/skills/lfg/SKILL.md`).

```mermaid
sequenceDiagram
  participant Lfg as /lfg
  participant WR as work-researcher
  participant RV as runtime-verifier
  participant RA as self-review agents
  participant LW as learning-writer
  participant Hook as Stop hook
  Lfg->>Lfg: Phase 1 load DoD, Phase 2 worktree
  Lfg->>WR: Phase 3 research brief
  Lfg->>Lfg: Phase 4 TDD and atomic commits
  Lfg->>RV: Phase 5 gate, MODE=gate
  RV-->>Lfg: PASS or FAIL with failing steps
  Lfg->>RA: Phase 6 one parallel review round
  Lfg->>Lfg: Phase 7 commit screenshots, open PR
  loop Phase 8 watch, up to 10 rounds
    Lfg->>Lfg: wait for CI and reviewers, fix, re-run Phase 5
  end
  Lfg->>RV: Phase 9 refresh gate
  Lfg->>LW: capture learnings, always
  Lfg->>Hook: touch .psd/finalizing
```

*The /lfg run as a sequence: the verify gate is re-run after every fix round, and the finalize sentinel arms the Stop hook.*

Phase summary:

1. **Load the DoD.** Issue number goes through `gh issue view`; otherwise the argument is treated as quick-fix text. The DoD is restated before coding.
<!-- openwiki: broken internal link [./worktree-creation.md] file "./worktree-creation.md" does not exist. Fix the href or restore the target, then delete this comment. -->
2. **Branch in an isolated worktree.** By default the run gets its own worktree `.claude/worktrees/<branch>`, based on `dev` when `origin/dev` exists and on the default branch otherwise. Branch names are `feature/<N>-<slug>` for issues and `fix/<slug>` for quick fixes. The session then enters the worktree with `EnterWorktree`. Setting `auto_worktree` to `false` in `.psd/verify.json` branches in place, and an already-linked worktree is used as-is. A fresh worktree has no installed dependencies, so the skill installs them before Phase 5. The `WorktreeCreate` entry in `plugins/psd-coding-system/hooks/hooks.json` (lines 54-65) runs `worktree-create.sh`, which symlinks `.env` into the new worktree. That hook replaces Claude Code's own worktree creation and creates `.claude/worktrees/<name>` on a `worktree-<name>` branch from HEAD, whereas the Phase 2 shell block branches from `origin/<base>`. The worktree mechanics and the parallel-session steps are described in [worktree creation](./worktree-creation.md).
3. **Research.** Dispatch `work-researcher`. If it fails, the run continues with what it has.
4. **Implement.** TDD where practical, one atomic commit per buildable and lintable unit. A bug follows the absorbed debug path: reproduce, find the root cause, fix the cause, add a regression test.
5. **Verify loop.** Dispatch `runtime-verifier` with `MODE=gate` and loop fix, commit and re-dispatch until PASS. The verifier writes `.psd/last-gate-result`, which the run confirms is GREEN at the current HEAD. The gate contents and the cached-result contract are documented in the [DoD gate page](./definition-of-done-gate.md).
6. **Self-review.** Dispatch, once and in parallel, the reviewers configured in `.psd/verify.json` `review_agents`. Fix every P1, P2 and P3 finding, then re-run Phase 5. Details in [Self-review wiring](#self-review-wiring).
7. **Open the PR with visual evidence.** Screenshots are committed to `screenshot_dir` (default `.verification`) and referenced by commit-SHA-pinned `https://github.com/<repo>/blob/<sha>/<path>?raw=true` URLs. When there is no UI surface the Evidence section says `N/A — no UI surface`. Local paths and `raw.githubusercontent.com` are not used.
8. **Watch until clean (cap 10 rounds).** Each round waits for CI with `gh pr checks --watch`, polls with the Monitor tool until every login in `.psd/verify.json` `reviewers` has posted a review, categorizes comments (actionable, discussion, already addressed, stylistic), fixes what is actionable, re-runs Phase 5 and posts a round-marker comment. The exit condition is `reviewDecision == APPROVED` (or no `CHANGES_REQUESTED` from a required reviewer), no failing required check, and every actionable comment addressed. The round machinery is shared with `routines/pr-fix/routine-prompt.md`, so interactive and [routine](../operations/cloud-routines.md#pr-fix) runs can interleave. After 10 rounds the run escalates with AskUserQuestion rather than stopping silently.
9. **Finalize.** Refresh the gate at the current HEAD, dispatch `learning-writer`, commit learnings when `commit_learnings` allows it, and touch `.psd/finalizing` to arm the Stop hook. Because a learnings commit moves HEAD after the refresh, re-run the gate after it (see [Stop hook and finalize gate](#stop-hook-and-finalize-gate)).

"No deferral" is a hard rule. Failing tests, lint warnings and reviewer findings are fixed in the same session, not turned into TODOs or follow-up issues, and never suppressed with `eslint-disable`, `# noqa` or `@ts-ignore`. The only exception is a fix blocked by an external constraint, which is raised with AskUserQuestion.

### Self-review wiring

`/lfg` Phase 6 does not hard-code a reviewer list. It reads `review_agents` from `.psd/verify.json`, which `/setup` writes in three groups (see `plugins/psd-coding-system/skills/setup/SKILL.md`):

- **`alwaysOn`**: `architecture-strategist`, `code-simplicity-reviewer`, `pattern-recognition-specialist`, `correctness-reviewer`, `adversarial-reviewer`, `security-reviewer`.
- **`languageReviewers`**: `typescript-reviewer`, `python-reviewer`, `swift-reviewer`, `sql-reviewer`, added per changed file extension.
- **`contextTriggered`**: 13 agents chosen by changed-path pattern, including `data-migration-expert`, `schema-drift-detector`, `deployment-verification-agent`, `data-integrity-guardian`, `configuration-validator`, `breaking-change-validator`, `document-validator`, `telemetry-data-specialist`, `agent-native-reviewer`, `bug-reproduction-validator`, `documentation-writer`, `performance-optimizer` and `ux-specialist`.

`/setup` writes every flag as `true`, so the reviewer set is what the project's config enables. The `/lfg` skill text describes the trigger patterns for most of these agents but not for `bug-reproduction-validator` or `documentation-writer`, and it does not spell out how a `false` flag is treated. Check the config and the skill text together when changing the set.

### Stop hook and finalize gate

The Stop hook is the enforcement backstop for Phase 9. It acts only when the `.psd/finalizing` sentinel exists and `.psd/verify.json` is present. It then requires the cached gate result to be GREEN, to match the current HEAD, and to sit on a clean tree. A sentinel older than 30 minutes is cleared rather than blocking forever (`plugins/psd-coding-system/scripts/verify-gate-stop-hook.sh`). Because the sentinel is only touched at finalize, the hook does not interfere with mid-implementation turns or the watch-loop polls. The full gate behaviour is on the [DoD gate page](./definition-of-done-gate.md).

The order of Phase 9 matters for the hook. The gate is refreshed first, then `learning-writer` runs, then the learnings are committed, and only then is the sentinel touched. A commit moves HEAD past the cached gate result, and a newly written learning file that is not committed (for example when `commit_learnings` is false) leaves the tree dirty. In both cases the hook blocks with "HEAD moved" or "Uncommitted changes present". The skill text does not re-run the gate after its own learnings commit, so the gate must be run again after any commit made in Phase 9 before the turn can end.

## Learnings and /evolve

### Learning capture in /lfg

`/lfg` Phase 9 dispatches `learning-writer` on every run. The dispatch is not conditional on the outcome; only the commit of its output is gated by `commit_learnings` in `.psd/verify.json`, which defaults to true. The commit runs `git add docs/learnings` only when that directory has changes.

`learning-writer` (`plugins/psd-coding-system/agents/workflow/learning-writer.md`) takes a session summary with `SUMMARY`, `KEY_INSIGHT`, `CATEGORY` and `TAGS`. It creates `docs/learnings/{CATEGORY}`, greps `./docs/learnings` for key phrases, and skips the write only for a substantially identical learning (same root cause and same solution). Otherwise it writes `docs/learnings/{CATEGORY}/{date}-{slug}.md` with frontmatter. The cloud `/lfg` routine dispatches the same agent as a non-blocking Step 13 (`routines/lfg/routine-prompt.md`).

### Storage

- Repo-root `docs/learnings/{category}/{date}-{slug}.md` is canonical and committed in this repo. The root `CLAUDE.md` names it as the canonical location.
- The plugin-internal `plugins/psd-coding-system/docs/learnings/` is gitignored, as is the `.evolve-state.json` under that plugin path (root `.gitignore`).
- Agent memory is local and separate from `docs/learnings/`.

### /evolve decision ladder

`/evolve` takes no arguments. Phase 0 warns when the installed plugin cache version differs from the repo version and proceeds anyway. Phase 1 reads `docs/learnings/.evolve-state.json`, applies a 90-day TTL to stragglers and runs a skill-drift check. Phase 2 then picks the first matching priority:

1. **Deep pattern analysis**: at least 8 learnings since `learnings_at_last_analyze`. Triggers Phase 3A.
2. **Release gap**: `last_updates_check` is null or older than 30 days. Compares against the Claude Code changelog (Phase 3B).
3. **Pattern contribution**: `applicable_to: universal` learnings with no matching file in `docs/patterns/` (Phase 3C).
4. **Plugin comparison**: `last_compare` null or older than 30 days (Phase 3D).
5. **Automation concepts**: `last_concepts` null or older than 14 days, and no new learnings in 14 days (Phase 3E).
6. **Health dashboard**: default when nothing else matches (Phase 3F).

Phase 3A dispatches `meta-reviewer` and then compounds. Each durable insight is folded into `CLAUDE.md`, `docs/patterns/` or an agent's instructions, and the compounded learning files are removed with `git rm` in a commit. This compound-then-prune step is the normal way learnings leave the repo; the 90-day TTL only catches learnings that were never compounded. Skill drift is flagged when a `SKILL.md` contains more than five deferral phrases.

Phase 3C never creates PRs on its own: it lists the uncontributed universal learnings and waits for explicit user confirmation.

### Findings routing (Phase 4.5)

`/evolve` routes each actionable finding by classification. Plugin-level findings (skills, agents, hooks, plugin architecture) go to `psd401/psd-claude-plugins` with the `evolve-feedback` label. Project-specific findings go to the repo where `/evolve` ran. A concrete project-specific fix is written in the issue contract shape with a DoD block and the `lfg-ready` label, so `/lfg` can pick it up. Release-gap and plugin-comparison findings are always plugin-level. Health-dashboard runs and pattern contribution do not create issues.

## Orphans and wiring

`plugins/psd-coding-system/docs/agent-manifest.md` is the dispatch map, but parts of it are stale:

- Its "Orphans" table lists nine agents that the current wiring does reach through `review_agents` in `/setup` and the context-triggered reviewers in `/lfg` Phase 6: `data-integrity-guardian`, `agent-native-reviewer`, `performance-optimizer`, `documentation-writer`, `configuration-validator`, `breaking-change-validator`, `document-validator`, `telemetry-data-specialist` and `bug-reproduction-validator`. Check the skill text and `review_agents` before treating any agent as an orphan.
- The manifest still names `/lfg` as the direct dispatcher of `work-validator`, and names `/evolve` as a direct dispatcher of `learning-writer`. Neither `skills/lfg/SKILL.md` nor `skills/evolve/SKILL.md` dispatches them. `work-validator`'s own description says it orchestrates the removed `/work` skill, so it is unwired. `/lfg` Phase 6 only mentions it in a parenthetical.
- The two `external/` agents (`gpt-5-codex`, `gemini-3-pro`) are still invoked only ad hoc.

## Related skills

<!-- openwiki: broken internal link [./worktree-creation.md] file "./worktree-creation.md" does not exist. Fix the href or restore the target, then delete this comment. -->
`/worktree` (`docs/patterns/worktrees-explained.md`; [worktree creation](./worktree-creation.md) for the create and parallel-session steps; `clean` prunes merged branches and worktrees), `/setup` (writes `.psd/verify.json`), and `/bump-version` ([release](../architecture/marketplace-structure.md#version-tracks-never-mix)).

## Change navigation

| Intent | Start | Check |
|---|---|---|
| Change what "done" means | `docs/patterns/definition-of-done.md`, `scripts/verify-gate.sh` | [DoD gate page](./definition-of-done-gate.md) |
| Change issue shape | `docs/patterns/issue-contract.md`, then `/plan` Phase 5 and `routines/triage/routine-prompt.md` (both emit it) and `/lfg` Phase 1 (parses it) | read all four |
| Change reviewer set | `/lfg` Phase 6, `/setup` `review_agents`, `docs/agent-manifest.md` | `claude plugin validate .` |
| Change watch loop | `/lfg` Phase 8 **and** `routines/pr-fix/routine-prompt.md` (shared marker format) | — |
| Change learning capture or pruning | `/lfg` Phase 9, `agents/workflow/learning-writer.md`, `/evolve` Phase 3A.5 | `docs/learnings/` contents and `.evolve-state.json` |

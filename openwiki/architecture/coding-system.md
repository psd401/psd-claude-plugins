---
type: Architecture
title: psd-coding-system plugin (skills, agents, hooks)
description: "Structure of the psd-coding-system plugin: the nine skills, the 44 agents by category and their dispatch chains, the model, effort and memory policy, the hook set (syntax feedback, secret redaction, Stop gate, PreCompact, worktree) and the scripts behind them."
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
    - Skills cannot invoke skills; orchestration happens through Task-dispatched agents.
  validation_commands:
    - "claude plugin validate ."
    - "shellcheck --severity=error plugins/psd-coding-system/scripts/*.sh"
verified:
  - by: openwiki/0.9.0
    at: 2026-11-30T08:01:48.026Z
sources:
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-a2371d6362e5db4bc834ad03
    resource: repo://CLAUDE.md
  - id: openwiki-source-2c2ab561ca444c951dcddcdd
    resource: repo://plugins/psd-coding-system/.claude-plugin/plugin.json
  - id: openwiki-source-bc173baedb3e4d491ad80009
    resource: repo://plugins/psd-coding-system/.claude-plugin/settings.json
  - id: openwiki-source-b0fa5248fd59659984b8d5b9
    resource: repo://plugins/psd-coding-system/agents/domain/architect-specialist.md
  - id: openwiki-source-c566cbb890ecb568fe76f2a2
    resource: repo://plugins/psd-coding-system/agents/domain/backend-specialist.md
  - id: openwiki-source-3eccd25a304a67fcfda8cd4a
    resource: repo://plugins/psd-coding-system/agents/external/gemini-3-pro.md
  - id: openwiki-source-e6b38caecdc899a7d3658ffe
    resource: repo://plugins/psd-coding-system/agents/external/gpt-5-codex.md
  - id: openwiki-source-113a0b104941c47a214098ae
    resource: repo://plugins/psd-coding-system/agents/meta/meta-reviewer.md
  - id: openwiki-source-0df305bc0f3a9bb2c2b1604a
    resource: repo://plugins/psd-coding-system/agents/quality/runtime-verifier.md
  - id: openwiki-source-cb077eb54d0ae078d166be38
    resource: repo://plugins/psd-coding-system/agents/quality/test-specialist.md
  - id: openwiki-source-d8cb76948740bfc666030479
    resource: repo://plugins/psd-coding-system/agents/research/learnings-researcher.md
  - id: openwiki-source-0a2b95b2b01e1906b2eb7586
    resource: repo://plugins/psd-coding-system/agents/review/correctness-reviewer.md
  - id: openwiki-source-73d10bfe6cc95a760018bb24
    resource: repo://plugins/psd-coding-system/agents/review/data-integrity-guardian.md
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
  - id: openwiki-source-b9a01502550812966b8b8cd7
    resource: repo://plugins/psd-coding-system/skills/bump-version/SKILL.md
  - id: openwiki-source-d20e63bb94ed8f60c411b379
    resource: repo://plugins/psd-coding-system/skills/evolve/SKILL.md
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-a395d8eec7ecfe43f253af34
    resource: repo://plugins/psd-coding-system/skills/plan/SKILL.md
  - id: openwiki-source-d57515d1c7ba094a67b155f0
    resource: repo://plugins/psd-coding-system/skills/setup/SKILL.md
  - id: openwiki-source-346f705ea391896ce3d5b1b5
    resource: repo://plugins/psd-coding-system/skills/worktree/SKILL.md
  - id: openwiki-source-3a530bb54e723da42e5a49ee
    resource: repo://plugins/psd-coding-system/tests/fixtures/meta-compound-analyze-fixture.json
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# psd-coding-system plugin

Version 3.8.11. This is the development-workflow plugin of the marketplace: nine skills, 44 agents, a hook set and helper scripts. v3.0.0 consolidated 21 overlapping skills into **three disciplined surfaces** (`/plan`, `/lfg`, `/evolve`) plus utilities. "Done" is a machine-checkable [Definition of Done](../workflows/definition-of-done-gate.md), not agent goodwill. The end-to-end loop is in [plan → lfg → evolve](../workflows/plan-lfg-evolve.md). Registration and versioning rules are in [marketplace structure](./marketplace-structure.md).

## Layout

```
plugins/psd-coding-system/
  .claude-plugin/{plugin.json,settings.json}   # manifest (Context7 MCP, http); permission allow-list
  skills/<name>/SKILL.md                       # 9 skills
  agents/<category>/<name>.md                  # 44 agents in 8 category dirs
  hooks/hooks.json   scripts/*.sh              # hook wiring and implementations
  workflows/chad-review.js                     # vendored workflow-tool script
  docs/{patterns/,agent-manifest.md,how-to-use.md}
  tests/fixtures/                              # one meta-compound fixture; no runner references it
```

## Skills

| Skill | Role | Notes |
|---|---|---|
| `/plan` | clarify → parallel research → design → tasks + DoD, optionally files contract issues | `claude-fable-5-1`, `xhigh` |
| `/lfg` | implement → verify gate → self-review → PR with evidence → watch CI/reviewers to clean | `effort: medium`; arms the Stop gate |
| `/evolve` | zero-argument; picks one of six priorities (deep pattern analysis of learnings, release gap, pattern contribution, plugin comparison, automation concepts, health dashboard), then compounds and prunes | `xhigh` |
| `/setup` | writes `.psd/verify.json` | see [gate](../workflows/definition-of-done-gate.md) |
| `/worktree` | create/list/remove/prune/`clean` worktrees and merged branches | `docs/patterns/worktrees-explained.md` |
| `/bump-version` | release ritual | [marketplace](./marketplace-structure.md#version-tracks-never-mix) |
| `/psd-sign` | sign/notarize/package macOS `.app` → `.pkg` for Jamf Self Service | macOS only |
| `/chad-review` | Chad ↔ defender review loop on a clone; runs `workflows/chad-review.js` | vendored from nityeshaga/claude-code-essentials v0.5.0; script body unmodified, note divergences in its header |
| `/hallmark` | anti-AI-slop visual design (design / `audit` / `redesign` / `study`); 21 OKLCH themes | vendored from nutlope/hallmark v1.1.0 (MIT, `LICENSE.upstream`); `references/tokens.css` vendored because most themes live there |

Removed in v3.0.0 (do not resurrect without reason): work, test, debug, optimize, review-pr, security-audit, architect, brainstorm, scope, product-manager, deepen-plan, issue, changelog, clean-branch, swarm, triage (intake now lives only in the [cloud routine](../operations/cloud-routines.md)).

### Skill-to-agent dispatch

- `/plan` → research agents (learnings-researcher, repo-research-analyst, best-practices-researcher, framework-docs-researcher, spec-flow-analyzer), architect-specialist (large scope only), and optionally plan-validator.
- `/lfg` → `work-researcher` (which fans out to a detected domain specialist, test-specialist, git-history-analyzer and security-reviewer, and runs `scripts/security-detector.sh` with the issue number), `runtime-verifier` in the verify loop, the configured self-review set, `work-validator`, and `learning-writer`.
- `/evolve` → `meta-reviewer` when at least 8 learnings are unanalysed (Priority 1), and `learning-writer`.

## Agents (44)

Eight category directories. Dispatch is by frontmatter `name:`, not filename; the one notable mismatch is `external/gpt-5-codex.md`, which registers as `gpt-5` (full id `psd-coding-system:external:gpt-5`).

| Category | Count | Character |
|---|---|---|
| `review` | 15 | Read-only reviewers. Tools are `Read, Grep, Glob`; five also have `Bash`. None has `Edit` or `Write`. Includes security-reviewer, correctness-reviewer, and the language reviewers (typescript, python, swift, sql). |
| `domain` | 7 | Specialists. backend, frontend and database have `Read, Edit, Write`; architect-specialist, llm, ux and shell-devops. Domain specialists are dispatched by detected domain from `work-researcher`. |
| `quality` | 4 | runtime-verifier, test-specialist, performance-optimizer, documentation-writer. |
| `research` | 6 | Knowledge and codebase research (learnings, repo, best practices, framework docs, git history, spec flow). |
| `workflow` | 4 | `work-researcher` and `work-validator` (orchestrators with `Task`), `learning-writer`, `bug-reproduction-validator`. |
| `external` | 2 | gpt-5-codex and gemini-3-pro. Second opinions, invoked ad hoc only; no skill dispatches them. |
| `meta` | 1 | meta-reviewer, which analyses learnings and agent memory. |
| `validation` | 5 | plan-validator, document-validator, configuration-validator, breaking-change-validator, telemetry-data-specialist. |

runtime-verifier is the **only agent that executes the app**: it runs the full DoD gate (build, zero-warning lint, typecheck, full suite, Playwright) and captures screenshots. Every other reviewer reads code.

`security-reviewer` is the v3.0.0 merge of the two former security agents.

### Self-review wiring and the orphans table

`/lfg` Phase 6 runs the reviewers named in `.psd/verify.json` `review_agents`: an always-on set (architecture-strategist, code-simplicity-reviewer, pattern-recognition-specialist, correctness-reviewer, adversarial-reviewer, security-reviewer), language reviewers for changed file types, and context-triggered reviewers matched to changed-file patterns. `/setup` writes a default `review_agents` block that enables all 13 context-triggered agents, including data-integrity-guardian, configuration-validator, breaking-change-validator, telemetry-data-specialist, document-validator, agent-native-reviewer, performance-optimizer, bug-reproduction-validator and documentation-writer.

`docs/agent-manifest.md` still has an "Orphans" table that lists most of these as unwired. That table is stale. The only agents with no skill dispatch are the two external second-opinion agents. Read the skill text, not the orphans table, for current wiring.

### Memory

Six agents carry `memory: project` for cross-session knowledge: runtime-verifier, test-specialist, learnings-researcher, work-researcher, learning-writer and meta-reviewer. Their frontmatter is the canonical list.

## Model, effort and memory policy

- **Agents, default:** `model: claude-sonnet-5`, the bare alias with no date suffix. A date-suffixed Sonnet id is treated as wrong by the repository's conventions.
- **Agents, heavy:** four agents use `model: claude-opus-5-5`: architect-specialist (`effort: high`), runtime-verifier (`high`), plan-validator (`high`) and meta-reviewer (`xhigh`). No other agent sets `effort`.
- **Skills:** `model: claude-opus-5-5` on every skill except `/plan`, which uses `claude-fable-5-1`. Effort: `/plan` and `/evolve` `xhigh`, `/lfg` `medium`, and the rest `high`.
- **Thinking depth** is controlled by `effort:`. The `extended-thinking` frontmatter key was removed in 3.8.11 because Claude Code did not recognise it.

## Hooks

Defined in `hooks/hooks.json`. Script hooks run as `"command": "bash"` with `"args": ["${CLAUDE_PLUGIN_ROOT}/scripts/..."]`, so no shell tokenisation occurs. The two worktree hooks use an inline shell string because they need compound logic.

<!-- openwiki: mermaid parse failed and this diagram was converted to a text fence so it does not break rendering. Fix the diagram source and restore the mermaid fence. Parser error: Heuristic: a semicolon inside a label breaks rendering; rephrase the label. -->
```text
flowchart LR
    E["Edit or Write tool call"] -->|"PostToolUse, if path ends .py or .json"| PE["post-edit-validate.sh"]
    PE -->|"syntax error: exit 2 and decision block"| FB["Feedback to model in same turn; edit not undone"]
    B["Bash tool call"] -->|"PostToolUse Bash"| RS["redact-secrets.sh (outputReplace)"]
    F["/lfg Phase 9 creates .psd/finalizing"] -->|"Stop"| SG["verify-gate-stop-hook.sh"]
    SG -->|"last result GREEN at HEAD, clean tree"| OK["Stop allowed"]
    SG -->|"otherwise exit 2"| NO["Stop blocked; agent keeps working"]
    C["Context compaction"] -->|"PreCompact"| PC["pre-compact-context.sh"]
    W["Worktree create or remove"] -->|"WorktreeCreate or WorktreeRemove"| WH["inline shell: symlink .env; log removal"]
```

| Event and matcher | Behaviour | Timeout |
|---|---|---|
| PostToolUse `Edit\|Write`, with `if` matching `\.(?:py\|json)$` | `post-edit-validate.sh`: `py_compile` for `.py`, `jq` for `.json`. On failure it emits `{"decision":"block"}` and exits 2. The entry sets `continueOnBlock: true`, so the reason reaches the model as same-turn feedback. The edit is not undone and execution is not halted. Malformed stdin exits 0. | 10 s |
| PostToolUse `Bash` | `redact-secrets.sh`: `outputReplace: true`. Perl-redacts `sk-`, `xoxb-`/`xoxp-`, `ghp_`/`ghu_`/`ghs_`, `AKIA`, `Bearer` and `AIza` tokens, and `password=`, `secret=`, `token=`, `api_key=` style assignments. It always echoes output, so valid output is never blanked. | 5 s |
| Stop | `verify-gate-stop-hook.sh`: described below. | 30 s |
| PreCompact | `pre-compact-context.sh`: prints a snapshot of branch, uncommitted files (first 15), branch commits ahead of the default branch (first 10), and the active issue if the branch matches `feature/NNN`. Outside a git worktree it prints a skip message and exits 0. | 10 s |
| WorktreeCreate | Inline shell: reads the worktree path from stdin JSON, symlinks `.env` into the new worktree, and sends human-readable output to stderr only. | 10 s |
| WorktreeRemove | Inline `echo` that logs the removed worktree path. | 5 s |

### Post-edit syntax feedback (not a blocker)

The hook is feedback-only. The `if` condition means it runs only for `.py` and `.json` files, so `.md`, `.sh`, `.yaml` and other types are skipped. There is **no `.ts/.tsx` branch**: a per-edit `tsc --noEmit` is a whole-project typecheck, and it was removed in v3.3.1 (issue #77). TypeScript and JavaScript typechecking now belongs to the Definition-of-Done gate, which runs the typecheck step before a turn can finish. The hook must stay cheap, so only single-file, sub-second checks belong in it.

### Stop gate

The Stop hook is a backstop for finalisation, not a general lint:

- It does nothing unless the `.psd/finalizing` sentinel exists. `/lfg` Phase 9 creates that sentinel after refreshing the gate, so mid-implementation turns and PR watch-loop waits are never blocked.
- It does not re-run tests. It trusts `.psd/last-gate-result` only when `STATUS=GREEN`, `HEAD` equals the current commit, and the working tree is clean.
- It allows the stop when `.psd/verify.json` is absent (repo not opted in). A sentinel older than 30 minutes is cleared so an abandoned session cannot block forever.
- Any other state exits 2 with a message telling the agent to run `verify-gate.sh`, fix failing steps, commit, and finish.

`verify-gate.sh` produces that result. It is inert when `.psd/verify.json` or `jq` is missing. Otherwise it runs build, lint, typecheck, test and e2e in order. e2e is required only when `e2e_required` is true. Failed required steps mark the result RED. `strictness` defaults to `block` (exit 1 on red); `warn` reports without failing. Details are in the [DoD gate](../workflows/definition-of-done-gate.md) page.

### PreCompact context

The PreCompact output is injected into the compacted conversation. It preserves branch, uncommitted work, branch commits and the active issue number. This is the only state the hook carries across compaction; it does not write any file.

### Helper scripts

- `security-detector.sh` is invoked by `work-researcher` with the issue or PR number. It is not a registered hook.
- `language-detector.sh` is documented in the plugin README, but no skill or agent in this repository invokes it. Treat it as a standalone helper until a caller exists.

## Permissions and MCP

`.claude-plugin/settings.json` allow-lists `gh issue`, `gh pr`, `gh repo view`, `gh label`, and `git` status, diff, add, restore, checkout, commit, log, branch, stash and tag. It also allows the Context7 MCP tools. `git push` is not on the list. `plugin.json` registers the `context7` MCP server over HTTP at `https://mcp.context7.com/mcp`.

## Change navigation

- **Add or modify a skill or agent:** edit `skills/<name>/SKILL.md` or `agents/<category>/<name>.md`, keep explicit `model:` and `effort:`, and update counts in `CLAUDE.md`, both READMEs, `plugin.json` and the marketplace entry. Update `docs/agent-manifest.md` if dispatch changes. Bump the version per [version tracks](./marketplace-structure.md#version-tracks-never-mix).
- **Add a hook:** keep per-edit hooks single-file and sub-second, add the entry to `hooks.json` in the nested shape, and shellcheck the script.
- **Validation:** `claude plugin validate .` for structure and frontmatter changes, and `shellcheck --severity=error <script>`. CI (`.github/workflows/psd-ci.yml`) runs shellcheck over every tracked `*.sh` file.
- **Tests:** this plugin has no test suite. `tests/fixtures/` holds one meta-compound fixture that no runner references. Behavioural checks are done by running the gate in a scratch repository.
- **Do not** edit vendored `chad-review.js` or hallmark upstream files in place without recording the divergence.

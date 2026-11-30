---
type: Operations
title: Cloud routines (triage, lfg, pr-fix)
description: "How the three autonomous Claude Code cloud routines work: the shared psd-automation environment, the in-session bootstrap that materializes plugin agents and skills, each routine's cadence and label state machine, protected-path rules, and first-run setup and manual prompt sync."
tags: [routines, automation, triage, lfg, pr-fix, freshservice, github-labels, cloud]
openwiki:
  roles: [operations, workflow]
  change_kinds: [routine-prompt, label-state-machine, bootstrap]
  source_paths:
    - routines/README.md
    - routines/shared/bootstrap.sh
    - routines/shared/env-setup.sh
    - routines/triage/routine-prompt.md
    - routines/lfg/routine-prompt.md
    - routines/pr-fix/routine-prompt.md
    - docs/routines/GETTING-STARTED.md
  invariants:
    - The repo files are documentation and reviewable history; the live routine config is pasted into the claude.ai web UI by hand.
    - Routines always run against psd-claude-plugins main, so a broken agent commit breaks every routine until reverted.
    - Routines never edit protected paths (.claude settings/hooks/agents/skills, .mcp.json, workflows, hooks.json); lfg blocks out, pr-fix marks pr-fix-stuck, and triage sets lfg-skip and writes a routine note.
    - Exactly one issue (lfg), one PR (pr-fix) or up to five tickets (triage) are handled per fire.
  validation_commands:
    - "shellcheck --severity=error routines/shared/bootstrap.sh routines/shared/env-setup.sh"
verified:
  - by: openwiki/0.9.0
    at: 2026-11-30T08:01:48.026Z
sources:
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-a54aa69eb7c21c3477507d5f
    resource: repo://docs/routines/GETTING-STARTED.md
  - id: openwiki-source-a985b362430f5771a3890e8b
    resource: repo://routines/lfg/README.md
  - id: openwiki-source-f384de09f44d4700da3c3bba
    resource: repo://routines/lfg/routine-prompt.md
  - id: openwiki-source-8b7038020598cb2b88910998
    resource: repo://routines/pr-fix/README.md
  - id: openwiki-source-47a594f1b096770dd2be049e
    resource: repo://routines/pr-fix/routine-prompt.md
  - id: openwiki-source-ececc6dd261890ace75309f6
    resource: repo://routines/README.md
  - id: openwiki-source-5df46f07a1acd455d5ac5073
    resource: repo://routines/shared/bootstrap.sh
  - id: openwiki-source-44a07a13fc00e46ecc72656f
    resource: repo://routines/shared/env-setup.sh
  - id: openwiki-source-583da47015ba52501fe7b795
    resource: repo://routines/triage/README.md
  - id: openwiki-source-32330ae1224a709c78cfd89e
    resource: repo://routines/triage/routine-prompt.md
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# Cloud routines

Three production routines run on Anthropic's cloud (claude.ai/code/routines) instead of on a developer machine. They replace a local `/loop`, which dies when the laptop sleeps or the session closes. The routines form a pipeline over three target repos: `psd401/aistudio`, `psd401/psd-workflow-automation`, and `psd401/psd-claude-plugins`. The user-facing guide is [Getting started](../../docs/routines/GETTING-STARTED.md); the architecture reference for people extending the system is [routines/README.md](../../routines/README.md).

Each fire starts in a fresh container. Routines share no in-memory or on-disk state with each other or with earlier fires. Their only durable state lives in GitHub labels and comments, plus the `[claude-routine-triaged]` marker on FreshService tickets.

```mermaid
flowchart LR
  FS["FreshService ticket"] -->|"triage daily"| ISS["GitHub issue with DoD block"]
  ISS -->|"human adds lfg-ready"| LFG["lfg every 6h"]
  LFG -->|"success lfg-pr-open"| PR["Pull request"]
  LFG -->|"failure lfg-blocked"| H["Human"]
  PR -->|"review comments or failing CI"| FIX["pr-fix every 3h"]
  FIX -->|"pr-fix-done or pr-fix-stuck"| H
```

*Issue → PR → clean-PR hand-offs. GitHub labels are the state machine that connects the routines.*

| Routine | Cron | Per fire | Output | Labels |
|---|---|---|---|---|
| `triage` | `0 10 * * *` | ≤5 tickets | GitHub issue in the target repo, a private note carrying `[claude-routine-triaged]` plus a public reply on the FreshService ticket, and the ticket set to Open | `triaged-from-freshservice`; adds `lfg-skip` when the fix touches protected paths |
| `lfg` | `41 */6 * * *` | 1 issue | PR from a `claude/lfg-issue-<N>-<slug>` branch, targeting `dev` if it exists, otherwise the default branch | `lfg-ready` → `lfg-in-progress` → `lfg-pr-open` or `lfg-blocked`; `lfg-skip` is a human opt-out |
| `pr-fix` | `30 */3 * * *` | 1 PR | Pushes to the PR's existing head branch and replies to review comments | `pr-fix-done` or `pr-fix-stuck`; `pr-fix-skip` is a human opt-out |

The cron minutes are staggered (`:41` for lfg, `:30` for pr-fix) so the two never start in the same minute. The schedules are configured in the web UI, not in the repo; see [manual sync](#manual-sync-and-prompt-drift).

## Shared environment and bootstrap

All three routines use one cloud environment, `psd-automation`. Its setup script, [`routines/shared/env-setup.sh`](../../routines/shared/env-setup.sh), runs as root during environment setup. It does four things:

1. Installs the `gh` CLI from the official apt repository if it is missing. If the install fails, it only warns; the routines then fall back to GitHub MCP tools. Setup diagnostics print only paths and versions.
2. Clones `psd-claude-plugins` at `main` with `--depth 1` into `/tmp/psd-plugins` on every fire, so the latest plugin contents are always used.
3. Copies every agent under `plugins/psd-coding-system/agents/**` and every skill directory from `plugins/*/skills/` into both `/root/.claude/` and `/home/user/.claude/`. It writes to both homes because the setup phase runs as root while the session runs as a different user.
4. Sanity-checks nine agents in `/home/user/.claude/agents/`. It does not fail the setup when an agent is missing.

The setup script does **not** validate or print secrets or environment values. The FreshService variables (`FRESHSERVICE_API_KEY`, `FRESHSERVICE_DOMAIN`, `FRESHSERVICE_WORKSPACE_ID`) are injected into the session, not the setup phase, so only triage checks them, in its own Step 1. Network access must allow `<domain>.freshservice.com`, because that domain is not on the default trusted list and calls fail with 403 without it.

Routines do not load plugins. Only skills committed to a cloned repo and agents under `~/.claude/agents/` are auto-discovered. So every prompt's Step 1 runs [`routines/shared/bootstrap.sh`](../../routines/shared/bootstrap.sh) inside the session, which is the step that makes the plugin contents usable:

- It locates the cloned `psd-claude-plugins` (checking `$HOME`, `/home/user`, `/root`, and `/workspace`, then a bounded `find`). If it cannot find the clone, it exits 1.
- It copies agents from `plugins/psd-coding-system/agents/**/*.md` into `$HOME/.claude/agents/`.
- It copies each skill directory that contains a `SKILL.md` from `psd-coding-system` and `psd-productivity` into `$HOME/.claude/skills/`, replacing any existing copy.
- It checks that nine agents exist: `repo-research-analyst`, `git-history-analyzer`, `bug-reproduction-validator`, `work-researcher`, `test-specialist`, `work-validator`, `runtime-verifier`, `security-reviewer`, and `learning-writer`. If any is missing it exits 1.

The plugin source under `plugins/**` stays the single source of truth; see [coding system](../architecture/coding-system.md). Because every fire pulls `main`, an agent or skill commit reaches the next fire automatically. The tradeoff is that a broken agent commit breaks every routine until it is reverted.

## Triage

The triage prompt files one GitHub issue per untriaged FreshService ticket, up to five per fire. It never modifies code and never opens a PR.

```mermaid
sequenceDiagram
  participant T as Triage session
  participant FS as FreshService
  participant GH as GitHub
  T->>FS: list workspace tickets, keep status Open or Pending
  T->>FS: read conversations and check for triaged marker
  T->>T: classify target repo and fan out three diagnosis agents
  T->>GH: create issue with triage labels
  T->>FS: post private note with marker and brief
  T->>FS: post public reply and set status Open
```

*One ticket's path through a triage fire. The marker is written last, so an errored ticket stays eligible.*

- **Ticket fetch.** Tickets are fetched by `workspace_id` alone, paginated, then filtered client-side to status 2 (Open) or 3 (Pending). The prompt warns not to combine `workspace_id` with the `new_and_my_open` filter, because that filter silently ignores the workspace. A safety check requires spot-checking that returned tickets actually belong to the software-development workspace; if they look like facilities tickets, the run stops.
- **Idempotency.** A ticket is skipped if any private note carries `[claude-routine-triaged]`. The marker is posted only after the issue exists, so a ticket that errored mid-flow is retried on the next fire.
- **Routing.** Target repo selection uses, in order, explicit keywords in the ticket, the FreshService category mapping, LLM judgment recorded as `**Routing reasoning**`, and a default of `psd401/aistudio` with a `**Routing uncertainty**` note.
- **Diagnosis.** Three subagents (`repo-research-analyst`, `git-history-analyzer`, `bug-reproduction-validator`) run in parallel. A failed agent is recorded as `_agent unavailable: <error>_` in the brief rather than filled in.
- **Issue contract.** The body follows the [issue contract](../workflows/plan-lfg-evolve.md#issue-contract), including the Definition of Done block between `<!-- dod:start -->` and `<!-- dod:end -->`.
- **Labels.** The issue always gets `triaged-from-freshservice`. Triage never adds `lfg-ready`, so a human must label the issue before lfg picks it up. Triage pre-creates `lfg-skip` and `triaged-from-freshservice` in the target repo if they are missing.

## lfg

The lfg prompt runs the `/lfg` skill workflow headlessly, but only Phases 3 through 7: research, implement, verify, self-review, and open the PR. It processes one issue per fire.

- **Selection.** Across the three repos it lists open `lfg-ready` issues, skips any carrying `lfg-skip`, `lfg-in-progress`, or `lfg-blocked`, and takes the oldest (FIFO).
- **Claim.** It swaps `lfg-ready` for `lfg-in-progress` and comments that it has picked the issue up.
- **Workflow source.** The skill is not duplicated in the prompt. Bootstrap materializes `~/.claude/skills/lfg/SKILL.md`, and the prompt tells the session to follow it. Phase 5 uses the `runtime-verifier` agent, and Phase 6 includes `security-reviewer`.
- **Base branch.** The PR base is `dev` if `origin` has it; otherwise the repo's default branch.
- **Watch loop deferred.** The prompt says explicitly not to run Phase 8 (watch-until-clean). That is left to pr-fix, so a six-hour fire does not block on reviewers.
- **Success.** Labels become `lfg-pr-open` and the issue gets a comment linking the PR. A `learning-writer` pass then runs; its failure is ignored.
- **Block-out.** If a phase hits an unrecoverable wall, or a protected path must be edited, the routine deletes the local branch without pushing it, swaps `lfg-in-progress` for `lfg-blocked`, and comments with the reason. A human retries by removing `lfg-blocked` and re-adding `lfg-ready`.

```mermaid
stateDiagram-v2
  [*] --> Ready: human adds lfg-ready
  Ready --> InProgress: routine swaps labels and comments
  InProgress --> PROpen: PR opened
  InProgress --> Blocked: failure, reason comment
  Blocked --> Ready: human removes lfg-blocked and re-adds lfg-ready
  PROpen --> [*]
```

*lfg label lifecycle. `lfg-skip` is a human opt-out that no transition sets or clears, so it sits outside this diagram.*

A stale `lfg-in-progress` left by a cancelled run is not picked up by any routine, and no timeout clears it. Someone has to fix the label by hand.

## pr-fix

The pr-fix prompt drives open PRs to clean, one PR per fire. It addresses review comments and failing checks, then labels the PR. It never opens PRs and never merges. Its branch pushes require the "Allow unrestricted branch pushes" setting, because PR branches can have any name.

- **Selection.** It walks the three repos in order and picks the first PR that is not a draft and has none of `pr-fix-skip`, `pr-fix-stuck`, or `pr-fix-done`. It is eligible when `CHANGES_REQUESTED` is set, a check has failed, or the total issue-comment count exceeds the number of round-marker comments. The last test is coarse: any non-marker comment makes the PR eligible, and the actual feedback is filtered later.
- **Rounds.** Each completed round posts a marker `<!-- review-pr:round:N:timestamp:T:sha:S -->`. The next fire reads the latest marker and reviews only comments created after its timestamp. The same marker format is used by interactive `/lfg` Phase 8, so the two can interleave without re-processing comments.
- **Categorization.** Each comment is classed as actionable, discussion, already addressed, or stylistic. If nothing is actionable and no check is failing, the PR is marked stuck.
- **Fixing.** Actionable items get their own commits, failing checks get `ci:` commits, then the branch is pushed and each comment receives a reply. The routine adds `pr-fix-done` only when the review decision is no longer `CHANGES_REQUESTED`, no check is failing, and every comment has been replied to. Otherwise labels are left alone for the next fire.
- **Stuck.** `pr-fix-stuck` is added with a comment explaining why. Only a human removes it.

`pr-fix-done` has a gap. The prompt assumes GitHub clears it when new commits or comments arrive, but the routine itself never removes it, and nothing in the repo does. So re-queueing a clean PR depends on that assumption or on a human removing the label.

## Protected paths

Autonomous sessions cannot answer permission prompts. Editing a protected path stalls the run until someone cancels it. The protected set is `.claude/settings*.json`, `.claude/hooks/**`, `.claude/agents/**`, `.claude/skills/**`, `.mcp.json`, `.devcontainer/**`, `.github/workflows/**`, `**/claude*.json`, `**/.claude*`, and `**/hooks.json`.

Each routine handles the rule differently:

- **lfg** scans the issue title and body for hints before starting, then stops at the first protected-path edit it actually needs and blocks out.
- **pr-fix** stops at the protected-path edit and marks the PR `pr-fix-stuck`, quoting the blocked path.
- **triage** greps the diagnosis brief for protected paths. On a match it sets `lfg-skip` on the issue and adds a routine note asking a human to implement the fix.

The protection is prompt-level: the instructions tell the session to stop. Neither `bootstrap.sh` nor `env-setup.sh` checks paths, so changing a prompt's protected list changes behavior only as far as the model follows it.

## First-run setup

The setup order from [Getting started](../../docs/routines/GETTING-STARTED.md) and the per-routine READMEs is:

1. Install the Claude GitHub App on the three target repos.
2. Create the `psd-automation` environment. Use custom network access with the default package managers and the FreshService domain allowed. Set the three FreshService variables, and paste the full text of `env-setup.sh` as the setup script.
3. Pre-create the labels in each target repo: the lfg set (`lfg-ready`, `lfg-in-progress`, `lfg-pr-open`, `lfg-blocked`, `lfg-skip`), the pr-fix set (`pr-fix-stuck`, `pr-fix-done`, `pr-fix-skip`), and `triaged-from-freshservice`.
4. Create each routine with its prompt, the three repos, and the `psd-automation` environment. Enable "Allow unrestricted branch pushes" only for pr-fix. Triage and lfg work through issues and `claude/` branches, so they do not need it.
5. Set the schedule using the daily preset, then `/schedule update` the cron expression.
6. Run each routine with **Run now** before enabling its schedule. For triage, expect one issue, one private note carrying the marker, and the ticket set to Open. A second run should skip that ticket. For lfg, label a small issue `lfg-ready` and expect a PR and `lfg-pr-open`. For pr-fix, use a PR with an unaddressed comment or failing check.

No automated tests exist for the routines. The only validation commands are `shellcheck --severity=error` on the two shell scripts and these first-run checks.

## Manual sync and prompt drift

The repo files are the canonical copy, but the cloud does not watch the repo. After editing `routines/<name>/routine-prompt.md` or a shell script, commit it and paste the new contents into the web UI. Cron changes go through `/schedule update`. The changelog records earlier drift, where console hand-edits were never backported to the repo and cadence text in the repo went stale. The repo and live prompts were later re-pasted and verified identical.

## Failure modes

- **Hang without output.** A protected-path permission prompt is waiting for a human. Cancel the run and check the transcript. A correct prompt should have blocked out instead.
- **No tickets found.** The `FRESHSERVICE_WORKSPACE_ID` does not match the software-development workspace. Re-check with `/api/v2/workspaces`.
- **Bootstrap failure.** lfg and pr-fix abort without labels or comments. Triage exits 1 on missing FreshService variables or a missing agent.
- **Stuck labels.** A leftover `lfg-in-progress` or `pr-fix-stuck` needs human removal. lfg will not pick up an issue that still carries `lfg-in-progress`, and pr-fix will not revisit a PR that carries `pr-fix-stuck`.
- **Bad agent commit.** Every routine breaks on the next fire because each one pulls `main`. Revert the commit, or pin the setup script to a tag if this proves risky.

## Change navigation

- **Routine prompt or shell script.** Edit `routines/<name>/routine-prompt.md` or `routines/shared/*.sh`, commit, then paste into the web UI. Test any agent or skill change with `/lfg` or `/plan` interactively before merging, since every fire will pick it up.
- **Label.** Add it to the routine prompt's state machine, to the label-creation loop in the READMEs for all three repos, and to `docs/routines/GETTING-STARTED.md` if it is user-facing. Also check the triage pre-create list if triage sets it.
- **Issue shape.** Change the issue contract in `plugins/psd-coding-system/docs/patterns/issue-contract.md`, then update triage, `/plan`, and `/lfg` Phase 1 together. See [the workflow page](../workflows/plan-lfg-evolve.md).
- **Watch loop.** Changes to `/lfg` Phase 8 must stay in step with the pr-fix round-marker format.
- **Protected-path list.** Update it in all three prompts (triage's detection regex, lfg's pre-start scan, and pr-fix's list). They are currently maintained separately.

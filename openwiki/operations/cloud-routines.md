---
type: Operations
title: Cloud routines (triage, lfg, pr-fix)
description: "How the three autonomous Claude Code cloud routines work: the shared psd-automation environment, in-session bootstrap that materializes plugin agents and skills, each routine's cadence, label state machines, protected-path rules and the manual copy-to-cloud update process."
tags: [routines, automation, triage, lfg, pr-fix, freshservice, github-labels, cloud]
openwiki:
  roles: [operations, workflow]
  change_kinds: [routine-prompt, label-state-machine, bootstrap]
  source_paths:
    - routines/README.md
    - routines/shared/bootstrap.sh
    - routines/shared/env-setup.sh
    - routines/triage/README.md
    - routines/triage/routine-prompt.md
    - routines/lfg/README.md
    - routines/lfg/routine-prompt.md
    - routines/pr-fix/README.md
    - routines/pr-fix/routine-prompt.md
    - docs/routines/GETTING-STARTED.md
  invariants:
    - The repo files are documentation and reviewable history; the live routine config is pasted into the claude.ai web UI by hand.
    - Routines always run against psd-claude-plugins main, so a broken agent commit breaks every routine until reverted.
    - Routines never edit protected paths (.claude settings/hooks/agents/skills, .mcp.json, workflows, hooks.json); they block or mark stuck instead.
    - Exactly one issue (lfg), one PR (pr-fix) or up to five tickets (triage) are handled per fire.
  validation_commands:
    - "shellcheck --severity=error routines/shared/bootstrap.sh routines/shared/env-setup.sh"
verified:
  - by: openwiki/0.9.0
    at: 2026-12-07T08:01:48.114Z
sources:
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
generated: { by: "openwiki/0.9.0", at: "2026-12-14T08:02:02.378Z" }
---

# Cloud routines

Three production routines run on Anthropic's cloud (claude.ai/code/routines), not on a developer machine, replacing a local `/loop`. User-facing guide: `docs/routines/GETTING-STARTED.md` (with infographics `routines-overview.png`, `routines-reference.png`); architecture reference: `routines/README.md`. They form a pipeline over three target repos (`psd401/aistudio`, `psd401/psd-workflow-automation`, `psd401/psd-claude-plugins`).

```mermaid
flowchart LR
  FS["FreshService ticket"] -->|"triage daily"| ISS["GitHub issue with DoD block"]
  ISS -->|"human adds lfg-ready"| LFG["lfg every 6h"]
  LFG -->|"success lfg-pr-open"| PR["Pull request"]
  LFG -->|"failure lfg-blocked"| H["Human"]
  PR -->|"review comments or failing CI"| FIX["pr-fix every 3h"]
  FIX -->|"pr-fix-done or pr-fix-stuck"| H
```

*Issue → PR → clean PR hand-offs; labels are the state machine.*

| Routine | Cron | Per fire | Output | Labels |
|---|---|---|---|---|
| `triage` | `0 10 * * *` | ≤5 tickets | GitHub issue written to the [issue contract](../workflows/plan-lfg-evolve.md#issue-contract), private-note marker `[claude-routine-triaged]` on the FreshService ticket (idempotency) | `triaged-from-freshservice`; `lfg-skip` added on protected-path issues |
| `lfg` | `41 */6 * * *` | 1 issue | PR on a `claude/` branch | `lfg-ready` → `lfg-in-progress` → `lfg-pr-open` / `lfg-blocked`; `lfg-skip` opt-out |
| `pr-fix` | `30 */3 * * *` | 1 PR | pushes to the PR's existing branch, replies to comments | `pr-fix-done` / `pr-fix-stuck`; `pr-fix-skip` opt-out |

## Shared environment and bootstrap

All routines share the cloud environment `psd-automation`. Its setup script (`routines/shared/env-setup.sh`) runs before the session: it installs the GitHub CLI (`gh`) if missing, and clones `psd-claude-plugins` from `main` with `--depth 1` into `/tmp/psd-plugins` on every fire. A failed `gh` install is only a warning; the prompts then fall back to GitHub MCP tools. The script copies every agent under `plugins/psd-coding-system/agents/**` into `~/.claude/agents/` and every skill directory from `psd-coding-system` and `psd-productivity` into `~/.claude/skills/`, writing to both `/root` and `/home/user` because the setup phase runs as root while the session may run as `user`. The FreshService variables (`FRESHSERVICE_API_KEY`, `FRESHSERVICE_DOMAIN`, `FRESHSERVICE_WORKSPACE_ID`) are session environment, not setup-phase environment. The setup script does **not** validate them even though the routine README lists that as a step; only the triage prompt checks them, at session start. The FreshService domain must be on the network allowlist, or FreshService calls fail with 403.

Routines **do not load plugins**; only repo-committed skills and `~/.claude/agents|skills` are discovered. So every prompt's Step 1 runs `routines/shared/bootstrap.sh` inside the session. It locates the cloned `psd-claude-plugins` among a few fixed candidate paths (with a `find` fallback), copies agents and skills into the session's own `$HOME`, and then checks that nine named agents exist: `repo-research-analyst`, `git-history-analyzer`, `bug-reproduction-validator`, `work-researcher`, `test-specialist`, `work-validator`, `runtime-verifier`, `security-reviewer` and `learning-writer`. It exits 1 if the repository is not found or if any of those agents is missing, and the prompts then abort. Single source of truth stays `plugins/**`; see [coding system](../architecture/coding-system.md). Staggered minutes (`:41` vs `:30`) keep lfg and pr-fix from starting together.

## Label lifecycles

The labels are the only coordination channel between routines and humans. Triage has no state label; its idempotency lives in the FreshService private note. lfg and pr-fix use the state machines below. The lfg diagram follows the `lfg` prompt's transition table and the README reference; the pr-fix diagram follows its prompt, which assumes GitHub clears `pr-fix-done` (see the pr-fix notes).

```mermaid
stateDiagram-v2
    [*] --> Ready: human adds lfg-ready
    Ready --> InProgress: routine claims, swaps labels
    InProgress --> PrOpen: success, PR opened
    InProgress --> Blocked: wall hit, reason comment posted
    Blocked --> Ready: human removes lfg-blocked and re-adds lfg-ready
    PrOpen --> [*]
```

*lfg label lifecycle; `lfg-skip` is a human opt-out that the routine never clears and that filters the issue out of selection.*

```mermaid
stateDiagram-v2
    [*] --> Eligible: PR open, not draft, no skip stuck or done label
    Eligible --> Done: clean after push, pr-fix-done added
    Eligible --> Stuck: nothing actionable, pr-fix-stuck added
    Eligible --> Eligible: partial progress, no label change
    Done --> Eligible: new commit or comment, per prompt assumption
    Stuck --> Eligible: human removes pr-fix-stuck
```

*pr-fix label lifecycle; there is no in-progress label because each fire handles one PR atomically.*

## Per-routine notes

### triage
Reads the software-development workspace. Do **not** combine `workspace_id` with the `new_and_my_open` filter: the prompt records that this filter silently ignores the workspace. The prompt therefore fetches by `workspace_id` alone, paginates (capped at 20 pages), and keeps only Open and Pending tickets client-side. Before trusting results it spot-checks a ticket's `workspace_id` and eyeballs subjects; if they do not look like software bugs, the run must stop and triage nothing. It classifies the target repo (default `aistudio` with a "Routing uncertainty" note), fans out three diagnosis agents, synthesizes a Diagnosis Brief, and files the issue. The brief is scanned for protected paths (Step 5.5), which sets `lfg-skip` and a routine note in the issue. Then it posts the private note with the marker, a public reply, and sets the ticket to status 2. Triage never modifies code or opens PRs.

Ordering matters for idempotency. The GitHub issue is created before the marker note. If a ticket fails after the issue exists but before the marker is posted, the prompt's rule "no marker for errored tickets" causes the next fire to re-file it, so a second issue can be created. The prompt has no step that searches GitHub for an existing issue first.

### lfg
<!-- openwiki: broken internal link [../workflows/plan-lfg-evolve.md#lfg-phases] heading anchor "lfg-phases" does not exist in "../workflows/plan-lfg-evolve.md". Fix the href or restore the target, then delete this comment. -->
Runs `/lfg` phases 3–7 headlessly ([the interactive skill](../workflows/plan-lfg-evolve.md#lfg-phases)). Selection is FIFO across the three repos: it lists open `lfg-ready` issues, drops any carrying `lfg-skip`, `lfg-in-progress` or `lfg-blocked`, and takes the oldest. The claim step removes `lfg-ready` and adds `lfg-in-progress` and posts a comment. Work happens in a branch cut from the PR base (`dev` if it exists, otherwise the default branch). The implementation contract is in the skill, not the prompt: the prompt's numbered steps run 1–5, then 11–14. Steps 6–10 are referenced only by name and are carried by the skill's phases. Phase 8 (watch-until-clean) is deliberately not run here, so a six-hour fire never blocks; pr-fix takes over. Escalation is `lfg-blocked` plus a comment, never a deferral. Learnings are captured at Step 13 and are non-blocking.

Selection does not exclude `lfg-pr-open`. The claim step removes only `lfg-ready`, so a human who re-adds `lfg-ready` to an issue that already has an open PR re-queues it.

### pr-fix
Selects one PR per fire. A PR is eligible when it is not a draft, has none of `pr-fix-skip`, `pr-fix-stuck` or `pr-fix-done`, and is flagged by a rough filter: review decision `CHANGES_REQUESTED`, a failing check, or more issue comments than round markers. That third test counts every issue comment, so bot comments also qualify, even though the prose asks to exclude bot accounts. Round markers `<!-- review-pr:round:N:timestamp:T:sha:S -->` mark the last handled round, so later fires only look at feedback newer than the last marker, which lets interactive `/lfg` and the routine interleave on one PR. Feedback is categorized as actionable, discussion, already addressed or stylistic. Actionable items are fixed in one commit each and pushed to the PR's existing head branch; the routine then replies to comments and posts a round marker. It adds `pr-fix-done` only if the review decision is no longer `CHANGES_REQUESTED`, no checks fail and every comment has a reply. It adds `pr-fix-stuck` only when nothing is actionable and no checks fail. Otherwise it leaves labels alone, and the PR stays eligible for the next fire. Nothing caps retries except the labels, so a PR with persistent failing CI is reprocessed every three hours. The routine never opens PRs or merges.

`pr-fix-done` is never removed by any code in this repository. The prompt says GitHub clears it when new commits or comments arrive, which is an assumption about GitHub behaviour rather than a mechanism the repo implements. Verify it on a real PR before relying on it to re-queue work.

## Protected paths

Autonomous sessions cannot answer permission prompts, so editing these stalls the run: `.claude/settings*.json`, `.claude/hooks|agents|skills/**`, `.mcp.json`, `.devcontainer/**`, `.github/workflows/**`, `**/claude*.json`, `**/.claude*`, `**/hooks.json`. Each prompt enforces this differently, and none checks paths mechanically:

- **lfg** greps the issue title and body for protected-path hints before it starts. If the fix needs one of these paths, it goes straight to block-out (Step 11) with a reason, without attempting the edit.
- **pr-fix** goes to `pr-fix-stuck` with a reason comment when addressing a review comment would require one of these paths.
- **triage** greps the Diagnosis Brief at Step 5.5. A match sets `lfg-skip` and adds a routine note to the issue, so lfg never picks it up. Its regex is broader than the list, for example `claude.*\.json`.

The detection is text-based heuristics. A fix that touches a protected path only indirectly, or a brief that omits the path, is not caught by the pre-scan. The prompts' fallback is the first attempted write, after which the session should block out. Do not add write-then-revert workarounds; the prompts say they trigger the same prompt.

## Change navigation

- Edit `routines/<name>/routine-prompt.md` (or `shared/*.sh`), commit, then **manually paste into the web UI** — the cloud does not watch the repo. Cron changes via `/schedule update`.
- Changing an agent or skill affects routines on their next fire (always pulls `main`). Test with `/lfg`/`/plan` interactively before merging; pin to a tag if this proves risky.
- Permissions differ per routine. pr-fix needs "Allow unrestricted branch pushes: YES" because it pushes to arbitrary PR branches; lfg must stay NO because it only pushes `claude/` branches; triage stays NO.
- New label: add it to the routine prompt's state machine table, the README `gh label create` loop for all three repos, and `docs/routines/GETTING-STARTED.md` / infographic if user-facing.
- Changing the issue shape also touches the triage prompt and `/lfg` Phase 1; see [plan-lfg-evolve](../workflows/plan-lfg-evolve.md#issue-contract).
- No automated tests exist for these routines. The first-run checklists in each routine README (run now on a throwaway issue, PR or ticket) are the validation path. [CI and automation](./ci-and-automation.md) covers the repo's own checks, which do not exercise these prompts. The `shellcheck` command in the frontmatter is the only mechanical check, and it covers the two shell scripts only.

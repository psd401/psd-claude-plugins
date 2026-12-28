---
type: Guide
title: PSD Claude Plugins wiki quickstart
description: "Entry point for the psd-claude-plugins knowledge base: what the PSD plugin marketplace contains (five Claude Code plugins, cloud routines, CI), a task-routing table to source files, symbols, tests and validation, links to every wiki page, and the open backlog."
tags: [quickstart, overview, marketplace, navigation]
openwiki:
  roles: [repository]
  change_kinds: [navigation]
  source_paths:
    - README.md
    - CLAUDE.md
    - AGENTS.md
    - .claude-plugin/marketplace.json
    - .github/workflows/psd-ci.yml
    - .github/workflows/claude-code-review.yml
    - .github/workflows/security-scan.yml
    - plugins/psd-coding-system/.claude-plugin/plugin.json
    - plugins/psd-coding-system/hooks/hooks.json
    - plugins/psd-coding-system/scripts/worktree-create.sh
    - plugins/psd-productivity/.claude-plugin/plugin.json
    - plugins/psd-productivity/skills/enrollment/SKILL.md
    - plugins/collab/.claude-plugin/plugin.json
    - plugins/n8n/.claude-plugin/plugin.json
    - plugins/documenso/.claude-plugin/plugin.json
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-09160a15c85836458c6d2077
    resource: repo://.claude-plugin/marketplace.json
  - id: openwiki-source-be5cf73d76241cd97cfddc1d
    resource: repo://.github/workflows/claude-code-review.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-2ec11422580d5c42b11b6396
    resource: repo://.github/workflows/security-scan.yml
  - id: openwiki-source-8037e2358a2c4f9b2c722a11
    resource: repo://AGENTS.md
  - id: openwiki-source-a2371d6362e5db4bc834ad03
    resource: repo://CLAUDE.md
  - id: openwiki-source-e409cdcd52b6098d71fc3aee
    resource: repo://plugins/collab/.claude-plugin/plugin.json
  - id: openwiki-source-8d9bdcee1359ff2478802eec
    resource: repo://plugins/documenso/.claude-plugin/plugin.json
  - id: openwiki-source-a0dc159894f4ae4f6dc16a9f
    resource: repo://plugins/n8n/.claude-plugin/plugin.json
  - id: openwiki-source-2c2ab561ca444c951dcddcdd
    resource: repo://plugins/psd-coding-system/.claude-plugin/plugin.json
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-9aab8f54ad8e572967d63d2d
    resource: repo://plugins/psd-coding-system/scripts/worktree-create.sh
  - id: openwiki-source-ecf465667b4adfd2049c93ad
    resource: repo://plugins/psd-coding-system/scripts/worktree-create.test.js
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-00a2c549ea9ab432900d07e0
    resource: repo://plugins/psd-productivity/skills/enrollment/SKILL.md
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# PSD Claude Plugins — quickstart

`psd401/psd-claude-plugins` is Peninsula School District's **plugin marketplace for Claude Code and Claude Cowork** (marketplace version 2.38.2). It is almost entirely Markdown prompts (skills, agents), a few shell/JS/Python helper scripts, two vendored Go CLIs, and a published TypeScript plugin (`collab`, upstream-owned). There is no root build; "development" means editing `SKILL.md`/agent files (hot-reloaded) and keeping JSON manifests and version numbers consistent.

| Plugin | Purpose | Wiki |
|---|---|---|
<!-- openwiki: broken internal link [./workflows/worktree-creation.md] file "./workflows/worktree-creation.md" does not exist. Fix the href or restore the target, then delete this comment. -->
| `psd-coding-system` v3.8.13 | `/plan` → `/lfg` → `/evolve` dev workflow, 44 agents, Definition-of-Done gate, hooks including the WorktreeCreate hook | [coding system](./architecture/coding-system.md), [DoD gate](./workflows/definition-of-done-gate.md), [workflow](./workflows/plan-lfg-evolve.md), [worktree creation](./workflows/worktree-creation.md) |
| `psd-productivity` v3.1.0 (3.0.0 breaking: docx/pdf/pptx/xlsx/skill-creator removed) | 33 district/productivity skills + `enrollment-validator` agent, including the P223 enrollment skill | [productivity plugin](./architecture/productivity-plugin.md), [enrollment automation](./architecture/enrollment-automation.md), [Go CLI skills](./integrations/go-cli-skills.md) |
| `n8n`, `documenso` v1.0.0 | Opt-in MCP connections (`defaultEnabled: false`) | [MCP plugins](./integrations/mcp-plugins.md) |
| `collab` v2.6.1 | Threads between colleagues' agents; **published from upstream, never hand-edit** | [collab](./integrations/collab-plugin.md) |

Outside the plugins: [cloud routines](./operations/cloud-routines.md) (triage / lfg / pr-fix) and [CI and automation](./operations/ci-and-automation.md). How the pieces fit together, versioning and release rules: [marketplace structure](./architecture/marketplace-structure.md). Shared secret lookup for productivity scripts: [secrets resolution](./concepts/secrets-resolution.md).

**Agent retrieval guidance.** The repo's `AGENTS.md` carries the OpenWiki retrieval guidance: retrieve wiki context just-in-time rather than preloading it, and treat source code and tests as authoritative over wiki prose. `CLAUDE.md` imports `AGENTS.md` (`@AGENTS.md`), so Claude Code sees the same guidance. If retrieval tools are unavailable, start from this page and follow its links.

## Wiki map

- Architecture: [marketplace structure](./architecture/marketplace-structure.md) · [coding system](./architecture/coding-system.md) · [productivity plugin](./architecture/productivity-plugin.md) · [P223 enrollment automation](./architecture/enrollment-automation.md)
- Concepts: [secrets resolution](./concepts/secrets-resolution.md)
<!-- openwiki: broken internal link [./workflows/worktree-creation.md] file "./workflows/worktree-creation.md" does not exist. Fix the href or restore the target, then delete this comment. -->
- Workflows: [plan → lfg → evolve](./workflows/plan-lfg-evolve.md) · [Definition-of-Done gate](./workflows/definition-of-done-gate.md) · [P223 monthly enrollment cycle](./workflows/p223-enrollment-cycle.md) · [worktree creation](./workflows/worktree-creation.md)
- Integrations: [MCP plugins (n8n, documenso)](./integrations/mcp-plugins.md) · [Go CLI skills (ParentSquare, Class Intercom)](./integrations/go-cli-skills.md) · [collab plugin](./integrations/collab-plugin.md)
- Operations: [cloud routines](./operations/cloud-routines.md) · [CI and automation](./operations/ci-and-automation.md) (includes [action pinning](./operations/ci-and-automation.md#action-pinning)). Current CI pins, all full commit SHAs: `psd-ci.yml` calls the PSD401 reusable workflow at v1.27.0 (pinned uv 0.12.17 and bun 1.4.2, Go toolchain go1.27.4 from `go.mod`); `claude-code-review.yml` calls the reusable Claude review at v1.28.4 and its caller grants `pull-requests: write`; `security-scan.yml` calls the reusable security scan at v1.25.0.
- Testing: [test suites and validation map](./testing/test-suites.md) (every runnable suite, what CI skips, narrowest proof per change)

## Task routing

Run commands from the repo root. Paths are under `plugins/` unless stated.

| Change area / intent | Wiki page | Source entry points | Key symbols / fields | Focused tests | Minimal validation |
|---|---|---|---|---|---|
| Add/rename/remove a plugin, bump versions, release | [marketplace structure](./architecture/marketplace-structure.md) | `.claude-plugin/marketplace.json`, `<plugin>/.claude-plugin/plugin.json`, `psd-coding-system/skills/bump-version/SKILL.md` | `metadata.version`, `plugins[].source`, `plugins[].version` | none (manifest checks) | `claude plugin validate .` ; `jq '.plugins[].name' .claude-plugin/marketplace.json` |
| Edit a `/plan`, `/lfg`, `/evolve`, `/setup`, `/worktree` skill | [plan → lfg → evolve](./workflows/plan-lfg-evolve.md) | `psd-coding-system/skills/<name>/SKILL.md`, `docs/patterns/{definition-of-done,issue-contract}.md` | frontmatter `model`, `effort`, `allowed-tools`; `<!-- dod:start -->` block | none; dry-run the skill in a scratch repo | `claude plugin validate .` |
| Change the verify gate / Stop hook / `.psd/verify.json` | [DoD gate](./workflows/definition-of-done-gate.md) | `psd-coding-system/scripts/verify-gate.sh`, `verify-gate-stop-hook.sh`, `hooks/hooks.json`, `skills/setup/SKILL.md` | `.psd/finalizing`, `.psd/last-gate-result`, `PSD_VERIFY_CONFIG`, `strictness` | none; scratch-repo matrix in page | `shellcheck --severity=error plugins/psd-coding-system/scripts/*.sh` |
<!-- openwiki: broken internal link [./workflows/worktree-creation.md] file "./workflows/worktree-creation.md" does not exist. Fix the href or restore the target, then delete this comment. -->
| Change the WorktreeCreate hook or worktree creation (`/worktree`, desktop app, `EnterWorktree`, agent isolation) | [worktree creation](./workflows/worktree-creation.md) | `psd-coding-system/scripts/worktree-create.sh`, `hooks/hooks.json` (`WorktreeCreate` and `WorktreeRemove` entries) | stdout must be exactly the absolute worktree path; `.claude/worktrees/<name>` on branch `worktree-<name>`; `.env` symlink; refuses foreign folders | `psd-coding-system/scripts/worktree-create.test.js` | `bun test plugins/psd-coding-system/scripts/` ; `shellcheck --severity=error plugins/psd-coding-system/scripts/worktree-create.sh` |
| Add/modify an agent or hook | [coding system](./architecture/coding-system.md) | `psd-coding-system/agents/<category>/*.md`, `docs/agent-manifest.md`, `scripts/*.sh` | agent frontmatter `name`, `model`, `effort`, `memory: project`; hook events | none | `claude plugin validate .` ; `shellcheck --severity=error <script>` |
| Add/modify a productivity skill | [productivity plugin](./architecture/productivity-plugin.md) | `psd-productivity/skills/<name>/SKILL.md`, `scripts/secrets.js`, `scripts/api_client.js` | `SECRETS`, `BaseApiClient`, `runHealthCheck` | `psd-atrium/scripts/common.test.js`, `psd-brand-guidelines/test_brand.py` | `bun test plugins/psd-productivity/skills/psd-atrium/` |
| Change P223 enrollment automation (FTE rules, report generation, validation, EDS export, Drive layout) | [enrollment automation](./architecture/enrollment-automation.md) and [P223 enrollment cycle](./workflows/p223-enrollment-cycle.md) | `psd-productivity/skills/enrollment/SKILL.md`, `scripts/*.py` (e.g. `fte_calculator.py`, `enrollment_validator.py`, `split_p223.py`, `eds_txt.py`, `drive_layout.py`), `references/fte-rules.md`, `references/p223-process.md` | `enrollment-validator` agent; Python entry scripts in `scripts/` | `psd-productivity/skills/enrollment/tests/test_consec_abs.py`, `tests/test_test_mode.py` | `cd plugins/psd-productivity/skills/enrollment && uv run --with pytest --with markdown pytest -q tests/` |
| Edit a productivity script that parses URLs or HTML, builds shell/child-process calls, writes temp files, or prints secret-related output | [productivity plugin](./architecture/productivity-plugin.md#input-handling-rules-for-scripts) | `psd-productivity/skills/board-policy-formatter/scripts/batch_format.py`, `writer/scripts/extract-blog-samples.js`, `writer/scripts/extract-email-samples.js`, `n8n-manager/scripts/deploy_workflow.js`, `scripts/test_pipeline.js`, `html-artifact/assets/chart-snippets.html`, `scripts/secrets.py` | `is_processable_url`, `hostIs`, `execFileSync`, `mkdtempSync`, `esc()`, `secrets.py --get` | none (no CI suite covers these scripts) | `python3 -m py_compile plugins/psd-productivity/scripts/secrets.py` ; `bun build --no-bundle <file.js> > /dev/null` |
| Add or rotate an API secret | [secrets resolution](./concepts/secrets-resolution.md), [productivity plugin](./architecture/productivity-plugin.md#secrets) | `psd-productivity/SECRETS-SETUP.md`, `scripts/secrets.js`, `scripts/secrets.py` | env → Keychain → legacy `.env` chain | none | `bun -e "require('./plugins/psd-productivity/scripts/secrets.js')"` (load smoke) |
| Change ParentSquare / Class Intercom CLI or binary fetch | [Go CLI skills](./integrations/go-cli-skills.md) | `…/parentsquare/cli`, `…/class-intercom/cli`, `…/scripts/ensure-binary.sh`, `.github/workflows/*-cli-release.yml` | `VERSION`, `TAG`, `create-draft` (forced `save_draft`) | `go test ./...` in each `cli/` (`root_test.go`, `client_test.go`, `tools_test.go`) | `cd <cli> && gofmt -l . && go vet ./... && go test ./...` |
| n8n / documenso MCP connection | [MCP plugins](./integrations/mcp-plugins.md) | `n8n/scripts/n8n-mcp-proxy.sh`, `documenso/scripts/documenso-mcp-proxy.sh`, each `plugin.json` | `defaultEnabled: false`, `mcpServers` | none | `shellcheck --severity=error plugins/n8n/scripts/*.sh plugins/documenso/scripts/*.sh` |
| collab plugin behavior (polling, shared checks between sessions, plugin version on calls, pane reads, send toasts from the transcript, listen, session section) | [collab plugin](./integrations/collab-plugin.md#shared-checks-between-sessions-230), [Claude's collab calls seen from the transcript](./integrations/collab-plugin.md#claudes-collab-calls-seen-from-the-transcript-260), and [plugin version on calls](./integrations/collab-plugin.md#plugin-version-on-calls-250) | change **upstream** `psd401/psd-collab-mcp` for server behavior; local reference `plugins/collab/hooks/register.tsx` (`pollOnce`, `usableSharedCheck`, `tick`, `pluginVersion`, `fetchInbox`, `paneRead`, `noteAsked`, `answersIn`, `noteSend`), `hooks/prompt.ts` (`sessionSection`), `hooks/pane.ts` (`untagged`), `hooks/inbox.ts` (`sharedCheckOf`), `.publish-source` | `register`, `pollOnce`, `usableSharedCheck`, `sharedCheckOf`, `pluginVersion`, `projectKey`, `statusText`, `noteAsked`, `answersIn`, `noteSend`, `untagged` | `plugins/collab/test/poll.test.ts` (search "shared check" / "another session" / "plugin version"), `listen.test.ts` (search "Code Mode" / "toasts"), `pane.test.ts` and `pane-model.test.ts` (search "tagged reads" / "plugin's version"), `hooks.test.ts` (Code Mode event refusal); upstream runtime only | `jq -r .version plugins/collab/.claude-plugin/plugin.json` must equal the `collab` entry's version in `.claude-plugin/marketplace.json`; the plugin's tests are not run here or in CI |
| Edit a cloud routine or its labels | [cloud routines](./operations/cloud-routines.md) | `routines/<name>/routine-prompt.md`, `routines/shared/bootstrap.sh` | label state machines, protected paths | none (first-run checklist in routine README) | `shellcheck --severity=error routines/shared/*.sh` |
| Change CI, security scan, `@claude` bot, wiki workflow | [CI and automation](./operations/ci-and-automation.md) | `.github/workflows/psd-ci.yml`, `security-scan.yml`, `claude.yml` (job `if:` author gate), `openwiki-update.yml`, `.gitleaksignore` | `lint-command`, `test-command`, `author_association` | the CI suites (incl. `ci/check-marketplace-pins.test.js`) | `shellcheck --severity=error $(git ls-files '*.sh')` |
| Change or run test suites (add a test, debug a failing suite, choose the proof for a change) | [test suites and validation map](./testing/test-suites.md) | `.github/workflows/psd-ci.yml` (`test-command`, `lint-command`), `ci/*.test.js`, `plugins/psd-coding-system/scripts/worktree-create.test.js`, `plugins/psd-productivity/skills/{parentsquare,class-intercom}/cli` (`go test`), `plugins/psd-productivity/skills/psd-atrium/`, `plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py`, `plugins/psd-productivity/skills/enrollment/tests/` | `test-command` and `lint-command` blocks in `psd-ci.yml`; the CI command for each suite | `ci/*.test.js`, `worktree-create.test.js`, `psd-atrium/scripts/common.test.js`, `psd-brand-guidelines/test_brand.py`, enrollment `tests/*.py`, Go `*_test.go` in each CLI | `bun test ci/` ; `cd plugins/psd-productivity/skills/psd-brand-guidelines && uv run --with pytest pytest -q test_brand.py` |
| Add or change a third-party marketplace entry (object `source` with `github`/`url`/`git-subdir`) | [marketplace structure](./architecture/marketplace-structure.md#invariants) and [CI and automation](./operations/ci-and-automation.md#what-ci-runs-psd-ciyml) | `.claude-plugin/marketplace.json`, `ci/check-marketplace-pins.js` | `plugins[].source.sha` (full 40-char lowercase SHA) | `ci/check-marketplace-pins.test.js` | `bun test ci/` ; `bun ci/check-marketplace-pins.js` |

Boundary checks worth remembering: a new skill/agent is only complete when counts in `README.md`, `CLAUDE.md`, plugin `README.md`, `plugin.json` and `marketplace.json` descriptions agree; a plugin ships nothing from another plugin (no cross-plugin dependencies, skills cannot call skills).

## Backlog

- `plugins/psd-productivity/skills/*` (individual skills such as `board-policy-formatter`, `n8n-manager`, `documenso-manager`, `multi-model-research`, `html-artifact`) — only mapped at group level in the [productivity plugin](./architecture/productivity-plugin.md); per-skill internals deserve their own pages. The enrollment skill is covered by [enrollment automation](./architecture/enrollment-automation.md).
- `plugins/psd-coding-system/skills/hallmark`, `chad-review`, `psd-sign` — vendored/specialized skills summarized only; internals not documented.
- `plugins/psd-coding-system/agents/**` — individual agent contracts are summarized by category; `docs/agent-manifest.md` still lists as "orphans" several agents that `/lfg` Phase 6 and `/setup` `review_agents` now wire (likely stale).
- `docs/META_LEARNING_GUIDE.md` and `plugins/psd-coding-system/docs/how-to-use.md` — reference removed commands (`/work`, `/review_pr`, `/clean_branch`); likely stale, not otherwise covered. The `how-to-use.md` images were not reviewed.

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
verified:
  - by: openwiki/0.9.0
    at: 2026-12-07T08:01:48.114Z
sources:
  - id: openwiki-source-09160a15c85836458c6d2077
    resource: repo://.claude-plugin/marketplace.json
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-8037e2358a2c4f9b2c722a11
    resource: repo://AGENTS.md
  - id: openwiki-source-a2371d6362e5db4bc834ad03
    resource: repo://CLAUDE.md
  - id: openwiki-source-e409cdcd52b6098d71fc3aee
    resource: repo://plugins/collab/.claude-plugin/plugin.json
  - id: openwiki-source-2c2ab561ca444c951dcddcdd
    resource: repo://plugins/psd-coding-system/.claude-plugin/plugin.json
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
generated: { by: "openwiki/0.9.0", at: "2026-12-07T08:01:48.114Z" }
---

# PSD Claude Plugins — quickstart

`psd401/psd-claude-plugins` is Peninsula School District's **plugin marketplace for Claude Code and Claude Cowork** (marketplace version 2.37.2). It is almost entirely Markdown prompts (skills, agents), a few shell/JS/Python helper scripts, two vendored Go CLIs, and a vendored TypeScript plugin. There is no root build; "development" means editing `SKILL.md`/agent files (hot-reloaded) and keeping JSON manifests and version numbers consistent.

| Plugin | Purpose | Wiki |
|---|---|---|
| `psd-coding-system` v3.8.11 | `/plan` → `/lfg` → `/evolve` dev workflow, 44 agents, Definition-of-Done gate, hooks | [coding system](./architecture/coding-system.md), [DoD gate](./workflows/definition-of-done-gate.md), [workflow](./workflows/plan-lfg-evolve.md) |
| `psd-productivity` v3.0.2 (3.0.0 breaking: docx/pdf/pptx/xlsx/skill-creator removed) | 33 district/productivity skills + `enrollment-validator` agent | [productivity plugin](./architecture/productivity-plugin.md), [Go CLI skills](./integrations/go-cli-skills.md) |
| `n8n`, `documenso` v1.0.0 | Opt-in MCP connections (start disabled) | [MCP plugins](./integrations/mcp-plugins.md) |
| `collab` v2.6.1 | Threads between colleagues' agents; **published from upstream, never hand-edit** | [collab](./integrations/collab-plugin.md) |

Outside the plugins: [cloud routines](./operations/cloud-routines.md) (triage / lfg / pr-fix) and [CI and automation](./operations/ci-and-automation.md). How the pieces fit together, versioning and release rules: [marketplace structure](./architecture/marketplace-structure.md).

**Agent retrieval guidance.** The repo's `AGENTS.md` carries the OpenWiki retrieval guidance: retrieve wiki context just-in-time rather than preloading it, and treat source code and tests as authoritative over wiki prose. `CLAUDE.md` imports `AGENTS.md` (`@AGENTS.md`), so Claude Code sees the same guidance. If retrieval tools are unavailable, start from this page and follow its links.

## Wiki map

- Architecture: [marketplace structure](./architecture/marketplace-structure.md) · [coding system](./architecture/coding-system.md) · [productivity plugin](./architecture/productivity-plugin.md)
- Workflows: [plan → lfg → evolve](./workflows/plan-lfg-evolve.md) · [Definition-of-Done gate](./workflows/definition-of-done-gate.md)
- Integrations: [MCP plugins (n8n, documenso, context7)](./integrations/mcp-plugins.md) · [Go CLI skills (ParentSquare, Class Intercom)](./integrations/go-cli-skills.md) · [collab plugin](./integrations/collab-plugin.md)
- Operations: [cloud routines](./operations/cloud-routines.md) · [CI and automation](./operations/ci-and-automation.md) (includes [action pinning](./operations/ci-and-automation.md#action-pinning))
<!-- openwiki: broken internal link [./testing/test-suites.md] file "./testing/test-suites.md" does not exist. Fix the href or restore the target, then delete this comment. -->
- Testing: [testing and validation map](./testing/test-suites.md) (every runnable suite, what CI skips, narrowest proof per change)

## Task routing

Run commands from the repo root. Paths are under `plugins/` unless stated.

| Change area / intent | Wiki page | Source entry points | Key symbols / fields | Focused tests | Minimal validation |
|---|---|---|---|---|---|
| Add/rename/remove a plugin, bump versions, release | [marketplace structure](./architecture/marketplace-structure.md) | `.claude-plugin/marketplace.json`, `<plugin>/.claude-plugin/plugin.json`, `psd-coding-system/skills/bump-version/SKILL.md` | `metadata.version`, `plugins[].source`, `plugins[].version` | none (manifest checks) | `claude plugin validate .` ; `jq '.plugins[].name' .claude-plugin/marketplace.json` |
| Edit a `/plan`, `/lfg`, `/evolve`, `/setup`, `/worktree` skill | [plan → lfg → evolve](./workflows/plan-lfg-evolve.md) | `psd-coding-system/skills/<name>/SKILL.md`, `docs/patterns/{definition-of-done,issue-contract}.md` | frontmatter `model`, `effort`, `allowed-tools`; `<!-- dod:start -->` block | none; dry-run the skill in a scratch repo | `claude plugin validate .` |
| Change the verify gate / Stop hook / `.psd/verify.json` | [DoD gate](./workflows/definition-of-done-gate.md) | `psd-coding-system/scripts/verify-gate.sh`, `verify-gate-stop-hook.sh`, `hooks/hooks.json`, `skills/setup/SKILL.md` | `.psd/finalizing`, `.psd/last-gate-result`, `PSD_VERIFY_CONFIG`, `strictness` | none; scratch-repo matrix in page | `shellcheck --severity=error plugins/psd-coding-system/scripts/*.sh` |
| Add/modify an agent or hook | [coding system](./architecture/coding-system.md) | `psd-coding-system/agents/<category>/*.md`, `docs/agent-manifest.md`, `scripts/*.sh` | agent frontmatter `name`, `model`, `effort`, `memory: project`; hook events | none | `claude plugin validate .` ; `shellcheck --severity=error <script>` |
| Add/modify a productivity skill | [productivity plugin](./architecture/productivity-plugin.md) | `psd-productivity/skills/<name>/SKILL.md`, `scripts/secrets.js`, `scripts/api_client.js` | `SECRETS`, `BaseApiClient`, `runHealthCheck` | `psd-atrium/scripts/common.test.js`, `psd-brand-guidelines/test_brand.py` | `bun test plugins/psd-productivity/skills/psd-atrium/` |
| Edit a productivity script that parses URLs or HTML, builds shell/child-process calls, writes temp files, or prints secret-related output | [productivity plugin](./architecture/productivity-plugin.md#input-handling-rules-for-scripts) | `psd-productivity/skills/board-policy-formatter/scripts/batch_format.py`, `writer/scripts/extract-blog-samples.js`, `writer/scripts/extract-email-samples.js`, `n8n-manager/scripts/deploy_workflow.js`, `scripts/test_pipeline.js`, `html-artifact/assets/chart-snippets.html`, `scripts/secrets.py` | `is_processable_url`, `hostIs`, `execFileSync`, `mkdtempSync`, `esc()`, `secrets.py --get` | none (no CI suite covers these scripts) | `python3 -m py_compile plugins/psd-productivity/scripts/secrets.py` ; `bun build --no-bundle <file.js> > /dev/null` |
| Add or rotate an API secret | [productivity plugin](./architecture/productivity-plugin.md#secrets-resolution) | `psd-productivity/SECRETS-SETUP.md`, `scripts/secrets.js`, `scripts/secrets.py` | env → Keychain → legacy `.env` chain | none | `bun -e "require('./plugins/psd-productivity/scripts/secrets.js')"` (load smoke) |
| Change ParentSquare / Class Intercom CLI or binary fetch | [Go CLI skills](./integrations/go-cli-skills.md) | `…/parentsquare/cli`, `…/class-intercom/cli`, `…/scripts/ensure-binary.sh`, `.github/workflows/*-cli-release.yml` | `VERSION`, `TAG`, `create-draft` (forced `save_draft`) | `go test ./...` in each `cli/` (`root_test.go`, `client_test.go`, `tools_test.go`) | `cd <cli> && gofmt -l . && go vet ./... && go test ./...` |
| n8n / documenso MCP connection | [MCP plugins](./integrations/mcp-plugins.md) | `n8n/scripts/n8n-mcp-proxy.sh`, `documenso/scripts/documenso-mcp-proxy.sh`, each `plugin.json` | `defaultEnabled: false`, `mcpServers` | none | `shellcheck --severity=error plugins/n8n/scripts/*.sh plugins/documenso/scripts/*.sh` |
| collab plugin behavior (polling, shared checks between sessions, plugin version on calls, pane reads, send toasts from the transcript, listen, session section) | [collab plugin](./integrations/collab-plugin.md#shared-checks-between-sessions-230), [Claude's collab calls seen from the transcript](./integrations/collab-plugin.md#claudes-collab-calls-seen-from-the-transcript-260), and [plugin version on calls](./integrations/collab-plugin.md#plugin-version-on-calls-250) | change **upstream** `psd401/psd-collab-mcp` for server behavior; local reference `plugins/collab/hooks/register.tsx` (`pollOnce`, `usableSharedCheck`, `tick`, `pluginVersion`, `fetchInbox`, `paneRead`, `noteAsked`, `answersIn`, `noteSend`), `hooks/prompt.ts` (`sessionSection`), `hooks/pane.ts` (`untagged`), `hooks/inbox.ts` (`sharedCheckOf`), `.publish-source` | `register`, `pollOnce`, `usableSharedCheck`, `sharedCheckOf`, `pluginVersion`, `projectKey`, `statusText`, `noteAsked`, `answersIn`, `noteSend`, `untagged` | `plugins/collab/test/poll.test.ts` (search "shared check" / "another session" / "plugin version"), `listen.test.ts` (search "Code Mode" / "toasts"), `pane.test.ts` and `pane-model.test.ts` (search "tagged reads" / "plugin's version"), `hooks.test.ts` (Code Mode event refusal); upstream runtime only | `jq -r .version plugins/collab/.claude-plugin/plugin.json` must equal the `collab` entry's version in `.claude-plugin/marketplace.json`; the plugin's tests are not run here or in CI |
| Edit a cloud routine or its labels | [cloud routines](./operations/cloud-routines.md) | `routines/<name>/routine-prompt.md`, `routines/shared/bootstrap.sh` | label state machines, protected paths | none (first-run checklist in routine README) | `shellcheck --severity=error routines/shared/*.sh` |
| Change CI, security scan, `@claude` bot, wiki workflow | [CI and automation](./operations/ci-and-automation.md) | `.github/workflows/psd-ci.yml`, `security-scan.yml`, `claude.yml` (job `if:` author gate), `openwiki-update.yml`, `.gitleaksignore` | `lint-command`, `test-command`, `author_association` | the CI suites (incl. `ci/check-marketplace-pins.test.js`) | `shellcheck --severity=error $(git ls-files '*.sh')` |
<!-- openwiki: broken internal link [./testing/test-suites.md] file "./testing/test-suites.md" does not exist. Fix the href or restore the target, then delete this comment. -->
| Change or run test suites (add a test, debug a failing suite, choose the proof for a change) | [testing and validation map](./testing/test-suites.md) | `.github/workflows/psd-ci.yml` (`test-command`, `lint-command`), `ci/*.test.js`, `plugins/psd-productivity/skills/{parentsquare,class-intercom}/cli` (`go test`), `plugins/psd-productivity/skills/psd-atrium/`, `plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py` | `test-command` and `lint-command` blocks in `psd-ci.yml`; the CI command for each suite | `ci/*.test.js`, `psd-atrium/scripts/common.test.js`, `psd-brand-guidelines/test_brand.py`, Go `*_test.go` in each CLI | `bun test ci/` ; `cd plugins/psd-productivity/skills/psd-brand-guidelines && uv run --with pytest pytest -q test_brand.py` |
| Add or change a third-party marketplace entry (object `source` with `github`/`url`/`git-subdir`) | [marketplace structure](./architecture/marketplace-structure.md#invariants) and [CI and automation](./operations/ci-and-automation.md#what-ci-actually-runs-psd-ciyml) | `.claude-plugin/marketplace.json`, `ci/check-marketplace-pins.js` | `plugins[].source.sha` (full 40-char lowercase SHA) | `ci/check-marketplace-pins.test.js` | `bun test ci/` ; `bun ci/check-marketplace-pins.js` |

Boundary checks worth remembering: a new skill/agent is only complete when counts in `README.md`, `CLAUDE.md`, plugin `README.md`, `plugin.json` and `marketplace.json` descriptions agree; a plugin ships nothing from another plugin (no cross-plugin dependencies, skills cannot call skills).

## Backlog

- `plugins/psd-productivity/skills/*` (individual skills such as `enrollment`, `board-policy-formatter`, `n8n-manager`, `documenso-manager`, `multi-model-research`, `html-artifact`) — only mapped at group level in the [productivity plugin](./architecture/productivity-plugin.md); per-skill internals (enrollment FTE rules, Python pipelines) deserve their own pages.
- `plugins/psd-coding-system/skills/hallmark`, `chad-review`, `psd-sign` — vendored/specialized skills summarized only; internals not documented.
- `plugins/psd-coding-system/agents/**` — individual agent contracts are summarized by category; `docs/agent-manifest.md` still lists as "orphans" several agents that `/lfg` Phase 6 and `/setup` `review_agents` now wire (likely stale).
- `docs/META_LEARNING_GUIDE.md` and `plugins/psd-coding-system/docs/how-to-use.md` — reference removed commands (`/work`, `/review_pr`, `/clean_branch`); likely stale, not otherwise covered. The `how-to-use.md` images were not reviewed.

---
type: Architecture
title: Marketplace structure, versioning and release rules
description: How the PSD plugin marketplace is laid out (marketplace.json, five plugins, plugin independence), which manifests must agree, the three independent version tracks plus the collab publish rule, model/effort pinning policy, and the PR-based release workflow (claude plugin validate, plain git tags, PR-only main). Start here before adding, removing or releasing a plugin.
tags: [marketplace, claude-code, plugins, versioning, release]
openwiki:
  roles: [architecture, delivery, repository]
  change_kinds: [plugin-registration, versioning, release]
  source_paths: [.claude-plugin/marketplace.json, CLAUDE.md, plugins/psd-coding-system/skills/bump-version/SKILL.md, plugins/collab/.publish-source, ci/check-marketplace-pins.js]
  invariants:
    - marketplace.json plugins[] must match the directories under plugins/ and each source must exist.
    - Object-typed third-party sources (github, url, git-subdir) must carry a full 40-character lowercase sha.
    - Plugins cannot depend on each other and skills cannot invoke other skills.
    - collab is published from upstream and never hand-edited or bumped here.
  validation_commands:
    - "claude plugin validate ."
    - "jq '.plugins[].name' .claude-plugin/marketplace.json"
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-09160a15c85836458c6d2077
    resource: repo://.claude-plugin/marketplace.json
  - id: openwiki-source-2da8525bad71927a9355d316
    resource: repo://.github/workflows/classintercom-cli-release.yml
  - id: openwiki-source-f8cffe8370a6f1fe0dc9ba8f
    resource: repo://.github/workflows/parentsquare-cli-release.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-01a5c5081c3faa596f9b20f2
    resource: repo://ci/check-marketplace-pins.js
  - id: openwiki-source-c5b515cac23d02401e06d09c
    resource: repo://ci/check-marketplace-pins.test.js
  - id: openwiki-source-aaeec37dfc5350e77fd1f552
    resource: repo://ci/check-workflow-pins.js
  - id: openwiki-source-a2371d6362e5db4bc834ad03
    resource: repo://CLAUDE.md
  - id: openwiki-source-e409cdcd52b6098d71fc3aee
    resource: repo://plugins/collab/.claude-plugin/plugin.json
  - id: openwiki-source-03d6f554da391083cd5a8a6a
    resource: repo://plugins/collab/.publish-source
  - id: openwiki-source-8d9bdcee1359ff2478802eec
    resource: repo://plugins/documenso/.claude-plugin/plugin.json
  - id: openwiki-source-a0dc159894f4ae4f6dc16a9f
    resource: repo://plugins/n8n/.claude-plugin/plugin.json
  - id: openwiki-source-2c2ab561ca444c951dcddcdd
    resource: repo://plugins/psd-coding-system/.claude-plugin/plugin.json
  - id: openwiki-source-b0fa5248fd59659984b8d5b9
    resource: repo://plugins/psd-coding-system/agents/domain/architect-specialist.md
  - id: openwiki-source-113a0b104941c47a214098ae
    resource: repo://plugins/psd-coding-system/agents/meta/meta-reviewer.md
  - id: openwiki-source-0df305bc0f3a9bb2c2b1604a
    resource: repo://plugins/psd-coding-system/agents/quality/runtime-verifier.md
  - id: openwiki-source-73181487f41a5a260ec2178e
    resource: repo://plugins/psd-coding-system/agents/review/security-reviewer.md
  - id: openwiki-source-48193c09d00c32656abe6db1
    resource: repo://plugins/psd-coding-system/agents/validation/plan-validator.md
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-ecf465667b4adfd2049c93ad
    resource: repo://plugins/psd-coding-system/scripts/worktree-create.test.js
  - id: openwiki-source-b9a01502550812966b8b8cd7
    resource: repo://plugins/psd-coding-system/skills/bump-version/SKILL.md
  - id: openwiki-source-d20e63bb94ed8f60c411b379
    resource: repo://plugins/psd-coding-system/skills/evolve/SKILL.md
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-a395d8eec7ecfe43f253af34
    resource: repo://plugins/psd-coding-system/skills/plan/SKILL.md
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-3eef7193f5cb0ad0e627673e
    resource: repo://plugins/psd-productivity/agents/enrollment-validator.md
  - id: openwiki-source-44909a39175b6b7fae02d57c
    resource: repo://plugins/psd-productivity/skills/documenso-manager/SKILL.md
  - id: openwiki-source-00a2c549ea9ab432900d07e0
    resource: repo://plugins/psd-productivity/skills/enrollment/SKILL.md
  - id: openwiki-source-df9d27f240827d2b25470536
    resource: repo://plugins/psd-productivity/skills/n8n-manager/SKILL.md
  - id: openwiki-source-23775c3de52f3ab95a13cb8b
    resource: repo://README.md
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# Marketplace structure, versioning and release rules

This repo is the **PSD Plugin Marketplace** for Claude Code and Claude Cowork, maintained by Peninsula School District. It is almost entirely Markdown, JSON and shell configuration that Claude Code reads directly: there is no build step, and skills hot-reload. Authoritative guidance lives in [`/CLAUDE.md`](../../CLAUDE.md); this page condenses the structural rules and points to the release skill that carries out the ritual.

## The five plugins

`.claude-plugin/marketplace.json` sets `metadata.pluginRoot` to `./plugins` and lists five independently installable plugins. Every entry uses a relative-path `source` (`./plugins/<name>`), so the catalog currently has no third-party sources.

| Plugin | Current version | What it is | Wiki page |
|---|---|---|---|
| `psd-coding-system` | 3.8.13 | 9 skills (`/plan`, `/lfg`, `/evolve`, `/setup`, `/worktree`, `/bump-version`, `/psd-sign`, `/chad-review`, `/hallmark`), 44 agents, hooks, scripts | [coding-system](./coding-system.md) |
| `psd-productivity` | 3.1.0 | 33 skills and 1 agent (`enrollment-validator`), Cowork-friendly | [productivity-plugin](./productivity-plugin.md) |
| `n8n`, `documenso` | 1.0.0 each | Opt-in MCP connections (`defaultEnabled: false`), each with a stdio proxy script and no skills | [mcp-plugins](../integrations/mcp-plugins.md) |
| `collab` | 2.6.1 | Hooks plus a hosted MCP server for threads between colleagues' agents; published from upstream | [collab-plugin](../integrations/collab-plugin.md) |

The marketplace itself is at version 2.38.2 (`metadata.version`). `CLAUDE.md` states the same value on its `**Version**` line. The root `README.md` shows it in a static Version badge (a shields.io image whose link target is empty) and on a `**Version**: 2.38.2` line; both are literal text in that file.

Plugins are leaf directories. The `n8n` and `documenso` plugins only *pair* with the `/n8n-manager` and `/documenso-manager` skills that ship in `psd-productivity`; that pairing is a convention in the descriptions, not a declared dependency.

## Manifests that must agree

Each plugin's version lives in more than one file. The following table lists the manifests that a change touches and the rule that ties them together.

| Manifest | Holds | Rule |
|---|---|---|
| `.claude-plugin/marketplace.json` | `plugins[]` entries (`name`, `source`, `version`) and `metadata.version` | `plugins[]` must match the real directory tree, and every `source` must point to an existing plugin directory. When the structure changes, update this file first. |
| `plugins/<name>/.claude-plugin/plugin.json` | Each plugin's own `version` and `mcpServers` | Its `version` must match the plugin's marketplace entry. Do not copy the marketplace version into a plugin version. |
| `CLAUDE.md` | `**Version**` line (marketplace track) | Moves with the marketplace track only. |
| `plugins/psd-coding-system/README.md`, `README.md` | `Version:` line and root badge | Moved by the release skill with their track. |

The `collab` row is an exception: its `plugin.json` and marketplace entry are written by the upstream publish, not by a local edit (see below).

**New, renamed or removed items.** When a plugin, skill or agent is added, renamed or removed, the counts and versions must agree across `README.md`, `CLAUDE.md`, the plugin README, the plugin's `plugin.json` description and the `marketplace.json` description. The change-navigation table below lists where each count appears. The `/bump-version` skill's Phase 8 gate recounts the numbers and compares the version fields with `jq` before a tag is made. CI does not perform this comparison.

## Invariants

- **Plugin independence.** Plugins cannot declare dependencies on each other. Skills cannot invoke other skills; workflows chain through Task-tool delegation to agents. Each plugin ships its own agents. `enabledPlugins` in `.claude/settings.json` controls selective enabling. Source: [`CLAUDE.md`](../../CLAUDE.md).
- **Third-party catalog entries are SHA-pinned.** Every third-party entry must use a full 40-character SHA pin. A `marketplace.json` entry whose `source` is an object of type `github`, `url` or `git-subdir` must carry `sha` as a full 40-character lowercase commit SHA; a branch name, a tag, or a short or uppercase value fails. Relative-path sources such as `./plugins/...` are exempt. [`ci/check-marketplace-pins.js`](../../ci/check-marketplace-pins.js) enforces this and exits 1, naming each offending entry; its test file checks the rule (including `main`, short and uppercase values) and that the repo's own catalog passes. The check runs in the `psd-ci.yml` test command (line 35; see [CI and repo automation](../operations/ci-and-automation.md)). The current catalog has only relative-path sources, so the check passes trivially today.
- **`collab` is not developed here.** `plugins/collab/.publish-source` records `psd401/psd-collab-mcp`. Fix defects upstream and re-publish. Do not hand-edit `plugins/collab/`. Its version (2.6.1 in both `plugin.json` and the marketplace entry) is set by the publish; upstream's own `plugin.json` carries no `version`, so installs with auto-update follow its commits.
- **Hook definitions are nested.** Hooks must be wrapped in a `"hooks"` array inside each event entry (see [coding-system hooks](./coding-system.md#hooks)).
- **Agent and skill frontmatter pins `model:` and `effort:` explicitly.** Model-pinned skills use `claude-opus-5-5` at `effort: high`, with `xhigh` for `/evolve`. Two exceptions: `/plan` runs `claude-fable-5-1` at `xhigh`, and `/lfg` runs `claude-opus-5-5` at `medium`. Agents default to `claude-sonnet-5`; the four heavy agents (architect-specialist, meta-reviewer, runtime-verifier, plan-validator) run `claude-opus-5-5`. Use bare aliases only, never date-suffixed IDs. Pinning `effort` means a model-default shift cannot silently change quality. Skills without `model:` inherit the session.

## Version tracks (never mix)

There are three independent version tracks, plus `n8n` and `documenso`, which each have their own bump rule. Each plugin's version records breaking changes for users of that plugin only.

| Track | Bump locations | When |
|---|---|---|
| Marketplace | `marketplace.json` `metadata.version`; `CLAUDE.md` `**Version**`; root `README.md` badge and text | Every release |
| psd-coding-system | its `plugin.json`, its marketplace entry, `plugins/psd-coding-system/README.md` | Only when its skills or agents change |
| psd-productivity | same pattern for its files | Only when its skills or agents change |
| n8n, documenso | each `plugin.json` and its marketplace entry | Only when that plugin's MCP server or proxy script changes |
| collab | not a bump track | Set by the upstream publish only |

Each track is versioned on its own. The marketplace version and the plugin versions are never copied into one another, and a release that touches one track does not have to touch the others.

**Worked example: the 2.38.0 release.** The [CHANGELOG](../../CHANGELOG.md) entry for 2.38.0 records `marketplace 2.37.2 → 2.38.0` and `psd-productivity 3.0.2 → 3.1.0`, with psd-coding-system unchanged at 3.8.11. The marketplace track moved in `metadata.version`, in the `CLAUDE.md` `**Version**` line and in the root `README.md` badge and text, all to 2.38.0. The psd-productivity track moved to 3.1.0 in its `plugin.json` and its marketplace entry. The same entry lists no changes to collab, n8n or documenso. Later CHANGELOG entries record marketplace 2.38.1 and 2.38.2 and psd-coding-system 3.8.12 and 3.8.13; the current manifests read 2.38.2 and 3.8.13. Counts are a separate check from versions: the skill and agent counts stated in `CLAUDE.md`, `README.md`, the plugin READMEs and the manifest descriptions must match the directory tree (9 skills and 44 agents for psd-coding-system; 33 skills and 1 agent for psd-productivity).

Run the `/bump-version` skill (`plugins/psd-coding-system/skills/bump-version/SKILL.md`) rather than enumerating files by hand.

## Release workflow

The release ritual is driven by `/bump-version`. In outline:

1. **Start clean.** Fetch, check out `main`, and require local `main` to equal `origin/main` with an empty working tree. Work on a `chore/bump-<timestamp>` branch so an aborted run never leaves `main` dirty.
2. **Pick the bump.** The argument is `patch`, `minor` or `major`. The marketplace version always bumps; plugin versions bump only for plugins whose skills or agents changed.
3. **Edit the files and CHANGELOG.** The release commit covers the marketplace track, any changed plugin tracks, and a `CHANGELOG.md` entry generated from commits since the last tag. Counts of skills and agents in the docs are recounted from the tree.
4. **Verify before tagging.** Recount every number in the changelog and commit subject, cross-check the version fields across all locations, and run `claude plugin validate .`. Fixes are made by amending the release commit, not with a follow-up commit, because nothing has been pushed yet.
5. **Open a PR.** `main` requires a pull request (ruleset, 0 approvals). A direct `git push origin main` is rejected with `GH013`. The PR is merged by the user.
6. **Tag the merge commit.** After the squash merge, check out and pull `main`, run `git tag -a vX.Y.Z` with a message, push that tag, and confirm with `git ls-remote --tags origin`. The dereferenced tag must equal the merge commit on `main`. If it does not, stop and report instead of force-retagging.

Two rules hold regardless of path. Always run `claude plugin validate .` before tagging. Tag with plain `git tag -a vX.Y.Z`, and **never** `claude plugin tag`: that command takes a plugin path and creates per-plugin `{name}--v{version}` tags, which do not match this repo's marketplace-wide `vX.Y.Z` convention. The repo reverted its use in version 2.21.2.

The repo has no plugin release or tagging workflow under `.github/workflows/`. The only release workflows there are the ParentSquare and Class Intercom CLI binary releases, which are not marketplace versioning. CI does not run `claude plugin validate` and does not create tags. The validation and tagging steps are manual steps of the release skill, so a release is only as checked as the operator's run of that skill.

## What CI enforces

[`psd-ci.yml`](../../.github/workflows/psd-ci.yml) runs on `pull_request` only (line 4), so a check does not re-run after merge. It calls a reusable psd-ci workflow pinned to a commit SHA (lines 8-10) and passes it this file's `install-command`, `lint-command` and `test-command` (lines 15-39).

- **Marketplace pin gates.** The `test-command` runs the bun tests under `ci/` (line 34), then `bun ci/check-marketplace-pins.js` (line 35), which fails any third-party catalog entry without a full 40-character `sha`, and `bun ci/check-workflow-pins.js` (line 37), which fails any `uses:` ref that is not a full commit SHA (or a `docker://` image without an `@sha256:` digest). Both gates run on every pull request, so an unpinned third-party source or action ref fails PR CI.
- **Plugin suites that touch the release surface.** `bun test plugins/psd-coding-system/scripts/` (lines 31-32) covers the WorktreeCreate hook, whose stdout must be exactly the worktree path. The same job runs the Go tests of the ParentSquare and Class Intercom CLIs (lines 28-29), `bun test` for psd-atrium (line 30), and pytest for psd-brand-guidelines and enrollment (lines 38-39). `plugins/collab/test` is not run; it is owned upstream.
- **Lint.** The `lint-command` runs `gofmt` and `go vet` on the two Go CLIs and `shellcheck --severity=error` on tracked `.sh` files (lines 20-24).

CI does not check version agreement across manifests, does not run `claude plugin validate .` and does not create tags. Those checks live only in the manual `/bump-version` release gate (Phase 8) described above, and in the change-navigation checks below. Plugin-level suites are also listed on the [CI page](../operations/ci-and-automation.md).

## Change navigation

| Intent | Start | Check |
|---|---|---|
| Add or remove a plugin | `.claude-plugin/marketplace.json`, then `plugins/<name>/.claude-plugin/plugin.json` | `claude plugin validate .`; `jq '.plugins[].name' .claude-plugin/marketplace.json` |
| Change skill or agent counts in docs | `CLAUDE.md`, `README.md`, plugin READMEs, `plugin.json` description, marketplace entry | Grep the old count; counts appear in all of these |
| Release | `/bump-version` | `claude plugin validate .` |
| Add a third-party plugin source | `.claude-plugin/marketplace.json` `plugins[].source` | `sha` present and 40-character lowercase; `bun ci/check-marketplace-pins.js` |

Stale-doc warning: `docs/META_LEARNING_GUIDE.md` still describes removed `/work`, `/test`, `/review_pr` and `/clean_branch` commands. `plugins/psd-coding-system/docs/agent-manifest.md` lists several agents as orphans that `/lfg` Phase 6 and `/setup`'s `review_agents` config now wire in. Prefer the skill sources. For what actually validates PRs, see [CI and repo automation](../operations/ci-and-automation.md).

For the coding-system workflow that the release relies on, see [Plan, lfg and evolve](../workflows/plan-lfg-evolve.md). For first-time setup, see the [quickstart](../quickstart.md).

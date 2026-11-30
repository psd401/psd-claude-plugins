---
type: Architecture
title: Marketplace structure, versioning and release rules
description: How the PSD plugin marketplace is laid out (marketplace.json, five plugins, plugin independence), the independent version tracks, the upstream-published collab plugin, third-party SHA pin validation, and the release ritual. Start here before adding, removing or releasing a plugin.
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
    at: 2026-11-30T08:01:48.026Z
sources:
  - id: openwiki-source-09160a15c85836458c6d2077
    resource: repo://.claude-plugin/marketplace.json
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-01a5c5081c3faa596f9b20f2
    resource: repo://ci/check-marketplace-pins.js
  - id: openwiki-source-c5b515cac23d02401e06d09c
    resource: repo://ci/check-marketplace-pins.test.js
  - id: openwiki-source-a2371d6362e5db4bc834ad03
    resource: repo://CLAUDE.md
  - id: openwiki-source-7c1ec2c56041e850ca4331c6
    resource: repo://docs/META_LEARNING_GUIDE.md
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
  - id: openwiki-source-48193c09d00c32656abe6db1
    resource: repo://plugins/psd-coding-system/agents/validation/plan-validator.md
  - id: openwiki-source-b3c9c62af726276c14be8e16
    resource: repo://plugins/psd-coding-system/docs/agent-manifest.md
  - id: openwiki-source-b9a01502550812966b8b8cd7
    resource: repo://plugins/psd-coding-system/skills/bump-version/SKILL.md
  - id: openwiki-source-014622c34570ff629fb86346
    resource: repo://plugins/psd-coding-system/skills/lfg/SKILL.md
  - id: openwiki-source-a395d8eec7ecfe43f253af34
    resource: repo://plugins/psd-coding-system/skills/plan/SKILL.md
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-3eef7193f5cb0ad0e627673e
    resource: repo://plugins/psd-productivity/agents/enrollment-validator.md
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# Marketplace structure, versioning and release rules

This repo is the **PSD Plugin Marketplace** for Claude Code and Claude Cowork, maintained by Peninsula School District. It is almost entirely Markdown, JSON and shell configuration that Claude Code reads directly: there is no build step, and skill edits hot-reload. The authoritative guidance lives in [`CLAUDE.md`](../../CLAUDE.md); this page condenses the structural rules, the version tracks and the release flow.

## The five plugins

`.claude-plugin/marketplace.json` declares the marketplace `psd-claude-plugins` with `metadata.pluginRoot: ./plugins` and lists five plugins. Every entry uses a relative-path `source` under `./plugins/`.

| Plugin | What it ships | Wiki page |
|---|---|---|
| `psd-coding-system` | 9 skills (`/plan`, `/lfg`, `/evolve`, `/setup`, `/worktree`, `/bump-version`, `/psd-sign`, `/chad-review`, `/hallmark`), 44 agents across 8 category directories, hooks and scripts. Its `plugin.json` also declares a Context7 HTTP MCP server. | [coding-system](./coding-system.md) |
| `psd-productivity` | 33 skills and 1 agent (`enrollment-validator`), Cowork-friendly. Its `plugin.json` declares an `n8n-docs` stdio MCP server (`bunx n8n-mcp@2.94.3`). | [productivity-plugin](./productivity-plugin.md) |
| `n8n`, `documenso` | Opt-in MCP connections to PSD's n8n and Documenso instances. Each `plugin.json` sets `defaultEnabled: false` and runs its own proxy script. Neither has skills. | [mcp-plugins](../integrations/mcp-plugins.md) |
| `collab` | Hooks plus a hosted `collab` HTTP MCP server for threads between colleagues' agents. No skills or agents. Published into this marketplace from upstream. | [collab-plugin](../integrations/collab-plugin.md) |

```mermaid
flowchart TD
  M[".claude-plugin/marketplace.json"] --> CS["plugins/psd-coding-system"]
  M --> PR["plugins/psd-productivity"]
  M --> N8["plugins/n8n (opt-in MCP)"]
  M --> DO["plugins/documenso (opt-in MCP)"]
  M --> CO["plugins/collab (published copy)"]
  CO -. "published from" .-> UP["psd401/psd-collab-mcp (upstream)"]
  N8 -. "/n8n-manager lives in" .-> PR
  DO -. "/documenso-manager lives in" .-> PR
```

The dotted edges are naming and usage conventions only. They are not declared dependencies: each plugin is an independently installable leaf directory.

## Marketplace manifest and its rules

- `plugins[]` must match the real directories under `plugins/`, and every `source` must point at an existing plugin directory. The five entries match the five directories today.
- Each plugin's `version` in `marketplace.json` should match that plugin's own `plugin.json`. When plugin structure changes, update `marketplace.json` first, then commit.
- The manifest is checked with `claude plugin validate .`, and the plugin list with `jq '.plugins[].name' .claude-plugin/marketplace.json`.

## Invariants

- **Plugin independence.** Plugins cannot declare dependencies on each other. Skills cannot invoke other skills; multi-step workflows chain through Task-tool delegation to agents. Each plugin ships its own agents. The `n8n` and `documenso` plugins only *pair* with `/n8n-manager` and `/documenso-manager`, which live in `psd-productivity`.
- **Third-party catalog entries are SHA-pinned.** A `marketplace.json` entry whose `source` is an object of type `github`, `url` or `git-subdir` must carry `sha` as a full 40-character lowercase commit SHA. Relative-path sources are exempt. The enforcement details are in [Third-party source pins](#third-party-source-pins) below.
- **`hooks.json` shape.** Hooks must be nested in a `"hooks"` array inside each event entry (see [coding-system hooks](./coding-system.md#hooks)).
- **`collab` is not developed here.** `plugins/collab/.publish-source` records `psd401/psd-collab-mcp`. Fix it upstream and re-publish. Never hand-edit `plugins/collab/`, and never bump its version here (see [collab](#collab-is-published-not-versioned-here)).
- **Model and effort are pinned explicitly.** Skills that specify `model:` use `claude-opus-5-5` at `effort: high` (`xhigh` for `/evolve`). The exceptions are `/plan`, which uses `claude-fable-5-1` at `xhigh`, and `/lfg`, which runs `claude-opus-5-5` at `medium`. Agents default to `claude-sonnet-5`, while architect-specialist, meta-reviewer, runtime-verifier and plan-validator pin `claude-opus-5-5`. Only bare aliases are used, never date-suffixed IDs. Pinning `effort` means a shift in a model's default cannot silently change quality. Skills without `model:` inherit the session.

## Third-party source pins

`ci/check-marketplace-pins.js` enforces the pin rule. It is a Bun script that reads `.claude-plugin/marketplace.json` (or a path argument) and:

1. Skips any plugin whose `source` is a string, which covers all of PSD's own plugins.
2. For object sources whose `source` type is `github`, `url` or `git-subdir`, requires `sha` to match `^[0-9a-f]{40}$`.
3. Reports each offending entry by name, for example `vendor-tool: github source has no sha; needs a full 40-character lowercase commit SHA`, and exits 1. If an entry has no name, it is reported by its index.

The checker validates only `sha`. It does not inspect other source fields such as a ref or branch. The current catalog has no object-typed sources, so the check passes trivially today.

<!-- openwiki: broken internal link [../operations/ci-and-automation.md#what-ci-actually-runs-psd-ciyml] heading anchor "what-ci-actually-runs-psd-ciyml" does not exist in "../operations/ci-and-automation.md". Fix the href or restore the target, then delete this comment. -->
CI runs it on pull requests. The `psd-ci.yml` workflow calls a reusable PSD CI workflow, and its `test-command` runs `bun test ci/` followed by `bun ci/check-marketplace-pins.js` (see [CI and repo automation](../operations/ci-and-automation.md#what-ci-actually-runs-psd-ciyml)). The adjacent `ci/check-marketplace-pins.test.js` covers the rule: an unpinned `github` entry fails and is named, a pinned one passes, relative-path entries pass, `url` and `git-subdir` sources are checked, short, uppercase, branch-like or over-long SHAs fail, every offending entry is reported, and this repo's own `marketplace.json` passes.

To add a third-party plugin, add its object `source` with a full commit SHA, then run `bun ci/check-marketplace-pins.js`.

## Version tracks (never mix)

There are three independent bump tracks for PSD's own plugins, plus one track each for the opt-in `n8n` and `documenso` plugins. Each track is bumped only when its own files change.

| Track | Bump locations | When |
|---|---|---|
| Marketplace | `marketplace.json` `metadata.version`; `CLAUDE.md` `**Version**`; root `README.md` badge and text | Every release |
| psd-coding-system | its `plugin.json`, its `marketplace.json` entry, `plugins/psd-coding-system/README.md` | Only when its skills or agents change |
| psd-productivity | same pattern for `psd-productivity` | Only when its skills or agents change |
| n8n, documenso | each `plugin.json` and its `marketplace.json` entry | Only when that plugin's MCP server or proxy script changes |

Do not copy the marketplace version into a plugin's version field. Each plugin version tracks breaking changes for that plugin's own users.

### collab is published, not versioned here

`collab` is not a fourth bump track. Its version lives in `plugins/collab/.claude-plugin/plugin.json` and in its `marketplace.json` entry (both currently `2.6.1`), but the publish from `psd401/psd-collab-mcp` sets both. Upstream's own `plugin.json` deliberately has no `version` field so that auto-updating installs follow its commits; the publish stamps one. `/bump-version` ignores `collab` entirely.

## Release flow

Releases are run with the `/bump-version` skill (`plugins/psd-coding-system/skills/bump-version/SKILL.md`) rather than by enumerating files by hand. Its phases, in order:

1. **Start from current `main`.** Fetch, fast-forward `main`, stop if it differs from `origin/main` or the tree is dirty, and work on a `chore/bump-<timestamp>` branch.
2. **Choose the bump.** The argument is `patch`, `minor` or `major`. The marketplace track always bumps; a plugin track bumps only if that plugin changed.
3. **Edit the track files** listed in the table above, add a `CHANGELOG.md` entry generated from commits since the last tag, and reconcile skill and agent counts across the docs.
4. **Commit without tagging or pushing.** Amending is free until the branch is pushed.
5. **Verify before tagging.** Recount the numbers in the changelog and commit subject from the tree, check that all version locations agree, and run `claude plugin validate .`. Fix problems by amending the commit, never with a follow-up commit.
6. **Open a PR.** `main` requires a pull request with 0 approvals, so a direct push to `main` is rejected (`GH013`). After checks pass, the user merges.
7. **Tag the merge commit.** After the merge, run `git tag -a vX.Y.Z -m "..."` on `main`, push the tag, and confirm with `git ls-remote --tags origin`. The dereferenced tag must equal the merge commit. If it does not, stop and report rather than force-retagging a pushed ref.

Two non-negotiables apply on any release path: always run `claude plugin validate .` before tagging, and tag with plain `git tag -a vX.Y.Z`. **Never** use `claude plugin tag`. It takes a plugin path and creates per-plugin `{name}--v{version}` tags, which do not match this repo's marketplace-wide `vX.Y.Z` convention.

## Change navigation

| Intent | Start | Check |
|---|---|---|
| Add or remove a plugin | `.claude-plugin/marketplace.json`, and a new `plugins/<name>/.claude-plugin/plugin.json` | `claude plugin validate .`; `jq '.plugins[].name' .claude-plugin/marketplace.json` |
| Change skill or agent counts in docs | `CLAUDE.md`, `README.md`, plugin READMEs, `plugin.json` descriptions, marketplace entries | Recount from the tree and grep for the old count; counts appear in all of these |
| Release | `/bump-version` | `claude plugin validate .`, then the tag check above |
| Add a third-party plugin source | `.claude-plugin/marketplace.json` `plugins[].source` | `sha` present and 40-character lowercase; `bun ci/check-marketplace-pins.js` |

Current counts, for reference: `psd-coding-system` has 9 skills and 44 agents, and `psd-productivity` has 33 skills and 1 agent. Recount from the directories when they change.

## Stale documentation warnings

Prefer the skill sources over older prose:

- `docs/META_LEARNING_GUIDE.md` (labelled v1.9.0) still documents `/review_pr` and other commands that were removed in v3.0.0.
- `plugins/psd-coding-system/docs/agent-manifest.md` lists several agents as orphans. `/lfg` Phase 6 and `/setup`'s review-agent configuration now wire in review agents, so that list is stale. Its note that the two `external/` agents are ad hoc by design still reflects the repo.

See also [CI and repo automation](../operations/ci-and-automation.md) for what validates pull requests.

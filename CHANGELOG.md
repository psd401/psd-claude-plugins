# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.38.2] - 2026-12-18

### Fixed
- **`psd-coding-system` 3.8.13 — WorktreeCreate hook hardening** (review nits from #186):
  - The hook reuses an existing `.claude/worktrees/<name>` folder only if it is a worktree of this repository. A plain folder or an unrelated clone at that path is now refused instead of returned.
  - The names `.`, `./x`, `x/.` and `x/./y` are rejected along with the existing `..` and absolute-path cases.
  - The main checkout is now resolved without assuming the git dir is named `.git`:
    - from the main checkout: `--show-toplevel`
    - from a linked worktree under `.claude/worktrees/`: the part of the path before it
    - otherwise: the first entry of `git worktree list`

  Before this, a repo created with `--separate-git-dir` resolved to the git dir's parent.

### Added
- **`plugins/psd-coding-system/scripts/worktree-create.test.js`** — 16 bun tests on throwaway repos. They assert that stdout is exactly the worktree path on success and empty on every failure, plus the cases above. `psd-ci.yml` now runs them.

### Changed
- Versions: **marketplace 2.38.1 → 2.38.2**, **psd-coding-system 3.8.12 → 3.8.13** (psd-productivity unchanged at 3.1.0).

## [2.38.1] - 2026-12-18

### Fixed
- **`psd-coding-system` 3.8.12 — WorktreeCreate hook blocked every worktree session.** A WorktreeCreate hook replaces Claude Code's own worktree creation: it must create the worktree and print its path on stdout. The 3.7.1 hook kept stdout empty and created nothing, so the desktop app and Claude Code refused with "hook succeeded but returned no worktree path". It also read `worktree_path`/`path` from stdin, but the input carries only `name`, so the `.env` symlink never ran. The new `scripts/worktree-create.sh` reads `name` and `cwd`, creates `<main checkout>/.claude/worktrees/<name>` on branch `worktree-<name>` from HEAD (reusing an existing branch or worktree), symlinks the main checkout's `.env`, sends git and status output to stderr, and prints only the absolute path. It rejects names that escape `.claude/worktrees` and exits non-zero outside a git repository. Timeout raised from 10 s to 60 s for large checkouts.

### Changed
- Versions: **marketplace 2.38.0 → 2.38.1**, **psd-coding-system 3.8.11 → 3.8.12** (psd-productivity unchanged at 3.1.0).

## [2.38.0] - 2026-12-10

### Added
- **`/enrollment` test mode** — `/enrollment run <month> test` runs the full collection without consequences: a `_district/TEST_RUN` marker, no posts to the notifications webhook (every posting command starts with a guard that exits when the marker exists), no sharing (`drive_layout.py --test` builds the folders under "Test Runs (not counts of record)" and never shares, even with `--share`), no tracker rows, a TEST banner on the findings doc, and follow-ups written as `building_followups.TEST.json` so nothing exists to post.
- **`/enrollment` tests in CI** — 27 pytest cases on invented data (`tests/test_consec_abs.py`, `tests/test_test_mode.py`), run by `psd-ci.yml`.

### Changed
- Versions: **marketplace 2.37.2 → 2.38.0**, **psd-productivity 3.0.2 → 3.1.0** (psd-coding-system unchanged at 3.8.11).
- **`/enrollment` 20-day absence list follows the rule's look-back from the count day** (WAC 392-121-108). New `scripts/consec_abs.py` builds the list in Phase 3 from every school's saved Consecutive Absence report plus the secondary schools' Student Schedule reports. Only students still absent on the count day from their scheduled classes are listed. Students who returned, students missing only some class periods, and students already outside the headcount stay in the data file but are not sent to buildings. Runs that stop at a term or schedule change are carried for the building to confirm. Validated on the December 2026 reports (13 of 17 schools' Consecutive Absence reports, 6 of 7 schedule reports at the time): students flagged in the headcount dropped from 26 to 11 (#174).
- **`/enrollment` Consecutive Absence scan** — ACT, IHS and HOS leave the scan, for ten excluded codes in all.
- **`/enrollment` student numbers are labeled** — every student number the run writes appears as `Student ID: <n>`, under the security standard 04 rule 24 enrollment exception (CIO ruling 2026-12-10). Names are never written.
- **`/enrollment` findings doc** — section 7 no longer says the Running Start reconciliation runs; it states what the run does and does not check.
- **Names to roles** (standard 04 rule 19) — the marketplace owner and the `documenso`, `n8n`, `psd-coding-system` and `psd-productivity` plugin authors are the department; staff names in docs and skill references became roles. Metadata and prose only.
- **CI** — Dependabot bumps to `anthropics/claude-code-action` (1.0.294), `actions/setup-go` (7.1.0) and the `PSD401/.github` reusable workflows (psd-ci, claude-review, openwiki); OpenWiki refreshed.

## [2.37.2] - 2026-12-01

### Changed
- Versions: **marketplace 2.37.1 → 2.37.2**, **psd-productivity 3.0.1 → 3.0.2** (psd-coding-system unchanged at 3.8.11).
- **ParentSquare and Class Intercom CLIs 1.0.2 → 1.0.3.** Both `ensure-binary.sh` scripts point at `v1.0.3`, and both `version.go` fallbacks say `1.0.3`. The `parentsquare-cli-v1.0.3` and `classintercom-cli-v1.0.3` binaries are the first built with certificate verification on (see Security below) and with `surf` v1.0.256 on Go 1.27 (see Fixed below). The next run of either skill fetches the new binary, because the cache directory is per version.

### Security
- **Both Go CLIs now verify the server's TLS certificate** (first shipped in the `v1.0.3` binaries; `v1.0.2` and earlier do not verify).
  - `surf` skips certificate verification unless the builder calls `SecureTLS()`, and neither `parentsquare/cli` nor `class-intercom/cli` called it. Each CLI's one HTTP client (`newHTTPClient` in `internal/client/client.go`) accepted any certificate, so a party on the network path could impersonate the service and receive the user's session. True with `surf` v1.0.199 and v1.0.256.
  - `newHTTPClient` now ends its builder chain with `SecureTLS()`.
  - New `internal/client/tls_verify_test.go` in both CLIs: `TestHTTPClientRejectsUntrustedCertificate` requires a request to a self-signed `httptest` server to fail on the certificate. It failed before the change and passes after.
  - The fixed client still gets HTTP 200 from both services' public sites.
- **Workflow hardening** (CI only). zizmor `--offline` now reports no findings on `.github/workflows`.
  - `claude.yml` (the `@claude` mention bot) runs only when the comment, review, or issue author is `OWNER`, `MEMBER`, or `COLLABORATOR`. The repo is public, so before this anyone could start the job and reach `id-token: write` and the OAuth token. claude-code-action also checks for write access, but only after the job has started. The `issue_comment` trigger is marked as an accepted zizmor `dangerous-triggers` finding, with that guard as the reason.
  - `persist-credentials: false` on the checkouts in `claude.yml` and both CLI release workflows, so the job token isn't left in `.git/config` (zizmor `artipacked`). The release steps authenticate through `GH_TOKEN`, and the org claude-review reusable already runs claude-code-action this way.
- **Every GitHub Actions `uses:` ref is pinned to a full commit SHA** (CI only, no plugin version bump).
  - The four callers of the `PSD401/.github` reusable workflows (psd-ci, security-scan, claude-code-review, openwiki-update) moved from `@main` to `@1aa5f5351a78b15f5c71668037f5d35b9613ae41` (`PSD401/.github` main on 2026-10-21). The `@main is deliberate … zizmor: ignore[unpinned-uses]` comments are gone. This closes CodeQL `actions/unpinned-tag` #98–#101.
  - `actions/checkout@v7` → `@3d3c42e…` (v7.0.1) and `actions/setup-go@v7` → `@b7ad1da…` (v7.0.0) in `claude.yml` and both CLI release workflows. CodeQL didn't flag these because GitHub-owned actions count as trusted, but a tag can still be moved.
  - New `ci/check-workflow-pins.js` with 7 bun tests, run in psd-ci's `test-command`. It fails on any `uses:` that isn't a 40-character lowercase commit SHA (`./` local refs are exempt; `docker://` refs need an `@sha256:` digest) and names each `file:line`.
  - psd-dev-standards standards/06 now requires this for every repo (psd401/psd-dev-standards#128). `PSD401/.github` cuts `vX.Y.Z` release tags (psd401/.github#30), and `1aa5f53` is `v1.0.0`. The four org pins now carry a `# v1.0.0` comment in place of `# PSD401/.github main @ 2026-10-21`, so Dependabot (`github-actions`, already configured) bumps the SHA and the comment together when a newer release is cut.

### Fixed
- **Both Go CLIs build again** (shipped in the `v1.0.3` binaries).
  - **What broke:** the `enetx` GitHub account, which published `surf` (the Chrome-impersonating HTTP client both CLIs use) and its dependencies, returns 404 (read 2026-12-01). The Go module proxy still serves the versions it had cached, but not `github.com/enetx/http3` v1.0.7, which `surf` v1.0.199 requires. With an empty module cache `go build`, `go vet` and `go test` failed in `parentsquare/cli` and `class-intercom/cli`, so `psd-ci` failed on every pull request from 2026-11-30.
  - **`github.com/enetx/surf` v1.0.199 → v1.0.256** in both CLIs, with `github.com/enetx/http` v1.0.28 → v1.0.49. From v1.0.205 `surf` no longer requires `http2`, `http3` or `iter`; it requires `enetx/quic-go` v1.0.40 and `enetx/utls` v1.0.10 instead. Every version in the new graph is served by proxy.golang.org (checked 2026-12-01). `go mod tidy` moved the other indirect versions it selects (`golang.org/x/crypto` v0.52.0 → v0.59.0, `x/net`, `x/sys`, `x/text`, `brotli`, `klauspost/compress`, `socks5`).
  - **Go 1.26 → 1.27** (`go 1.27`, `toolchain go1.27.4` in both `go.mod`): every `surf` release from v1.0.205 requires it. Both CLI release workflows build with `go-version: 1.27.x`, and the build-from-source fallback message in both `ensure-binary.sh` scripts says Go 1.27.4+.
  - **Verified** with an empty module cache and `GOPROXY=https://proxy.golang.org` only: `gofmt -l` empty, `go vet`, `go test ./...` (6 packages each), `go mod verify`, and the three release cross-builds (darwin/arm64, linux/amd64, windows/amd64, `CGO_ENABLED=0`) for both CLIs.
  - **Not verified:** live requests to ParentSquare or Class Intercom with the new `surf`. The release workflows run when the `v1.0.3` tags are pushed.
  - **Still true:** `surf` and the other `enetx` modules have no upstream repository. Builds depend on the proxy keeping its copies; `go.sum` pins what is fetched.

### Added
- **Cloud routines for triage, lfg, and pr-fix** (no plugin version bump — routines are infrastructure, not part of `/plugin install` distribution):
  - **`routines/triage`** — autonomous FreshService → GitHub triage. Runs once a day (cron `0 10 * * *`). Polls software-dev workspace (ID 13), filters by `[claude-routine-triaged]` private-note marker, classifies tickets to `psd401/aistudio` / `psd401/psd-workflow-automation` / `psd401/psd-claude-plugins`, runs full Phase 1.5 diagnosis fan-out (`repo-research-analyst` + `git-history-analyzer` + `bug-reproduction-validator`), files an issue, posts private note (with diagnosis brief) + public reply to FreshService. Per-fire cap of 5 tickets.
  - **`routines/lfg`** — autonomous end-to-end implementation for issues labeled `lfg-ready`. Runs every 6 hours at `:41` (cron `41 */6 * * *`). Label state machine: `lfg-ready` → `lfg-in-progress` → `lfg-pr-open` / `lfg-blocked`. Branches `claude/lfg-issue-<N>-<slug>` from `dev` (PSD convention), runs research + implement + test + validate + security-audit, opens PR targeting `dev`. One issue per fire. Honors `lfg-skip` opt-out label.
  - **`routines/pr-fix`** — autonomous PR review-feedback handler for open PRs across the three target repos. Runs every 3 hours at `:30` (cron `30 */3 * * *`), staggered from lfg by minute. Uses the same `<!-- review-pr:round:N:timestamp:T:sha:S -->` marker convention as the `/review-pr` skill so interactive and routine runs interleave without re-processing comments. Detects "no actionable info" situations (only discussion/already-addressed/stylistic comments + no failing CI) and tags `pr-fix-stuck` to stop re-checking. Marks `pr-fix-done` when fully clean. Honors `pr-fix-skip` opt-out.
  - **`routines/shared/bootstrap.sh`** — in-session bootstrap invoked as Step 1 of every routine prompt. Locates the already-cloned `psd-claude-plugins`, copies all plugin agents into `$HOME/.claude/agents/` and skills into `$HOME/.claude/skills/`. Bypasses cloud-env setup-script caching by running in-session every fire, writing to the session user's own HOME — no user/HOME mismatch.
  - **`routines/shared/env-setup.sh`** — cloud env setup script for the shared `psd-automation` environment. Installs `gh` CLI from the official `cli.github.com` apt repo (stable tools belong in cached setup; agents do not).
  - **GitHub label taxonomy** documented per routine and pre-created across all three target repos: `triaged-from-freshservice`; `lfg-ready` / `lfg-in-progress` / `lfg-pr-open` / `lfg-blocked` / `lfg-skip`; `pr-fix-stuck` / `pr-fix-done` / `pr-fix-skip`. Designed for mobile-tap workflows from GitHub's app.
  - **Pattern 1 validation pilot** at `routine-pilots/agent-discovery-check/` (since removed after validation) — confirmed via pilot fires that project-scope `.claude/agents/*.md` AND user-scope `~/.claude/agents/*.md` written by setup are auto-discovered at routine session start, and the env setup script re-runs on every fire with a fresh HOME.

## [2.37.1] - 2026-10-21

### Security
Fixes for the open code-scanning alerts that pointed at real problems, plus Dependabot #38 (psd-productivity 3.0.1).
- **`scripts/secrets.py --get`** no longer prints the first and last four characters of the secret. It reports only that the secret is set, because CLI output lands in terminals and agent transcripts.
- **`n8n-manager/scripts/deploy_workflow.js`** runs the validator through `execFileSync` with an argv array instead of a shell command, so workflow JSON is never parsed as shell syntax.
- **`scripts/test_pipeline.js`** writes the n8n validation file into a private `mkdtempSync` directory instead of a predictable name in shared `/tmp`.
- **`board-policy-formatter/scripts/batch_format.py`** and **`writer/scripts/extract-blog-samples.js`** match the parsed hostname exactly (or as a subdomain) instead of by substring. Before, `https://evil.example/?docs.google.com` counted as a Google Docs URL, and `medium.com.evil.example` counted as Medium.
- **`writer/scripts/extract-email-samples.js`** strips HTML with Bun's built-in `HTMLRewriter` (a real tokenizer) instead of regexes: `<script>`, `<style>`, and `<head>` are dropped with their content, other tags are unwrapped, stray `<`/`>` from malformed markup are removed, and entities are decoded once with `&amp;` last.
- **`legislative-tracker/scripts/get_committees.js`** decodes `&amp;` last, so `&amp;lt;` becomes `&lt;` instead of `<`.
- **`html-artifact/assets/chart-snippets.html`** passes every data-derived string, element text and `aria-label` attributes alike, through an `esc()` helper before it reaches `innerHTML`. A label such as `<img onerror=...>` now renders as text, checked in a browser.
- **parentsquare and class-intercom CLIs** (`internal/mcp/tools.go`): the map size hint drops its `+6` headroom (CodeQL `go/allocation-size-overflow`). The parentsquare CLI also gets `klauspost/compress` 1.18.7 (Dependabot #38), the same bump #112 made for class-intercom. Both are vendored Printing Press output, patched locally.

## [2.37.0] - 2026-10-21

### Removed
- **`extended-thinking: true` frontmatter dropped from every skill and agent** (psd-coding-system 3.8.11, psd-productivity 3.0.0; #113, replaces #109) (66 files across psd-coding-system and psd-productivity). Claude Code does not recognize the key, so it never did anything; on the one enabled agent file (`psd-productivity/agents/enrollment-validator.md`) it produced a startup warning (`has a frontmatter key Claude Code does not recognize or apply: "extended-thinking"`). Thinking depth is already controlled by the `effort:` key each file carries.
  - `CLAUDE.md` Model Selection Strategy no longer lists the key as a convention.
  - `agent-native-reviewer` no longer recommends it in its agent checklist; its skill checklist lists `effort` as the optional field instead.
  - `skill-creator/scripts/quick_validate.py` allows `effort` in place of `extended-thinking` and adds `paths`, so the repo's standard `effort:` and `paths:` keys no longer fail validation.
  - The provenance note in `hallmark/SKILL.md` is left as written (historical record of the upstream rewrite).
- **psd-productivity 3.0.0 (breaking): `docx`, `pdf`, `pptx`, `xlsx`, and `skill-creator` skills removed** (#114, replaces #110). Use the built-in `anthropic-skills:docx`/`pdf`/`pptx`/`xlsx`/`skill-creator` instead; anyone without Claude's built-in skills loses these. The PSD brand-integration notes in the old `docx/docx-js.md` are not carried over (`psd-brand-guidelines/brand-config.json` stays). (38 → 33 skills). These are copies of skills Claude now ships built in (`anthropic-skills:docx`, `:pdf`, `:pptx`, `:xlsx`, `:skill-creator`). With the plugin enabled, every session listed each skill twice with near-identical descriptions — noise that contributes to the skill listing exceeding Claude Code's 30,000-character budget (descriptions get truncated) and left Claude choosing between two versions of the same skill. The built-in versions are maintained by Anthropic and stay current; these copies were not.
  - No other skill in the repo loads files from the removed folders. `presentation-master` refers to "the pptx skill" by name only, which the built-in `pptx` skill satisfies.
  - The `pptx` folder also carried leftover working files (sample PNGs, conversion logs, one-off scripts) that are removed with it.
  - `pdf/scripts/check_bounding_boxes_test.py` is removed along with the script it tests. CI never ran it (`psd-ci.yml` runs only the parentsquare and class-intercom Go tests, `psd-atrium` bun tests, and `test_brand.py`), so CI coverage is unchanged.
  - Skill counts updated in `README.md`, `CLAUDE.md`, `plugins/psd-productivity/README.md`, `plugin.json`, and `marketplace.json`.

## [2.36.0] - 2026-10-20

### Changed
- **psd-productivity** (2.26.0) no longer carries the `n8n-instance` and `documenso` MCP servers. Their proxy scripts exit 1 before any network call when the credentials are missing ("N8N_HOST not set", "DOCUMENSO_API_KEY not set"), so every psd-productivity user without them saw two failed ("Connection closed") servers in every session. The `n8n-docs` server and all 38 skills stay, `/n8n-manager` and `/documenso-manager` included.
- **Upgrade:** if you use either server, `/plugin install n8n` and/or `/plugin install documenso`, then turn it on from the Installed tab of `/plugin`. Your Keychain items keep working. The tools now come from the new plugin, so their names change from `mcp__plugin_psd-productivity_n8n-instance__*` to `mcp__plugin_n8n_n8n-instance__*` and from `mcp__plugin_psd-productivity_documenso__*` to `mcp__plugin_documenso_documenso__*`; update any permission rule that names the old ones.

### Added
- **`n8n` plugin** (1.0.0, `defaultEnabled: false`): the `n8n-instance` MCP server. `n8n-mcp-proxy.sh` moved here unchanged from `psd-productivity/skills/n8n-manager/scripts/`, so it reads `N8N_HOST` and `N8N_MCP_TOKEN` exactly as 2.35.4 did (environment, then the login Keychain, then the legacy `.env`) and keeps the `mcp-remote@0.15.1` pin and the token-out-of-argv header.
- **`documenso` plugin** (1.0.0, `defaultEnabled: false`): the `documenso` MCP server. `documenso-mcp-proxy.sh` moved here unchanged from `psd-productivity/skills/documenso-manager/scripts/`, with the same credential lookup and the `@documenso/sdk-typescript@0.9.1` pin. The accepted risk recorded in 2.35.4 (API key visible in argv) is unchanged.

## [2.35.4] - 2026-10-19

### Security
- **psd-productivity `n8n-instance` MCP proxy** (2.25.3) — the n8n bearer token no longer appears in the process list. `n8n-mcp-proxy.sh` now passes the single-quoted header `Authorization: Bearer ${N8N_MCP_TOKEN}` and exports the variable; `mcp-remote@0.15.1` substitutes `${VAR}` in header values from its own environment. Verified against a local mock MCP endpoint (header received; `ps -axww` shows only the placeholder); not checked against the live n8n instance. Details in #108.
- **Accepted risk — psd-productivity `documenso` MCP proxy: the API key is still visible in argv.** `@documenso/sdk-typescript@0.9.1` (latest on 2026-10-19) only sends a key passed as `--api-key`; `mcp start` sets `apiKey` to `flags["api-key"] ?? ""`, which defeats the SDK's `DOCUMENSO_API_KEY` fallback (confirmed against a local mock API: env-only sent no `Authorization` header). Any local user can read the key with `ps` while the server runs. No code change; the script comment records the limit. Revisit when a newer SDK release reads the key from the environment.

## [2.35.3] - 2026-10-19

### Security
- **psd-productivity `n8n-instance` and `documenso` MCP proxies** (2.25.2) — pin the packages they fetch at start-up. Both scripts loaded an API credential into the environment and then ran an unpinned `npx -y` download, so whatever version the registry served next would start with `N8N_MCP_TOKEN` or `DOCUMENSO_API_KEY` in reach. `n8n-mcp-proxy.sh` now runs `bunx mcp-remote@0.15.1` and `documenso-mcp-proxy.sh` runs `bunx --package @documenso/sdk-typescript@0.9.1 mcp start` (the latest published versions on 2026-10-19), matching the `bunx` + exact-version approach the `n8n-docs` server took in 2.25.1. Checked with an empty Bun cache and placeholder credentials: the Documenso server answered `initialize` (serverInfo `Documenso 0.9.1`) and `tools/list` (89 tools); `mcp-remote 0.15.1`, pointed at a local mock MCP endpoint, sent the bearer header and relayed `initialize` and `tools/list`. Not checked against the live n8n or Documenso instances. Future upgrades are a deliberate one-line edit to each script. Pinning stops silent drift to `latest`; it is not an integrity check, so the pinned artifact itself is still trusted.

## [2.35.2] - 2026-10-19

### Fixed
- **psd-productivity `n8n-docs` MCP server** (2.25.1) — runs `bunx n8n-mcp@2.94.3` instead of `npx -y n8n-mcp`. The unpinned `npx` call downloaded the package each time the server started and could exceed Claude Code's 30-second MCP startup timeout (reported on 2.17.0). Pinning a version and using `bunx` (the repo's standard JS runtime, already required by skills such as `research`) removes the per-start registry resolve; a cold-cache `bunx` start answered `initialize` in under a second. `n8n-instance` and `documenso` already used `${CLAUDE_PLUGIN_ROOT}` paths as of 2.25.0, so no change there.

## [2.35.1] - 2026-10-10

### Fixed
- **psd-coding-system `/bump-version`** (3.8.10) — releases through a PR. `main` requires a pull request, so the skill's direct `git push origin HEAD` was rejected (`GH013`). It now fetches and checks local `main` against `origin/main` before reading versions (a stale clone picked an already-released version for 2.35.0), works on a `chore/bump-<timestamp>` branch from the start (so an aborted run leaves `main` clean), opens a PR, hands the merge to the user, and tags the merge commit on `main` afterward. It also notes that `collab` isn't a version track here: its folder and entry come from the psd-collab-mcp publish.
- **CLAUDE.md Git Workflow** — branch from `main`; there is no `dev` branch, and `main` requires a PR.

## [2.35.0] - 2026-10-09

### Added

- **`collab` 1.0.0 documented as the marketplace's third plugin.** The plugin files and its `marketplace.json` entry landed in "Publish collab 1.0.0" (#99) without any prose, so nothing told a reader it existed or how to turn it on. The root `README.md` gains a `### collab` section covering: what it is (threads between PSD staff members' Claude Code agents, replacing hand-passed `.md` files, with replies summarized back into the session); its surfaces (`/collab` pane for listing, filing, read state, archiving and **Listen here**; `/collab listen` / `/collab unlisten`; the `collab: N waiting` status entry; sender toasts; plain-language requests); its guardrails (every outbound message shown in full in Claude Code's permission prompt and sent only on Yes, inbound messages treated as untrusted data that Claude summarizes and investigates read-only but never acts on unsupervised, per-project thread filing so a session reads only threads filed under its own project or unfiled); and its prerequisites (Claude Code 2.1.287+ — the server refuses older clients — plus a psd401.net account in `tsd-engineering@psd401.net`, and the `/mcp` → **plugin:collab:collab** → **Authenticate** step that install alone does not cover). Overview wording goes from "Two independently installable plugins" to three; Quick Start gains `/plugin install collab` and a note about the sign-in step; the Architecture tree gains `plugins/collab/`.
- **Upstream provenance recorded in `CLAUDE.md`.** A `collab` row in the plugin table (0 skills, 0 agents — it ships hooks and an MCP server, not skills) plus an explicit note that the plugin is **not developed in this repo**: it is published from `psd401/psd-collab-mcp` (the origin is recorded in `plugins/collab/.publish-source`), which also holds the server, so fixes go upstream and are re-published rather than hand-edited under `plugins/collab/`. The marketplace directory tree gains the same entry.
- **Double-install warning.** `psd401/psd-collab-mcp` is also its own marketplace (`psd-collab`), and its README tells people to install from there. Both copies declare an `mcpServers.collab` pointing at the same Lambda URL, so installing from both marketplaces yields two copies of the server and two sets of collab tools. The README now says to pick one marketplace.
- **`collab` versioning recorded as a non-track.** The `/bump-version` ritual's three tracks are unchanged; a note under `CLAUDE.md`'s version-track table explains that `collab`'s version in `plugins/collab/.claude-plugin/plugin.json` and `marketplace.json` is **set by the publish** and never hand-edited — upstream's `plugin.json` deliberately carries no `version` field so auto-update there follows commits, and the publish stamps one. Verified: upstream's `plugin.json` has no `version` key; this marketplace's copy reads `1.0.0`.

### Fixed

- **Read-guard wording in the README made precise.** The first draft said a session "only reads threads filed under the project it runs in (or not yet filed)", which overstates what unfiled means. `plugins/collab/hooks/prompt.ts` instructs Claude to list unfiled threads with their suggested project and **ask before reading them** unless one clearly belongs to this project, and `read_thread` is refused outright for a thread filed only under other projects. The README now says that.
- **The upstream documentation link is labelled private.** `psd401/psd-collab-mcp` is private, so the "Full documentation" link 404s for anyone without repo access; it now says so rather than looking broken.
- **The Claude Code 2.1.287 floor is sourced, not assumed.** Verified against upstream: its `README.md` states "2.1.287 or newer" and its `CLAUDE.md` records that every tool call is refused unless `clientInfo` reports `claude-code` 2.1.287+. The gate is the server's, which is why the README phrases it as the server refusing older clients.

### Unchanged

- No plugin versions bumped: `psd-coding-system` stays 3.8.9, `psd-productivity` stays 2.25.0, `collab` stays 1.0.0. This release is marketplace-level documentation for a plugin that shipped in 2.34.0's wake. Counts re-verified against `find … -name SKILL.md`: 9 / 44 for psd-coding-system, 38 / 1 for psd-productivity.

## [2.34.0] - 2026-10-09

### psd-productivity 2.25.0

- **Added: `/blog-to-site`.** Publishes a blog post on psd401.ai from the author's text (Google Doc link, pasted text or a file) and images. Keeps the author's words exactly as written, proven by a normalised text diff against the source; sets the byline, tag and a description of 160 characters or fewer; crops the header image to the site's 16:9 frame; asks before publishing a photo of an identifiable student. Opens a PR, waits for CI, merges, and confirms the page is live.
- **Changed: `/slides-to-site` rewritten for the redesigned psd401.ai.** The old skill hand-wrote frontmatter without the `type` and `resource` fields the site now requires (its files failed `content:validate`), pushed straight to `main`, and only ran from one machine's checkout path. It now reads the slides, speaker notes and a PDF export of the deck, works out the date, presenters, audience and format, asks only for what the deck does not say, and goes through a branch, PR, CI, merge and a live-page check.
- Both skills find or clone a psd401.ai checkout (`$PSD401_AI_REPO`, the current directory, or a fresh full clone) and follow the playbooks in that repo's `.claude/skills/psd401-publish/` (`presentation.md`, `post.md`, `ship.md`), so the site's rules live next to the site's code. If the agent's environment blocks the merge, the skill stops and gives the exact `gh pr merge` command.
- **Requires the psd401.ai publish playbooks on that repo's `main`.** As of this release they are on its `claude/publish-playbooks` branch, not `main`. Until that lands, both skills stop at step 2 and say so instead of working without the playbook's checks and merge gate.
- Both skills check for student names, identifiable photos, student work and student data before publishing, and ask the person about each one. They clone into a `mktemp -d` directory instead of a predictable `/tmp` path.
- Skill count 37 -> 38, including the two places in the root `README.md` that state it.

## [2.33.4] - 2026-10-09

### psd-productivity 2.24.4

- **`/enrollment` — `machine-setup.md`: the n8n API key must not go through the interactive Keychain prompt.** `security add-generic-password -w` with no value silently truncates at 128 characters (verified: 267 sent, 128 stored), and the key is longer than that. The admin-machine step now uses `read -s KEY && security add-generic-password … -w "$KEY"` and a length check. The webhook token and URL are short enough for the prompt.

## [2.33.3] - 2026-10-08

### psd-productivity 2.24.3

- **Removed: the `docusign-manager` skill.** PSD no longer uses DocuSign (migration to Documenso complete). Also removed: the `SECRETS.docusign` getter and the five `DOCUSIGN_*` names from `scripts/secrets.js`, DocuSign rows in both READMEs, the skill from the `paths:` table in `CLAUDE.md`, and "DocuSign migration/export" from the plugin descriptions. Skill count 38 -> 37. `api_client.js` keeps the generic `fetchAllOffset` helper (no current caller). Historical references to the DocuSign -> Documenso migration in n8n-manager references and the triage routine are unchanged.

## [2.33.2] - 2026-10-08

### psd-productivity 2.24.2

- **`/enrollment` — Consecutive Absence also excludes `P (Present First Five Days)`** (CIO, 2026-10-08). The scan now runs with every attendance code except TDY, TDX, LU, LVE, LBR, OTH and P. Validated at AES on the October window: result header `Code(s): ACT,AES,CUT,EXC,EXDN,EXP,HDE,HMBD,HOS,IHS,ILL,INX,SUS,UNV,UNX,VAC`, same single hit as before. Wording updated in `report-checklist.md`, SKILL.md, `school-config.md`, `p223-process.md` and `findings_doc.py`.

## [2.33.1] - 2026-10-08

### psd-productivity 2.24.1

- **`/enrollment` — Student Schedule Report also becomes a Google Doc.** The 2.33.0 rule uploaded it as a plain `.html` on the assumption it was too large to convert; a 3.4 MB, 509-table page converted with every table intact, so every rendered report now follows the same path (page serializer → `.html` locally → Google Doc in the school's folder). Download path re-validated end to end after allowing multiple automatic downloads for the PowerSchool site in Chrome: blob download, ReportWorks ZIP, 3.4 MB serialized page.

## [2.33.0] - 2026-10-08

### psd-productivity 2.24.0

- **`/enrollment` + `/browser-control` — browser layer replaced.** PowerSchool is now driven through the **Claude in Chrome** extension (`mcp__claude-in-chrome__*`) in the operator's own Chrome: no Brave Nightly, no `--remote-debugging-port=9222`, no `~/.psd-browser-automation` profile, nothing launched by script. The `chrome-devtools` MCP server is removed from `plugin.json` (nothing used it any more); `skills/browser-control/scripts/launch-chrome.sh` stays only because `/writer` and `/research` still reference the Geoffrey CDP profile. Validated live 2026-10-08: school switch, Enrollment Summary datepicker, Consecutive Absence submit + queue poll + result, Student Schedule Report, ReportWorks ZIP download, 41-second `javascript_tool` calls.
- **`/browser-control`** — rewritten for the extension: session workflow (`tabs_context_mcp` first, work in that tab), `javascript_tool` rules learned the hard way (REPL semantics; return small JSON — URL-like results come back as `[BLOCKED: Cookie/query string data]`; one call never spans a navigation; ≤ ~40 s per call), the two download patterns, and the troubleshooting table.
- **`/enrollment` — no print-to-PDF any more.** `scripts/save_pdf.js` (CDP `Page.printToPDF`) is deleted. Rendered report pages are saved by a **page serializer** (`references/report-checklist.md`): in-page JavaScript strips the PowerSchool chrome and hidden elements, inlines a small stylesheet and downloads a self-contained `<SCHOOL>_<Report>_<date>.html`; on upload those become **Google Docs** in the school's Drive folder (Drive previews a raw `.html` as source code). The Student Schedule Report (3–4 MB, one table per student) is uploaded as a plain `.html`. The only PDFs are PowerSchool's own (P223 form page, Class Attendance Audit). Headless Chrome `--print-to-pdf` was tried and hangs under the district's managed Chrome policy, and a separate headless browser was ruled out.
- **`/enrollment` — Consecutive Absence attendance codes.** The report now runs with every attendance code **except the partial-day codes TDY, TDX, LU, LVE, LBR and OTH** (enrollment officer, 2026-10-08: students who attended part of a day were being listed as 20+ days absent). `Param_Att_Codes` is a multi-select whose "ALL CODES" option is one entry; the snippet selects every other option not on the exclusion list and the run verifies the result header's `Code(s):` list. Wording updated in `findings_doc.py` (section 5.4), `school-config.md`, `p223-process.md`.
- **`/enrollment` — Student Schedule Report (secondary).** The PSD Enrollment account received the privilege 2026-10-08; Report 6 in `report-checklist.md` now carries the validated automation (`studschedmatrixprefs.html` form, `UF-…` fields by label, force `target=_self`, readiness poll) instead of a manual path. Phase 2 collects it at the 7 secondary schools from November.
- **`/enrollment` — `references/machine-setup.md` rewritten** for Chrome + the extension: the two Chrome settings that matter (`chrome://settings/downloads` ask-where-to-save off; `chrome://settings/content/automaticDownloads` allowing the PowerSchool host — Chrome otherwise silently drops every scripted download after the first one), site allow prompts, and an explicit note that scheduled/unattended `daily-check` is **not validated** with the extension. Automation still never retries a login.
- `report-checklist.md`: ReportWorks and System-queue polling rewritten as `javascript_tool` snippets that record a baseline job id before submit and return ids only; the P223 ZIP download navigates from inside the script; Class Attendance Audit PDF fetched in-page as a Blob; Section Enrollment Audit URL corrected to `/admin/tech/checkclassdates.html`.

## [2.32.13] - 2026-10-08

### psd-productivity 2.23.4

- **Fixed: the `n8n-instance` and `documenso` MCP servers failed to start ("Connection closed") unless Claude Code was launched from the root of this repo.** `plugin.json` gave each proxy script a path relative to the working directory (`plugins/psd-productivity/skills/...`). Both now use `${CLAUDE_PLUGIN_ROOT}/skills/...`.
- **Fixed: the n8n and Documenso proxies built `http://` URLs from a bare host name.** `mcp-remote` rejects non-HTTPS URLs except for localhost, so `n8n-instance` exited even with the right path. A bare host now gets `https://`, which also keeps the bearer token off the wire in cleartext. A host stored with an explicit scheme is used as is.
- **Changed: the Documenso proxy reads `DOCUMENSO_HOST` and `DOCUMENSO_API_KEY` from the macOS login Keychain** (service = variable name, account = `$USER`) before falling back to the legacy Geoffrey `.env`, matching the n8n proxy.

## [2.32.12] - 2026-10-01

### psd-productivity 2.23.3

- `/enrollment`: the run now records each school's Consecutive Absence hits in `_district/consec_abs.json` (student number, grade, first/last date, days). `district_checks.py` warns per school when a student absent 20+ consecutive school days through the count date is still in the P223 headcount (WAC 392-121-108); `findings_doc.py` adds section 5.4, a building follow-up item and a next-steps row for them.
- `/enrollment`: Running Start from October on. `eds_txt.py` fills fields 163-167 the way PowerSchool's own state file does (headcount by Student Type RunningStart*, RS-only = college-only types, capped RS FTE over those students) instead of counting students with RS FTE, so missing overrides surface in the checks rather than shrinking the file. `district_checks.py` fails when RS students have no RS FTE override and warns when RS FTE sits on a non-RS student.
- `/enrollment`: the "PowerSchool zeroes Running Start" note is corrected to September only, which is correct by rule; from October PowerSchool fills the RS fields.

## [2.32.11] - 2026-09-24

Sync of the repo's routine prompts and cadence documentation with the three live cloud routines. Documentation/infrastructure only — no plugin skill or agent changed, so both plugin versions stay put.

### Changed

- **`routines/lfg/routine-prompt.md`** — backported from the live `psd-lfg` routine, which was hand-edited on claude.ai on 2026-07-25. The `## ANTI-DEFERRAL MANDATE` heading and its shouty body are now `## No deferral` with the same rules stated once in plain prose: a review-agent finding, a failing test, or a warning gets fixed in the run rather than deferred to a TODO or a follow-up GitHub issue, and `lfg-blocked` with an explanation remains the only acceptable exit without a PR. Separately, the Phase-8 handoff note now says the `pr-fix` routine runs "every ~3h" instead of "every ~4h", matching pr-fix's actual cron.
- **`routines/pr-fix/routine-prompt.md`** — backported from the live `psd-pr-fix` routine (same 2026-07-25 hand-edit): opening line now reads "running autonomously every ~3 hours" instead of "~4 hours".
- **`routines/triage/routine-prompt.md`** — opening line now reads "running autonomously once a day" instead of "on a 12-hour schedule". The live routine's cron is `0 10 * * *`; the prompt had never been updated after the schedule changed.
- **Cadence documentation synced to the live cron expressions** across `routines/README.md`, `routines/triage/README.md`, `routines/lfg/README.md`, `routines/pr-fix/README.md`, and `docs/routines/GETTING-STARTED.md`:

  | Routine | Documented before | Live cron (now documented) |
  |---------|-------------------|----------------------------|
  | triage | every 12h (`0 6,18 * * *`) | daily — `0 10 * * *` |
  | lfg | every 6h (`0 */6 * * *`) | every 6h at :41 — `41 */6 * * *` |
  | pr-fix | every 4h (`30 */4 * * *`) | every 3h at :30 — `30 */3 * * *` |

  The pr-fix README's stagger note was rewritten accordingly: the two routines no longer stagger by interval (6h vs 4h) but by minute (`:41` vs `:30`), so they never start in the same minute. The triage README's "Before enabling the 12-hour schedule" first-run heading now says "daily schedule", and the pr-fix README's daily-workflow line now promises pickup "within 3 hours".

- **Live routine model upgrade — recorded here, not a repo change.** The `psd-lfg` and `psd-pr-fix` routines were switched on claude.ai from `claude-opus-5` to `claude-opus-5-5`. That is routine configuration held in the cloud console, not a file in this repo, so nothing in `routines/` encodes it; this entry is the only record. `psd-triage`'s model was not part of this change.

### Fixed

- **`CHANGELOG.md` `[Unreleased]` routines entry** — its triage, lfg, and pr-fix schedule lines now state the live crons above instead of the original `0 6,18 * * *` / `0 */6 * * *` / `30 */4 * * *`, so the two sections no longer contradict each other.
- **Repo/live routine-prompt drift** — all three live routine prompts were re-pasted from the repo after these edits and verified byte-identical to `routines/{triage,lfg,pr-fix}/routine-prompt.md`. The drift had two sources: hand-edits made in the claude.ai console that were never backported (lfg, pr-fix), and cadence text in the repo that went stale when the schedules were changed in the console (all three). Repo and live are now the same text.

Versions: **marketplace 2.32.10 → 2.32.11**, **psd-coding-system unchanged at 3.8.9**, **psd-productivity unchanged at 2.23.2**.

## [2.32.10] - 2026-09-24

Orphan cleanup follow-up to the v2.32.9 infrastructure scrub.

### Removed

- **`plugins/psd-coding-system/.freshservice.env.example`** — deleted. The file was the credential-setup template for the `/triage` skill, which was removed in v3.0.0 when triage intake moved to the cloud routine. Nothing in the repo reads it: no skill, agent, script, or hook references `.freshservice.env.example` or the `~/.claude/freshservice.env` file it told operators to create. Its last edit (v2.32.9) only genericized an example domain in a comment, which confirmed it was dead weight rather than retiring it. The `.gitignore` entries for `*.freshservice.env`, `plugins/psd-coding-system/.freshservice.env`, and `.freshservice.env` stay in place as a guard against a real credential file ever being committed. Freshservice credentials for the live `/freshservice-manager` skill are unaffected — they come from `FRESHSERVICE_DOMAIN` / `FRESHSERVICE_API_KEY` via `plugins/psd-productivity/scripts/secrets.js`, which this deletion does not touch.

Versions: **marketplace 2.32.9 → 2.32.10**, **psd-coding-system 3.8.8 → 3.8.9**, **psd-productivity unchanged at 2.23.2**.

## [2.32.9] - 2026-09-24

Internal-infrastructure scrub. This repo is public; skills, references, scripts, and routine docs had accumulated PSD-specific hostnames, a private LAN IP, a Freshservice tenant/workspace/agent ID, and staff names in worked examples. Every one of those is now an env var, a Keychain lookup, or a `<placeholder>`. No skill logic changed except where a literal had to become a lookup (three cases, listed below).

### Changed

- **`/browser-control`** — the visible-launch start URL no longer hardcodes the PowerSchool host. `launch-chrome.sh` resolves `POWERSCHOOL_HOST` from the env, then the login Keychain; with neither set it opens Brave's default page instead of a dead URL. `PSD_BROWSER_START_URL` still overrides both. SKILL.md documents the resolution order.
- **`/enrollment`** — the n8n notification webhook URL is now `ENROLLMENT_NOTIFY_URL` (env → Keychain → `https://$N8N_HOST/webhook/enrollment-notify` on admin machines) rather than a literal in two `curl` blocks. `references/machine-setup.md` adds the `ENROLLMENT_NOTIFY_URL` and `POWERSCHOOL_HOST` Keychain entries to the operator-machine setup and renumbers the debug-browser steps.
- **`/freshservice-manager`** — `get_workspaces.js` now calls `GET /workspaces?per_page=100` instead of fanning out over a hardcoded list of ten tenant-specific workspace IDs; it returns whatever workspaces the API key can see. SKILL.md drops the workspace-ID table and the named Team Context roster, pointing at `bun get_workspaces.js` instead, and the domain is sourced from `FRESHSERVICE_DOMAIN` via `scripts/secrets.js`. Example ticket/agent IDs and email addresses in the worked examples are now placeholders.
- **`/documenso-manager`, `/n8n-manager`** — reference docs and example `curl`/node payloads use `$DOCUMENSO_HOST`, `<your-documenso-host>`, `<your-n8n-host>`, and `<your-domain>.freshservice.com` in place of the real hosts. `trigger_workflow.js` usage examples no longer print the internal LAN address.
- **`scripts/secrets.js`** — the `ATRIUM_HOST` comment no longer names the dev host.
- **`routines/triage`** — the Software Development workspace ID moves from a hardcoded `13` in the routine prompt to a required `FRESHSERVICE_WORKSPACE_ID` env var. The prompt's Step 1 preflight now fails fast when it is unset, the ticket fetch and the workspace-scoping safety check both read it, and `routines/README.md`, `routines/shared/env-setup.sh`, `routines/triage/README.md`, and `docs/routines/GETTING-STARTED.md` document it as a third required variable.
- **`psd-coding-system/.freshservice.env.example`** — the example domain in a comment is now `example-org`. Comment-only; the file is not referenced by any skill, agent, script, or hook.

Historical CHANGELOG entries are left at their original values per this repo's standing precedent — the `[Unreleased]` routines entry still records "workspace (ID 13)" as the shape that shipped at the time.

Versions: **marketplace 2.32.8 → 2.32.9**, **psd-coding-system 3.8.7 → 3.8.8**, **psd-productivity 2.23.1 → 2.23.2**.

## [2.32.8] - 2026-09-23

### psd-productivity 2.23.1

- `/enrollment`: building contacts get **Content manager** (`fileOrganizer`) on their school's run folder instead of commenter, so office managers and registrars can rename files to note what they reviewed (business-office request). `drive_layout.py --share` defaults to that role, upgrades an existing lower direct grant in place, and takes `--share-role` to override.
- `/enrollment`: `split_p223.py` also writes `_district/P223_District_Audit_<date>.csv`, one district-wide audit CSV that matches the EDS file (elementary rows from the 1-day run, secondary rows from the 5-day run), uploaded to the District folder with the rest.

## [2.32.7] - 2026-09-22

### Changed
- **`/bump-version` Phase 6 — the two illustrative examples now match reality**, completing the work v2.32.6 started. Documentation-only. Exactly one content file changed — `plugins/psd-coding-system/skills/bump-version/SKILL.md`; the other six paths in this release commit are version and changelog locations. No skill logic, grep pattern, agent, hook, script, or manifest content changed.
  - **Category 3 ("genuinely unrelated") gained a concrete example.** v2.32.6 defined the three-way classification but left category 3 as the bare abstraction "a count of something that is not skills or agents" — no anchor for the one category the phase says is safe to skip, which is precisely the category where a wrong judgment hides a defect. It now carries a real hit from this repo's own grep output: `- **claude-sonnet-5**: Default for agents and lightweight coding tasks`, which matches only because of the `5` in the model ID. The line also names the recurring shapes that land here — version numbers, model IDs, and the `v2.1.x` adoption column of CLAUDE.md's feature table.
  - **Category 2's illustration no longer quotes a stale number.** It cited `` `paths:` … 5 skills `` — the pre-v2.32.6 wrong value that v2.32.6 itself corrected in CLAUDE.md — so the example read as though the feature-adoption table still claimed 5. Now `` `paths:` … 10 skills ``. Both illustrative figures in that paragraph ("Enabled on 6 key agents", "`paths:` … 10 skills") agree with the tree as of this release.

**Deliberately unchanged — the three `"5 key agents"` occurrences that remain in this CHANGELOG**, one each in the `[2.32.3]`, `[2.32.5]`, and `[2.32.6]` entries. (Referenced by entry rather than by line number, because line numbers move every release.) The `[2.32.3]` occurrence accurately records the guidance that release actually shipped; the `[2.32.5]` occurrence accurately records that release's decision to defer the fix; the `[2.32.6]` occurrence accurately describes the fix in past tense. Two reasons for leaving them: this repo has twice-stated precedent that historical CHANGELOG entries are point-in-time records left at their original values (see the `memory: project` note in `[2.32.5]` and the "Out of scope, deliberately untouched: historical CHANGELOG entries" line in the model-ID sweep), and the three together form a self-documenting correction chain — claim → flagged-and-deferred → fixed. Rewriting the `[2.32.3]` occurrence would break that chain by making v2.32.6 appear to fix something that entry never claimed.

**CLAUDE.md is untouched in this release.** Its `paths:` row (10 skills, full sorted list) and `keep-coding-instructions:` row (11, `runtime-verifier` included) were corrected in v2.32.6 and re-verified against frontmatter here as still accurate.

**Verified counts at this release:** 9 coding skills · 44 coding agents · 38 productivity skills, agreeing across `CLAUDE.md`, the root `README.md`, and `plugins/psd-coding-system/README.md`; the psd-coding-system README command table carries 9 `/skill` rows. Scope counts recounted from frontmatter: `memory: project` = 6, `paths:` = 10, `keep-coding-instructions:` = 11, `effort: xhigh` = 3, `initialPrompt:` = 4, `mcpServers:` = 3 — all matching what CLAUDE.md states.

Versions: **marketplace 2.32.6 → 2.32.7**, **psd-coding-system 3.8.6 → 3.8.7**, **psd-productivity 2.23.0 (unchanged)**.

## [2.32.6] - 2026-09-22

### Changed
- **`/bump-version` Phase 6 — skip guidance replaced with a three-category classification.** The phase previously told operators the count grep "deliberately over-matches" and named `"5 key agents"` and "the feature-adoption table" as examples of unrelated prose to eyeball past. That instruction was wrong, and it was load-bearing: `"5 key agents"` was a real stale count for several releases (fixed in v2.32.5), and two further rows of that same table were stale for the same reason. The guidance was not describing noise — it was concealing defects the grep had already surfaced.
  - Every returned line is now classified as exactly one of three things, and only the third may be passed over: **(1) a total** — skills or agents in a plugin, checked against the three recounted numbers; **(2) a scope count** — how many skills or agents adopted a feature, equally checkable from frontmatter and drifting just as often; **(3) genuinely unrelated** — a count of something that is not skills or agents.
  - Category 2 ships with runnable recount commands for `memory: project`, `paths:`, `keep-coding-instructions:`, and `effort: xhigh`, plus an explicit statement that **CLAUDE.md's feature-adoption table is nothing but scope counts**, and that the named lists beside each number go stale independently of the number itself.
  - Adds a **"Do not treat category 2 as noise"** paragraph naming the exact past failure, so the rationale travels with the rule rather than being rediscovered.
  - The skip list is narrowed from an open-ended "eyeball them" to the **single verified case**: the root `README.md`'s "Meta & Validation (6 agents)" combined heading (meta 1 + validation 5), confirmed against the category dirs.

### Fixed
- **`CLAUDE.md` feature-adoption table — two stale `Scope` rows**, both of which the old Phase 6 guidance had been instructing operators to skip. Documentation-only; no skill, agent, hook, script, or manifest content changed.
  - **`paths:` file access scoping** — said "5 skills | enrollment, pdf-builder, documenso, docusign, n8n" against an actual **10**. Now "10 skills" with the full sorted list: `board-policy-formatter`, `class-intercom`, `documenso-manager`, `docusign-manager`, `enrollment`, `html-artifact`, `n8n-manager`, `parentsquare`, `pdf-builder`, `psd-atrium`. Note the three names in the old list were also abbreviated forms that do not match the skill directories (`documenso` → `documenso-manager`, `docusign` → `docusign-manager`, `n8n` → `n8n-manager`) — the named list had drifted separately from the number.
  - **`keep-coding-instructions:`** — said "10 skills/agents | 7 skills + work-researcher, learning-writer, test-specialist" against an actual **11**. Now "11 skills/agents | 7 skills + learning-writer, runtime-verifier, test-specialist, work-researcher". `runtime-verifier` carried the field but was absent from both the count and the named list.

**Every other row of that table was recounted under the new rule and is accurate — no other row changed.** `initialPrompt:` 4 agents (`learning-writer`, `meta-reviewer`, `work-researcher`, `work-validator`); `effort: xhigh` 3 (`plan`, `evolve`, `meta-reviewer`); `mcpServers` 3 (`best-practices-researcher`, `framework-docs-researcher`, `repo-research-analyst`); `disallowed-tools` "all 15 read-only agents" — exactly 15 agents carry a `tools:` allowlist with no Edit/Write/Bash (5 research + 10 review). `memory: project` 6 was corrected in v2.32.5 and re-verified here.

**Verified counts at this release:** 9 coding skills · 44 coding agents · 38 productivity skills, agreeing across `CLAUDE.md`, the root `README.md`, and `plugins/psd-coding-system/README.md`. The psd-coding-system README command table carries 9 `/skill` rows; the agent category dirs sum to 44 (review 15 · domain 7 · research 6 · validation 5 · quality 4 · workflow 4 · external 2 · meta 1); the root README's productivity category table sums to 38.

## [2.32.5] - 2026-09-22

### Fixed
- **`CLAUDE.md` `memory: project` agent count** — the Model Selection Strategy bullet list said "Enabled on **5** key agents" against an actual **6**. Documentation-only; no skill, agent, hook, script, or manifest content changed.
  - **The file contradicted itself.** Two other lines in the same document already stated the correct figure and named the agents — the Agents section ("six agents carry `memory: project` ... runtime-verifier, test-specialist, learnings-researcher, work-researcher, learning-writer, meta-reviewer") and the Memory-Based Learning System section ("Six agents carry `memory: project`"). Line 228 was the outlier, so it was the line that moved.
  - **Ground truth re-verified from frontmatter, not from prose:** `grep -rl "^memory: project" plugins/*/agents` returns exactly 6 files — `agents/quality/runtime-verifier.md`, `agents/quality/test-specialist.md`, `agents/research/learnings-researcher.md`, `agents/workflow/work-researcher.md`, `agents/workflow/learning-writer.md`, `agents/meta/meta-reviewer.md`. The count most likely went stale when runtime-verifier gained `memory: project` without the bullet following.
  - **Surfaced by the Phase 6 count grep added in v2.32.3** — the second real defect that phase has caught, after the root README's "7 user-invocable skills" in v2.32.3. Notably, this one was hiding *inside the noise the phase told readers to skip*: both `skills/bump-version/SKILL.md` and the v2.32.3 CHANGELOG entry cite `"5 key agents"` by name as an example of unrelated prose the pattern over-matches. The over-match was a real hit. Those two references are now themselves inaccurate and are left for a follow-up rather than widened into this release.

**Verified counts at this release:** 9 coding skills · 44 coding agents · 38 productivity skills, agreeing across `CLAUDE.md`, the root `README.md`, and `plugins/psd-coding-system/README.md`; the psd-coding-system README command table carries 9 `/skill` rows. No other document states a `memory: project` count (the historical v2.1.x CHANGELOG entry is a point-in-time record and is left alone). `CLAUDE.md`'s "all 15 read-only agents already have allowlists" was re-checked and is accurate — 5 research + 10 review agents carry `Read, Grep, Glob`-only allowlists.

## [2.32.4] - 2026-09-22

### Fixed
- **`/bump-version` Phase 6 comment accuracy** — the v2.32.3 release shipped an in-line comment in `skills/bump-version/SKILL.md` claiming ugrep "does not honor `\b` in `-E` mode." That is overstated and would mislead a future editor into removing working `\b` patterns elsewhere in the repo. The comment now states the precise, reproduced condition and the measured miss rate. **The grep pattern itself is unchanged and was already correct — no behavior change in this release.**
  - **The actual condition.** ugrep 7.8.4's non-backtracking ERE engine fails to match only when a `\b` sits immediately on *both* sides of a bounded repeat. Reproduced against the line `consolidates 21 skills down to 6`:

    | Pattern | `-E` | `-P` |
    |---|---|---|
    | `\b[0-9]+\b[^.]{0,30}\bskills\b` | **0** | 1 |
    | `\b[0-9]+[^.]{0,30}\bskills\b` (left `\b` dropped) | 1 | — |
    | `\b[0-9]+\b[^.]{0,30}skills\b` (right `\b` dropped) | 1 | — |

    Dropping *either* flanking `\b` restores the match, and PCRE (`-P`) matches in all cases. A plain `\b(word|word)\b` alternation with no repeat is unaffected.
  - **Corrected miss rate.** The earlier claim that the `\b` form "matched 0 of the 3 real stale counts" was wrong. Re-measured against the three actual stale lines Phase 6 exists to catch — the psd-coding-system README's "consolidates 21 skills down to 6" and "Eight skills, each with a clear lane", and the root README tree's "7 user-invocable skills" — the `\b` form catches **1 of 3** (only the literal "Eight", which contains no repeat) and the shipped explicit-boundary form catches **3 of 3**. The comment now says 1 of 3. The conclusion holds; only the magnitude was overstated.

### Changed
- **Fleet audit of every `\b` in skills and agents** — recorded here so the question is not re-opened. No other code is affected:
  - `plugins/psd-productivity/skills/tech-writing/SKILL.md:215` — `\b(alternation)\b` with no bounded repeat; tested working under ugrep 7.8.4.
  - `plugins/psd-coding-system/agents/validation/breaking-change-validator.md` — runs through the `Grep` tool and `rg` (ripgrep 14.1.1, Rust regex engine), not ugrep; unaffected.
  - `parentsquare` and `class-intercom` `cli/README.md` hits are Windows paths (`PrintingPress\bin`), not regex.

**No functional change.** Documentation and comment accuracy only; the Phase 6 detection grep, all skills, agents, hooks, scripts, and manifests are byte-identical to v2.32.3 apart from version strings.

## [2.32.3] - 2026-09-22

### Changed
- **`/bump-version` Phase 6** — widened from "recount coding skills/agents, reconcile against `CLAUDE.md`" to reconciling every doc that asserts a count. Three docs state counts and drift independently (`CLAUDE.md`, root `README.md`, `plugins/psd-coding-system/README.md`); checking only one is what let two stale claims survive several releases. The phase now also counts psd-productivity skills, and adds three checks:
  - A detection grep over all three docs that matches **spelled-out** numbers as well as digits — `six|seven|eight|nine|ten|eleven|twelve`. "Eight skills" is the exact form that survived three releases, so the word alternatives are load-bearing, not decoration. The pattern deliberately over-matches (unrelated prose like "5 key agents" and the feature-adoption table appear); a few extra lines to eyeball costs less than a missed stale count.
  - **The pattern must not use `\b`.** This environment's `grep` is ugrep 7.8.4, which does not honor `\b` in `-E` mode — the original pattern used `\b` and silently matched nothing. The in-line comment forbidding it is a correctness guard, not a style note.
  - Two structural checks the grep cannot make: the psd-coding-system README's command table must have exactly one `| /skill |` row per skill, and the root README's directory tree carries hand-written counts inside `#` comments that no generator maintains.
  - Documents `Meta & Validation (6 agents)` in the root README as a **deliberate combined heading** (meta 1 + validation 5), not drift — so future runs stop re-investigating it.

### Fixed
- **Root `README.md` directory tree** — the `skills/` comment claimed "7 user-invocable skills" against an actual **9**. Found by the new Phase 6 check while testing it, which is the first evidence the widened phase catches what the narrow one missed. The sibling `agents/ # 44 specialized agents` line was already correct.

**Verified counts at this release:** 9 coding skills · 44 coding agents · 38 productivity skills, agreeing across all three docs. `CLAUDE.md`'s "7 skills" in the `keep-coding-instructions:` adoption row is a feature-scope count, not a total, and is intentionally left alone.

## [2.32.2] - 2026-09-22

### Fixed
- **psd-coding-system README** — corrected two stale skill-count claims that had drifted since `/psd-sign` (v3.4.0), `/chad-review` (v3.6.0), and `/hallmark` (v3.7.0) were added without the surrounding prose following:
  - The "What Is This?" paragraph said the v3.0.0 overhaul consolidates 21 skills down to **6** with no indication the plugin ships **9** today. It now carries a parenthetical naming the three skills added since, while keeping the original "consolidates / replaces / makes" parallel phrasing intact.
  - The Workflow Commands intro said "Eight skills, each with a clear lane" while the command table directly beneath it already listed all nine rows including `/hallmark`. Now reads "Nine skills".
- No skill, agent, hook, script, or manifest content changed — this release is documentation-only. The `9 skills + 44 specialized agents` line in the same README and every count claim in the root README and `CLAUDE.md` were already accurate and were left untouched; all were re-verified against the tree at 9 coding skills / 44 coding agents (review 15, domain 7, research 6, validation 5, quality 4, workflow 4, external 2, meta 1) / 38 productivity skills.

## [2.32.1] - 2026-09-22

### Changed

- **`/bump-version` — the release ritual no longer tags before it verifies.** The old Phase 7 ran commit, `claude plugin validate`, `git tag`, and two pushes as a single block, so any error found in the CHANGELOG prose or the commit subject *after* tagging could only be corrected by a follow-up commit that lands after the tag. The tag then permanently points at the version carrying the wrong text. This is not hypothetical — it happened on v2.32.0 and required force-retagging an already-pushed ref. The phase is now split into four:
  - **Phase 7 — commit only.** Explicitly no tag, no push, with a stated reason: the commit must stay amendable, which it is only before a push.
  - **Phase 8 — verification gate (new).** Must pass before anything is tagged. Recount every number asserted in the CHANGELOG entry and the commit subject against the real diff, cross-check all three version tracks against each other (`marketplace.json` metadata + both plugin entries, both `plugin.json` files, `CLAUDE.md`), and run `claude plugin validate .`. The file list comes from `git show --name-only`, and the phase says in-line **never `--stat`** — `--stat` elides long paths to `.../skills/<name>/SKILL.md`, so any count grepped out of stat output silently undercounts. On failure the instruction is `git commit --amend`, never a follow-up commit.
  - **Phase 9 — tag and push**, reachable only after the gate passes, and followed by a `git ls-remote --tags origin` check that the dereferenced tag ref actually points at the bump commit. If it does not, stop and ask rather than force-retagging a published ref.
  - **Phase 10 — summary**, now reporting the commit SHA the tag resolved to and the gate's pass state alongside the version table.
- The `claude plugin tag` warning (per-plugin `{name}--v{version}` tags don't match this repo's marketplace-wide `vX.Y.Z` convention) moved with the tagging step into Phase 9.

Versions: **psd-coding-system 3.8.0 → 3.8.1**, **psd-productivity 2.23.0 (unchanged)**, **marketplace 2.32.0 → 2.32.1**.

## [2.32.0] - 2026-09-22

### Changed

- **Model migration to Opus 5.5 / Fable 5.1** — all 28 `model:` frontmatter pins in the marketplace moved off the Claude 5 generation. **No `effort:` value changed**, and no skill or agent body logic changed.
  - **`claude-opus-5` → `claude-opus-5-5`** on 27 surfaces: 8 psd-coding-system skills (`/bump-version`, `/chad-review`, `/evolve`, `/hallmark`, `/lfg`, `/psd-sign`, `/setup`, `/worktree`), the 4 heavy agents (`architect-specialist`, `meta-reviewer`, `runtime-verifier`, `plan-validator`), and 15 psd-productivity skills (`board-policy-formatter`, `browser-control`, `chief-of-staff`, `class-intercom`, `documenso-manager`, `docusign-manager`, `enrollment`, `google-workspace-cli`, `html-artifact`, `n8n-manager`, `parentsquare`, `pdf-builder`, `psd-atrium`, `slides-to-site`, `tech-writing`).
  - **`claude-fable-5` → `claude-fable-5-1`** on `/plan`, which keeps `effort: xhigh`.
  - Opus 5.5 is *cheaper* than the model it replaces — $4/$20 per MTok vs Opus 5's $5/$25 — so the migration lowers cost on every model-pinned surface.
- **CLAUDE.md model policy rewritten** to the 5.5 standard, with a new **"Effort is always explicit — do not rely on the model default"** rule: Opus 5.5 defaults to `effort: medium` where Opus 5 defaulted to `high`, so a repo that left `effort:` unpinned would have taken a silent quality drop on this migration. Every skill and agent here pins `effort:`, which is why the migration was frontmatter-only.
- **`configuration-validator` enforcement updated** — model-consistency checks now require `claude-opus-5-5` for skills and the four heavy agents, `claude-fable-5-1` for `/plan`, and treat `claude-opus-5` / `claude-opus-4-8` / `claude-fable-5` as stale IDs to flag.
- **`agent-native-reviewer` frontmatter checklist updated** — the valid-model-ID list is now `claude-sonnet-5`, `claude-opus-5-5`, `claude-fable-5-1`.

Versions: **psd-coding-system 3.7.1 → 3.8.0**, **psd-productivity 2.22.1 → 2.23.0**, **marketplace 2.31.1 → 2.32.0**.

## [2.31.1] - 2026-09-21

### psd-productivity 2.22.1

- `/enrollment`: new `references/known-exclusions.csv` (student number, school, reason, added) for PowerSchool demo/test accounts that are flagged exclude-from-state-reporting and therefore sit on the Enrollment Summary export but never in the P223 audit. `district_checks.py` reads it by default (`--known-exclusions <file>` overrides) and leaves those students out of the gap lists, the WARN details, and `building_followups.json`, so buildings stop being asked to confirm the same demo accounts every month; the check message and the findings doc state how many were skipped. Seeded with the four district demo accounts.

## [2.31.0] - 2026-09-18

### psd-productivity 2.22.0

- `/enrollment`: every pull of a month, including a rerun, is its own `Run <date>` Drive folder with one folder per school plus `District`; `drive_layout.py --share` grants each school's contact (from the tracking sheet's new `Buildings` tab) commenter access to that school's folder with no notification email, and records the result in `drive_layout.json`.
- `/enrollment`: `findings_doc.py` now also writes `_district/building_followups.json` (per school: folder link, students outside the P223 headcount with reasons, zero-FTE students, TK without FTE, Section Enrollment Audit conflicts). Phase 3 step 7f posts it to the notifications webhook as `event: building_followups`; n8n sends one email per building (reply-to the enrollment officer, internal list in CC), a summary to the list, and stamps `DistrictStatus!N`.
- `/enrollment`: the gap-list ask tells high schools that `excluded` rows are college-only Running Start or Open Doors students PowerSchool leaves out of the building headcount on purpose.
- `/enrollment`: rerun naming unified — tracker rows and webhook `month` use `<Month YYYY> (run <date>)`, local staging `~/Enrollment/P223-<Month>-<Year>-run-<YYYYMMDD>/`, findings doc titled `(Run <date>)` at the run folder root.
- `/enrollment`: TK on its own count date — `eds_txt.py --tk-folder/--tk-date` takes the TK fields (223-225) from a separate TK-dated district pass (September 2026: K-12 on 9/8, TK on 9/22 per Handbook 4.A).
- `/enrollment`: webhook token ladder documented as env → macOS Keychain → live workflow (read in-script, never printed).

## [2.30.0] - 2026-09-15

### Added
- **`/enrollment` — five new scripts** (psd-productivity 2.21.0), turning Phases 0–3 from prose into tooling:
  - `split_p223.py` — splits the district P223 ZIP into one form page and one audit CSV per school (elementary from Run A, secondary from Run B) and writes `_district/p223_totals.json`. Replaces hand-splitting
  - `district_checks.py` — district-wide integrity pass: per-school gap-student lists from the Student List export, Running Start cap / September-zero / HS-share checks, zero-FTE, expected-ALE, TK-without-FTE and EDS field completeness, emitting `validation.json` + `schools.json`
  - `eds_txt.py` — rebuilds the EDS upload file, because PowerSchool's `P223_*.txt` omits TK (fields 223-225), Open Doors (218-220), Running Start (163-167) and expected-ALE fields; also emits `eds_txt_changes.md`
  - `findings_doc.py` — generates the monthly findings doc (Markdown + HTML) including the CTE 7-8 / 9-12 split, TK, ALE, and correction/delta sections for reruns
  - `drive_layout.py` — creates per-run and per-school Drive folders (`<Month YYYY>/Run <date>/{schools…, District}`) so no run overwrites another and a school's folder can be shared with that building
- **`/enrollment` reference data** — expected-ALE school list (HBHS is all-ALE for 2026-27) and the 2026-27 OSPI state due-date table added to `school-config.md`

### Changed
- **`/enrollment` Running Start rules** — aligned with the 2026-27 OSPI Enrollment Handbook (read 2026-09-15): combined district + RS FTE cap is **1.30** (previously recorded as 1.20), the high school's own share must be ≤ 1.00, Running Start is reported October–June only so **September RS is reported as zero**, and December/January term overlap is warn-only (SQEAF). Applied across `SKILL.md`, `fte-rules.md`, `cant-automate.md`, `report-checklist.md`, `BUILD-PLAN.md`, `ale_reconciler.py`, `rs_reconciler.py`, `enrollment_validator.py`, `fte_calculator.py` and `compare_runs.py`
- **`/enrollment` validation report** — `validation_report.py` now carries TK counts and the CTE 7-8 / 9-12 split through to the EDS import JSON
- **`/enrollment` workflow** — Phase 0/1/2/3 in `SKILL.md` are now script-driven; rerun mode uses `drive_layout.py --label Rerun` instead of hand-created Drive subfolders, and PowerSchool's raw `P223_*.txt` is explicitly no longer treated as the EDS upload file

## [2.29.2] - 2026-09-15

**psd-productivity 2.20.1 → 2.20.2** (psd-coding-system unchanged at 3.7.1)

### Changed
- **`/enrollment` completion-webhook token resolution** (`SKILL.md` step 7d) — the token now resolves through an explicit three-step ladder instead of assuming an env var: `ENROLLMENT_NOTIFY_TOKEN` env var → login Keychain (`security find-generic-password -s ENROLLMENT_NOTIFY_TOKEN`) → the live workflow's `Validate Token and Payload` node via n8n-manager (admin machines only, needs `N8N_API_KEY`). A machine with no n8n API access can now send the completion email on its own. Unchanged failure behavior: if nothing resolves, say so, leave column M blank, hand the user the payload — never fake the send, never fall back to `gws gmail`
- **`/enrollment` machine setup — operator vs admin profiles** (`references/machine-setup.md` §4, retitled "n8n access" → "Webhook token") — setup now defines two machine profiles. An **operator machine** (enrollment officer's computer, the office Mac mini) holds only `ENROLLMENT_NOTIFY_TOKEN` in the login Keychain and needs no n8n API key at all. An **admin machine** (CIO laptop) holds `N8N_HOST` + `N8N_API_KEY` and reads the webhook token from the live workflow rather than storing it. Replaces the previous guidance that the token is "*not* stored on the machine," which forced n8n API access onto every machine that sends the email

## [2.29.1] - 2026-09-15

**psd-productivity 2.20.0 → 2.20.1** (psd-coding-system unchanged at 3.7.1)

### Added
- **`/enrollment daily-check` — sheet-driven rerun trigger** (`SKILL.md`, `references/machine-setup.md`) — the `Calendar` tab gains a `RerunDate` column (column G). When today matches a month's `RerunDate`, the weekday `daily-check` runs `/enrollment run <month> rerun` end to end instead of exiting. Requesting a re-collection on the unattended office mini is now a single sheet edit — no machine access, config change, or code change. The check fires only on an exact date match, so a stale value cannot re-trigger; the calendar read range widens from `Calendar!A1:E12` to `Calendar!A1:G12`

### Changed
- **`/enrollment daily-check` role ladder** (`SKILL.md`) — renumbered to four roles (count day, T-1, rerun day, nothing) with the rerun branch evaluated alongside the existing ones

### Fixed
- **`/enrollment` secrets loader docs** (`scripts/secrets.py`) — docstring and step comments now match the actual Keychain lookup order (env var → Keychain → legacy iCloud `.env`)

## [2.29.0] - 2026-09-15

**psd-productivity 2.19.6 → 2.20.0** (psd-coding-system unchanged at 3.7.1)

### Added
- **`/enrollment` — monthly findings doc + completion email are now a required step** (`SKILL.md`) — Phase 5 gains step 7: write `<Month><Year>_Findings.md` (district + per-school tables, critical findings with student numbers only, warnings, scope gaps, collection gaps, file inventory, owner-per-row next steps), convert it to a Google Doc in the month's Drive folder via HTML import (markdown extraction alone does not render), then fire the `BUS - Enrollment Notifications` webhook with `event: collection_complete`. n8n owns the recipient list and writes `FindingsDoc` (col L) and `CompletionEmailSent` (col M) on the month's `DistrictStatus` row. The skill never sends mail itself and never fakes a send. The former "after EDS confirmation" trigger is now step 9 with an explicit `event: eds_submitted`, so the two notifications can no longer be confused
- **`/enrollment run [month] rerun`** (`SKILL.md`) — re-collect a month already collected (e.g. Running Start overrides entered after count day) without touching the original, which stays as the audit record. Defines the `RUN_LABEL` convention (`<Month YYYY> (rerun YYYY-MM-DD)`) used as the tracker `Month` value and webhook `month` field so n8n routes to the rerun's own row with no workflow change, a separate local staging folder, a `Rerun <YYYY-MM-DD>` Drive subfolder, and the rule that report parameters stay identical to the original run
- **`/enrollment` — `scripts/compare_runs.py`** — computes per-school deltas between an original run's and a rerun's `_district` output and emits a markdown table for the findings doc's "What changed since the <date> run" section
- **macOS Keychain as a secrets source** (`scripts/secrets.py`, `scripts/secrets.js`, `skills/n8n-manager/scripts/n8n-mcp-proxy.sh`) — all three loaders now check the login Keychain (generic password, service = variable name, account = `$USER`) between the environment variable and the legacy iCloud `.env`. Lookups are cached per process, misses included; non-darwin platforms skip the check. The n8n MCP proxy resolves `N8N_HOST` / `N8N_MCP_TOKEN` the same way, so the MCP server works on a machine with no `.env`

### Changed
- **`SECRETS-SETUP.md`** — Keychain is now Option A (recommended), shell profile Option B, `.env` file Option C (legacy). Documents `security add-generic-password -a "$USER" -s NAME -w` (prompts, so nothing lands in shell history), how to replace a value (`-U`), how to confirm a value exists without printing it, and the unattended-run constraint: the login Keychain is readable only while that user is logged in — screen lock is fine, logged out is not
- **`secrets.js` missing-secret error message** — now leads with the Keychain command instead of the shell-profile export
- **`/enrollment` machine setup** (`references/machine-setup.md`) — section 4 replaces the "export `ENROLLMENT_NOTIFY_TOKEN` in your shell profile" instruction with n8n access: `N8N_HOST` + `N8N_API_KEY` in the Keychain, and the token itself read from the live workflow's `Validate Token and Payload` node rather than stored on the machine. A local copy, if needed, belongs in the Keychain only
- **`/enrollment` tracking-sheet contract** (`SKILL.md`) — `DistrictStatus` column ownership is now spelled out per webhook event (I/J from `eds_submitted`, L/M from `collection_complete`), with the standing rule that notification addresses live only in the live n8n workflow, never in the skill, the sheet, or any committed file

## [2.28.6] - 2026-09-09

**psd-productivity 2.19.5 → 2.19.6** (psd-coding-system unchanged at 3.7.1)

### Changed
- **`/enrollment` — post-EDS notification scope corrected to internal-only** (`SKILL.md`, `references/BUILD-PLAN.md`, `references/report-checklist.md`) — the `BUS - Enrollment Notifications` webhook fired after a human confirms EDS submission is documented as a single internal "count submitted" confirmation to the enrollment notification list, not a Board/Cabinet announcement plus a Sodexo CNTRL email. The recipient list is maintained in the live n8n workflow rather than duplicated in the skill, so it can change without a plugin release

### Removed
- **`/enrollment` — Board/Cabinet and Sodexo email steps** (`references/report-checklist.md`) — the two manual post-submission email checklist items are replaced by the one automated internal confirmation; no other groups are emailed as part of the monthly count

## [2.28.5] - 2026-09-09

**psd-productivity 2.19.4 → 2.19.5** (psd-coding-system unchanged at 3.7.1)

### Added
- **`/enrollment` — school switching via the Angular school picker** (`references/report-checklist.md`) — documented the validated sequence: open `#school_picker_adminSchoolPicker_toggle_btn`, click the school's `<li role="menuitem">` in `#school_choices`, then confirm the picker label before running any report. The switch is session-wide, so every open tab follows it
- **`/enrollment` — report-engine result collection** (`references/report-checklist.md`) — the System report queue lives at `/admin/reportqueue/home.html` (ReportWorks is `prhome.html`) and must be polled with an in-page `fetch` + `DOMParser` rather than `wait_for`. PDF results must be fetched in-page and saved through a Blob + `<a download>` click, because navigating to them opens Brave's PDF viewer instead of downloading; HTML results are navigated to and printed with `save_pdf.js`
- **`/enrollment` — Student List Export automation path** (`references/report-checklist.md`) — full click path from the Start Page through `#selectedFunctionButtonStudent` → `#filenum=1` → `#utableid=351`, including the non-obvious step of clicking the `DOTHISFOR=selected` radio (the default targets a single student, not the selection). Records template id `352` for the Monthly Withdraw List

### Changed
- **`/enrollment` — Section Enrollment Audit direct URL** (`references/report-checklist.md`) — the audit renders immediately at `/admin/locale/checkclassdates.html` for the current school with no submit step
- **`/enrollment` — Google Workspace command examples corrected** (`SKILL.md`) — the `gws sheets +append` helper has no tab/range flag and would have appended school-status rows to the first tab (`Calendar`) instead of `SchoolStatus`; the example now uses the raw `sheets spreadsheets values append` form with an explicit range. The `gws drive +upload` helper cannot see shared-drive parents, so the backup-upload example now uses `drive files create` with `supportsAllDrives`
- **`/enrollment` — backup-report rehearsal recorded** (`references/BUILD-PLAN.md`) — the pre-count rehearsal item is closed with the 2026-09-09 live-session results (Artondale, 9/8 count date), including the Student List Export's CR line endings, which make `wc -l` report 0 and require validator scripts to read with universal newlines

### Fixed
- **`/enrollment` — Entry/Exit Report parameters** (`references/report-checklist.md`) — the page's inline script keeps an internal pause flag that only the checkbox's own `change` handler flips, so setting `pause.checked = false` by property left results hidden indefinitely. The documented sequence now dispatches `change` on every control and toggles pause on-then-off to trigger `loadResults()`, plus a results poll and a school-year check on the header row
- **`/browser-control` — `launch-chrome.sh` hangs the calling tool** (`scripts/launch-chrome.sh`) — Brave inherited the shell's stdout/stderr pipe, so the caller blocked until Brave exited. Launch is now fully detached (`nohup … > log 2>&1 < /dev/null &` + `disown`). Readiness is also no longer inferred from a bound port via `lsof`: the script polls the DevTools endpoint (`/json/version`) or Brave's own "DevTools listening" log line for up to ~15s, and the failure message points at the log
- **`/n8n-manager` — `rotate_documenso_key.js` could not rotate anything** (`scripts/rotate_documenso_key.js`) — every PUT failed with `request/body must NOT have additional properties`, so a real rotation of 18 workflows wrote zero changes. The PUT body was a denylist of the GET payload; it is now an allowlist of `name`/`nodes`/`connections`/`settings` (plus stripping the legacy `settings.binaryMode` that the schema rejects), which cannot rot as n8n adds read-only fields. Success is also no longer judged from the PUT response — each workflow is re-fetched and asserted (zero old-key references, at least as many new-key references), with mismatches surfacing as `verify_mismatch` and failing the run

## [2.28.4] - 2026-08-31

**psd-productivity 2.19.3 → 2.19.4** (psd-coding-system unchanged at 3.7.1)

### Added
- **`/enrollment` count-date table — T-1 reminder column** (`references/school-config.md`) — every 2026-27 count date now carries its precomputed "day before" reminder date with the weekday spelled out, so the reminder never lands on a non-school day. Five of the ten are not the literal calendar day before: September reminds on Fri 9/4 (9/7 is Labor Day), January on Fri 12/18 (last day before winter break), February on Fri 1/29 (staff semester-break day), June on Fri 5/28 (5/31 is Memorial Day), and the Monday count dates all back up to the prior Friday. All ten weekday labels verified against the calendar

### Changed
- **`/enrollment` machine-setup — Layer 4 (automated login) ruled out by test** (`references/machine-setup.md`) — a 2026-08-31 test established that Brave's saved PowerSchool login is **not reachable by automation**: no autofill on page load, none on a trusted CDP click, and keyboard-selecting the suggestion submitted an empty form, which PowerSchool recorded as a failed attempt. Password autofill requires real human interaction with browser-chrome UI by design. The reference now states the hard rule that **automation must never retry logins** — lockout before a count day is the worst available failure mode — and replaces the single "stored credential" suggestion with three ranked options: PowerSchool's own server-side report scheduler (the P223 form's `schedulerEnableOption`, no credentials involved, shrinking the browser dependency to result download), an operator-provisioned keychain login script with its stated audit/security tradeoff, or accepting the ~30-second monthly login that Layer 2's alert already makes deterministic

## [2.28.3] - 2026-08-31

**psd-productivity 2.19.2 → 2.19.3** (psd-coding-system unchanged at 3.7.1)

### Changed
- **`/enrollment` school-config reference** — the **Enrollment Officer** entry in `references/school-config.md` no longer names an individual. It now points to the district staff directory and states the convention explicitly: name roles, never individuals, because a named person dates the doc the moment the role changes hands. Keeps a distributed plugin reference from going stale on staff turnover and removes an individual's name from a public repo

## [2.28.2] - 2026-08-31

**psd-productivity 2.19.1 → 2.19.2** (psd-coding-system unchanged at 3.7.1)

Smoke-test hardening: the `/enrollment` P223 pipeline was run live against PowerSchool on 2026-08-31 (service account, 26-27 data). Everything documented below is what that run actually proved or broke on — not projection.

### Added
- **District-level P223 batch, validated live** — one `allSchools` run returns all 17 schools in under a minute (the March per-school approach took roughly two hours). Because the form carries a single FTE-window setting, count day needs **two** district runs: 1-Day window + FTE Calc Date = count date for the 10 elementary schools, 5-Day window + blank FTE Calc Date for the 7 MS/HS. `SKILL.md` Phase 1 and `report-checklist.md` Report 0 now spell out both runs and what each ZIP contains — a 17-page `WA_P223_Form.pdf` (one page per school, split at post-processing), one all-school `WA_P223_Audit.csv`, and a fixed-width state-format `P223_*.txt` that is a candidate direct EDS upload
- **PowerSchool form gotchas** in `report-checklist.md` — the hidden `schoolNumberSetSelectSchools` field accepts `allSchools` or exactly one school number (a comma list fails at submit with `For input string`), and selecting options in the visible multi-select via JS does not update it because synthetic change events don't fire PowerSchool's handler; set the hidden field directly. Submit is `document.getElementById('submitReportSDKRuntimeParams').click()`
- **Queue-poll pattern replacing `wait_for`** — chrome-devtools-mcp ≥1.8 attaches a full page snapshot to every `wait_for` result, which floods the context window (and `"Completed"` false-matches the always-present "Completed Reports" heading). `report-checklist.md` now carries a validated in-page `fetch` loop run through `evaluate_script` with `waitForStableDom: false`, plus the `prdetails.html` → `prreport.html` → `window.location.href` download hop. The queue page's rendered DOM goes stale — always re-fetch
- **PowerSchool school codes** for all 17 schools in `school-config.md` (previously only GHHS and PHS were filled in), plus a new **3-char audit-CSV code → standard abbreviation** mapping table (GHH→GHHS, KMS→Kopa, MES→MCES, VGE→VOY, HBH→HBHS, …). The audit CSV keys on 3-char codes; the validator scripts key on 4-char abbreviations
- **Unattended-operation guide** — `machine-setup.md` section 7 lays out the four layers between the current setup and a run with nobody at the computer: machine always ready (auto-login, no sleep, browser at login), detection (the existing `daily-check` session probe), a frequent keep-alive probe to hold the PowerSchool session open, and — flagged as a deliberate CIO decision that is **not** built — a credentialed service-account auto-login. Also notes the long-term exit via PowerSchool plugin API / ODBC. Handoff moves to section 8

### Changed
- **`launch-chrome.sh` opens the PowerSchool admin login page** on a visible launch (`PSD_BROWSER_START_URL` overrides; headless launches stay blank). An expired session lands the operator on exactly the page they need, so a human touch is "type password, walk away" rather than "navigate, then type password"
- **`SKILL.md` context-management rule tightened** from "avoid reading full `wait_for` results" to "do not use `wait_for` at all in the run loop", pointing at the queue-poll pattern
- **`BUILD-PLAN.md` open items rewritten** against the smoke-test outcome — the live smoke test and Phase 7 district-batch validation are now recorded as passed, and the remaining work is confirming whether the ZIP's `P223_*.txt` is directly EDS-uploadable, wiring the 3-char code mapping into the validator scripts, rehearsing one school's backup-report set before 9/8, the TCC watcher mailbox, and the Mac mini setup including a Brave saved-login auto-fill test

## [2.28.1] - 2026-08-31

**psd-productivity 2.19.0 → 2.19.1** (psd-coding-system unchanged at 3.7.1)

### Added
- **`/enrollment` — Phase 0: Ensure Drive month folder.** The P223 monthly workflow now starts by checking for the `<Month Year>` folder under the `AUTOMATION BACKUP (P223)` shared-drive folder and creating it when missing, instead of assuming the n8n automation already created it. Adds the exact `gws drive files list` / `gws drive files create` calls (with `supportsAllDrives` / `includeItemsFromAllDrives` set for shared-drive traversal) ahead of the Phase 1 district-level batch, so a missing folder no longer surfaces later as a failed report upload.

## [2.28.0] - 2026-08-31

**psd-productivity 2.18.1 → 2.19.0** (psd-coding-system unchanged at 3.7.1)

### Added
- **`/enrollment daily-check`** — new lightweight weekday entry point for scheduled (unattended) operation on the office Mac mini. Reads the tracking sheet's `Calendar` tab and branches: normal day → PowerSchool session-health probe (`fetch` of `activenotificationOther.json.html`, checking `r.ok && !r.redirected`) with an email alert on expiry; T-1 → readiness summary (session + Drive BACKUP folder); count day → full `/enrollment run`
- **`scripts/save_pdf.js`** — the CDP `Page.printToPDF` save helper now ships inside the enrollment skill instead of being hand-copied into per-month Desktop folders. Bun script, `CDP_PORT` env override (default 9222), optional tab-title filter with first-page fallback
- **`references/machine-setup.md`** — complete one-time-per-machine setup checklist: Brave Nightly debug browser, bun, uv, `gws` CLI auth, the `ENROLLMENT_NOTIFY_TOKEN` env var, `~/Enrollment` staging directory, and the Mac mini scheduled-task configuration (local schedule, not a cloud routine — the browser runs on the machine)
- **2026-27 count-date table** in `references/school-config.md` — all ten count dates with verified weekdays. September is **Tuesday 2026-09-08** (4th school day; also the first day of kindergarten); October–June are the 1st school day of each month. Mirrored to the tracking sheet's `Calendar` tab for n8n and cross-machine use
- **Shared-state tracking sheet** — `Calendar` / `SchoolStatus` / `DistrictStatus` tabs (`1t10gPECTUd2s9kMrm2jsOIvMHKnRpTcbhJGq-hO7Yg0`). The skill writes per-school and district rows via `gws`; n8n and humans read. `/enrollment status` and the Phase 2 completion loop now resume from the sheet rather than local state, so a run can move between machines
- **n8n handoff for EDS notifications** — after a human confirms EDS submission, the skill POSTs to the `BUS - Enrollment Notifications` webhook (`X-Enrollment-Token` header) to fire Board/Cabinet and Sodexo emails. Degrades safely: an unset token or failed call is reported and falls back to updating `DistrictStatus` directly, never faked
- **Plugin-namespaced chrome-devtools MCP tool names** in the `allowed-tools` of both `enrollment` and `browser-control` — `mcp__plugin_psd-productivity_chrome-devtools__*`, listed alongside the legacy `mcp__chrome-devtools__*` names for cross-version compatibility

### Changed
- **Enrollment skill is now machine-portable** — every script and asset path is skill-relative (`<skill-dir>/scripts/...`) instead of repo- or Desktop-relative; local output stages to `~/Enrollment/P223-<Month>-<Year>/` with Drive as the home of record. `~/Enrollment/` added to the skill's `paths:` scope
- **Division of labor with n8n documented** — n8n owns the schedule and notification layer (count-day calendar, T-1 reminders, monthly Drive BACKUP folder creation, post-EDS emails, TCC Running Start report watcher); the skill owns browser collection and Python computation. Tracking-sheet or n8n unavailability never blocks a local run
- **`/enrollment` effort lowered `high` → `medium`** — the monthly run is a long mechanical loop; the March failure mode was context-window pressure, not reasoning depth (same rationale as `/lfg` on Opus 5)
- **Browser automation is main-session only** — stated explicitly in the skill and the build plan: subagents cannot access MCP tools, so browser steps are never delegated. Validation, which is pure computation, is now explicitly dispatched **concurrently** across schools via parallel `enrollment-validator` agents
- **Session-expiry handling split by run mode** — attended runs re-authenticate and resume from the current school; unattended runs alert a human by email and stop cleanly with state recorded so the next invocation resumes
- **Running Start FTE cap confirmed at 1.20 for 2026-27** (the CIO, 2026-08-31) in `fte-rules.md`, with the historical note that the state allowed 1.40 for 25-26 while PowerSchool capped at 1.20. Bell schedules verified unchanged for 2026-27
- **`browser-control` launch instructions** now use the skill-relative script path and point at the installed-plugin location, with a note that installed plugins live under `~/.claude/plugins/marketplaces/`
- **Download pre-flight reframed from per-session to per-machine** — "Ask where to save each file before downloading" persists in the debug profile once turned off, so it is verified before the first run on a new machine rather than every session

### Removed
- **`click_at` and `get_tab_id`** from the `allowed-tools` of `enrollment` and `browser-control` — these tools no longer exist in chrome-devtools-mcp

### Fixed
- **chrome-devtools MCP pinned to `chrome-devtools-mcp@1.8.0`** in `psd-productivity/.claude-plugin/plugin.json` (was `@latest`) — an unpinned MCP server changes its tool surface underneath the skills' `allowed-tools` allowlists without warning

## [2.27.1] - 2026-08-23

### Fixed
- **`psd-coding-system` 3.7.1 — WorktreeCreate hook broke worktree creation**: the hook echoed a status banner to stdout, but a WorktreeCreate hook's stdout is interpreted as the path of the worktree it created — so every isolated-worktree agent launch failed with "hook returned a path that is not a directory" (and the single-quoted `${worktree_path}` never expanded, so the banner printed a literal variable). The hook now reads the worktree path from its stdin JSON, sends all human output to stderr, keeps stdout empty, and preserves the `.env` symlink behavior.

## [2.27.0] - 2026-08-22

### Added
- **`/hallmark` skill vendored into `psd-coding-system`** (plugin 3.6.0 → 3.7.0, marketplace 2.26.0 → 2.27.0) — a ninth skill, and the plugin's first surface aimed at how something *looks* rather than whether it works.
  - **Source:** [`nutlope/hallmark`](https://github.com/nutlope/hallmark) by Hassan El Mghari (`nutlope`), made by Together AI. Upstream **v1.1.0**, commit `13ac0ec` (2026-08-06). **MIT licensed** — unlike the `/chad-review` vendoring, this one has a real license, and the license text travels with the copy as `skills/hallmark/LICENSE.upstream` to satisfy the MIT attribution requirement.
  - **Mechanism:** picks a macrostructure for the brief (21 documented macrostructures), dresses it in one of 21 OKLCH themes with a per-theme font stack, then runs 57 slop-test gates plus a pre-emit self-critique scored 1–5 on six axes (Philosophy, Hierarchy, Execution, Specificity, Restraint, Variety); anything under 3 triggers a revision pass. A diversification rule logged to `.hallmark/log.json` stops consecutive outputs from sharing a fingerprint. Four verbs: default (design), `audit` (score against the anti-patterns, punch list, **no edits**), `redesign` (keep copy + IA + brand, rebuild the visual structure), `study` (extract a design's DNA from a screenshot or URL — refuses pixel-clones and template-marketplace sources).
  - **Component-scope branch:** a short brief naming a single element routes away from the page apparatus (no macrostructure, no nav/footer archetype, no hero enrichment) and into an 8-state discipline instead — default · hover · `:focus-visible` · `:active` · disabled · loading · error · success, all mandatory.

### Fixed (vendoring adaptations)
- **Vendored `site/css/tokens.css` → `skills/hallmark/references/tokens.css`.** This is a **functional** dependency, not a documentation link: only 5 of the 21 themes ship a `references/themes/*.md`; the other 16 exist *solely* as `[data-theme="..."]` token blocks in that file. Copying `skills/hallmark/` alone — the upstream install path — would have shipped a skill whose theme catalog points at a file that isn't there.
- **Vendored `docs/recipes.md` and `docs/study-examples.md` → `references/`** (worked briefs and worked DNA-extractions the SKILL.md links for human readers).
- **Repointed the remaining out-of-skill links at upstream GitHub** — `site/examples/*` canonical builds and `site/_tests/*` fixtures, which are full HTML builds not worth vendoring. All 109 markdown files were then link-checked: every relative link resolves.
- **Frontmatter rewritten to the PSD plugin standard** — `model: claude-opus-5`, `effort: high`, `extended-thinking: true`, plus an `argument-hint`. The upstream `version: 1.1.0` field moved into the attribution block.
- **Description narrowed to avoid colliding with `/lfg`.** Upstream's trigger ("Use when the user asks to build a new app or landing page") would fire on ordinary feature work, where `/lfg` owns the build-to-done loop. The vendored description scopes to visual/design intent and states the boundary explicitly: *this skill styles, it does not ship*.

## [2.26.0] - 2026-08-18

### Added
- **`/chad-review` skill (psd-coding-system)** — vendored third-party skill that strips the showing-off from an artifact. Chad (the artifact's intended audience, personality of the "Chad vs Virgin" meme, refuses to be impressed) reviews a **clone** and leaves blunt feedback comments ending with a bird's-eye comment; a defender who treats Chad as an asset addresses every comment — edits the clone or rejects it with a reason written to Chad — and the same Chad re-reviews for N rounds (default 3). Runs at two altitudes: the whole bundle first in reading order (catches cross-file duplication and contradictions), then each surviving file in parallel. Returns the comment table, the per-unit change summaries, and the unresolved tensions for the human to rule on. The original is never touched — apply by diffing the clone.
  - **Provenance:** copied from [`nityeshaga/claude-code-essentials/plugins/chad-review`](https://github.com/nityeshaga/claude-code-essentials/tree/main/plugins/chad-review) at upstream **v0.5.0**. Upstream declares **no LICENSE**; vendored with attribution in both `SKILL.md` and the workflow header. Re-evaluate if upstream adds a license or objects.
  - **Files:** `plugins/psd-coding-system/skills/chad-review/SKILL.md` (adapted) and `plugins/psd-coding-system/workflows/chad-review.js` (**byte-identical to upstream** below the attribution header — verified by diff). New `workflows/` directory in the plugin.
  - **Adaptations from upstream:** frontmatter aligned to repo convention (`model: claude-opus-5`, `effort: high`, `extended-thinking: true`, `argument-hint`); attribution block added; upstream's "Sibling" section (pointing at the `elon-algorithm` plugin, which this marketplace does not ship) removed; a **PSD notes** section added covering the Workflow-tool opt-in rule, the agent-count blast radius, the `rm -rf "<path>-clone"` clone step, Claude-Code-only support, and how Chad relates to the existing `/lfg` verify gate and `agents/review/` reviewers.
  - **Not vendored:** upstream's `README.md`, `.claude-plugin/plugin.json`, and `assets/*.png` (README decoration only; not referenced by the skill).
  - **Security review before vendoring** (all 367 upstream lines read): no network calls, no credential access, no obfuscated or encoded payloads, no hooks, no dependencies, no prompt-injection-style instructions. One destructive command — the clone step runs `rm -rf "<path>-clone" && cp -R "<path>" "<path>-clone"` — bounded to a suffixed path but **unquoted against paths containing shell metacharacters**; documented in the skill's PSD notes.

### Changed
- Versions: **psd-coding-system 3.5.0 → 3.6.0**, **marketplace 2.25.1 → 2.26.0**.
- Skill counts updated from 7 → 8 for psd-coding-system in `CLAUDE.md`, root `README.md`, and `plugins/psd-coding-system/README.md`.
- `CLAUDE.md` repo tree now lists the plugin's new `workflows/` directory.

## [2.25.1] - 2026-08-18

### Security
- **`/pptx` skill (psd-productivity)** — bumped `sharp` `^0.34.5` → `^0.35.3` (Dependabot alert #30: inherited libvips CVEs, patched in 0.35.0). Lockfile regenerated; playwright and pptxgenjs unchanged. The skill's `sharp` usage (SVG rasterization via `sharp(buffer).png()`) is unaffected by the 0.35 API.
- **Dependabot alerts #31/#32 (`image-size` ≤ 2.0.2, infinite-loop DoS in ICNS/JXL/HEIF parsers) dismissed as tolerable risk** — no patched release exists (2.0.2 is the latest published version and is itself vulnerable); the dependency is transitive via `pptxgenjs@4.0.1` (already latest, requires `^1.2.1`); impact is limited to a local hang while parsing a malicious image during local slide generation. Revisit when image-size ships a fix or pptxgenjs updates.

### Changed
- **`.gitignore`** — ignore the local `artifacts/` directory (HTML-artifact session outputs, not plugin content).
- Versions: **psd-productivity 2.18.0 → 2.18.1**, **marketplace 2.25.0 → 2.25.1**.

## [2.25.0] - 2026-08-18

### Added
- **`/tech-writing` skill (psd-productivity)** — writing style guide distilled from the complete Google developer documentation style guide (~60 pages, all sections researched page-by-page). Lean SKILL.md carries the doc-type table (task/concept/reference verb forms), the core rules, a 5-pass review workflow, a runnable style-lint grep, and a word-swap table; 7 reference files (~4,400 lines) carry the depth — principles/voice/accessibility/inclusive language, grammar, punctuation, formatting, code & UI, names & example values, and the full 598-entry A–Z word list. Benchmarked with-skill 24/25 assertions vs 20/25 baseline across review/write/edit evals; 20/20 trigger-description accuracy.
- **Atrium collection management commands (psd-productivity)** — manage Atrium collections from the `/psd-atrium` skill.

### Changed
- **CI** — migrated to org reusable workflows (#86).
- Versions: **psd-productivity 2.17.0 → 2.18.0**, **marketplace 2.24.0 → 2.25.0**.

## [2.24.0] - 2026-07-28

_Backfilled entry — this release shipped without a changelog entry or a `v2.24.0` tag._

### Added
- **`/psd-atrium` skill (psd-productivity)** — publish documents and HTML artifacts into AI Studio Atrium: create native Atrium markdown documents and interactive HTML/JSX artifacts, embed images, edit, set visibility, and publish to the internal intranet reader.

### Changed
- Versions: **psd-productivity 2.16.0 → 2.17.0**, **marketplace 2.23.0 → 2.24.0**.

## [2.23.0] - 2026-07-24

### Changed
- **Claude 5 model migration (both plugins)** — every model-pinned skill and agent moves to the Claude 5 family:
  - **`/plan` → `claude-fable-5`** (`effort: xhigh` kept) — the deep-design surface gets Anthropic's most capable model (always-on thinking, 1M context; 2× Opus pricing accepted for planning depth).
  - **`/lfg` → `claude-opus-5` at `effort: medium`** (was opus-4-8/xhigh) — on Opus 5, medium effort is the cost/latency sweet spot with near-xhigh quality; Opus 5 is a drop-in upgrade at Opus 4.8 pricing.
  - **All other `model: claude-opus-4-8` frontmatter → `claude-opus-5`**, effort values unchanged: 5 psd-coding-system skills (evolve xhigh; bump-version, psd-sign, setup, worktree high), 4 heavy agents (architect-specialist, runtime-verifier, plan-validator high; meta-reviewer xhigh), and all 13 model-pinned psd-productivity skills (high).
  - The 41 `claude-sonnet-5` agents were already current (migrated in 2.21.x) — untouched. `evolve`'s Task-dispatch `model: opus` alias untouched (the Agent tool takes bare aliases only; `opus` now resolves to Opus 5 at runtime).
- **Context-engineering adaptation of `/plan` and `/lfg`** per Anthropic's "New Rules of Context Engineering for Claude 5 Generation Models" (remove over-constrained guidance; trust model judgment):
  - `/plan`: added an intent-first framing line (Fable performs better given the *why*, worse with step enumeration); dropped the "2–5 minutes each" task-sizing prescription in favor of "small, independently verifiable tasks"; kept the researcher-agent dispatch list and optional plan-validator (fresh-context verifier subagents remain Anthropic-recommended).
  - `/lfg`: "ANTI-DEFERRAL MANDATE" softened to "No deferral" — same bar, plain language (Claude 5 models follow instructions literally; aggressive phrasing overtriggers), plus the finish-the-whole-task clause from Anthropic's Opus 5 guidance; Phase 6 gains delegation discipline (Opus 5 reaches for subagents more readily than 4.8 — dispatch the configured reviewer set once, no ad-hoc verification subagents). The DoD verify-gate machinery is untouched — that's machine verification, not prompt scaffolding.
- **Policy docs refreshed to the Claude 5 standard**: CLAUDE.md "Model Selection Strategy"/"Rules" sections rewritten (also fixes stale `/architect`//`/product-manager` skill names and the obsolete Sonnet 4.6 effort-blocker history); `configuration-validator` body now enforces `claude-sonnet-5` (agents) / `claude-opus-5` (skills) / `claude-fable-5` (/plan) with `claude-opus-4-8` as the old-ID example; `agent-native-reviewer` valid-ID checklist updated.
- **psd-productivity body-text updates**: `assistant-architect` AI Studio model tables `claude-3-5-sonnet`/`claude-3-opus`/`claude-3-haiku` → `claude-sonnet-5`/`claude-opus-5`/`claude-haiku-4-5` (AI Studio registry confirmed to carry Claude 5); `skill-creator` benchmark schema example `claude-sonnet-4-20250514` → `claude-sonnet-5`.
- Versions: **psd-coding-system 3.4.1 → 3.5.0**, **psd-productivity 2.15.3 → 2.16.0**, **marketplace 2.22.1 → 2.23.0**.

Out of scope, deliberately untouched: historical CHANGELOG entries, `docs/learnings/**`, `meta/implementation-fixes.md`, vendored Playwright agents in `pptx/node_modules`, non-Anthropic model configs (multi-model-research, research, image-gen, external agents), and the pptx demo slides.

## [2.22.1] - 2026-07-10

### Changed
- **Adopted hooks `args` exec form (v2.1.139)** for the four script-based hooks (PostToolUse syntax-validation + secret-redaction, Stop verify-gate, PreCompact): `"command": "bash", "args": ["${CLAUDE_PLUGIN_ROOT}/scripts/…"]` — script paths are no longer shell-tokenized. The two Worktree hooks deliberately stay in shell form: they need compound shell logic, and official docs do not document whether `${worktree_path}` is delivered to exec-form `args` (converting blind risks silently killing the `.env`-symlink feature).
- **Adopted PostToolUse `continueOnBlock` (v2.1.139)** on the syntax-validation hook (closes the last live item of issue #63): `post-edit-validate.sh` now emits `{"decision":"block","reason":…}` + exit 2 on a `.py`/`.json` syntax failure, and `continueOnBlock: true` feeds that reason back to the model as same-turn feedback — previously errors went to exit-0 stdout, invisible to the model. Still never halts or undoes the edit; clean/unknown/malformed-stdin paths exit 0 unchanged. Behavior matrix verified (7 paths).
- **Evaluated and rejected `disallowed-tools` (v2.1.152)** for the 15 read-only agents: per official docs it is redundant when a `tools:` allowlist is set, which all 15 already have. Recorded in the feature-adoption table as evaluated-not-adopted.
- Versions: **psd-coding-system 3.4.0 → 3.4.1**, **marketplace 2.22.0 → 2.22.1** (psd-productivity unchanged at 2.15.3).

### Housekeeping
- **Closed issue #63** (Claude Code v2.1.122–157 feature adoption): Opus 4.8 evaluation resolved (all skills on opus-4-8, agents on sonnet-5 since #74); dynamic-workflows-vs-`/swarm` and `/goal`-for-loops resolved by the v3.0.0 redesign (swarm deleted; `/lfg` uses the DoD verify gate + Stop hook); `$CLAUDE_EFFORT` hook gating obsolete post-#77 (hook is ~41ms); the three live items dispositioned above; the stale version range is superseded by the fixed `/evolve` Phase 3B, which will regenerate a current release-gap analysis.

## [2.22.0] - 2026-07-10

### Added
- **`/psd-sign` skill (psd-coding-system)** — salvaged from stale PR #39. Signs, notarizes, and packages a macOS `.app` into a `.pkg` for PSD Jamf Self Service deployment: full Apple Developer ID pipeline (quarantine strip → codesign hardened-runtime → notarize → staple → pkgbuild → notarize pkg → staple → Gatekeeper verify). Placed in **psd-coding-system** (not psd-productivity as the PR had it) because it requires a local Mac with Xcode CLT + PSD Developer ID certs — it can't run in Cowork, and it's end-of-dev-lifecycle tooling alongside `/worktree`/`/bump-version`. Changes from the PR: frontmatter normalized to current conventions (dropped nonstandard `triggers:`/`version:`; added `model`/`effort`/`context`/`agent`); added optional Step 0 storing a `notarytool` keychain profile so the app-specific password stays out of process listings and shell history (CLI-flag fallback preserved).

### Housekeeping
- **Closed stale `pr-fix-stuck` PRs #23 and #40** — both CONFLICTING against layouts that no longer exist. #23 targeted the pre-v2.0.0 `psd-claude-coding-system/commands/` structure; #40 patched `work`/`test`/`review-pr`/`security-audit`/`debug` skills and the pre-merge security agents, all removed in v3.0.0. #39 closed as superseded by this release.

### Changed
- Versions: **psd-coding-system 3.3.3 → 3.4.0** (new skill = minor), **marketplace 2.21.5 → 2.22.0** (psd-productivity unchanged at 2.15.3).

## [2.21.5] - 2026-07-10

### Fixed
- **Re-applied PR #68's `/evolve` release-check fix to the v3.0.0-rewritten skill** (issue #65). The overhaul rewrote `evolve/SKILL.md` but did not absorb the fix, leaving Phase 3B fetching the lossy/stale GitHub blob CHANGELOG. Now: primary source `https://code.claude.com/docs/en/changelog` + GitHub Releases cross-check; significance-ranked Tier 1/2/3 checklist (Tier 1 headline features — new slash commands, orchestration models — MUST all be listed even without an adoption recommendation, so misses like `/goal`/dynamic workflows can't recur); tiered report format. Phase 3D: fetch CE's canonical CHANGELOG and delta-filter to entries after `last_compare` instead of full-snapshot comparisons, with a "CE changes since last compare" report table.

### Housekeeping
- **Closed stale pre-overhaul PRs #66, #67, #68** (all CONFLICTING; opened 2026-06-16 by the lfg routine against the pre-v3.0.0 skill layout — swarm/architect/brainstorm no longer exist). #68's substance re-applied above; #66's parent issue #63 stays open for re-scoped feature adoption; #67's parent issue #64 closed as superseded (its add-more-surfaces premise contradicts the v3.0.0 consolidation, and `/evolve` Priority 4 owns competitor-pattern adoption).

### Changed
- Versions: **psd-coding-system 3.3.2 → 3.3.3**, **marketplace 2.21.4 → 2.21.5** (psd-productivity unchanged at 2.15.3).

## [2.21.4] - 2026-07-10

### Security
- **Full vulnerability sweep of both vendored Go CLIs with `govulncheck` — patched everything patchable.** After v2.21.3's quic-go fix, Dependabot's rescan surfaced 26 more alerts (13 `golang.org/x/crypto` advisories × 2 CLIs — 5 critical, 2 high, 6 medium, mostly SSH-related). These pre-existed in the dependency graph at x/crypto v0.51.0; the rescan surfaced them.
  - **`golang.org/x/crypto` v0.51.0 → v0.52.0** (first patched version) in both `parentsquare/cli` and `class-intercom/cli`. Indirect dep; the vulnerable SSH code paths are not called by either CLI (confirmed by govulncheck reachability analysis) — defense-in-depth bump.
  - **Go toolchain 1.26.4 → 1.26.5** (`toolchain go1.26.5` in both go.mod). govulncheck found two *stdlib* vulnerabilities Dependabot can't see: GO-2026-5856 (`crypto/tls` Encrypted Client Hello privacy leak — **reachable** from both CLIs' HTTP client paths) and GO-2026-4970 (`os`, imported not called). Both fixed in Go 1.26.5.
  - **Post-fix scan is clean**: 0 called + 0 imported vulnerabilities in both CLIs. One known module-level advisory remains open by necessity — GO-2026-5932 (`x/crypto@v0.52.0`) has **no patched release yet** and its code is not imported by either CLI.
  - **Rebuilt and republished binaries** as `parentsquare-cli-v1.0.2` / `classintercom-cli-v1.0.2` (darwin/arm64, linux/amd64, windows/amd64; Go 1.26.5, `CGO_ENABLED=0 -ldflags "-s -w"`). `ensure-binary.sh` pointers bumped to v1.0.2, CLI `version.go` fallbacks to 1.0.2, Go hint in error text to 1.26.5+. Full `go build` + `go test ./...` pass on 1.26.5 in both CLIs.

### Changed
- Versions: **psd-productivity 2.15.2 → 2.15.3**, **marketplace 2.21.3 → 2.21.4** (psd-coding-system unchanged at 3.3.2).

## [2.21.3] - 2026-07-09

### Security
- **Patched quic-go HTTP/3 QPACK memory-exhaustion vulnerability (GHSA-vvgj-x9jq-8cj9, moderate) in both vendored Go CLIs** — the two open Dependabot alerts on the default branch. `github.com/quic-go/quic-go` (indirect dep via `enetx/surf` → `enetx/http3`) bumped v0.59.0 → v0.59.1 in `parentsquare/cli` and `class-intercom/cli` go.mod/go.sum. Practical exposure was low — the flaw lets a malicious HTTP/3 server exhaust a client's memory via QPACK trailer expansion, and these CLIs only talk to the district's ParentSquare/Class Intercom vendors — but the patch is trivial, so shipped.
- **Rebuilt and republished the prebuilt binaries** so shipped artifacts (not just source) carry the fix: new GitHub Releases `parentsquare-cli-v1.0.1` and `classintercom-cli-v1.0.1` (darwin/arm64, linux/amd64, windows/amd64; built with Go 1.26.4, `CGO_ENABLED=0 -ldflags "-s -w"`). Both `ensure-binary.sh` scripts now fetch `v1.0.1`; CLI `version.go` fallbacks bumped to 1.0.1. Full `go build` + `go test ./...` pass in both CLIs.

### Changed
- Versions: **psd-productivity 2.15.1 → 2.15.2**, **marketplace 2.21.2 → 2.21.3** (psd-coding-system unchanged at 3.3.2).

## [2.21.2] - 2026-07-09

### Fixed
- **Release tagging reverted from `claude plugin tag` to plain `git tag -a`** (bump-version skill Phase 7 + CLAUDE.md release workflow + feature-adoption table). The `claude plugin tag` CLI now takes a plugin *path* and creates per-plugin `{name}--v{version}` tags, which does not match this repo's marketplace-wide `vX.Y.Z` tag convention (v2.21.1 was already tagged manually for this reason). `claude plugin validate` is retained as the pre-tag consistency check.
- **`docs/learnings/` location documented accurately**: the repo-root `docs/learnings/` is the canonical learnings location used by the learning-writer agent and `/evolve` (`PLUGIN_DIR="$(pwd)"`), and it is **committed** in this repo — the CLAUDE.md privacy note claiming "local only, gitignored" was wrong for this path (only the plugin-internal `plugins/psd-coding-system/docs/learnings/` is gitignored). Moved the #77 session learning (`performance/2026-07-09-per-edit-hook-must-be-single-file-not-whole-project.md`) into the repo-root location.

### Changed
- Versions: **psd-coding-system 3.3.1 → 3.3.2**, **marketplace 2.21.1 → 2.21.2**.

## [2.21.1] - 2026-07-09

### Fixed
- **`post-edit-validate.sh` no longer runs a whole-project typecheck per `.ts/.tsx` edit** (issue #77). The PostToolUse hook ran `npx tsc --noEmit` — a **full-project** typecheck, not the single-file syntax check the hook is meant to be — after every TypeScript edit. Transcript telemetry (50 sessions / 6 weeks, aistudio repo): 844 firings, **~4s median (max 7.8s)**, ~60% cancelled mid-run and discarded, ≈56 min of blocked agent-loop time. Fix (issue author's recommended Option 1): **drop the `ts|tsx` branch** from the script and narrow the `hooks.json` `if` matcher from `(?:ts|tsx|py|json)` to `(?:py|json)` so the hook no longer even spawns for `.ts/.tsx` edits. The cheap single-file `.py` (py_compile) and `.json` (jq) checks are unchanged. Behavior verified: a `.ts` edit with a type error + tsconfig present now returns in ~45ms (was ~4s), and the hook exits 0 (non-blocking) on every path, including malformed stdin.
  - **Trade-off (explicit):** this is a coverage change, not a pure redundancy removal. For repos that have opted into the gate (`.psd/verify.json` with a `typecheck` command) and drive work through `/lfg`, the Definition-of-Done gate (`verify-gate.sh` / the Stop hook) runs a full typecheck before a turn can finish — strictly more thorough than the old per-edit check. Repos/sessions *outside* that envelope (no `.psd/verify.json`, or ad-hoc edits not driven by `/lfg`) now get no automated TS type feedback until CI/PR review. Given ~60% of the old per-edit runs were cancelled and discarded anyway, this is an accepted trade.
  - Also fixed a pre-existing robustness bug in the same file surfaced during review: malformed hook stdin made `jq` exit non-zero which `set -e`+`pipefail` turned into a hook failure; the stdin parse now falls back to a clean `exit 0`.

### Changed
- Versions: **psd-coding-system 3.3.0 → 3.3.1**, **marketplace 2.21.0 → 2.21.1**. Updated the hook description in `CLAUDE.md` (Hooks section + `if`-conditional feature-adoption row) and the `psd-coding-system` README hook table.

## [2.21.0] - 2026-06-30

### Added
- **`/worktree clean` — post-merge hygiene** (restores the useful part of the removed `/clean-branch`). One command sweeps: stale worktrees (both `.worktrees/*` and the auto `.claude/worktrees/*`), merged local branches, lingering remote branches whose PR merged/closed, and issues still open whose PR already merged. **Squash-merge-aware** — detects merged branches via `gh pr list --head <branch> --state merged`, not just `git branch --merged` (which misses squash merges, the default for this org). Excludes `main`/`dev`/`master`, `dependabot/*`, and any branch with an open PR; **confirms** the destructive remote-branch deletions and issue closes via AskUserQuestion before running. Documents the auto-close gotcha (GitHub only auto-closes an issue when its PR merges into the repo's *default* branch). The lightweight worktrees-only sweep is split out as its own `/worktree prune` subcommand.

### Changed
- Versions: **psd-coding-system 3.2.0 → 3.3.0**, **marketplace 2.20.0 → 2.21.0**. Updated `worktrees-explained.md`, `how-to-use.md`, the plugin README, and the CLAUDE.md skill table for the new `clean` subcommand.

## [2.20.0] - 2026-06-30

### Added
- **Visual How-to-Use guide + 5 infographics** — new `docs/how-to-use.md` (a scannable walkthrough of the three commands, the `/lfg` loop, the Definition-of-Done gate, parallel worktrees, and the cloud routines) plus `docs/images/` (modern tech-illustration infographics generated with the image-gen skill). Linked from the plugin README with a hero image.
- **`/lfg` auto-creates an isolated git worktree per issue.** Open several Claude windows in the repo root, run `/lfg <issue>` in each, and each window auto-isolates into `.claude/worktrees/<branch>` on its own branch (base = `dev` if it exists, else the default) via `git worktree add` + the native `EnterWorktree` tool — no collisions, no manual setup. Skipped automatically when the session is already in a worktree (detected by a linked worktree's `.git` being a file). New `auto_worktree` knob in `.psd/verify.json` (default `true`) opts out. `/lfg` also bootstraps the fresh worktree's dependencies before the verify gate, and `.claude/worktrees/` is added to `.git/info/exclude` so it never dirties the main checkout.

### Fixed
- **`/lfg` now actually attaches screenshots to the PR.** Previously it captured screenshots locally, but the PR body carried a placeholder image link and the evidence commit used a non-forced `git add` that silently dropped gitignored screenshot dirs — so the PR *described* "visual evidence" with no images embedded. Phase 7 now force-adds the screenshots, commits + pushes them, and builds the Evidence block from the committed files using **commit-SHA-pinned** `github.com/<owner>/<repo>/blob/<sha>/<path>?raw=true` URLs (which render in private repos — unlike `raw.githubusercontent.com` — and survive branch deletion). Added a hard rule: the Evidence section must contain a real rendered image per captured screenshot, or the literal `N/A — no UI surface` — never prose implying attachment without a link.

### Changed
- Versions: **psd-coding-system 3.1.0 → 3.2.0**, **marketplace 2.19.0 → 2.20.0**. Updated `worktrees-explained.md`, `how-to-use.md`, the README parallel-work flow, and the `definition-of-done.md` / `/setup` config schema for the new `auto_worktree` and screenshot-evidence behavior.

## [2.19.0] - 2026-06-30

### Changed
- **All 41 agents migrated to Claude Sonnet 5** (`model: claude-sonnet-4-6` → `claude-sonnet-5`) — 40 in psd-coding-system, plus psd-productivity's `enrollment-validator`. Sonnet 5 supports the `effort` parameter (`low`/`medium`/`high`/`xhigh`/`max`), so the old Sonnet-4.6 effort-rejection blocker (GitHub issue #30795) no longer applies. The four heavy agents (`runtime-verifier`, `meta-reviewer`, `architect-specialist`, `plan-validator`) stay on `claude-opus-4-8`.
- Version bumps: **psd-coding-system 3.0.0 → 3.1.0**, **psd-productivity 2.15.0 → 2.15.1**, **marketplace 2.18.0 → 2.19.0**.

### Fixed
- **Stale model-ID convention.** `agents/validation/configuration-validator.md` previously taught "append a date suffix (`claude-sonnet-4-6-20250929`)" as the correct standard — reversed to the current convention: the **bare alias** `claude-sonnet-5` with **no date suffix** (a date-suffixed Sonnet alias 404s); its validation example now flags date-suffixed IDs as the error.
- Refreshed illustrative model references in `agent-native-reviewer.md` and the CLAUDE.md "Model Selection" rules/strategy to `claude-sonnet-5` (agents default to Sonnet 5; skills still default to `claude-opus-4-8`). Historical CHANGELOG entries left at their original values.

## [2.18.0] - 2026-06-30

### Changed
- **psd-coding-system → 3.0.0 (major, breaking): wholesale overhaul to a verification-first, run-to-100%-clean system.** Consolidated 21 overlapping skills into **3 disciplined surfaces + 3 utilities**:
  - **`/plan`** — clarify → parallel research → design → emit tasks + a machine-checkable Definition of Done (+ contract-compliant issues). Absorbs `/architect`, `/brainstorm`, `/scope`, `/product-manager`, `/deepen-plan`, `/issue`.
  - **`/lfg`** — autonomous build-to-done: implement → **verify-loop** (build, zero-warning lint, typecheck, **full** test suite, Playwright E2E + screenshots) until green → open a PR with embedded visual evidence → **watch CI + the project's AI reviewers and fix every round until `reviewDecision=APPROVED` and all checks pass** (self-paced ~3-min polls, cap 10, then escalate). Commits learnings. Absorbs `/work`, `/test`, `/debug`, `/optimize`, `/review-pr`, `/security-audit`. Removed the soft `|| true` lint gate.
  - **`/evolve`** — now compounds each learning into CLAUDE.md/patterns/agents then **prunes** the source file (capture → commit → compound → prune), replacing the blunt 90-day TTL; refreshed competitor sources (Obra superpowers, Every compound-engineering, Boris Cherny, Matt Pocock).

### Added
- **Definition-of-Done verify gate** — `scripts/verify-gate.sh` + `.psd/verify.json` (per-project commands, E2E flows, strictness, AI-reviewer logins, commit-learnings, active review agents), written by the rewritten `/setup`. Inert in repos without the config so it never disrupts opted-out repos.
- **Stop hook** (`hooks.json` → `scripts/verify-gate-stop-hook.sh`) — blocks finishing while the local DoD gate is not verifiably green at the current commit with a clean tree; armed only by the `.psd/finalizing` sentinel so it never fires mid-implementation or during PR-watch waits.
- **`runtime-verifier` agent** — the first agent that actually runs the app (build/lint/typecheck/full-suite/Playwright + screenshot capture), returning PASS/FAIL with evidence paths. Wired into `work-validator` as the terminal validation step.
- **Pattern docs** — `docs/patterns/{definition-of-done,issue-contract,worktrees-explained}.md` (incl. the multi-window parallel-`/lfg` how-to).
- **`agents/MANIFEST.md`** — skill→agent dispatch map.
- **PR visual evidence** — `/lfg` embeds Playwright screenshots that render on the GitHub PR page; the empty-checkbox PR template is gone.

### Changed (agents & routines)
- Merged `security-analyst` + `security-analyst-specialist` → **`security-reviewer`**. Renamed stale `agents/meta/meta-orchestrator.md` → `meta-reviewer.md` (matches its registered name). Agent total unchanged at 44.
- **Cloud routines unified to one source of truth:** the `lfg` routine now executes the `/lfg` SKILL.md workflow (Phases 3–7) instead of duplicating it and hands watch-until-clean to `pr-fix`; the `triage` routine now emits issue-contract-compliant issues (Definition-of-Done block).

### Removed
- 16 skills folded into the 3 surfaces (`work`, `test`, `debug`, `optimize`, `review-pr`, `security-audit`, `architect`, `brainstorm`, `scope`, `product-manager`, `deepen-plan`, `issue`, `changelog`, `clean-branch`, `swarm`, `triage`) and the loose snippet files (`git-workflow.md`, `parallel-dispatch.md`, `security-scan.md`, `test-runner.md`, `swarm-orchestration.md`).

## [2.17.0] - 2026-06-18

### Added
- **`/class-intercom` skill (psd-productivity → 2.15.0)** — self-contained Class Intercom social-comms CLI, generated with Printing Press from the live Class Intercom web app (a React SPA with a cookie/CSRF-authenticated Rails `/api` backend; no public API/spec — discovered via an authenticated in-page `fetch`/XHR capture) and hand-extended for PSD:
  - **Read commands** — social `channels` (with their UUIDs), the content/activity feed (`content list-content`), content tasks/failed-count/holidays (`content list-holidays` requires `--date-start`/`--date-end`), the social feed (`social list-feed`), `libraries`, the `moderation` queue, `reports`, `tasks` (+ `list-assignables`), `binder`, and per-resource `list-filters-config`. All hit real JSON `/api/...` endpoints.
  - **`create-draft`** — creates an *unsent* draft social post via `POST /api/compose-v2/submit_new` with `state` hard-forced to `save_draft` (never `publish`/`schedule`), so it structurally cannot post or notify; dry-run by default, `--confirm` to create. Generates a fresh `assignment_id` (v4 UUID) per draft like the composer does, and fetches the Rails CSRF token from an app page to send as `X-CSRF-Token` (the write 422s without it). Live-verified against PSD's workspace (HTTP 200, `state:"draft"`).
  - **Cookie auth** — `auth login --chrome` reads the Class Intercom session cookie from Chrome via `pycookiecheat` (base URL `app.classintercom.com`).
  - **Distribution (no committed binaries)** — Go source vendored under `plugins/psd-productivity/skills/class-intercom/cli/`; prebuilt binaries (darwin/arm64, linux/amd64, windows/amd64; pure-Go `modernc.org/sqlite`, `CGO_ENABLED=0`, ~13 MB gzipped) published via GitHub Release and fetched on first run by `scripts/ensure-binary.sh` (falls back to `go build` when offline + Go present). New `.github/workflows/classintercom-cli-release.yml` cross-builds + publishes the gzipped binaries on a `classintercom-cli-v*` tag.

## [2.16.0] - 2026-06-16

### Added
- **`/parentsquare` skill (psd-productivity → 2.14.0)** — self-contained ParentSquare district-data CLI, generated with Printing Press from the live ParentSquare web app (no public API/spec; discovered via authenticated browser-sniff) and hand-extended for PSD:
  - **15 read endpoints** — district student/staff rosters (`dashboard/*.json`), school directories (`/api/v2/schools/{id}/directory`), class rosters (`/api/v2/sections/{id}/students|staff`), district/school/group/class event calendars, user autocomplete search, attendance report contacts, and `/api/v2/districts/{id}/data_health_stats | sync_info | totals`.
  - **`notification-activity`** — parses ParentSquare's server-rendered Notifications Activity report (no JSON API exists for it): per-school / per-staff / per-recipient message counts (posts, DMs, alerts, auto-notices, secure documents), with district→school drill-in and `--section` (school-usage / staff-usage / recipients) / `--resource` / date-range filters.
  - **`create-draft`** — creates an *unsent* draft post; hard-forces `publish_option=DRAFT` and zeroes every recipient include, so it structurally cannot notify anyone (there is no "send" path); dry-run by default, `--confirm` to create.
  - **Cookie auth** — `auth login --chrome` reads the ParentSquare session cookie from Chrome via `pycookiecheat` (host-scoped to `www.parentsquare.com`).
  - **Distribution (no committed binaries)** — Go source vendored under `plugins/psd-productivity/skills/parentsquare/cli/`; prebuilt binaries (darwin/arm64, linux/amd64, windows/amd64; pure-Go, `CGO_ENABLED=0`) published via GitHub Release and fetched on first run by `scripts/ensure-binary.sh` (falls back to `go build` when offline + Go present). New `.github/workflows/parentsquare-cli-release.yml` cross-builds + publishes the gzipped binaries on a `parentsquare-cli-v*` tag.

## [2.15.0] - 2026-05-29

### Added
- **`/html-artifact` data register** (psd-productivity 2.13.0) — the skill can now build self-contained data dashboards, data-rich analytical reports, and data-story / scrollytelling landing pages, alongside the existing document/design/interactive/multi-variant registers.
  - **`references/data-viz.md`** — charting doctrine: inline the dataset as JSON (always self-contained), hybrid rendering (hand-built inline SVG by default; CDN library only for complex/interactive, with a vetted `file://`-safe list — Observable Plot, uPlot, ECharts, Chart.js, D3), and the chart-taste rules (one chart/one message, direct labeling, honest zero baselines, restrained grid, accent-derived color that is never the sole encoding, no chartjunk, humanized numbers, motivated motion, required `role="img"`/aria-label or hidden-table fallback).
  - **`references/dashboard-patterns.md`** — the three page shapes (analytical dashboard, data-story landing, analytical report), tasteful KPI cards (number + comparison context + trend, no gradient), bento/grid layout with mixed cell sizes, sticky filter toolbars that re-render from the inline data, BLUF/findings→recommendations structure, and data-honesty rules.
  - **`assets/chart-snippets.html`** — a reference scaffold with data-driven inline-SVG bar, line+area (with reference line and end label), sparkline, and KPI-card patterns, all reading from an inline JSON block.
  - Wired into SKILL.md routing (new "Data / dashboard" register), nuanced the `anti-slop-bans.md` hero-metric ban (bans the cliché execution, not KPI cards), cross-linked `document-patterns.md`, and added data-specific checks to `preflight-audit.md`.

## [2.14.0] - 2026-05-29

### Added
- **`/html-artifact` skill** (psd-productivity 2.12.0) — generates beautiful, self-contained single-page HTML artifacts with an anti-slop design doctrine synthesized from Thariq's "Unreasonable Effectiveness of HTML" and four open-source taste skills (`pbakaus/impeccable`, `alchaincyf/huashu-design`, `nextlevelbuilder/ui-ux-pro-max-skill`, `leonxlnx/taste-skill`). Routes by register — document/report, design/marketing, interactive editor, multi-variant exploration — and loads only the relevant guidance. Capabilities: self-contained single `.html` (inline CSS/JS, CDN fonts, opens via `file://`, auto-opens in browser via `scripts/open.sh`), interactive editors with copy-as-JSON/markdown/prompt exports, multi-variant comparison grids, and a mechanical pre-flight self-audit gate run against its own output before delivery.
  - **Reference set** (`references/`): `taste-core.md` (typography/color/layout/motion/copy rules + a rotate-don't-default font-pairing list), `anti-slop-bans.md` (reflex-reject fonts, the AI-purple ban, banned beige+brass hex palettes, codex tells with "why" + fixes), `document-patterns.md`, `interactive-patterns.md`, `multivariant.md`, `preflight-audit.md`, and `psd-branding.md`.
  - **Taste-first with opt-in PSD branding** — defaults to distinctive brief-appropriate taste; applies PSD identity (Sea Glass/Pacific palette, Josefin Sans/Slab, real logo files) only on request or for clear PSD audiences, reading values directly from the existing `psd-brand-guidelines` skill's `brand-config.json`/`assets/` (never AI-generated logos). Complements the Anthropic `frontend-design` skill rather than duplicating it.
  - **Structural-only scaffold** (`assets/base-scaffold.html`) ships reset, a11y, `prefers-reduced-motion`, print CSS, fluid type scale, and an embedded pre-flight checklist — deliberately no visual identity, to avoid converging every artifact on the same look.
  - Frontmatter: `model: claude-opus-4-8`, `effort: high`, `extended-thinking: true`, `paths:` scoped.
- **`/board-policy-formatter` skill** (psd-productivity 2.12.0) — reformats a Google Doc, PDF, or Word document into the official PSD school board policy/procedure template with zero text modification (extract → format → fidelity-verify → build docx). Previously developed but untracked; now committed and documented in the skill tables, directory trees, and counts. Scripts: `extract_text.py`, `convert_pdf.py`, `format_policy.py`, `build_docx.py`, `verify_fidelity.py`, `batch_format.py`.

### Changed
- **Upgraded all Opus model references from 4.6 to 4.8** (psd-coding-system 2.4.0 + psd-productivity 2.12.0) — updated `model: claude-opus-4-6` → `model: claude-opus-4-8` across 31 skill frontmatter files (10 psd-productivity + 21 psd-coding-system) and 3 agent frontmatter files (`plan-validator`, `architect-specialist`, `meta-orchestrator`), plus 2 agent documentation references (`agent-native-reviewer`, `configuration-validator`) and the CLAUDE.md "Model Selection" rules/strategy prose. Opus 4.8 is the current Claude Code default frontier model. Historical CHANGELOG entries were intentionally left at their original `4-6`/`4-5` values. Sonnet references remain `claude-sonnet-4-6` (current Sonnet); the hard rule still holds — never put `model: claude-sonnet-4-6` in skill frontmatter, since Sonnet 4.6 rejects the `effort` parameter Claude Code sends (GitHub issue #30795).

## [2.13.1] - 2026-04-29

### Fixed
- **psd-coding-system plugin failed to load** (psd-coding-system 2.3.1) — removed invalid `alwaysLoad` field from the `context7` mcpServers entry in `plugin.json`. The field is not part of the plugin manifest schema and caused `claude plugin validate` to fail with `mcpServers: Invalid input`, which prevented the entire plugin (all skills and agents) from loading. The `alwaysLoad` "adoption" claim from v2.13.0 has been removed from CLAUDE.md's adopted-features table; if/when this is supported in plugin.json the table can be restored.

## [2.13.0] - 2026-04-28

### Added
- **Adopt Claude Code v2.1.83-v2.1.122 features** (psd-coding-system 2.3.0, PR #58, closes #56):
  - **`alwaysLoad` MCP config** (v2.1.121) — Context7 tools (`resolve-library-id`, `query-docs`) eagerly loaded, eliminating deferred-search latency
  - **`$schema` in plugin.json** (v2.1.120) — added to both psd-coding-system and psd-productivity, enables `claude plugin validate`
  - **`keep-coding-instructions: true`** (v2.1.94) — added to work-researcher, learning-writer, and test-specialist agents
  - **`PreCompact` hook** (v2.1.105) — new `pre-compact-context.sh` preserves branch, uncommitted changes, recent commits, and active issue number before context compaction
  - **Agent `mcpServers` frontmatter** (v2.1.117) — framework-docs-researcher, best-practices-researcher, and repo-research-analyst now declare Context7 dependency directly
  - **PostToolUse `outputReplace`** (v2.1.121) — new `redact-secrets.sh` auto-redacts API keys, Bearer tokens, AWS keys, and password assignments from Bash output before Claude sees them (perl-based for macOS BSD portability)

### Fixed
- **learning-writer agent producing zero output** (psd-coding-system 2.3.0, PR #59, closes #57):
  - Added `Bash` tool so the agent can run `mkdir -p` for category directories — previously `Write` failed silently when the directory did not exist
  - Removed stale `TRIGGER_REASON` input field that no skill ever populated
  - Removed "Skip if routine" escape hatch from all six consuming skills (`/work`, `/test`, `/review-pr`, `/lfg`, `/debug`, `/optimize`) — template placeholders were being passed literally and read as "routine," suppressing every learning capture
  - Added `[FILL:]` prefixes to skill prompts to force real data substitution rather than placeholder text
  - Strengthened agent behavior to "Write the learning document" unconditionally
  - Quoted the `mkdir -p` path against special characters in category names
  - Replaced `etc.` shorthand in `/review-pr` CATEGORY list with the exact 11-category enum from the agent definition

## [2.12.0] - 2026-04-27

### Changed
- **`/triage` skill — deep diagnosis + dual FreshService update** (psd-coding-system 2.2.0):
  - New Phase 1.5 fans out three research agents in parallel — `repo-research-analyst`, `git-history-analyzer`, `bug-reproduction-validator` — to produce a Diagnosis Brief (suspected root cause, likely files, related commits, reproduction status, open questions) before invoking `/issue`
  - Diagnosis Brief is appended to the issue description so `/issue` populates Steps to Reproduce / Root Cause / Proposed Fix from real evidence rather than placeholders
  - Captures GitHub issue URL after `/issue` completes; aborts Phase 3 if URL not parseable
  - Phase 3 split into two FreshService writes: a **private internal note** (`POST /tickets/{id}/notes` with `private: true`) carrying the full Diagnosis Brief + GitHub URL, and a sanitized **public reply** to the requester containing the GitHub URL plus a status acknowledgement
- **`/issue` skill — mandatory Completion Criteria** (psd-coding-system 2.2.0):
  - New top-level "Mandatory Completion Criteria" section defines the universal floor every issue must satisfy
  - All three templates (Feature Request, Bug Report, Improvement/Refactoring) gained a Completion Criteria block above their Acceptance Criteria — unit/integration tests, e2e tests, zero lint warnings on touched files, type-check clean, e2e framework scaffold if missing, PR description listing every touched file
  - Each template's Acceptance Criteria now includes an explicit `E2E flow(s) covered:` line with `N/A — <reason>` escape hatch for refactors with no UI surface
- **`/work` skill — strict touched-files quality gate + e2e enforcement** (psd-coding-system 2.2.0):
  - Phase 4 testing replaced with strict per-file lint enforcement: ESLint `--max-warnings 0` for JS/TS, ruff/flake8 for Python, shellcheck for shell, jq for JSON. **Pre-existing warnings on touched files MUST be fixed** — no `eslint-disable`, `# noqa`, or `@ts-ignore` suppressions. TypeScript `tsc --noEmit` runs without error suppression
  - New Phase 4.5 enforces e2e coverage: detects Playwright / Cypress / custom e2e setups and runs them; scaffolds Playwright if no framework exists; honors `E2E flow.*N/A` waiver from the issue body
  - Phase 5 result handling: `PASS_WITH_WARNINGS` is promoted to FAIL when the warning lives on a touched file
  - Phase 6 PR body now includes a Completion Criteria checklist plus a `## Touched Files` list emitted from `git diff --name-only`

## [2.11.0] - 2026-04-23

### Added
- **`/debug` skill — structured root-cause analysis** (psd-coding-system 2.1.0):
  - Reproduce → hypothesize → test → verify → fix → learn workflow
  - Automatic learning capture on completion
- **`/optimize` skill — metric-driven iterative optimization** (psd-coding-system 2.1.0):
  - Baseline measurement → targeted optimization loops → verification
- **correctness-reviewer agent** (psd-coding-system 2.1.0):
  - Validates logical correctness, edge cases, and invariant preservation
- **adversarial-reviewer agent** (psd-coding-system 2.1.0):
  - Stress-tests code against adversarial inputs, race conditions, and failure modes
- **Cross-skill integration test harness** (psd-productivity 2.11.0):
  - Reusable test framework for validating skill interactions and shared infrastructure
- **Shared BaseApiClient refactor** (psd-productivity 2.11.0):
  - Common API client library extracted from duplicate patterns across skills
  - Consistent error handling, rate limiting, and retry logic

### Changed
- **Claude Code feature adoption** (psd-coding-system 2.1.0): Updated skills and agents for latest Claude Code capabilities (PR #49)
- **`/clean-branch` fix** (psd-coding-system 2.1.0): Corrected branch cleanup logic (PR #51)
- **Skill hardening from MV migration** (psd-productivity 2.11.0): Robustness improvements to skills based on lessons learned from McKinney-Vento DocuSign migration (PR #42)

### Fixed
- `/clean-branch` skill now correctly handles edge cases in post-merge cleanup

## [2.10.0] - 2026-04-17

### Added
- **n8n-manager: MCP-based folder management** (psd-productivity 2.10.0):
  - `n8n_mcp_client.js` — shared MCP client for n8n's native MCP server (JSON-RPC, bearer token auth)
  - `list_folders.js` — list folders via MCP `search_folders` tool
  - `manage_folders.js` — folder/tag management: list, search, organize report, ensure standard tags, tag workflows
  - 8 standard PSD tags: `psd-production`, `psd-ess`, `psd-google`, `psd-infrastructure`, `psd-evaluations`, `psd-timesheets`, `psd-compliance`, `psd-documenso`
  - Folder structure conventions: ESS Evaluations, ESS Timesheets, ESS Compliance, PSD Infrastructure, PSD Servers
  - Organization audit report: missing folders, missing tags, naming compliance
  - Auto-discovers projectId from workflow shared field (MCP search_projects returns personal projects)
- **pdf-builder: custom table column widths** — `col_widths` property (fractional array) for non-uniform table columns
- **pdf-builder: custom table row height** — `row_height` property on table sections
- **letterhead: bold department name** — department line in contact block now renders in Inter-Bold

### Changed
- **n8n-manager SKILL.md** — added folder & organization command reference, folder structure table, standard tags table, folder creation note (UI only — public API limitation)

## [2.9.0] - 2026-04-02

### Added
- **`/docusign` skill — DocuSign migration and export manager** (psd-productivity 2.9.0):
  - JWT authentication with RSA-SHA256 signing, token caching, auto-refresh, base URI discovery
  - Token bucket rate limiter for 3,000 calls/hour API limit
  - Template operations: list, get, export as Documenso JSON, download PDFs with field coordinate mapping
  - Envelope operations: list/search, get, download signed PDFs, download audit trails/certificates
  - PowerForm operations: list, get with migration hints
  - Account inventory export (templates, PowerForms, groups, brands, envelope stats by year)
  - Bulk download with checkpointing for 55K+ envelopes (~18 hours), resume, retry, progress reporting
  - 20-day migration plan, DocuSign→Documenso mapping guide, JWT setup guide
  - 13 scripts, 3 reference docs, no npm dependencies

## [2.8.2] - 2026-04-02

### Added
- **n8n-manager**: Naming convention table for workflows, envelopes, templates, and Drive files. Multi-page form data merge warning with code example in node catalog.
- **documenso-manager**: Envelope naming convention documentation (title prefix pattern used by router for dispatching).
- **pdf-builder**: Duplicate field label warning (same label produces same manifest slug, losing one field's position). Spacer page break tip (~80pt after signatures pushes next section to new page).

## [2.8.1] - 2026-04-01

### Added
- **n8n-manager**: Community Edition limitations section, Code node sandbox restrictions (complete available/unavailable list), Form Trigger branding guide (iframe workaround, CSS variables, deactivation cycle), Google Sheets gotchas (auto-map pitfalls, schema format), Google Drive known issues (download bug, template server workaround), API deployment gotchas (shell escaping, `__rl` format, settings stripping, body serialization), 3 new workflow templates (Document Completion Router, Asset Server, Error Notification Handler), expanded tag convention
- **documenso-manager**: Field pre-filling section (`fieldMeta.text` + `readOnly` pattern with examples), webhook ID mismatch warning (numeric vs `envelope_xxxxx`), `envelopeItems` naming documentation, webhook management UI-only note, signing preview CSS bug #2669 documentation, same-email deduplication warning
- **pdf-builder**: Custom `height` property on `field_row` fields (for textarea-sized boxes), Template Server pattern section (base64-embedded webhook serving), critical n8n gotchas in integration guide (sandbox, shell escaping, form URLs, hidden fields, resource locator format)

### Changed
- **pdf-builder/generate_pdf.py**: `field_row` now supports per-field `height` property (default 22pt, configurable per field)

## [2.8.0] - 2026-04-01

### Added
- **`/pdf-builder` skill — branded PSD PDF generator** (psd-productivity 2.8.0):
  - **Branded letterhead system**: PSD horizontal logo, Pacific (#25424C) color bar, district address/phone/website, Sea Glass (#6CA18A) accent lines, page-aware footer with page numbers
  - **Font system**: Inter Regular/Bold (Google Fonts) for body/form fields, Josefin Sans Bold for headings — clean, legible form typography separate from brand display fonts
  - **3 scripts**: `generate_pdf.py` (core generator with JSON spec + template modes), `letterhead.py` (letterhead module), `install_fonts.py` (one-time font downloader from Google Fonts CDN)
  - **8 built-in templates**: permission-slip, employment-agreement, contractor-agreement, policy-acknowledgment, field-trip-waiver, board-resolution, leave-request, generic-form
  - **7 section types**: heading, paragraph, field_row (labeled input boxes), checkbox_group, table, signature_block (multi-signer), spacer, divider
  - **Documenso field manifest**: every PDF outputs a `.fields.json` with percentage coordinates (0-100) that map directly to Documenso's `add_fields` API — automatic reportlab-to-Documenso coordinate conversion
  - **10 field types**: TEXT, DATE, NAME, EMAIL, NUMBER, SIGNATURE, INITIALS, CHECKBOX, DROPDOWN, MULTILINE_TEXT — all with correct Documenso outer/inner type mapping
  - **Dual-mode operation**: interactive via `/pdf-builder` in Claude + scriptable via `uv run generate_pdf.py --json/--template` for n8n automation
  - **Template data variables**: `{{variable}}` substitution in paragraph text + pre-filled field values
  - **Multi-page support**: page 1 letterhead + continuation page headers with document title
  - **4 reference docs**: coordinate-system.md (reportlab↔Documenso conversion), field-manifest-spec.md (JSON schema), document-layouts.md (page structure, sizing), n8n-integration.md (complete workflow pattern)
  - **n8n workflow pattern**: webhook → build spec → generate PDF → create Documenso envelope → add fields from manifest → distribute

## [2.7.0] - 2026-03-31

### Added
- **`/documenso` skill — document signing manager** (psd-productivity 2.7.0):
  - **Two-layer architecture**: official Documenso SDK MCP server for document/template discovery + 23 custom Bun/JS scripts for full v2 REST API CRUD
  - **23 scripts**: documenso_client.js (shared HTTP client with `api_xxx` auth), health_check.js, 6 envelope management scripts (list/get/create/update/delete/duplicate), 4 distribution scripts (distribute/redistribute/download/audit-log), 6 recipient & field scripts (add/update/remove for both), 4 template & folder scripts (list/get/use-template, list/create folder), documenso-mcp-proxy.sh
  - **Envelope builder protocol**: natural language → design recipients/fields → create with PDF upload → place signature fields → distribute for signing → track → download signed PDF
  - **4 reference documents**: API reference (v2 endpoints, 11 field types, 5 recipient roles, 13 webhook events), envelope lifecycle (states, field positioning guide with percentage coordinates), 8 PSD signing template patterns (employment contract, coaching stipend, vendor MOU, board acknowledgement, field trip permission, media release, facility use, substitute agreement), end-to-end PSD signing workflows with n8n integration patterns
  - **Safety guardrails**: never auto-distribute (sends real emails), confirm before delete, field coordinate validation (rejects >100%), status-aware operations
  - **n8n integration**: added Documenso to n8n-manager's PSD integration map with auth method, webhook events, community node reference, and key workflow pattern (HR template → sign → webhook → Google Drive)
  - **Server URL never hardcoded** — all scripts read DOCUMENSO_HOST from environment/secrets
  - **API gotchas documented**: auth is NOT Bearer (literal `api_xxx`), field coordinates are percentages (0-100) not pixels, `fieldMeta.type` must be lowercase, `placeholder` field is required, batch endpoints use `data` key not named arrays

### Changed
- **`secrets.js`** — added `SECRETS.documenso` namespace (host, apiKey)
- **`secrets.py`** — added DOCUMENSO_HOST, DOCUMENSO_API_KEY to KNOWN_SECRETS and VAULT_MAP
- **`plugin.json`** (psd-productivity) — added Documenso MCP server, updated description and skill count (29→30)
- **n8n integration map** — added Documenso section with auth, endpoints, webhook events, community node info

## [2.6.0] - 2026-03-31

### Added
- **`/n8n` skill — comprehensive n8n workflow automation manager** (psd-productivity 2.6.0):
  - **Three-layer architecture**: n8n native Instance MCP (workflow discovery/execution), czlonkowski/n8n-mcp (1,396 node docs + 2,709 templates), and 24 custom Bun/JS scripts for full REST API CRUD
  - **24 scripts**: n8n_client.js (shared HTTP client with cursor-based pagination), health_check.js, 7 workflow management scripts (list/get/create/update/delete/activate/deactivate), validate_workflow.js (catches duplicate node names and broken connections), deploy_workflow.js (validate + create + auto-inject settings), trigger_workflow.js (webhook POST), 3 execution scripts (list/get/retry), 3 credential scripts (list/schema/create), 2 tag scripts, 2 variable scripts, run_audit.js, n8n-mcp-proxy.sh (dynamic MCP proxy reading host from .env)
  - **Workflow builder protocol**: natural language → design → generate JSON → validate → deploy → test → activate
  - **4 reference documents**: workflow JSON spec (connection model, node format), node catalog (15+ common nodes with JSON snippets), PSD integration map (Freshservice, PowerSchool, Google Workspace, Red Rover, Slack credential configs), 7 PSD workflow templates (equipment request, absence digest, student intake, report scheduler, health monitor)
  - **Safety guardrails**: confirm before destructive actions, enforce unique node names, tag convention (psd-production/staging/template), no direct production edits, webhook authentication required
  - **Server URL never hardcoded** — all scripts and MCP proxy read N8N_HOST from environment/secrets for easy migration
- **`secrets.js` — JavaScript secrets manager** (psd-productivity 2.6.0):
  - Created `plugins/psd-productivity/scripts/secrets.js` as JS counterpart to secrets.py
  - Fixes 18 existing broken freshservice-manager and redrover-manager scripts that referenced non-existent secrets.js
  - Priority chain: environment variables → `~/Library/Mobile Documents/.../Geoffrey/secrets/.env`
  - Service-specific namespaces: `SECRETS.freshservice`, `SECRETS.redrover`, `SECRETS.n8n`, `SECRETS.openai`, etc.
  - CLI mode: `bun secrets.js` shows availability of all known secrets

### Fixed
- **`secrets.py` ENV_FILE path** — corrected from `~/.config/psd-productivity/.env` (didn't exist) to actual location at `~/Library/Mobile Documents/com~apple~CloudDocs/Geoffrey/secrets/.env`
- **`secrets.py` KNOWN_SECRETS** — added N8N_HOST, N8N_API_KEY, N8N_MCP_TOKEN, RED_ROVER_USERNAME, RED_ROVER_PASSWORD

### Changed
- **`plugin.json`** (psd-productivity) — added n8n-instance and n8n-docs MCP servers, updated description and skill count (28→29)

## [2.5.8] - 2026-03-20

### Improved
- **`/slides-to-site` thumbnail automation** (psd-productivity 2.5.6) — replaced broken `gws drive files export` with Slides API `presentations.pages.getThumbnail` endpoint. Automatically fetches a 1600×900 PNG of the first slide and downloads it via curl, eliminating the need for manual screenshot capture.

## [2.5.7] - 2026-03-20

### Added
- **`/slides-to-site` skill** (psd-productivity 2.5.5) — converts Google Slides presentations into psd401.ai presentation pages. Reads full slide content via `gws slides`, collects metadata interactively, generates properly formatted markdown with frontmatter, exports thumbnails, and supports batch mode with commit-and-push to trigger Amplify deploy.

## [2.5.6] - 2026-03-20

### Fixed
- **`/enrollment` skill — speed & reliability overhaul** (psd-productivity 2.5.4):
  - **P223 never skipped**: Report order now strictly numbered STEP 1–8 with P223 as `[REQUIRED]` first — if P223 fails, execution stops immediately instead of silently continuing with backup reports
  - **Anti-stopping mandate**: Added completion-driven loop (Ralph-Loop pattern) that defines DONE and loops until all 17 schools are processed — replaces linear step list that invited stopping at school boundaries
  - **Context window pressure**: Added context management rules — no `take_snapshot` unless debugging, use `evaluate_script` for data extraction, `take_screenshot` with `filePath` for archival (prevents 50KB+ DOM snapshots from filling context)
  - **daysToScan=3 bug**: Consecutive Absence `daysToScan` field defaults to 3 in some school contexts — added explicit JS override to force 20 and post-run header verification
  - **District-level batching**: Restructured `/enrollment run` into Phase 1 (district batch: P223 + Enrollment Summary + Consecutive Absence at District Office level) → Phase 2 (per-school completion loop) → Phase 3 (post-reports) — estimated 50% time reduction pending live validation
  - **BUILD-PLAN.md**: Added Phase 7 documenting root causes, fixes, and district-level batching items needing live testing

## [2.5.5] - 2026-03-17

### Fixed
- **`/clean-branch`, `/bump-version`, `/triage`, `/evolve`, `/setup`, `/worktree`, `/changelog`, `/swarm`** (psd-coding-system 2.0.3) — completed the sonnet→opus fix missed in v2.5.4. All 8 remaining skills with `model: claude-sonnet-4-6` + `context: fork` were also failing due to the same Claude Code v2.1.68+ effort parameter regression. Zero `model: claude-sonnet-4-6` entries remain in any SKILL.md.

## [2.5.4] - 2026-03-17

### Fixed
- **`/review-pr`, `/security-audit`, `/test`** (psd-coding-system 2.0.2) — changed `model: claude-sonnet-4-6` → `model: claude-opus-4-6` + `effort: high` to fix API 400 errors caused by Claude Code v2.1.68+ unconditionally sending the `effort` parameter to all model invocations. Sonnet 4.6 does not support `effort`; Opus 4.6 does. (GitHub issue #30795)
- **`/enrollment`, `/browser-control`, `/chief-of-staff`, `/google-workspace`** (psd-productivity 2.5.3) — same model fix applied to all four skills that had `model: claude-sonnet-4-6` in frontmatter.
- **CLAUDE.md** — added "Model Selection Rules for Skills" section documenting the constraint: never explicitly specify `model: claude-sonnet-4-6` in skill frontmatter while Claude Code default is Opus 4.6. Lightweight skills without a `model:` field are safe (they inherit the default).

## [2.5.3] - 2026-03-15

### Changed
- **`/work`, `/lfg`, `/review-pr`, `/security-audit`** — eliminated the GitHub issue creation escape hatch from all implementation skills. These skills no longer call `gh issue create` for findings discovered during a session. Every flagged issue must be fixed inline. If a fix is genuinely blocked by an external constraint, the skill now stops and uses `AskUserQuestion` to ask the user how to proceed — no TODOs, no deferred issues.
- **`/review-pr` Phase 2 agent prompts** — all 8 conditional feedback agents (security, performance, test, architecture, telemetry, shell/DevOps, configuration, UX) now require direct code implementation rather than analysis-and-recommend. Prompts changed from "Analyze and provide solutions" to "Analyze... then implement fixes directly. Do not just report — make the code changes."

## [2.5.2] - 2026-03-14

### Fixed
- **`enrollment` skill — `report-checklist.md`** — corrected 5 broken/missing automation patterns discovered during live DES run:
  - **P223 URL**: `/admin/reports/compliance/p223form.html` 404s — replaced with `statereports.html?repType=state` + JS link finder
  - **P223 form scroll**: `window.scrollTo` has no effect; must use `document.getElementById('content-main').scrollTop = 1200`
  - **P223 output**: documented ZIP download + bash extract/rename command for `WA_P223_Form.pdf` and `WA_P223_Audit.csv`
  - **Enrollment Summary date trigger**: Tab key pattern does not work — jQuery datepicker `onSelect` skips if `lastVal === date`; correct pattern clears `data.lastVal = null` then calls `data.settings.onSelect.call(input, date, data)`
  - **`wait_for` false positives**: `"Completed Reports"` and `"Result File"` match static DOM elements before reports finish; replaced with `["Download Completed", "Download Pdf"]` for queue polls and `["Total In Grade"]` for Enrollment Summary
  - **Session health check**: added pre-flight JS snippet to detect expired PS sessions before starting reports

## [2.5.1] - 2026-03-13

### Fixed
- **`enrollment` skill** — removed non-functional `powerschool-navigator` agent; subagents cannot inherit Chrome DevTools MCP tools from parent session. All PowerSchool browser automation now runs directly in the main session.
- **`enrollment` skill** — reordered report sequence: P223 Form and Audit moved to first position as the primary EDS deliverable. Added pre-flight checklist (disable Brave "Ask where to save" setting). Added proven `evaluate_script` JS patterns for all report forms.
- **`report-checklist.md`** — added direct URLs, explicit JS field patterns, and save commands for each report type. Documented Entry/Exit auto-refresh behavior (no submit button), Class Attendance Audit radio/checkbox patterns, and Consecutive Absence multi-select picker.
- **`browser-control/SKILL.md`** — replaced stale powerschool-navigator delegation reference with main-session automation guidance.

## [2.5.0] - 2026-03-13

### Fixed
- **`enrollment` skill** — restored 18 `mcp__chrome-devtools__*` tools to `allowed-tools` and switched browser automation from agent delegation to direct MCP tool use. The `powerschool-navigator` agent cannot access MCP tools when invoked as a subagent (MCP servers are not propagated to subagent contexts), so the enrollment skill now drives PowerSchool navigation directly. The original rate limit errors were caused by the 1M context window model variant, not the MCP tool declarations.

## [2.4.0] - 2026-03-13

### Fixed
- **`enrollment` skill** — removed 18 `mcp__chrome-devtools__*` tools from `allowed-tools` that caused "Rate limit reached" errors on skill load. Browser automation is delegated to the `powerschool-navigator` agent which declares its own Chrome DevTools tools, so the enrollment skill never needed direct MCP tool access.

## [2.3.0] - 2026-03-13

### Added
- **Browser control skill** (`/browser-control`) — browser automation for authenticated web apps using Chrome DevTools MCP, replacing unreliable Claude-in-Chrome integration
  - Connects to Brave Browser Nightly via `--remote-debugging-port=9222` to bypass PSD district MDM restrictions on Chrome remote debugging
  - Persistent debug profile at `~/.psd-browser-automation` preserves login sessions across restarts
  - Launch script with status check, headless mode support
  - 30 Chrome DevTools MCP tools: navigation, clicking, form filling, screenshots, snapshots, JavaScript evaluation, network inspection
- **Chrome DevTools MCP server** — declared in `psd-productivity` plugin.json `mcpServers` for automatic registration on plugin install

### Changed
- **`powerschool-navigator` agent** — migrated from 11 `mcp__claude-in-chrome__*` tools to 18 `mcp__chrome-devtools__*` tools + Bash
- **`enrollment` skill** — migrated from 10 `mcp__claude-in-chrome__*` tools to 17 `mcp__chrome-devtools__*` tools, added browser launch prerequisite
- **`psd-productivity`** — 26 → 27 skills
- **All version references** bumped to 2.3.0

## [2.2.1] - 2026-03-13

### Fixed
- **Model identifiers** — all `psd-productivity` skills and agents used invalid `sonnet-4-6` model ID instead of `claude-sonnet-4-6`, causing skill launch failures
  - Skills: `enrollment`, `chief-of-staff`, `google-workspace-cli`
  - Agents: `powerschool-navigator`, `enrollment-validator`

## [2.2.0] - 2026-03-13

### Added
- **P223 enrollment automation** (`/enrollment`) — complete rewrite from placeholder to 13-command workflow automating Peninsula School District's monthly state enrollment reporting
  - 6 reference docs extracted from P223 Compliance Form, PSD Comprehensive Enrollment Reporting Manual, and 25-26 Enrollment Handbook
  - 7 Python scripts: FTE calculator, enrollment validator, month-over-month comparison, entry/exit balancer, ALE reconciler, Running Start reconciler, validation report + EDS import generator
  - `powerschool-navigator` agent — Claude-in-Chrome browser automation for 9 PowerSchool report types with correct parameters per school level (ES/MS/HS)
  - `enrollment-validator` agent — 9 validation checks (headcount consistency, FTE calc, 20-day absence, entry/exit balance, RS cap, program compliance, teacher assignment, FTE override audit, non-FTE course check)
- **Google Workspace CLI skill** (`/google-workspace`) — shared skill providing Drive, Sheets, Gmail, Calendar, Chat, and Docs access via `gws` CLI with multi-account auth support
- **`.gitignore`** — added Python `__pycache__` and `.pyc` patterns

### Changed
- **`psd-productivity`** — 25 → 26 skills, 0 → 2 agents
- **All version references** bumped to 2.2.0

## [2.1.0] - 2026-03-13

### Added
- **23 skills migrated to `psd-productivity`** from Geoffrey personal assistant — plugin now has 25 total skills (23 new + 2 existing placeholders)
- **Productivity** (3): `freshservice-manager`, `redrover-manager`, `legislative-tracker`
- **Content & Document Generation** (9): `writer`, `docx`, `pptx`, `pdf`, `pdf-to-markdown`, `xlsx`, `presentation-master`, `assistant-architect`, `sop-creator`
- **Research & Intelligence** (3): `research`, `multi-model-research`, `strategic-planning-manager`
- **Audio & Media** (3): `elevenlabs-tts`, `local-tts`, `image-gen`
- **Planning & Decision-Making** (2): `seven-advisors`, `skill-creator`
- **PSD-Specific** (3): `psd-athletics`, `psd-brand-guidelines`, `psd-instructional-vision`

### Changed
- **`psd-productivity` plugin.json** — version 2.0.0 → 2.1.0, updated description and keywords
- **marketplace.json** — version 2.0.0 → 2.1.0, updated psd-productivity entry
- **All documentation** — CLAUDE.md, README.md, psd-productivity README updated with full skill inventory

## [2.0.0] - 2026-03-13

### Changed
- **Marketplace rebranded** from `psd-claude-coding-system` to `psd-claude-plugins` — now a multi-plugin marketplace for Claude Code and Claude Cowork
- **Coding plugin renamed** from `psd-claude-coding-system` to `psd-coding-system` — directory, plugin.json name, and all 87 `subagent_type` references updated
- **Repository name** changed from `psd-claude-coding-system` to `psd-claude-plugins`
- **Version bumping** now covers 7 locations (added `psd-productivity` plugin.json)

### Added
- **`psd-productivity` plugin** scaffolded as a new independently installable plugin for general-purpose productivity workflows, designed for both Claude Code and Claude Cowork
- **`/enrollment` skill** (placeholder) — enrollment workflow for PSD families
- **`/chief-of-staff` skill** (placeholder) — daily briefings, priority management, and executive support
- **Multi-plugin marketplace architecture** — `marketplace.json` now lists two plugins that can be installed independently

### Removed
- **`psd-claude-coding-system` name** — replaced by `psd-coding-system` (shorter, cleaner)

## [1.28.1] - 2026-03-10

### Fixed
- **Anti-deferral mandate** added to `/work`, `/review-pr`, and `/lfg` skills — explicit instruction to fix all findings now, with legitimate deferrals requiring a GitHub issue via `gh issue create` (not PR comments or TODOs)
- **"Consider for Improvement" deferral language** removed from 5 agents (`security-analyst-specialist`, `telemetry-data-specialist`, `configuration-validator`, `shell-devops-specialist`, `security-scan`) — replaced with "Low Priority (Fix Before Merge)"
- **"Non-blocking" warnings** in `work-validator` changed to "must fix" — all findings now labeled as requiring action
- **P3 severity label** in `/review-pr` changed from "Suggestions (Non-Blocking)" to "Low Priority (Fix Before Merge)"
- **"Consider Refactoring"** in `pattern-recognition-specialist` changed to "Refactor Now"
- **PASS_WITH_WARNINGS handling** in `/work` tightened from soft "fix the warnings" to "fix ALL warnings — they are issues, not suggestions"
- **Follow-up issue escape hatch** removed from `/review-pr` — replaced with rule that legitimate deferrals must become GitHub issues, never PR comments

## [1.28.0] - 2026-03-09

### Added
- **`/evolve` skill drift detector** — Phase 1 scans all `SKILL.md` files for deferral language (`consider`, `optional`, `if needed`, `where reasonable`, `follow-up issue`) and flags files with >5 hits as behavioral drift candidates. Catches cross-cutting work-avoidance patterns before they affect output quality.
- **`/evolve` learning capture health check** — After TTL cleanup, warns if <3 learnings exist despite >5 commits in last 14 days. Helps detect when learning-writer is underactive.
- **`/evolve` issue → implementation pipeline** — Phase 5 now lists issues created in Phase 4.5 with `/work #N` commands, eliminating the manual context switch from identification to implementation.
- **`/bump-version` cache refresh prompt** — After `git push origin vX.Y.Z`, the skill prompts to run `/reload-plugins`, preventing recurring stale cache warnings in subsequent `/evolve` runs.
- **`deployment-verification-agent` and `bug-reproduction-validator`** added to `/setup` config schema — these conditional agents were previously omitted despite being dispatched by `/review-pr`.

### Changed
- **`/review-pr` Phase 0.7** — Now reads `.claude/review-config.json` (created by `/setup`) before agent dispatch. Agents set to `false` are skipped via `agent_enabled()` helper, making `/setup` integration functional.
- **`/setup` `show` command** — Now calls `exit 0` after displaying config instead of falling through to interactive agent selection.
- **`/setup` agent count** — Corrected from "14" to "20" throughout; added 2 missing context-triggered agents; renumbered language reviewers 15–18 → 17–20.

### Fixed
- **`grep -c || echo 0` double-output bug** in `/evolve` drift check — `grep -c` outputs `0` on no-match but exits 1, causing `|| echo 0` to append a second `0`, breaking arithmetic comparison with "integer expression expected". Fixed with `HITS=${HITS:-0}` pattern.
- **`printf` format string vulnerability** in `/evolve` drift check — `printf "$DRIFT_FILES"` used variable as format string. Fixed to `printf "%s" "$DRIFT_FILES"`.
- **Learning health check ran before TTL cleanup** — `TOTAL_LEARNINGS` was counted pre-deletion, inflating the check. Moved to after TTL cleanup block.
- **`/deepen-plan` argument-hint** — Removed unimplemented `'clipboard'` option that was never handled in Phase 1.

## [1.27.0] - 2026-03-09

### Added
- **`/changelog` skill** — Auto-generate structured Keep-a-Changelog entries from git history. Reads commits since a tag, classifies into Added/Changed/Fixed categories, and optionally inserts into CHANGELOG.md. Eliminates manual changelog writing in the `/bump-version` workflow.
- **`/deepen-plan` skill** — Parallel per-section plan research. Takes a plan file from `/architect` or `/scope` and spawns research agents simultaneously — best-practices-researcher for high-risk sections, framework-docs-researcher for medium-risk, learnings-researcher for low-risk. Produces annotated plan with research notes inline.
- **`/setup` skill** — Per-project review agent configuration. Interactive setup creating `.claude/review-config.json`; `/review-pr` now reads this config (Phase 0.7) and skips agents set to `false`. Supports `show`, `reset`, and selective disable by number across all 20 review and language agents.

## [1.26.0] - 2026-03-09

### Added
- **`effort: high` on all opus-based skills and agents** — Since Claude Code v2.1.68, Opus 4.6 defaults to medium effort for Max/Team subscribers. Explicitly setting `effort: high` prevents silent degradation of reasoning depth on critical skills (`/work`, `/lfg`, `/brainstorm`, `/issue`, `/architect`, `/scope`, `/product-manager`) and agents (`plan-validator`, `meta-reviewer`, `architect-specialist`).
- **WorktreeCreate/WorktreeRemove hooks** — New hook events (v2.1.50, fixed in v2.1.69) auto-symlink `.env` into new worktrees and log cleanup on removal.
- **Plugin `settings.json`** — Ships recommended default auto-allow permissions for `gh`, `git`, and Context7 MCP tools (v2.1.49 feature).

### Changed
- **CLAUDE.md and `/evolve`** — Reference `/reload-plugins` command (v2.1.69) as primary refresh method instead of manual git pull + `/plugin install`.

### Deferred (evaluation needed)
- `/simplify` and `/batch` integration into workflows (items 7-8)
- HTTP hooks for external notifications (item 9)
- `InstructionsLoaded` hook for version display (item 10)
- Auto-memory vs learning system relationship (item 14)
- `includeGitInstructions` setting (item 15)
- `isolation: worktree` coverage audit for review agents (item 17)

## [1.25.1] - 2026-03-02

### Changed
- **Eliminate work deferral across skills** — Skills now fix all identified issues instead of deferring them as "suggestions to consider" or "follow-up issues"
- **`/review-pr`** — P3 findings must be fixed (not "applied where reasonable"), removed "Outstanding Items" section from PR comment template, follow-up issues only allowed for true scope-creep (unrelated to PR's purpose)
- **`/security-audit`** — Renamed "Suggestions (Consider for Improvement)" tier to "Low Priority (Fix Before Merge)", hardened Required Actions to say "Fix" not "Consider", added Step 3 to actually fix all findings after posting the review comment
- **`/lfg`** — P3 items are now fixed instead of skipped, commit message updated to reflect P1/P2/P3 fixes, PASS_WITH_WARNINGS requires fixing before proceeding
- **`/work`** — PASS_WITH_WARNINGS now requires fixing warnings before proceeding to PR creation instead of just noting them in PR body

## [1.25.0] - 2026-02-28

### Added
- **Iterative `/review-pr`** — Multi-round PR feedback handling. Rounds 2+ only process new comments since last run via PR comment markers (`<!-- review-pr:round:N:timestamp:T:sha:S -->`).
- **Phase 0.5: Incremental Detection** — Searches PR comments for round markers, sets `INCREMENTAL` mode with `SINCE_TIMESTAMP` filtering on all comment fetches.
- **`--full` flag** — Force complete re-review on any round: `/review-pr 123 --full`.
- **Early exit on no new feedback** — Incremental runs with no new comments exit gracefully with "PR up to date" message.

### Changed
- **Always-on structural agents skipped on rounds 2+** — architecture-strategist, code-simplicity-reviewer, pattern-recognition-specialist only run on Round 1. Incremental runs focus on addressing new reviewer feedback.
- **Phase 4 summary comment** — Now includes round marker with timestamp and HEAD SHA for stateless cross-session tracking.
- **All `$ARGUMENTS` references → `$PR_NUMBER`** — Supports `--full` flag parsing without breaking gh commands.
- **Learning capture** — Includes round number and incremental context in learning-writer prompt.
- **Learnings gitignored** — `docs/learnings/**/*.md` no longer committed to git. Learning files are local working data; agents build knowledge as you work.
- **90-day TTL on learnings** — `/evolve` Phase 1 now auto-deletes learning files older than 90 days (based on `date:` frontmatter). Runs on every `/evolve` invocation regardless of priority.

## [1.24.0] - 2026-02-28

### Added
- **`/bump-version` skill** — automates the 6-file version bump ritual. Reads current version from plugin.json, increments based on patch/minor/major argument, patches all 6 locations, prompts for CHANGELOG entry, commits, tags, and pushes.
- **`/evolve` Phase 0** — cache staleness check comparing repo version vs installed plugin cache version. Warns user with refresh command when stale.

### Fixed
- **`/evolve` Phase 4.5 repo detection** — multi-fallback chain: `gh repo view` → `git remote get-url origin` parsing → explicit warning. Fixes silent failure when `gh repo view .` fails in subdirectories.
- **`/evolve` Phase 4.5 label creation** — idempotent `evolve-feedback` label creation before issue creation. No more "label not found" errors on first run.
- **Item 5 from #27 (auto-commit state)** — moot since `.evolve-state.json` was gitignored in v1.23.0

### Changed
- **Skill count** 15 → 16

## [1.23.0] - 2026-02-28

### Added
- **`/brainstorm` skill** — collaborative requirements exploration using opus. Produces structured briefs with approaches, risks, and recommended next step before `/scope` or `/work`.
- **`/worktree` skill** — user-invocable git worktree management (create, list, remove, clean). Supports issue-number-based branch creation for parallel development.
- **`/swarm` skill** — orchestrates parallel agent teams. Falls back to Task-parallel dispatch when Agent Teams is not enabled. Decomposes tasks into parallelizable work units with dependency ordering.
- **`isolation: worktree`** added to deployment-verification-agent, data-migration-expert, work-validator (from #25)
- **`background: true`** added to learning-writer agent (from #25)
- **`.evolve-state.json` gitignored** — local per-machine state no longer tracked in git

### Changed
- **Skill count** 12 → 15

## [1.22.0] - 2026-02-27

### Changed
- **`/evolve` Phase 4.5 — Issue Routing** — Rewrote the feedback loop to detect whether `/evolve` is running inside the plugin repo or a consumer project. Findings are now classified as plugin-level or project-specific and routed to the correct GitHub repo. Previously, all issues were hardcoded to `psd401/psd-claude-coding-system` even when findings were project-specific.

## [1.21.0] - 2026-02-27

### Added
- **`/evolve` skill** - Zero-argument auto-decision command that reads system state and picks the highest-value action. Priority cascade: deep pattern analysis (≥8 unanalyzed learnings) → Claude Code release gap check → universal pattern contribution → plugin comparison → automation concepts → health dashboard
- **`.evolve-state.json`** - State tracking file at `docs/learnings/.evolve-state.json` recording timestamps of last analysis, release check, comparison, and concepts extraction
- **Plugin feedback loop** - `/evolve` Phase 4.5 auto-creates GitHub issues on psd401/psd-claude-coding-system when findings require plugin changes

### Removed
- **7 knowledge skills consolidated into `/evolve`**: `/compound`, `/meta-review`, `/meta-health`, `/claude-code-updates`, `/compound-plugin-analyzer`, `/compound-concepts`, `/contribute-pattern`

### Changed
- **Skill count** 18 → 12 (removed 7, added 1)
- **All documentation** updated to reference `/evolve` instead of removed skills
- **README.md** Quick Start and usage examples updated
- **CLAUDE.md** skill lists, directory trees, and data flow diagrams updated

## [1.20.1] - 2026-02-26

### Changed
- **GPT model upgrade** - `gpt-5.2-pro` → `gpt-5.3-codex` in gpt-5-codex agent and plan-validator agent
- **Gemini model upgrade** - `gemini-3-pro-preview` → `gemini-3.1-pro-preview` in gemini-3-pro agent
- **Codex reasoning effort** - Upgraded `model_reasoning_effort` from "high" to "xhigh" in gpt-5-codex and plan-validator agents

## [1.20.0] - 2026-02-18

### Added
- **Context7 MCP server** - Live framework docs for 100+ frameworks via `resolve-library-id` and `query-docs` tools. Configured in plugin.json, no API key required
- **`/lfg` skill** - Autonomous end-to-end workflow: implement → test → review → fix → learn. Delegates 5 of 10 phases to Task agents for context budget management. Dispatches test-specialist, work-validator, security-analyst-specialist, and language reviewers
- **Swarm orchestration documentation** - `docs/patterns/swarm-orchestration.md` documenting Agent Teams (experimental) leader/teammate/inbox pattern for future integration

### Changed
- **Learning capture now always-run** - `/work` (Phase 7), `/test` (Phase 6), `/review-pr` (Phase 6) always dispatch learning-writer agent instead of conditional triggers. Agent handles deduplication and novelty detection internally
- **plugin.json description/keywords cleaned** - Removed stale "telemetry", "self-improving", "meta-learning" references from plugin.json and marketplace.json
- **Skill count** 17 → 18 (added `/lfg`)

## [1.19.0] - 2026-02-18

### Added
- **`learning-writer` agent** (workflow) - Lightweight automatic learning capture agent with `memory: project`. Deduplicates against existing learnings and writes to `docs/learnings/{category}/`
- **`meta-reviewer` agent** (meta) - Deep analysis of accumulated learnings and agent memory. Uses opus-4-6 with `memory: project` and extended-thinking. Complete rewrite of the former meta-orchestrator
- **`/meta-review` skill** - On-demand analysis of accumulated learnings, producing prioritized improvement roadmaps via meta-reviewer agent
- **Conditional learning capture** in `/work` (Phase 7), `/test` (Phase 6), `/review-pr` (Phase 6) — triggers only when notable patterns detected (3+ errors, self-healing activated, P1 issues found, etc.)
- **`memory: project`** frontmatter on 4 agents: learnings-researcher, work-researcher, test-specialist, learning-writer, meta-reviewer — enables cross-session knowledge retention

### Changed
- **Sonnet 4.5 → 4.6** - Upgraded `claude-sonnet-4-5` to `claude-sonnet-4-6` across all 51 agent and skill files
- **`/meta-health` rewritten** - Replaced 759-line aspirational dashboard with simple, honest health check that counts learnings, lists agent memory files, and shows recent activity
- **hooks.json stripped** to PostToolUse only — removed SessionStart, UserPromptSubmit, SubagentStop, and Stop hook events
- **Agent counts** updated: 43 → 42 total, meta 3 → 1, workflow 3 → 4
- **Skill counts** updated: 25 → 17 total (removed 9 meta-*, added /meta-review, rewrote /meta-health)
- **Model strategy** updated in CLAUDE.md to reference sonnet-4-6 as default

### Removed
- **9 meta-* skills** that never worked on real data: meta-analyze, meta-learn, meta-implement, meta-experiment, meta-evolve, meta-document, meta-predict, meta-improve, meta-compound-analyze
- **2 dead meta agents**: code-cleanup-specialist, pr-review-responder
- **4 telemetry scripts**: telemetry-init.sh, telemetry-command.sh, telemetry-agent.sh, telemetry-track.sh (telemetry.json was always empty)
- **Telemetry architecture section** from CLAUDE.md (hooks data flow diagram, debugging instructions for telemetry)
- **Stale telemetry references** from /test and /review-pr skills

## [1.18.0] - 2026-02-05

### Added
- **New agents (2):**
  - `work-researcher` (workflow) - Pre-implementation research orchestrator that dispatches learnings-researcher, repo-research-analyst, best-practices-researcher, git-history-analyzer, test-specialist, domain specialists, security-analyst, and ux-specialist in parallel
  - `work-validator` (workflow) - Post-implementation validation orchestrator that dispatches language reviewers in LIGHT mode and deployment/migration validators based on changed files
- **`/test` self-healing loop** - Phase 4.5 "Fix & Retry Loop" automatically categorizes test failures as FIXABLE or NOT_FIXABLE, applies targeted fixes, and retries (max 3 iterations)
- **Post-edit validation hook** - PostToolUse hook (`scripts/post-edit-validate.sh`) validates syntax after Edit/Write operations: `.ts/.tsx` via tsc, `.py` via py_compile, `.json` via jq. Non-blocking with 10s timeout

### Changed
- **Refactored `/work` skill** from 594 lines to ~192 lines — decomposed into slim 6-phase orchestrator backed by work-researcher and work-validator agents. Research phases (1.5, 1.55, 1.6, 2.5, 2.6) collapsed into single work-researcher Task call. Validation phases (4.3, 4.4) collapsed into single work-validator Task call. Critical steps (branch creation Phase 2, commit/PR Phase 6) marked with `[REQUIRED — DO NOT SKIP]` headers
- **`/work` auto-detects default branch** via `gh repo view --json defaultBranchRef` instead of hardcoding `dev`
- **`/work` uses `git push -u origin HEAD`** for simpler push that works with any branch name
- **Updated agent counts** from 41 to 43 across all documentation (CLAUDE.md, README.md, plugins/README.md)
- **Workflow agents category** expanded from 1 to 3 agents

## [1.17.0] - 2026-02-05

### Added
- **New agents (4):**
  - `git-history-analyzer` (research) - Git archaeology agent for blame analysis, change velocity, hot file detection, fix-on-fix patterns, and ownership mapping
  - `repo-research-analyst` (research) - Codebase onboarding and deep research for architecture mapping, tech stack identification, and convention discovery
  - `schema-drift-detector` (review) - ORM-agnostic schema drift detection comparing model definitions, migrations, and raw SQL schemas across Prisma, Django, SQLAlchemy, TypeORM, Drizzle, and ActiveRecord
  - `data-integrity-guardian` (review) - PII and compliance scanning for GDPR, FERPA (K-12 education), sensitive data handling, and access control validation

### Changed
- **Enhanced `performance-optimizer` agent** - Added Big O complexity analysis (flag O(n^2)+ in hot paths), scalability projections (10x/100x load estimates), sub-200ms response time targets, memory leak pattern detection (unbounded caches, event listener leaks, closure captures), and database N+1 query detection with ORM-specific fix patterns
- **Enhanced `/work` skill** - Added Phase 1.55 (codebase research for unfamiliar repos via repo-research-analyst), Phase 2.5 (git history analysis for existing files via git-history-analyzer), Phase 4.4 schema-drift-detector alongside deployment-verification
- **Enhanced `/architect` skill** - Added repo-research-analyst invocation in parallel during Phase 1 context gathering for codebase structure context
- **Enhanced `/review-pr` skill** - Added conditional schema-drift-detector (triggers on migration/schema/ORM changes) and data-integrity-guardian (triggers on PII-related file changes) in Phase 2 parallel agent dispatch
- **Enhanced `/security-audit` skill** - Added Step 1.5 data-integrity-guardian invocation for PII/FERPA/GDPR compliance scanning on every security audit
- **Corrected agent counts** - Fixed total from 38 to 41, review from 13 to 14, research from 4 to 6 (previous counts were inaccurate)

## [1.16.0] - 2026-02-05

### Fixed
- **Critical: Agent subagent_type path resolution** - All subagent_type references in skill files now include category subdirectory prefixes (e.g., `psd-claude-coding-system:security-analyst-specialist` → `psd-claude-coding-system:review:security-analyst-specialist`). The v1.14.0 agent reorganization into category subdirectories broke agent invocation from skills that still used flat paths. Affected skills: `/security-audit`, `/work`, `/test`, `/issue`, `/architect`, `/product-manager`, `/review-pr`, plus `parallel-dispatch.md` and `security-scan.md` helper skills.

### Changed
- **Upgraded all Opus model references from 4.5 to 4.6** - Updated `claude-opus-4-5-20251101` → `claude-opus-4-6` across 16 skill frontmatter files, 3 agent files (plan-validator, architect-specialist, meta-orchestrator), and 2 agent documentation references (configuration-validator, agent-native-reviewer). Opus 4.6 is the latest frontier model available in Claude Code 2.1.32+.

## [1.15.2] - 2026-01-29

### Changed
- **Renamed `/plan` skill to `/scope`** - Resolves collision with Claude Code's built-in `/plan` command (which enters plan mode). The skill's core value is scope classification + tiered routing to execution, making `/scope` a more accurate name.
- Skill directory: `skills/plan/` → `skills/scope/`
- Frontmatter: `name: plan` → `name: scope`
- All documentation references updated (CLAUDE.md, README.md, plugin README)

## [1.15.1] - 2026-01-29

### Fixed
- hooks.json schema corrected to use nested `"hooks"` array wrapper required by Claude Code validator
- Previous flat format caused "expected array, received undefined" validation errors on plugin load

## [1.15.0] - 2026-01-29

### Added
- **New `/plan` skill** - Flexible planning on-ramp with tiered output (tasks/issues/PRD), scope classification, parallel research, and execution routing
- **New agents (6)**:
  - `best-practices-researcher` - Two-phase knowledge lookup (local → online) with mandatory deprecation validation
  - `framework-docs-researcher` - Framework/API deprecation checking with traffic-light status output
  - `bug-reproduction-validator` - Documented bug reproduction with evidence collection and root cause verification
  - `architecture-strategist` - SOLID compliance review and anti-pattern detection with structured checklists
  - `code-simplicity-reviewer` - YAGNI enforcement, complexity scoring, and simplification recommendations
  - `pattern-recognition-specialist` - Code duplication detection with threshold-based analysis (50+ tokens)
- New `agents/workflow/` category directory for workflow-specific agents
- `docs/learnings/` directory (was referenced by `/work` and `/compound` but missing)

### Changed
- **Enhanced `/review-pr`** - Massive parallelism with 3 new always-on review agents (architecture-strategist, code-simplicity-reviewer, pattern-recognition-specialist) + P1/P2/P3 severity classification output + conditional agent activation (data-migration-expert only for migrations, bug-reproduction-validator only for bug PRs)
- **Enhanced `/work`** - Incremental commit heuristic in Phase 3 ("Can I write a complete commit message right now?") + risk-based external research routing in Phase 1.6 for security/payments/auth topics via best-practices-researcher
- **Enhanced `/compound`** - YAML validation gates (Phase 4.5) block saving until frontmatter is complete and valid, with auto-fix for date/severity/title-length and re-prompting for missing required sections
- Updated CLAUDE.md with accurate agent/skill counts (38 agents, 25 skills) and new components

## [1.14.1] - 2026-01-22

### Fixed
- `learnings-researcher` agent now uses configured tools (Read, Grep, Glob) instead of bash commands
- Resolves "No such tool available: Bash" errors when agent is invoked

## [1.14.0] - 2026-01-22

### Added
- **Compound Engineering Integration** - Major update integrating best practices from Every's Compound Engineering plugin

**New Agents (9 total):**
- `deployment-verification-agent` - Go/No-Go checklists for risky deployments (migrations, schema changes)
- `data-migration-expert` - Validates ID mappings, foreign key integrity, data transformation logic
- `spec-flow-analyzer` - Gap analysis for feature specs, user flow permutations, edge case identification
- `agent-native-reviewer` - Validates AI-agent architecture parity, prompt consistency
- `learnings-researcher` - Searches knowledge base for relevant past learnings before implementation
- `typescript-reviewer` - Language-specific reviewer for TypeScript/JavaScript (light and full modes)
- `python-reviewer` - Language-specific reviewer for Python (type hints, async patterns, security)
- `swift-reviewer` - Language-specific reviewer for Swift (optionals, memory management, SwiftUI)
- `sql-reviewer` - Language-specific reviewer for SQL (injection prevention, performance, migrations)

**New Skills (2 total):**
- `/compound` - Capture learnings from current session for knowledge compounding
- `/contribute-pattern` - Share universal patterns to the plugin repository

**New Infrastructure:**
- `docs/patterns/` directory for plugin-wide universal patterns
- `scripts/language-detector.sh` for automatic language detection

### Changed
- **Agent Reorganization** - All 30 agents reorganized into category subdirectories:
  - `agents/review/` - 10 code review specialists
  - `agents/domain/` - 7 domain specialists
  - `agents/quality/` - 3 quality assurance agents
  - `agents/research/` - 2 research agents (NEW)
  - `agents/external/` - 2 external AI providers
  - `agents/meta/` - 3 meta-learning agents
  - `agents/validation/` - 5 validator agents

- **Enhanced `/work` skill** - Added three new phases:
  - Phase 1.5: Knowledge Lookup - Searches `docs/learnings/` and plugin patterns via `learnings-researcher`
  - Phase 4.3: Language-Specific Review - Light mode review before PR creation
  - Phase 4.4: Deployment Verification - Conditional checklist for migrations/schema changes

- **Enhanced `/review-pr` skill**:
  - Phase 2.5: Language-Specific Deep Review with full mode analysis
  - Phase 2.6: Deployment Verification for migration PRs
  - Auto-triggers based on file extensions in PR diff

- **Enhanced `/issue` skill**:
  - Phase 1.5: Spec Flow Analysis for complex user-flow features

- **Simplified telemetry-track.sh**:
  - Removed complex transcript parsing for errors/corrections
  - Added high-signal session detection
  - The `/compound` skill now handles sophisticated analysis

### Security
- Language reviewers check for SQL injection, XSS, command injection, and other OWASP vulnerabilities

## [1.13.2] - 2026-01-21

### Changed
- **Naming convention alignment** - All skill `name:` fields now use kebab-case to match directory names
  - `review_pr` → `review-pr`, `clean_branch` → `clean-branch`, `security_audit` → `security-audit`
  - `compound_concepts` → `compound-concepts`, `compound_plugin_analyzer` → `compound-plugin-analyzer`
  - `claude_code_updates` → `claude-code-updates`
  - All 10 `meta_*` skills → `meta-*` (meta-analyze, meta-learn, meta-implement, etc.)
- **Documentation updated** - All user-facing command references now use kebab-case invocations
  - README.md, all SKILL.md files, parallel-dispatch.md updated
- **Telemetry scripts updated** - `telemetry-command.sh` COMMAND_LIST now tracks kebab-case commands
  - Also added missing skills: triage, meta-compound-analyze, compound-plugin-analyzer, claude-code-updates

### Fixed
- Skill invocation commands now correctly match directory names per Claude Code 2.1.x conventions

## [1.13.1] - 2026-01-21

### Added
- **New `/compound_plugin_analyzer` skill** - Analyzes the Every Compound Engineering plugin and compares it to our plugin, generating prioritized improvement suggestions
  - Fetches remote plugin structure via WebFetch
  - Compares agents, skills, patterns, and commands
  - Outputs gap analysis with priorities and implementation roadmap
  - Supports optional focus area filtering (agents, skills, patterns, commands, safety)

## [1.13.0] - 2026-01-21

### Added
- **Skills Architecture Migration** - Aligned with Claude Code 2.1.x
  - All 20 commands migrated to `skills/<name>/SKILL.md` directory structure
  - New frontmatter fields: `context: fork`, `agent` type specification
  - Skills support hot-reload (changes apply without session restart)
- **New `/claude_code_updates` skill** - Analyzes Claude Code releases and recommends plugin improvements
- **Agent improvements**:
  - Added missing `color` fields to 8 agents (security-analyst, backend-specialist, frontend-specialist, database-specialist, documentation-writer, performance-optimizer, llm-specialist, test-specialist)
  - Fixed `security-analyst-specialist` missing `tools` field (added Bash, Read, Grep, Glob)

### Changed
- Directory structure: `commands/` deprecated in favor of `skills/`
- Updated CLAUDE.md with new skills-based architecture documentation
- All workflow and meta-learning commands now use skills format

### Deprecated
- `commands/` directory - all files migrated to `skills/`, directory kept for backwards compatibility

## [1.12.3] - 2026-01-20

### Fixed
- Correct hooks.json structure to enable telemetry collection

## [1.12.2] - 2026-01-19

### Added
- Gemini 3 Pro agent for multimodal analysis

## [1.12.1] - 2026-01-18

### Added
- Inline review comments feature for `/review_pr`

### Fixed
- Eliminated redundant API calls in `/review_pr`

## [1.12.0] - 2026-01-17

### Added
- UX Specialist Agent - evaluates UI against 68 usability heuristics from 7 HCI frameworks
- Automatic UX review auto-invoked for `/work`, `/product-manager`, `/review_pr`, `/architect`, `/test` when UI work detected

### Changed
- Upgraded `gpt-5-codex` and `plan-validator` agents to use gpt-5.2-pro model

## [1.11.0] - Previous

### Added
- Initial workflow automation system
- Meta-learning commands
- Telemetry integration via hooks
- Specialized domain agents

---

**Note**: For versions prior to 1.11.0, see git commit history.

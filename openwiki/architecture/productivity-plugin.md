---
type: Architecture
title: psd-productivity plugin architecture
description: "Architecture of the psd-productivity plugin at version 3.1.0: the 33 skills and 1 agent grouped by domain, the shared secrets loaders and their documentation drift, the vendored Go binary fetch, the BaseApiClient convention, and the input-handling rules for scripts that parse URLs, HTML or shell arguments."
tags: [psd-productivity, skills, secrets, keychain, api-client, enrollment, atrium, binary-fetch, input-handling, cowork]
openwiki:
  roles: [architecture, integration]
  change_kinds: [skill, secrets, api-client, binary-fetch, script-input]
  source_paths:
    - .github/workflows/psd-ci.yml
    - plugins/psd-productivity/.claude-plugin/plugin.json
    - plugins/psd-productivity/scripts/secrets.js
    - plugins/psd-productivity/scripts/secrets.py
    - plugins/psd-productivity/scripts/api_client.js
    - plugins/psd-productivity/scripts/health_check_base.js
    - plugins/psd-productivity/scripts/test_pipeline.js
    - plugins/psd-productivity/SECRETS-SETUP.md
    - plugins/psd-productivity/agents/enrollment-validator.md
    - plugins/psd-productivity/skills/parentsquare/scripts/ensure-binary.sh
    - plugins/psd-productivity/skills/class-intercom/scripts/ensure-binary.sh
    - plugins/psd-productivity/skills/psd-atrium/scripts/run.js
    - plugins/psd-productivity/skills/enrollment/SKILL.md
  symbols: [BaseApiClient, RateLimiter, normalizeHost, SECRETS, getSecret, requireSecret, runHealthCheck, ensure-binary.sh]
  test_paths:
    - plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js
    - plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py
    - plugins/psd-productivity/skills/enrollment/tests/test_consec_abs.py
    - plugins/psd-productivity/skills/enrollment/tests/test_test_mode.py
  invariants:
    - Secrets resolve environment first, then macOS login Keychain, then the legacy .env file in the iCloud Drive secrets folder; secrets.py additionally tries 1Password last.
    - The legacy .env path read by the loaders is the iCloud Drive secrets path; the ~/.config/psd-productivity/.env location in SECRETS-SETUP.md is not read by either loader.
    - Skills in this plugin work without psd-coding-system installed.
    - Skill file references are relative to the skill directory, never repo paths.
    - Scripts never echo secret values; secrets.py --get reports only that a secret is set.
    - Data from URLs, HTML, or workflow JSON is never interpolated into a shell command string.
    - ensure-binary.sh prints only the binary path on stdout; diagnostics go to stderr.
  validation_commands:
    - "bun test plugins/psd-productivity/skills/psd-atrium/"
    - "cd plugins/psd-productivity/skills/psd-brand-guidelines && uv run --with pytest pytest -q test_brand.py"
    - "cd plugins/psd-productivity/skills/enrollment && uv run --with pytest --with markdown pytest -q tests/"
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-f8cffe8370a6f1fe0dc9ba8f
    resource: repo://.github/workflows/parentsquare-cli-release.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-38331058a9a7a326bfee4830
    resource: repo://plugins/documenso/scripts/documenso-mcp-proxy.sh
  - id: openwiki-source-762508617e26ffe07e25842f
    resource: repo://plugins/n8n/scripts/n8n-mcp-proxy.sh
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-3eef7193f5cb0ad0e627673e
    resource: repo://plugins/psd-productivity/agents/enrollment-validator.md
  - id: openwiki-source-f51e6790287d6adc1c48af89
    resource: repo://plugins/psd-productivity/README.md
  - id: openwiki-source-a079599964d502f471bcb5d1
    resource: repo://plugins/psd-productivity/scripts/api_client.js
  - id: openwiki-source-cd7d18af7b49a8412ef16b7f
    resource: repo://plugins/psd-productivity/scripts/health_check_base.js
  - id: openwiki-source-cfe6212df886f5246f2455e7
    resource: repo://plugins/psd-productivity/scripts/secrets.js
  - id: openwiki-source-d1f72ac2da1b7fbc933335cb
    resource: repo://plugins/psd-productivity/scripts/secrets.py
  - id: openwiki-source-e8bcad172ad38441cff0528f
    resource: repo://plugins/psd-productivity/scripts/test_pipeline.js
  - id: openwiki-source-c6d6ea7b8804481bdb1e2705
    resource: repo://plugins/psd-productivity/SECRETS-SETUP.md
  - id: openwiki-source-589713b50c9c10292d9d756e
    resource: repo://plugins/psd-productivity/skills/board-policy-formatter/scripts/batch_format.py
  - id: openwiki-source-7d53e6a47d22dd1c3a823c5d
    resource: repo://plugins/psd-productivity/skills/class-intercom/scripts/ensure-binary.sh
  - id: openwiki-source-d3c62557d899959c77ae0143
    resource: repo://plugins/psd-productivity/skills/documenso-manager/scripts/documenso_client.js
  - id: openwiki-source-012c3254940142a5aa821b8d
    resource: repo://plugins/psd-productivity/skills/documenso-manager/scripts/health_check.js
  - id: openwiki-source-7c1dec925338c88de8fcee87
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/consec_abs.py
  - id: openwiki-source-00a2c549ea9ab432900d07e0
    resource: repo://plugins/psd-productivity/skills/enrollment/SKILL.md
  - id: openwiki-source-3fba25b12fb06492c74cf546
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_consec_abs.py
  - id: openwiki-source-05b01c8e9bb2cab00cd821e0
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_test_mode.py
  - id: openwiki-source-6258141b68d35da02dd420b8
    resource: repo://plugins/psd-productivity/skills/html-artifact/assets/chart-snippets.html
  - id: openwiki-source-b76346cde143802173c30adb
    resource: repo://plugins/psd-productivity/skills/legislative-tracker/scripts/get_committees.js
  - id: openwiki-source-0c809ccdfc679a97c345ed95
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/deploy_workflow.js
  - id: openwiki-source-fe9d0950f9947db68f2bcd08
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/health_check.js
  - id: openwiki-source-adf093709f80654c5e69bf72
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/n8n_client.js
  - id: openwiki-source-1fa962c93cf8f193c7957848
    resource: repo://plugins/psd-productivity/skills/parentsquare/scripts/ensure-binary.sh
  - id: openwiki-source-cf1adb0cce1ab057cfd5290d
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/atrium_client.js
  - id: openwiki-source-b691eeb432998adf29ca2be9
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/common.js
  - id: openwiki-source-d2841545b536295cd211811d
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js
  - id: openwiki-source-5b303f6d05b667e5db4a748a
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/run.js
  - id: openwiki-source-4a48ed3fc1ff12d54b09eb39
    resource: repo://plugins/psd-productivity/skills/writer/scripts/extract-blog-samples.js
  - id: openwiki-source-dbaf1a16b25895b31a7fae10
    resource: repo://plugins/psd-productivity/skills/writer/scripts/extract-email-samples.js
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# psd-productivity plugin architecture

Version 3.1.0. The plugin ships 33 skills and one agent (`agents/enrollment-validator.md`). It works in Claude Code and Claude Cowork and has no dependency on the [coding system](./coding-system.md). Prerequisite: `bun` on `PATH`, because the `n8n-docs` MCP server in `plugin.json` starts via `bunx n8n-mcp@2.94.3` and many skills run bun scripts. Registration and version tracks are described in [marketplace structure](./marketplace-structure.md).

Recent history that shapes the current layout:

- **3.0.0 (breaking)** removed the `docx`, `pdf`, `pptx`, `xlsx`, and `skill-creator` skills (38 to 33) because Claude ships built-in equivalents. `presentation-master` refers to the built-in pptx skill by name.
- **3.0.1** was a security-fix patch to scripts (changelog entry 2.37.1). The fixes are listed under [input-handling rules](#input-handling-rules-for-scripts).
- **3.0.2** (changelog entry 2.37.2) bumped the ParentSquare and Class Intercom CLI binaries to `v1.0.3`, which verify TLS certificates.
- **3.1.0** (changelog entry 2.38.0) added an `/enrollment` test mode, in which a `_district/TEST_RUN` marker blocks posting, sharing, and tracker rows. It also changed the Consecutive Absence list to follow the 20-day look-back from the count day, and added 27 enrollment pytest cases that CI runs. The skill's rules are described in [enrollment automation](./enrollment-automation.md), and the run sequence is on the [P223 enrollment cycle](../workflows/p223-enrollment-cycle.md) workflow page.

The skill's own `SKILL.md` frontmatter description is the source of truth for what it does. The roster below is only a map.

## Plugin layout

| Path | Role |
|---|---|
| `.claude-plugin/plugin.json` | Plugin manifest, version, and the `n8n-docs` stdio MCP server |
| `skills/<name>/` | One directory per skill: `SKILL.md`, plus `scripts/`, `references/`, `assets/`, and sometimes a vendored `cli/` |
| `agents/enrollment-validator.md` | Validation agent for P223 enrollment data |
| `scripts/` | Shared helpers: `secrets.js`, `secrets.py`, `api_client.js`, `health_check_base.js`, `test_pipeline.js` |
| `SECRETS-SETUP.md`, `README.md` | Operator setup guide and plugin overview |

## Skill map

| Category | Skills |
|---|---|
| Productivity | `freshservice-manager`, `redrover-manager`, `legislative-tracker` (public WA SOAP API, `config/topics.yaml`), `google-workspace-cli` |
| Content & docs | `writer`, `pdf-builder`, `pdf-to-markdown`, `presentation-master`, `assistant-architect`, `sop-creator`, `tech-writing`, `html-artifact`, `board-policy-formatter`, `slides-to-site`, `blog-to-site`, `psd-atrium` |
| Communications | `parentsquare`, `class-intercom`; see [Go CLI skills](../integrations/go-cli-skills.md) |
| E-signature / automation | `documenso-manager`, `n8n-manager`, `browser-control`; the first two pair with the opt-in [MCP plugins](../integrations/mcp-plugins.md) |
| Research & planning | `research`, `multi-model-research`, `strategic-planning-manager`, `seven-advisors` |
| Audio & media | `elevenlabs-tts`, `local-tts`, `image-gen` |
| PSD-specific | `psd-athletics`, `psd-brand-guidelines`, `psd-instructional-vision`, `enrollment`, `chief-of-staff` |

Frontmatter conventions used here: `paths:` file-scoping (adopted on board-policy-formatter, class-intercom, documenso-manager, enrollment, html-artifact, n8n-manager, parentsquare, pdf-builder, psd-atrium), and explicit `model:` and `effort:` keys. Per-skill internals are intentionally grouped here; consult each `SKILL.md` for detail.

## Enrollment-validator agent

`agents/enrollment-validator.md` is the plugin's only agent. It runs on `claude-sonnet-5` with the tools `Read`, `Bash`, `Glob`, `Grep`, `Write`, and `Edit`. It validates P223 enrollment data that the [enrollment skill](#notable-skills) has already collected and computed. It does not collect data itself.

Its nine checks cover headcount consistency, FTE recalculation, consecutive-absence exclusions, entry/exit balancing, month-over-month backdated exits, Running Start combined FTE, program compliance, non-FTE placeholder courses, and teacher assignment. For consecutive absences it cross-checks the list in `_district/consec_abs.json` (written by the skill's `scripts/consec_abs.py`) against the P223 exclusion flags, and it does not rebuild the list from raw reports. The output is a markdown report with Summary, Critical Issues, Warnings, Passed Checks, and Details sections. The agent flags discrepancies for human review; people decide what to fix and submit to EDS.

The agent reads three reference documents under `plugins/psd-productivity/skills/enrollment/references/` by repo-relative path. The enrollment skill's own rules forbid repo-relative paths inside skills, because an installed plugin lives under `~/.claude/plugins/marketplaces/`, not in a checkout. The agent file is outside a skill directory, so the rule does not apply to it. Keep that distinction in mind if the agent is ever moved into a skill.

## Secrets

The lookup chain is defined once, on the [secrets resolution](../concepts/secrets-resolution.md) concept page. In this plugin, `scripts/secrets.js` (bun) and `scripts/secrets.py` (Python) implement it: the environment variable first, then the macOS login Keychain (darwin only), then the legacy `.env` file in the iCloud Drive secrets folder. Only `secrets.py` adds a final 1Password fallback, through `op read` and `VAULT_MAP`. A key that exists only in 1Password is therefore found by Python skills and not by bun skills. A missing required secret raises an error that includes setup instructions.

Plugin-specific notes that matter when editing these helpers:

- **Known names and defaults.** `secrets.js` exposes per-service getters (for example `SECRETS.atrium`). `ATRIUM_HOST` defaults to `aistudio.psd401.ai`, because the origin is pinned in every first-party client, and the variable exists only to point at a dev host. `secrets.py` keeps a `KNOWN_SECRETS` list that `--list` and `--check` print.
- **Legacy file.** Both loaders read only `~/Library/Mobile Documents/com~apple~CloudDocs/Geoffrey/secrets/.env`, which is being retired. Do not add new secrets there.
- **Documentation drift.** `SECRETS-SETUP.md` and the README describe `~/.config/psd-productivity/.env` as a place to keep keys, and `SECRETS-SETUP.md` lists it as the second lookup step. The `_load_env_file` docstring in `secrets.py` names it too, and the `pdf-to-markdown` conversion script tells users to put keys there. Neither loader reads that path. Treat the `~/.config` instructions as a documentation bug, and fix the docs or the loaders rather than relying on that location.
- **Output discipline.** `secrets.py --get <VAR>` prints `<VAR>: set` on success and exits 1 with the resolution error on stderr when the secret is missing. It must never print any part of the value, because CLI output lands in terminals and agent transcripts. The same rule applies to `secrets.js` CLI mode, which prints only `SET` or `NOT SET`. Keep that rule when editing either helper.
- **Shell MCP proxies moved.** The shell MCP proxies for n8n and Documenso are no longer shipped by this plugin. Since 2.36.0 they live in the separate `n8n` and `documenso` plugins (`n8n-mcp-proxy.sh` and `documenso-mcp-proxy.sh`), and they apply the same environment, Keychain, and legacy-file chain in shell, without 1Password. See [MCP plugins](../integrations/mcp-plugins.md). Which skill needs which key is tabulated in `SECRETS-SETUP.md`; never document or log key values.

## Vendored binary fetch

Two skills vendor a Go CLI: `parentsquare` and `class-intercom`. The ParentSquare and Class Intercom CLI binaries are not committed to the repository. Each skill keeps its source under `cli/` and a `scripts/ensure-binary.sh` that fetches or builds the binary and prints the path of a runnable binary. The Go-specific details are in [Go CLI skills](../integrations/go-cli-skills.md); this page covers the shared shape.

```mermaid
flowchart TD
  A["ensure-binary.sh"] --> B{"executable in per-version cache dir?"}
  B -- yes --> Z["print cached path"]
  B -- no --> C["curl GitHub Release asset for OS and arch, gunzip, chmod"]
  C -- ok --> Z
  C -- fails --> E{"go on PATH?"}
  E -- yes --> F["CGO_ENABLED=0 go build from skill cli dir"]
  F --> Z
  E -- no --> G["exit 1 with error on stderr"]
```

Caption: the three-tier binary resolution. The first tier is a cache hit, the second is a prebuilt download, and the third is a source build.

- **Cache.** The directory is `${XDG_CACHE_HOME:-$HOME/.cache}/<name>-pp-cli/<VERSION>`. Each `VERSION` gets its own directory, so a bump forces a fresh download.
- **Contract.** Callers capture stdout (`BIN="$(ensure-binary.sh)"`). All diagnostics go to stderr, and the script exits 1 with a fix hint when no tier succeeds.
- **Platform matrix.** The script maps `uname` to `darwin`, `linux`, or `windows`, and `arm64` or `aarch64` to `arm64`, with everything else treated as `amd64`. The release workflows publish only `darwin/arm64`, `linux/amd64`, and `windows/amd64`. An Intel Mac or Linux arm64 machine therefore requests an asset that is never published. It falls back to the Go build only if `go` is on `PATH`, and otherwise exits 1.
- **Version pin.** `VERSION` in each script must match the GitHub Release tag (`<name>-cli-vX.Y.Z`) that the matching workflow publishes. Both scripts currently pin `v1.0.3`. The release must exist before the bump, or users fall back to a Go build.
- **Lint.** CI runs `shellcheck --severity=error` over every tracked `*.sh` file, so these scripts are covered by lint but not by a behavior test.

## API client convention

`scripts/api_client.js` exports `BaseApiClient`, `RateLimiter`, and `normalizeHost`. `BaseApiClient` reads its config from `SECRETS[serviceName]`, sends authenticated JSON requests, and parses error bodies into `{ error, status }` objects instead of throwing. It provides three pagination strategies: page-based (`fetchAllPages`, used by Documenso), cursor-based (`fetchAllCursor`, used by n8n), and offset-based (`fetchAllOffset`, which has no current caller). An optional token-bucket `RateLimiter` throttles requests.

Service clients override `serviceName`, `buildBaseUrl`, and `buildAuthHeaders`, and may override `buildUiUrl`. The current subclasses are `DocumensoClient` (`documenso-manager/scripts/documenso_client.js`), `N8nClient` (`n8n-manager/scripts/n8n_client.js`), and `AtriumClient` (`psd-atrium/scripts/atrium_client.js`).

`scripts/health_check_base.js` exports `runHealthCheck(fn)`, which standardizes JSON output and exits non-zero when the check returns `status: "error"` or throws. The `health_check.js` scripts of `documenso-manager` and `n8n-manager` use it. `psd-atrium` has no `health_check.js`.

## Input-handling rules for scripts

Many skill scripts take untrusted data (a document URL, scraped HTML, workflow JSON, API text) and run in agent sessions. The 3.0.1 security pass fixed several patterns, and these rules still apply when editing or adding scripts:

- **Match URL hosts by parsed hostname, never by substring.** `board-policy-formatter/scripts/batch_format.py` (`is_processable_url`) parses with `urlparse` and compares the hostname to `docs.google.com` and `drive.google.com`. `writer/scripts/extract-blog-samples.js` (`getDomain`, `hostIs`) uses `new URL(...).hostname` and accepts the exact host or a dot-subdomain. A substring check accepts `https://evil.example/?docs.google.com`.
- **Pass data to child processes as argv arrays.** `n8n-manager/scripts/deploy_workflow.js` calls `execFileSync('bun', [validator, JSON.stringify(workflow)])`, not a template-string `execSync`, so workflow JSON is never parsed by a shell.
- **Use private temp dirs.** `scripts/test_pipeline.js` writes the n8n validation file inside a `mkdtempSync` directory and removes the directory in `finally`, instead of a predictable name in shared `/tmp`.
- **Strip HTML with a real tokenizer, and decode entities once, with `&amp;` last.** `writer/scripts/extract-email-samples.js` uses Bun's `HTMLRewriter` rather than regexes and drops `<script>`, `<style>`, and `<head>` with their content. `legislative-tracker/scripts/get_committees.js` decodes `&amp;` last, so `&amp;lt;` becomes `&lt;`, not `<`.
- **Escape data before `innerHTML`.** `html-artifact/assets/chart-snippets.html` routes every data-derived string, including SVG `aria-label` values, through `esc()`. Follow this pattern when adding chart or dashboard snippets.
- **Never echo secrets or build shell strings from data.** Secret helpers print only set or unset status (see [Secrets](#secrets)), and data from URLs, HTML, or workflow JSON never becomes part of a shell command string.

No automated test covers these scripts (see [Tests and validation](#tests-and-validation)). Validate syntax with `python3 -m py_compile <file.py>` or `bun build --no-bundle <file.js> > /dev/null`, then check behavior with a hostile input, such as an `<img onerror=...>` label for the chart snippet.

## Notable skills

- **psd-atrium** (`scripts/run.js`, `common.js`, `atrium_client.js`): version-based read/write over AI Studio's `/api/v1/content` REST API. Subcommands include `status`, `collections`, `create-document`, `create-artifact`, `edit`, `publish`, `set-visibility`, and image uploads (20 MiB cap, presigned PUT). Exit codes: 0 ok (including approval-required), 1 usage or config, 11 unauthorized or missing scope, 12 upstream error, 14 rate-limited. Key scopes are `content:read|create|update|publish_internal`; `publish_public` is deliberately withheld, so a public publish returns a queued-for-approval result that an admin must approve. Live collaborative-editor features are not reachable.
- **enrollment** (P223 monthly enrollment): a short summary here. The skill drives PowerSchool report collection through Claude in Chrome and runs deterministic Python checks and reconcilers from `scripts/` with `uv run`. It is human-in-the-loop, so it flags issues and people submit to EDS. Its SKILL.md portability rules keep file references relative to the skill directory. The rules for FTE validation, the 20-day absence list, and test mode are covered on the [enrollment automation](./enrollment-automation.md) page, and the full cycle and machine setup are on the [P223 enrollment cycle](../workflows/p223-enrollment-cycle.md) page. The sibling agent is described above.
- **board-policy-formatter**: Python pipeline (`extract_*`, `format_*`, `build_*_docx|pdf`, `verify_fidelity.py`) with a zero-text-modification fidelity check.
- **html-artifact**, **image-gen**, **pdf-builder**, **multi-model-research** (`research.py`, `llm_client.py`, `pyproject.toml`), and **elevenlabs-tts** / **local-tts** are script and reference bundles; consult each `SKILL.md`.

## Tests and validation

CI (see [CI and automation](../operations/ci-and-automation.md)) runs from `.github/workflows/psd-ci.yml`. That workflow triggers on `pull_request` only, so a check does not re-run after merge. It calls a SHA-pinned reusable workflow from the PSD401 `.github` repository, installs uv 0.12.17 and bun 1.4.2, and takes Go from the runner, which fetches the `go.mod` toolchain. Its test command runs these suites:

- `go test ./...` in the `parentsquare` and `class-intercom` `cli/` modules. The lint step runs `gofmt -l` and `go vet` on both modules first.
- `bun test plugins/psd-productivity/skills/psd-atrium/` covers `scripts/common.test.js`: body encoding, sha256, content-type detection, presigned headers, argument, collection, and grant parsers, and the idempotency key.
- `uv run --with pytest pytest -q test_brand.py` in `psd-brand-guidelines`.
- `uv run --with pytest --with markdown pytest -q tests/` in `enrollment`: 27 cases on invented data, 22 in `test_consec_abs.py` (the 20-day absence list) and 5 in `test_test_mode.py` (the test-run guards).
- `shellcheck --severity=error` over every tracked `*.sh` file.

The same CI job also runs repo-level checks that are not owned by this plugin: bun tests for the `psd-coding-system` scripts and the `ci/` directory, and the marketplace and workflow SHA-pin checks. The `collab` plugin's tests are not run in CI.

The Python and JS helpers are not all covered by CI. Of the shared helpers, only the psd-atrium `scripts/common.js` has a CI-run unit test. `scripts/secrets.js`, `scripts/secrets.py`, `scripts/api_client.js`, and `scripts/health_check_base.js` have no CI test. `scripts/test_pipeline.js` is an offline cross-skill harness that CI does not run, and the input-handling scripts listed above have no CI test either. Validate those by running `health_check.js` or `--help` against a configured environment, which requires credentials. For the wider test layout, see [test suites](../testing/test-suites.md).

## Change navigation

- **New skill:** `skills/<name>/SKILL.md` with explicit `model`, `effort`, `allowed-tools`, and `paths` if script-bearing. Update counts in `plugin.json`, the marketplace entry, both READMEs, and `CLAUDE.md`. Add keys to `SECRETS-SETUP.md`. Bump the version per [version tracks](./marketplace-structure.md#version-tracks-never-mix).
- **New API-backed skill:** subclass `BaseApiClient`, add a `SECRETS` entry in `secrets.js` and `secrets.py`, and add a `health_check.js` that uses `runHealthCheck`.
- **Secrets change:** keep the chain order defined on the [secrets resolution](../concepts/secrets-resolution.md) page, with 1Password only in `secrets.py`. Update `SECRETS-SETUP.md` in the same change, including the `~/.config` drift noted above.
- **Vendored CLI change:** push a `<name>-cli-vX.Y.Z` tag to publish the release, then bump `VERSION` in that skill's `ensure-binary.sh` to match.
- **Script input or output change:** follow the [input-handling rules](#input-handling-rules-for-scripts). Do not reintroduce substring URL checks, shell-string interpolation, or secret echoes.
- **Do not** commit credentials or compiled Go binaries, and do not use repo-relative paths inside skills.

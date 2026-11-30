---
type: Architecture
title: psd-productivity plugin (skills, shared scripts, secrets chain)
description: "Map of the psd-productivity plugin: its 33 skills by category, the enrollment-validator agent, the secrets lookup order (environment, macOS Keychain, legacy .env, and 1Password in Python only), the BaseApiClient and health-check helpers, input-handling rules for URL, child-process, temp-file, and HTML scripts, and which skills have automated tests."
tags: [psd-productivity, skills, agent, enrollment-validator, secrets, api-client, input-handling, atrium, cowork]
openwiki:
  roles: [architecture, integration]
  change_kinds: [skill, agent, secrets, api-client, input-handling]
  source_paths:
    - plugins/psd-productivity/.claude-plugin/plugin.json
    - plugins/psd-productivity/scripts/secrets.js
    - plugins/psd-productivity/scripts/secrets.py
    - plugins/psd-productivity/scripts/api_client.js
    - plugins/psd-productivity/scripts/health_check_base.js
    - plugins/psd-productivity/scripts/test_pipeline.js
    - plugins/psd-productivity/SECRETS-SETUP.md
    - plugins/psd-productivity/agents/enrollment-validator.md
    - plugins/n8n/scripts/n8n-mcp-proxy.sh
    - plugins/psd-productivity/skills/psd-atrium/scripts/run.js
    - plugins/psd-productivity/skills/enrollment/SKILL.md
  symbols: [BaseApiClient, RateLimiter, SECRETS, runHealthCheck, getSecret, requireSecret, get_secret, require_secret]
  test_paths:
    - plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js
    - plugins/psd-productivity/skills/psd-brand-guidelines/test_brand.py
  invariants:
    - Secrets resolve environment first, then macOS login Keychain, then the legacy Geoffrey .env file.
    - Skills in this plugin work without psd-coding-system installed.
    - Skill file references are relative to the skill directory, never repo paths.
    - Scripts never echo secret values; `secrets.py --get` reports only that a secret is set.
    - Data from URLs, HTML, or workflow JSON is never interpolated into a shell command string.
  validation_commands:
    - "bun test plugins/psd-productivity/skills/psd-atrium/"
    - "cd plugins/psd-productivity/skills/psd-brand-guidelines && uv run --with pytest pytest -q test_brand.py"
verified:
  - by: openwiki/0.9.0
    at: 2026-11-30T08:01:48.026Z
sources:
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
  - id: openwiki-source-d3c62557d899959c77ae0143
    resource: repo://plugins/psd-productivity/skills/documenso-manager/scripts/documenso_client.js
  - id: openwiki-source-00a2c549ea9ab432900d07e0
    resource: repo://plugins/psd-productivity/skills/enrollment/SKILL.md
  - id: openwiki-source-6258141b68d35da02dd420b8
    resource: repo://plugins/psd-productivity/skills/html-artifact/assets/chart-snippets.html
  - id: openwiki-source-b76346cde143802173c30adb
    resource: repo://plugins/psd-productivity/skills/legislative-tracker/scripts/get_committees.js
  - id: openwiki-source-0c809ccdfc679a97c345ed95
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/deploy_workflow.js
  - id: openwiki-source-adf093709f80654c5e69bf72
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/n8n_client.js
  - id: openwiki-source-cf1adb0cce1ab057cfd5290d
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/atrium_client.js
  - id: openwiki-source-b691eeb432998adf29ca2be9
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/common.js
  - id: openwiki-source-d2841545b536295cd211811d
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/common.test.js
  - id: openwiki-source-5b303f6d05b667e5db4a748a
    resource: repo://plugins/psd-productivity/skills/psd-atrium/scripts/run.js
  - id: openwiki-source-d52d346bb0ba804d9230ca85
    resource: repo://plugins/psd-productivity/skills/psd-atrium/SKILL.md
  - id: openwiki-source-4a48ed3fc1ff12d54b09eb39
    resource: repo://plugins/psd-productivity/skills/writer/scripts/extract-blog-samples.js
  - id: openwiki-source-dbaf1a16b25895b31a7fae10
    resource: repo://plugins/psd-productivity/skills/writer/scripts/extract-email-samples.js
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# psd-productivity plugin

Version 3.0.1. The plugin ships 33 skills (one directory each, with a `SKILL.md`) and one agent, `agents/enrollment-validator.md`, which validates P223 enrollment data. It works in Claude Code and Claude Cowork and has no dependency on the [coding system](./coding-system.md). The prerequisite is `bun` on `PATH`: the `n8n-docs` MCP server in `plugin.json` starts with `bunx n8n-mcp@2.94.3`, and many skills run bun scripts. Registration and version tracks are covered in [marketplace structure](./marketplace-structure.md).

The skill's own `SKILL.md` frontmatter description is the source of truth for what it does. The roster below is only a map.

## Version history that affects the layout

- **3.0.0 (breaking).** The `docx`, `pdf`, `pptx`, `xlsx`, and `skill-creator` skills were removed (38 to 33) because Claude ships built-in equivalents. Anyone without those built-ins lost the skills. `presentation-master` refers to the built-in pptx skill by name.
- **3.0.1.** A security-fix patch to scripts. The fixes are listed under [input-handling rules](#input-handling-rules-for-scripts).
- **2.36.0 (earlier).** The `n8n-instance` and `documenso` MCP servers moved out of this plugin into their own `n8n` and `documenso` plugins. `plugin.json` now declares only the `n8n-docs` server.

## Skill map

| Category | Skills |
|---|---|
| Productivity | `freshservice-manager`, `redrover-manager`, `legislative-tracker` (public WA SOAP API, `config/topics.yaml`), `google-workspace-cli` |
| Content & docs | `writer`, `pdf-builder`, `pdf-to-markdown`, `presentation-master`, `assistant-architect`, `sop-creator`, `tech-writing`, `html-artifact`, `board-policy-formatter`, `slides-to-site`, `blog-to-site`, `psd-atrium` |
| Communications | `parentsquare`, `class-intercom`. See [Go CLI skills](../integrations/go-cli-skills.md). |
| E-signature / automation | `documenso-manager`, `n8n-manager`, `browser-control`. The first two pair with the opt-in [MCP plugins](../integrations/mcp-plugins.md). |
| Research & planning | `research`, `multi-model-research`, `strategic-planning-manager`, `seven-advisors` |
| Audio & media | `elevenlabs-tts`, `local-tts`, `image-gen` |
| PSD-specific | `psd-athletics`, `psd-brand-guidelines`, `psd-instructional-vision`, `enrollment`, `chief-of-staff` |

The table totals 33 skills, matching the `plugin.json` description and the 33 skill directories.

Frontmatter conventions: `paths:` file-scoping appears on board-policy-formatter, class-intercom, documenso-manager, enrollment, html-artifact, n8n-manager, parentsquare, pdf-builder, and psd-atrium. Skills also set explicit `model:` and `effort:` keys. The `extended-thinking` key was removed everywhere in 3.0.0 because Claude Code does not recognize it; `effort:` controls thinking depth.

## Enrollment-validator agent

`agents/enrollment-validator.md` is the plugin's only agent. Its frontmatter sets `model: claude-sonnet-5` and the tools `Read`, `Bash`, `Glob`, `Grep`, `Write`, and `Edit`. Before any check, it must read three enrollment references: `fte-rules.md`, `school-config.md`, and `p223-process.md`, all under the `enrollment` skill's `references/` directory.

The agent runs nine validation groups against downloaded P223 report data:

1. Headcount consistency between the enrollment summary and the student list, per grade.
2. FTE recalculation for students with adjusted FTE.
3. Consecutive-absence exclusions (20 or more consecutive absences must be excluded).
4. Entry/exit balancing, previous headcount plus entries minus exits.
5. Month-over-month comparison, including backdated exits that cross count days.
6. Running Start combined FTE, capped at 1.20 per student in this district's system, even though the state allows 1.40 for 25-26.
7. Program compliance for Running Start, Fresh Start, and TBIP dates.
8. Non-FTE placeholder courses.
9. Teacher assignment for every student.

The output is a markdown report with a summary count, critical issues, warnings, passed checks, and student-level details. The agent flags discrepancies for human review. It does not submit anything. The rules it restates are authoritative only in the reference files, so when a rule changes, update the reference, not the agent prompt.

The [enrollment skill](#notable-skills) runs the deterministic Python calculations, and this agent is the independent check on their output.

## Secrets resolution

The canonical lookup order is implemented in `scripts/secrets.js` and `scripts/secrets.py`. The first non-empty hit wins:

```mermaid
flowchart TD
  A["Caller asks for a secret name"] --> B{"Set in environment?"}
  B -- yes --> R1["Return environment value"]
  B -- no --> C{"macOS Keychain item found?"}
  C -- yes --> R2["Return Keychain value"]
  C -- no --> D{"Legacy Geoffrey .env has the key?"}
  D -- yes --> R3["Return .env value"]
  D -- no --> E{"Python only: 1Password fallback finds it?"}
  E -- yes --> R4["Return 1Password value"]
  E -- no --> F["Not found: requireSecret or require_secret throws setup help"]
```

Caption: the secret lookup chain. The 1Password step exists only in `secrets.py`.

1. **Environment variables** (from the shell profile).
2. **macOS login Keychain**, read with `security find-generic-password -a <$USER> -s <VAR_NAME> -w`. This runs only on `darwin`. Unattended runs need the user logged in.
3. **Legacy `.env`** at `~/Library/Mobile Documents/com~apple~CloudDocs/Geoffrey/secrets/.env`. This file is being retired, so do not add new secrets to it.
4. **1Password CLI**, Python only. `secrets.py` maps each name to an `op://` reference in `VAULT_MAP` and tries it last, and only when `op` is installed and authenticated.

The two loaders differ in caching and fallback:

- `secrets.js` (`getSecret`, `requireSecret`, and the `SECRETS` getters) caches Keychain hits and misses in a `Map`, so a missing item costs one `security` call. It has no 1Password step.
- `secrets.py` (`get_secret`, `require_secret`, and the `SECRETS` accessor) caches Keychain lookups with `lru_cache`, loads the `.env` file once, and then tries 1Password.

`SECRETS.atrium` in `secrets.js` defaults the host to the production AI Studio host when `ATRIUM_HOST` is unset. That is the only non-secret default in the getters. Which skill needs which key is tabulated in `SECRETS-SETUP.md`. Do not document or log key values.

Two documents describe an older order and should not be copied. `SECRETS-SETUP.md`'s "How it works" section and README Option C describe a `~/.config/psd-productivity/.env` file checked second, with 1Password last. The loaders do not read that path. Follow the loaders.

The shell MCP proxies follow the same chain for their credentials. `plugins/n8n/scripts/n8n-mcp-proxy.sh` checks `N8N_HOST` and `N8N_MCP_TOKEN` in the environment, then the Keychain, then the legacy `.env`. The `documenso` proxy uses the same Keychain-first lookup, as recorded in the changelog for 2.36.0.

### Output and failure rules

- `secrets.py --get <VAR>` prints `<VAR>: set` on success. On failure it writes the setup message to stderr and exits 1. It never prints any part of the value, because CLI output lands in terminals and agent transcripts. Keep this rule when editing either helper.
- `requireSecret` and `require_secret` throw an error that names the missing key and gives three setup options: Keychain, shell profile, and the legacy `.env`.
- `secrets.py --check` and `secrets.js` run as CLI modes and print only `SET` or `NOT SET` per name.

## API client and health-check base

`scripts/api_client.js` exports `BaseApiClient`, `RateLimiter`, and `normalizeHost`. A service client extends `BaseApiClient` and overrides:

- `serviceName`: the key in `SECRETS`.
- `buildBaseUrl(config)`: the API base URL, which may be async.
- `buildAuthHeaders(config)`: the auth headers.
- `buildUiUrl(config, id)`, optional: a link to a resource in the service UI.

Current subclasses are `DocumensoClient` (`documenso-manager/scripts/documenso_client.js`), `N8nClient` (`n8n-manager/scripts/n8n_client.js`), and `AtriumClient` (`psd-atrium/scripts/atrium_client.js`).

```mermaid
sequenceDiagram
  participant Skill as Service skill script
  participant Base as BaseApiClient
  participant Limiter as RateLimiter
  participant Secrets as SECRETS getters
  participant API as Service API
  Skill->>Base: fetch(path, options)
  Base->>Limiter: acquire() when a limiter is configured
  Base->>Secrets: getConfig() by serviceName
  Base->>Base: buildBaseUrl and buildAuthHeaders
  Base->>API: HTTP request with JSON or FormData body
  API-->>Base: HTTP response
  alt non-2xx status
    Base-->>Skill: error text and status object
  else 2xx
    Base-->>Skill: parsed JSON, success true, or raw text as data
  end
```

Caption: one authenticated request through `BaseApiClient.fetch`. Errors come back as `{ error, status }` objects rather than thrown exceptions, so callers must check `result.error`.

Behavior callers depend on:

- **Errors are return values.** `fetch` returns `{ error, status }` for HTTP failures. An empty success body returns `{ success: true }`, and a non-JSON body returns `{ data: text }`. The pagination helpers propagate the same error object.
- **Rate limiting is optional.** `RateLimiter` is a token bucket with a default burst of 480 and a refill of 16 tokens per second. When the bucket is empty, `acquire()` waits before the request.
- **Three pagination strategies.** `fetchAllPages` uses page and `perPage` (Documenso). `fetchAllCursor` uses `limit` and a cursor (n8n). `fetchAllOffset` uses `start_position` and `count`, and its source comment says it has no current caller.

`scripts/health_check_base.js` exports `runHealthCheck(fn)`. It prints the returned object as JSON and exits 1 when `status` is `"error"`, or when the function throws. Each skill's `health_check.js` uses it so that every service reports health the same way.

## Input-handling rules for scripts

Many skill scripts take untrusted data, such as a document URL, scraped HTML, workflow JSON, or API text, and run inside agent sessions. The 3.0.1 security pass fixed several patterns. Keep these rules when you edit or add scripts.

- **Match URL hosts by parsed hostname, never by substring.** `board-policy-formatter/scripts/batch_format.py` (`is_processable_url`) parses the URL with `urlparse` and compares `hostname` against an exact set, `docs.google.com` and `drive.google.com`. `writer/scripts/extract-blog-samples.js` uses `new URL(...).hostname` in `getDomain`, and `hostIs` accepts an exact host or a dot-subdomain of it. A substring check accepts `https://evil.example/?docs.google.com`.
- **Pass data to child processes as argv arrays.** `n8n-manager/scripts/deploy_workflow.js` calls `execFileSync('bun', [validator, JSON.stringify(workflow)])`, so workflow JSON never goes through a shell. Do not use a template-string `execSync` for this.
- **Use private temp directories.** `scripts/test_pipeline.js` creates its scratch files with `mkdtempSync` under the OS temp dir and removes them afterward, instead of writing to a predictable name in shared `/tmp`.
- **Decode HTML entities once, with `&amp;` last.** `writer/scripts/extract-email-samples.js` removes `<script>`, `<style>`, and `<head>` with Bun's `HTMLRewriter` before it decodes entities, and the decode order puts `&amp;` last. `legislative-tracker/scripts/get_committees.js` also decodes `&amp;` last, so `&amp;lt;` becomes `&lt;`, not `<`.
- **Escape data before `innerHTML`.** `html-artifact/assets/chart-snippets.html` defines `esc()` and routes every data-derived string through it, including the text of SVG labels and the `aria-label` attributes. Follow this pattern when you add chart or dashboard snippets.

No automated test covers these scripts (see [Tests and validation](#tests-and-validation)). Check syntax with `python3 -m py_compile <file.py>` or `bun build --no-bundle <file.js> > /dev/null`. Then check behavior with a hostile input, such as an `<img onerror=...>` label for the chart snippet.

## Notable skills

- **psd-atrium** (`scripts/run.js`, `common.js`, `atrium_client.js`): version-based read and write over AI Studio's `/api/v1/content` REST API. Subcommands include `status`, `collections`, `create-document`, `create-artifact`, `edit`, `publish`, `set-visibility`, and image uploads. The failure exits are 1 for usage or configuration errors (the default in `fail`), 11 for an unauthorized or scope-missing key, 12 for an upstream error, and 14 for rate limiting. `0` covers success, including a result that needs approval. The `content:publish_public` scope is deliberately withheld from default keys, so a public publish returns a queued-for-approval result instead of an error. Live collaborative-editor features are not reachable.
- **enrollment** (P223 monthly enrollment): drives PowerSchool reports through Claude in Chrome, then runs deterministic Python scripts with `uv run`, such as `fte_calculator.py`, `enrollment_validator.py`, and `entry_exit_balancer.py`. The skill flags issues for human review, and people submit to EDS. Shared state lives in a Google tracking sheet written through the `gws` CLI. Reference docs are under `references/`. Stage working files in `~/Enrollment/P223-<Month>-<Year>/` and keep reference paths relative to the skill directory. The sibling agent is described above.
- **board-policy-formatter**: a Python pipeline (`extract_*`, `format_*`, `build_*_docx|pdf`, `verify_fidelity.py`) with a zero-text-modification fidelity check.
- **html-artifact**, **image-gen**, **pdf-builder**, **multi-model-research** (`research.py`, `llm_client.py`, `pyproject.toml`), and **elevenlabs-tts** and **local-tts**: script and reference bundles. Consult each `SKILL.md`.

## Tests and validation

CI (see [CI and automation](../operations/ci-and-automation.md)) runs three things for this plugin:

- `bun test plugins/psd-productivity/skills/psd-atrium/`, which covers `common.test.js`: body encoding, sha256, content-type detection, presigned headers, argument, collection, and grant parsers, and idempotency keys.
- `uv run --with pytest pytest -q test_brand.py` in `psd-brand-guidelines`.
- The two Go CLI suites for `parentsquare` and `class-intercom`.

All other scripts, including `test_pipeline.js` and every input-handling fix above, are not run in CI. Validate them by running their `--help` or `health_check.js` against a configured environment, which requires credentials. The `test_pipeline.js` harness itself is offline and structural. It runs manifest, documenso, n8n, and snapshot suites when you run it by hand.

## Change navigation

- **New skill:** add `skills/<name>/SKILL.md` with explicit `model`, `effort`, `allowed-tools`, and `paths` if it bundles scripts. Update the counts in `plugin.json`, the marketplace entry, both READMEs, and `CLAUDE.md`, as the 3.0.0 change did. Add its keys to `SECRETS-SETUP.md`, and bump the version per [version tracks](./marketplace-structure.md#version-tracks-never-mix).
- **New API-backed skill:** subclass `BaseApiClient`, add a `SECRETS` getter in both `secrets.js` and `secrets.py`, and add a `health_check.js` that uses `runHealthCheck`.
- **Script input or output change:** follow the [input-handling rules](#input-handling-rules-for-scripts). Do not reintroduce substring URL checks, shell-string interpolation, or secret echoes.
- **Secrets lookup change:** update both loaders together and the tables in `SECRETS-SETUP.md`. Fix the stale "How it works" section while you are there.
- **Do not** commit credentials or compiled Go binaries, and do not use repo-relative paths inside skills.

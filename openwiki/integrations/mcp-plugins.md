---
type: Integration
title: Opt-in MCP plugins (n8n, documenso) and Context7
description: "How the n8n and documenso plugins launch MCP servers through bash proxy scripts that resolve credentials (env, Keychain, legacy .env), why they start disabled, the pinned mcp-remote and Documenso SDK versions and token-exposure trade-offs, plus the Context7 and n8n-docs servers configured elsewhere."
tags: [mcp, n8n, documenso, context7, secrets, proxy, opt-in]
openwiki:
  roles: [integration, operations]
  change_kinds: [mcp-server, secrets, version-pin]
  source_paths:
    - plugins/n8n/.claude-plugin/plugin.json
    - plugins/n8n/scripts/n8n-mcp-proxy.sh
    - plugins/documenso/.claude-plugin/plugin.json
    - plugins/documenso/scripts/documenso-mcp-proxy.sh
    - plugins/psd-coding-system/.claude-plugin/plugin.json
    - plugins/psd-productivity/.claude-plugin/plugin.json
  symbols: [defaultEnabled, mcpServers, n8n-instance, documenso, context7, n8n-docs]
  invariants:
    - The n8n and documenso plugins declare defaultEnabled false so people without credentials never see a failed server.
    - The n8n bearer token reaches mcp-remote through an environment placeholder, not argv; the Documenso API key is necessarily on argv with SDK 0.9.1.
    - Credential lookup order is env, then macOS Keychain, then legacy Geoffrey .env.
  validation_commands:
    - "shellcheck --severity=error plugins/n8n/scripts/n8n-mcp-proxy.sh plugins/documenso/scripts/documenso-mcp-proxy.sh"
    - "claude plugin validate ."
verified:
  - by: openwiki/0.9.0
    at: 2026-12-21T08:01:59.203Z
sources:
  - id: openwiki-source-09160a15c85836458c6d2077
    resource: repo://.claude-plugin/marketplace.json
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-8d9bdcee1359ff2478802eec
    resource: repo://plugins/documenso/.claude-plugin/plugin.json
  - id: openwiki-source-38331058a9a7a326bfee4830
    resource: repo://plugins/documenso/scripts/documenso-mcp-proxy.sh
  - id: openwiki-source-a0dc159894f4ae4f6dc16a9f
    resource: repo://plugins/n8n/.claude-plugin/plugin.json
  - id: openwiki-source-762508617e26ffe07e25842f
    resource: repo://plugins/n8n/scripts/n8n-mcp-proxy.sh
  - id: openwiki-source-2c2ab561ca444c951dcddcdd
    resource: repo://plugins/psd-coding-system/.claude-plugin/plugin.json
  - id: openwiki-source-bc173baedb3e4d491ad80009
    resource: repo://plugins/psd-coding-system/.claude-plugin/settings.json
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-a55da894547675df2406d2f4
    resource: repo://plugins/psd-coding-system/scripts/redact-secrets.sh
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-cfe6212df886f5246f2455e7
    resource: repo://plugins/psd-productivity/scripts/secrets.js
  - id: openwiki-source-d3c62557d899959c77ae0143
    resource: repo://plugins/psd-productivity/skills/documenso-manager/scripts/documenso_client.js
  - id: openwiki-source-adf093709f80654c5e69bf72
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/n8n_client.js
  - id: openwiki-source-887dd3ed4cd0504099a1e3e3
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/n8n_mcp_client.js
generated: { by: "openwiki/0.9.0", at: "2026-12-21T08:01:59.203Z" }
---

# MCP server plugins

The marketplace configures five MCP servers across its plugins. Only two of them, `n8n-instance` and `documenso`, need a bash proxy script, and both are opt-in. The other three are plain configuration entries: `context7` and `n8n-docs` are enabled with their plugins, and `collab` is documented on its own [collab plugin](./collab-plugin.md) page.

| Server | Declared in | Transport | Credentials | Enabled by default |
|---|---|---|---|---|
| `n8n-instance` | `plugins/n8n/.claude-plugin/plugin.json` | stdio → `scripts/n8n-mcp-proxy.sh` | `N8N_HOST`, `N8N_MCP_TOKEN` | no (`defaultEnabled: false`) |
| `documenso` | `plugins/documenso/.claude-plugin/plugin.json` | stdio → `scripts/documenso-mcp-proxy.sh` | `DOCUMENSO_API_KEY`; optional `DOCUMENSO_HOST` for self-hosted | no (`defaultEnabled: false`) |
| `context7` | [psd-coding-system](../architecture/coding-system.md) `plugin.json` | http `https://mcp.context7.com/mcp` | none | yes (no flag set) |
| `n8n-docs` | [psd-productivity](../architecture/productivity-plugin.md) `plugin.json` | stdio `bunx n8n-mcp@2.94.3` | none | yes (no flag set) |
| `collab` | [collab plugin](./collab-plugin.md) `plugin.json` | http (hosted) | Google sign-in via `/mcp` | see collab page |

## Why separate opt-in plugins

The marketplace lists `n8n` and `documenso` as separate plugins, each at version 1.0.0 and described as opt-in and starting disabled. Their `plugin.json` files each set `"defaultEnabled": false`. Install the plugin, then enable it from the **Installed** tab of `/plugin`. Keeping them out of psd-productivity means staff without the credentials never see a failing MCP server. The n8n plugin was split out of psd-productivity in an earlier release, with its proxy moved unchanged ([CHANGELOG](../../CHANGELOG.md)).

The matching skills, `/n8n-manager` and `/documenso-manager`, stay in psd-productivity. Their REST clients extend `BaseApiClient` ([productivity plugin](../architecture/productivity-plugin.md#api-client-convention)). `/n8n-manager` also has `n8n_mcp_client.js`, which calls the instance MCP endpoint directly with a bearer token read from `N8N_MCP_TOKEN`. The skill does not depend on the opt-in MCP server being enabled. The enrollment workflow's use of n8n is described on its own page: [P-223 enrollment cycle](../workflows/p223-enrollment-cycle.md).

## Proxy launch flow

Each opt-in plugin declares one `mcpServers` entry that runs `bash ${CLAUDE_PLUGIN_ROOT}/scripts/<name>-mcp-proxy.sh` over stdio. The proxy resolves credentials and then replaces itself with the real MCP client via `exec`.

```mermaid
flowchart TD
  start[Plugin MCP entry starts the proxy] --> env[Keep variables already set in the environment]
  env --> kc[For each unset variable, read the macOS login Keychain]
  kc --> legacy[For variables still unset, read the legacy Geoffrey .env]
  legacy --> check{Required values present?}
  check -- no --> err[Print a JSON error on stderr and exit 1]
  check -- yes --> exec[exec bunx runs mcp-remote or the Documenso SDK MCP server]
```

<!-- openwiki: broken internal link [../architecture/productivity-plugin.md#secrets-resolution] heading anchor "secrets-resolution" does not exist in "../architecture/productivity-plugin.md". Fix the href or restore the target, then delete this comment. -->
The chain matches `secrets.js` and `secrets.py` in psd-productivity: environment, then the Keychain (service = variable name, account = `$USER`), then the legacy `.env` file, which is being retired ([secrets resolution](../architecture/productivity-plugin.md#secrets-resolution); setup in `plugins/psd-productivity/SECRETS-SETUP.md`). The proxies only fall back to the next source for variables that are still empty, so a value set in the environment always wins.

### n8n-instance

- **Variables:** `N8N_HOST` and `N8N_MCP_TOKEN`. The script exits 1 with a JSON error on stderr if either is missing; the token error points the user to enable Instance-level MCP in n8n Settings.
- **URL:** `https://<N8N_HOST>/mcp-server/http`. A bare host gets `https://`. A host value that already starts with `http` is used as written. The script comment says `mcp-remote` refuses plain http except for localhost, and that the bearer token must not travel in cleartext.
- **Launch:** `bunx mcp-remote@0.15.1 <url> --header 'Authorization: Bearer ${N8N_MCP_TOKEN}'`. The header is single-quoted so the shell passes the literal placeholder. The script exports `N8N_MCP_TOKEN`, and `mcp-remote` substitutes the value from its own environment. The token therefore stays out of argv and `ps`.
- **Pin:** the `0.15.1` version is load-bearing. Re-check `${VAR}` header substitution before bumping it.

### documenso

- **Variables:** `DOCUMENSO_API_KEY` is required. `DOCUMENSO_HOST` is optional. Without it, the SDK uses its default server. The script checks only the API key.
- **Base URL:** when `DOCUMENSO_HOST` is set, the proxy uses it as written if it starts with `http`, or prefixes `https://` otherwise. The SDK receives `--server-url <base>/api/v2`.
- **Launch:** `bunx --package @documenso/sdk-typescript@0.9.1 mcp start --api-key "$DOCUMENSO_API_KEY"`, plus `--server-url` when a host is set.
- **Exposure trade-off:** the API key is on the command line and is visible in `ps`. The script comment says SDK 0.9.1 has no non-argv way to pass it. Its `mcp start` sets `apiKey = flags["api-key"] ?? ""`, and the empty string stops the SDK from falling back to `DOCUMENSO_API_KEY` in the environment. Revisit this when a newer SDK release reads the key from the environment.

### Version pins

Both proxies pin the packages they fetch: `mcp-remote@0.15.1` and `@documenso/sdk-typescript@0.9.1`. An earlier release replaced unpinned `npx -y` downloads, which ran after the credential had been loaded into the environment, with exact-version `bunx` calls. Pinning stops silent drift to `latest`. It does not verify the artifact, so the pinned package is still trusted ([CHANGELOG](../../CHANGELOG.md)).

## Context7 (no API key)

`context7` is declared in `plugins/psd-coding-system/.claude-plugin/plugin.json` as an `http` server at `https://mcp.context7.com/mcp`. The entry has no `env`, `headers`, or key, so no credential is needed. Its tools are allowed by `mcp__plugin_psd-coding-system_context7__*` in `plugins/psd-coding-system/.claude-plugin/settings.json`. Research agents such as `framework-docs-researcher` list `context7` among their tools ([coding system](../architecture/coding-system.md)).

`n8n-docs` is declared in `plugins/psd-productivity/.claude-plugin/plugin.json` as a stdio server running `bunx n8n-mcp@2.94.3` with `MCP_MODE`, `LOG_LEVEL`, and `DISABLE_CONSOLE_OUTPUT` set in `env`. It has no proxy script and no `defaultEnabled` flag, so it is on whenever psd-productivity is installed.

## Operations and secrets

- Never print or log token values. Only the variable names belong in docs and setup notes. The repo's `redact-secrets.sh` hook runs on Bash tool output only, so it does not cover other tool outputs ([hooks](../architecture/coding-system.md#hooks)).
- Shell scripts are linted in CI with `shellcheck --severity=error $(git ls-files '*.sh')`, which includes both proxy scripts.

## Change navigation

- **Bump a pinned package:** edit the proxy `exec` line and test the script locally with real credentials. Then bump that plugin's version in its `plugin.json` and its `marketplace.json` entry. Plugin version tracks are independent of the marketplace version ([version tracks](../architecture/marketplace-structure.md#version-tracks-never-mix)).
- **Add a new MCP plugin:** create `plugins/<name>/.claude-plugin/plugin.json` with `$schema`, `defaultEnabled: false` if it needs credentials, and `mcpServers` using `${CLAUDE_PLUGIN_ROOT}/scripts/...`. Add the marketplace entry first.
- **Change credential handling:** update the proxy, `secrets.js`, and `SECRETS-SETUP.md` together so the lookup order stays the same.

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
    at: 2026-11-30T08:01:48.026Z
sources:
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
  - id: openwiki-source-09f767c29dccff7ad38774e0
    resource: repo://plugins/psd-coding-system/agents/research/best-practices-researcher.md
  - id: openwiki-source-75b8b442e02ec72b25905340
    resource: repo://plugins/psd-coding-system/agents/research/framework-docs-researcher.md
  - id: openwiki-source-a5debdae3c2d01c3ad0bdeaa
    resource: repo://plugins/psd-coding-system/agents/research/repo-research-analyst.md
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-2dcee8a42355e8d812cddefb
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/list_folders.js
  - id: openwiki-source-887dd3ed4cd0504099a1e3e3
    resource: repo://plugins/psd-productivity/skills/n8n-manager/scripts/n8n_mcp_client.js
  - id: openwiki-source-23775c3de52f3ab95a13cb8b
    resource: repo://README.md
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# MCP server plugins

Five MCP servers are declared across the marketplace. Two of them, `n8n-instance` and `documenso`, are credentialed, opt-in plugins that start through bash proxy scripts. Context7 and `n8n-docs` are configured in other plugins and need no proxy. The `collab` server is covered in [collab plugin](./collab-plugin.md).

| Server | Declared in | Transport | Credentials |
|---|---|---|---|
| `n8n-instance` | `plugins/n8n/.claude-plugin/plugin.json` | stdio → `scripts/n8n-mcp-proxy.sh` | `N8N_HOST`, `N8N_MCP_TOKEN` |
| `documenso` | `plugins/documenso/.claude-plugin/plugin.json` | stdio → `scripts/documenso-mcp-proxy.sh` | `DOCUMENSO_API_KEY` (+ `DOCUMENSO_HOST` for self-hosted) |
| `context7` | [psd-coding-system](../architecture/coding-system.md) `plugin.json` | http `https://mcp.context7.com/mcp` | none; live framework docs |
| `n8n-docs` | [psd-productivity](../architecture/productivity-plugin.md) `plugin.json` | stdio `bunx n8n-mcp@2.94.3` | none; node documentation |
| `collab` | see [collab plugin](./collab-plugin.md) | http (hosted) | Google sign-in via `/mcp` |

## Why separate opt-in plugins

Both `n8n` and `documenso` declare `"defaultEnabled": false` in their `plugin.json`. Users install the plugin with `/plugin install n8n` or `/plugin install documenso`, then turn it on from the **Installed** tab of `/plugin` (the same steps are given in the repository README and in the `/n8n-manager` and `/documenso-manager` skill docs). The plugins were split out of psd-productivity so that staff without the credentials never see a failing MCP server. Before that split, psd-productivity 2.26.0 removed both servers because their proxies exited with "Connection closed" for every user lacking credentials.

The skills remain in psd-productivity. `/documenso-manager` talks to the REST API through its `documenso_client.js`, which is a `BaseApiClient` subclass (see [API client and health-check base](../architecture/productivity-plugin.md#api-client-and-health-check-base)). `/n8n-manager` uses both the REST client and its own `n8n_mcp_client.js`, which calls the native n8n MCP endpoint directly rather than going through the plugin proxy. That client reads the token through the shared secrets loader, so the token is also read on the skill path.

## Proxy launch flow

Both proxies follow the same control flow. The n8n proxy is shown; the documenso proxy has the same shape with `DOCUMENSO_HOST` and `DOCUMENSO_API_KEY`.

```mermaid
flowchart TD
  A["Claude Code starts plugin MCP server"] --> B["bash ${CLAUDE_PLUGIN_ROOT}/scripts/*-mcp-proxy.sh"]
  B --> C{"Variable already set and non-empty?"}
  C -- yes --> D["Keep value"]
  C -- no --> E["Read macOS Keychain item (service = var name, account = $USER)"]
  E --> F{"Still missing after Keychain?"}
  D --> F
  F -- yes --> G["Parse legacy Geoffrey .env, keeping existing values"]
  F -- no --> H["Validate required values"]
  G --> H
  H -- missing --> I["Print JSON error to stderr and exit 1 before any launch"]
  H -- present --> J["Build URL and exec bunx pinned package"]
```

Details that matter when debugging or changing the scripts:

- **Lookup order.** For each variable the proxy first keeps an existing non-empty environment value. Otherwise it runs `/usr/bin/security find-generic-password -a "$USER" -s <VAR> -w`, suppressing stderr and ignoring failures, so the same script runs on machines without a Keychain. Only then does it fall back to the legacy `.env` at `~/Library/Mobile Documents/com~apple~CloudDocs/Geoffrey/secrets/.env`, which is being retired. The `.env` parser skips comments and blank lines and strips surrounding quotes. This is the same chain described in [secrets resolution](../architecture/productivity-plugin.md#secrets-resolution), but implemented separately in bash, so the Node and Python loaders are not involved.
- **Fail before launch.** A missing required value causes exit 1 with a JSON `error` object on stderr, before any network call or package download. The n8n proxy requires both `N8N_HOST` and `N8N_MCP_TOKEN`. The documenso proxy requires only `DOCUMENSO_API_KEY`; `DOCUMENSO_HOST` is optional.
- **Paths.** `plugin.json` references scripts through `${CLAUDE_PLUGIN_ROOT}`. An earlier revision used paths relative to the working directory, which failed unless Claude Code was launched from the repository root; the changelog records the switch to `${CLAUDE_PLUGIN_ROOT}` as a fix.

### n8n (`n8n-instance`)

- The URL is `https://<N8N_HOST>/mcp-server/http`. A bare host gets the `https://` prefix. A value that already starts with `http` is used as given and gets `/mcp-server/http` appended. The script comments state that `mcp-remote` refuses plain http except for localhost, and that the bearer token must not travel in cleartext.
- The launch line is `bunx mcp-remote@0.15.1 <url> --header 'Authorization: Bearer ${N8N_MCP_TOKEN}'`. The header value is a literal placeholder because the shell does not expand it. The script exports `N8N_MCP_TOKEN` and then `exec`s the command, so `mcp-remote` substitutes the value from its own environment. The token therefore does not appear in argv or in `ps` output.
- **The `0.15.1` pin is load-bearing.** Its header-placeholder substitution must be re-verified before the pin is bumped.

### documenso (`documenso`)

- When `DOCUMENSO_HOST` is set, the base URL is that host (with `https://` added to a bare host), and the launch adds `--server-url <base>/api/v2`. When it is unset, the SDK default server is used.
- The launch line is `bunx --package @documenso/sdk-typescript@0.9.1 mcp start --api-key "$DOCUMENSO_API_KEY"` plus the optional server URL. The key is **visible in `ps`**. The script comment says SDK 0.9.1 has no non-argv way to pass it: `mcp start` sets `apiKey = flags["api-key"] ?? ""`, and that empty string stops the SDK from falling back to `DOCUMENSO_API_KEY` in the environment. The changelog records this as an accepted risk. Revisit it when a newer SDK release reads the key from the environment.

### Version pins

The `bunx` package versions (`mcp-remote@0.15.1`, `@documenso/sdk-typescript@0.9.1`, `n8n-mcp@2.94.3`) are exact pins. The changelog records that the n8n and documenso pins replaced unpinned `npx -y` downloads, which could start a server holding a credential in its environment with whatever version the registry served. A pin prevents silent drift to `latest`, but it is not an integrity check, so the pinned artifact is still trusted. Upgrades are deliberate one-line edits to the `exec` line of each script, followed by a local run with credentials.

## Context7 and n8n-docs

- **Context7** (`context7`) is declared in `plugins/psd-coding-system/.claude-plugin/plugin.json` as an HTTP MCP server at `https://mcp.context7.com/mcp`. It has no proxy, no credentials, and no `defaultEnabled: false`, so it comes with the coding-system plugin. The coding-system permissions allow-list `mcp__plugin_psd-coding-system_context7__*`, and three research agents (`best-practices-researcher`, `framework-docs-researcher`, `repo-research-analyst`) declare `context7` in their frontmatter. See [coding system permissions and MCP](../architecture/coding-system.md#permissions-and-mcp).
- **`n8n-docs`** is declared in psd-productivity's `plugin.json` as a stdio server that runs the pinned `n8n-mcp@2.94.3` package through `bunx`, with `MCP_MODE=stdio`, `LOG_LEVEL=error`, and `DISABLE_CONSOLE_OUTPUT=true`. It is not opt-in and needs no credentials. The psd-productivity changelog records the pin as a fix for slow, unpinned `npx` startups that could exceed Claude Code's MCP startup timeout.

## Tool names and permissions

The plugin split changed the MCP tool names that permission rules must match. The changelog gives the new prefixes: `mcp__plugin_n8n_n8n-instance__*` and `mcp__plugin_documenso_documenso__*`. The old `mcp__plugin_psd-productivity_*` names no longer exist. Any permission rule that names the old prefixes must be updated.

## Change navigation

- **Bump a pinned package:** edit the `exec` line in the proxy and test it locally with real credentials. Then bump that plugin's version in its `plugin.json` and its `marketplace.json` entry. Plugin version tracks are independent of the marketplace version ([version tracks](../architecture/marketplace-structure.md#version-tracks-never-mix)).
- **Add a new credentialed MCP plugin:** create `plugins/<name>/.claude-plugin/plugin.json` with `$schema`, `defaultEnabled: false`, and `mcpServers` that reference `${CLAUDE_PLUGIN_ROOT}/scripts/...`. Add the marketplace entry first. Copy the Keychain-then-`.env` lookup from an existing proxy so the credential order stays consistent.
- **Validate:** run `shellcheck --severity=error plugins/n8n/scripts/n8n-mcp-proxy.sh plugins/documenso/scripts/documenso-mcp-proxy.sh` locally. CI runs `shellcheck --severity=error $(git ls-files '*.sh')` on every tracked shell script. Run `claude plugin validate .` after changing any `plugin.json`.
- **Never print or log token or key values.** Check any debug output from these proxies for leaked values before sharing it, because the `ps` exposure of the documenso key is already a known risk.

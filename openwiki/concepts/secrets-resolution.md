---
type: concept
title: Secrets resolution
description: The cross-cutting secret lookup chain (environment variable, macOS login Keychain, legacy iCloud .env, and for Python only 1Password) used by productivity scripts and MCP proxies, with the divergences between secrets.js and secrets.py and the rules for adding or rotating secrets without committing them.
tags: [secrets, keychain, environment-variables, configuration, security, productivity-plugin, mcp, credentials]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-ea70eb6c045047448e446296
    resource: repo://.gitignore
  - id: openwiki-source-b2a5d2c3a1de1c425c34e169
    resource: repo://.gitleaksignore
  - id: openwiki-source-38331058a9a7a326bfee4830
    resource: repo://plugins/documenso/scripts/documenso-mcp-proxy.sh
  - id: openwiki-source-762508617e26ffe07e25842f
    resource: repo://plugins/n8n/scripts/n8n-mcp-proxy.sh
  - id: openwiki-source-5d73e0b79e919de612fc9e27
    resource: repo://plugins/psd-coding-system/hooks/hooks.json
  - id: openwiki-source-a55da894547675df2406d2f4
    resource: repo://plugins/psd-coding-system/scripts/redact-secrets.sh
  - id: openwiki-source-cfe6212df886f5246f2455e7
    resource: repo://plugins/psd-productivity/scripts/secrets.js
  - id: openwiki-source-d1f72ac2da1b7fbc933335cb
    resource: repo://plugins/psd-productivity/scripts/secrets.py
  - id: openwiki-source-c6d6ea7b8804481bdb1e2705
    resource: repo://plugins/psd-productivity/SECRETS-SETUP.md
  - id: openwiki-source-ecc7d9cfc8afb052e1838f8e
    resource: repo://plugins/psd-productivity/skills/enrollment/references/machine-setup.md
  - id: openwiki-source-a6df4a17c40202ceaebf920c
    resource: repo://plugins/psd-productivity/skills/pdf-to-markdown/scripts/convert_to_markdown.py
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# Secrets resolution

Several skills and MCP proxies in the PSD plugins need API keys and host names at runtime. They do not read a single config file. Instead they resolve each named secret through a fixed lookup chain, and the same chain is implemented in three places: the JavaScript loader, the Python loader, and the shell MCP proxies. This page describes that chain, where the implementations differ, what each failure looks like, and how to add or rotate a secret without writing it into the repository.

Skill-level usage (which skill needs which key) lives in the [productivity plugin](../architecture/productivity-plugin.md) page and in `plugins/psd-productivity/SECRETS-SETUP.md`. The plugin page also covers the API client convention that consumes these helpers.

## Responsibilities and entrypoints

| Component | Language | Role |
|---|---|---|
| `plugins/psd-productivity/scripts/secrets.js` | Bun/JS | Named lookup (`getSecret`), mandatory lookup (`requireSecret`), per-service getters on `SECRETS`, and a `--check`-style CLI. Used by `api_client.js` (`BaseApiClient` reads `SECRETS[serviceName]`) and by skill scripts. |
| `plugins/psd-productivity/scripts/secrets.py` | Python | Same chain plus a 1Password fallback. Exposes `get_secret`, `require_secret`, `load_secrets`, a `SecretsAccessor`, and a CLI with `--list`, `--get NAME`, and `--check`. Skills import it, and the `pdf-to-markdown` converter imports `get_secret` directly. |
| `plugins/n8n/scripts/n8n-mcp-proxy.sh` | Bash | Resolves `N8N_HOST` and `N8N_MCP_TOKEN` before launching the n8n MCP server through `mcp-remote`. |
| `plugins/documenso/scripts/documenso-mcp-proxy.sh` | Bash | Resolves `DOCUMENSO_HOST` and `DOCUMENSO_API_KEY` before launching the Documenso SDK MCP server. |
| `plugins/psd-coding-system/scripts/redact-secrets.sh` | Bash | A PostToolUse hook that masks secret-shaped strings in Bash tool output. It is not a resolver. |

The `api_client.js` helper is the main consumer of the JavaScript loader: a service client gets its credentials through `SECRETS.<service>` and never reads the environment directly. Those per-service getters are described under [Named secrets](#named-secrets-and-service-getters).

## The lookup chain

Both loaders check sources in the same order and return the first non-empty value. Environment variables are read live on each call. The other sources are cached for the life of the process.

```mermaid
flowchart TD
  A["getSecret(NAME) / get_secret(NAME)"] --> B{"process.env / os.environ has NAME (non-empty)?"}
  B -- yes --> Z["return value"]
  B -- no --> C{"darwin and login Keychain has generic password service=NAME, account=user?"}
  C -- yes --> Z
  C -- no --> D{"legacy iCloud .env has NAME=value?"}
  D -- yes --> Z
  D -- no --> E{"Python only: op available and VAULT_MAP has NAME?"}
  E -- yes --> Z
  E -- no --> N["return undefined / None"]
```

1. **Environment variable.** The value comes from the shell profile or the process environment. An empty string counts as absent.
2. **macOS login Keychain.** The loaders run `/usr/bin/security find-generic-password -a <account> -s <NAME> -w`. The service is the variable name and the account is the login user. The check runs only on `darwin`. Other platforms skip it.
3. **Legacy `.env` file.** Both loaders read only `~/Library/Mobile Documents/com~apple~CloudDocs/Geoffrey/secrets/.env`. This file is being retired.
4. **1Password (Python only).** If the `op` CLI is installed and `op account list` succeeds, `secrets.py` looks up `NAME` in its `VAULT_MAP` and runs `op read`. `secrets.js` has no equivalent step.

The shell proxies implement steps 1 to 3 in Bash. They fill only variables that are still empty, so a value already present in the environment always wins. They do not implement the 1Password step.

## Where the two loaders diverge

The JavaScript and Python loaders are meant to behave alike, and their header comments say so. They differ in the following ways, which matter when a secret is present in one place and missing in another.

- **1Password.** `secrets.py` falls back to 1Password last. A key that exists only in 1Password is found by Python skills and not by bun skills. The [productivity plugin](../architecture/productivity-plugin.md) page records the same split.
- **Keychain account.** `secrets.js` uses the OS user name from `userInfo()`. `secrets.py` uses the `USER` environment variable, which is empty if unset. The two match only when `USER` is set to the login name.
- **Keychain timeout.** The Python lookup has a 5-second timeout. The JavaScript `execFileSync` call has none.
- **`.env` parsing.** The JavaScript loader strips a quote character only when the value starts and ends with the same quote. The Python loader strips any leading or trailing quote characters. The JavaScript loader also swallows read errors for the file. The Python loader does not guard `read_text()`, so an unreadable `.env` raises.
- **Missing-secret message.** `requireSecret` lists three options, with the Keychain first. `require_secret` lists only the shell profile and the `.env` file and does not mention the Keychain.

The shell proxies differ as well. They run the Keychain lookup once per launch without a cache, and they do not use 1Password. Their error messages name the missing variable and exit non-zero, but they do not print setup instructions.

## Named secrets and service getters

Both loaders keep a list of known names. Those lists contain the same names:

- Freshservice: `FRESHSERVICE_DOMAIN`, `FRESHSERVICE_API_KEY`
- AI providers: `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `PERPLEXITY_API_KEY`, `XAI_API_KEY`, `ELEVENLABS_API_KEY`
- Google Workspace: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- RedRover: `RED_ROVER_USERNAME`, `RED_ROVER_PASSWORD`, `RED_ROVER_API_KEY`
- n8n: `N8N_HOST`, `N8N_API_KEY`, `N8N_MCP_TOKEN`
- Documenso: `DOCUMENSO_HOST`, `DOCUMENSO_API_KEY`
- AI Studio Atrium: `ATRIUM_HOST`, `ATRIUM_API_KEY`

`secrets.js` groups these into getters on `SECRETS` (`freshservice`, `n8n`, `documenso`, `atrium`, and so on). Each getter calls `requireSecret` for mandatory names and `getSecret` for optional ones. Optional names are `RED_ROVER_API_KEY`, `N8N_MCP_TOKEN`, and `GOOGLE_API_KEY`. `ATRIUM_HOST` is also optional and defaults to `aistudio.psd401.ai`, because AI Studio's origin is pinned in every first-party client. Skill scripts destructure these getters, for example `const { host, apiKey } = SECRETS.n8n`.

`secrets.py` offers the same names as properties on `SecretsAccessor` for a subset of services, and it has `load_secrets(names)` for batch reads. Python skills that need other names call `get_secret` or `require_secret` directly.

## Failure semantics

- **Optional lookup.** `getSecret` and `get_secret` return `undefined` or `None` and do not raise.
- **Required lookup.** `requireSecret` throws an `Error`, and `require_secret` raises `ValueError`. The message names the missing variable and includes setup steps. A required secret missing from the chain stops the script before any request is made.
- **Empty value is missing.** Both loaders treat an empty string as absent at every step, so a blank export does not block a later source.
- **Shell proxies.** The n8n and Documenso proxies print a JSON error on stderr and exit 1 if the required variable is still empty. The n8n proxy also builds `https://` URLs for bare hosts and refuses to run without a token.
- **Keychain failure.** A locked Keychain, a missing entry, or a non-zero `security` exit is treated as a miss, not an error. The chain then falls through to the `.env` file.

## Output discipline

Secret values must never reach a terminal or an agent transcript through the helpers' own output.

- `secrets.py --get NAME` prints `NAME: set` on success and does not echo any part of the value. On failure it prints the resolution error to stderr and exits 1.
- `secrets.py --check` and the `secrets.js` CLI print only `SET` or `NOT SET` for each known name.
- The n8n proxy passes the MCP token to `mcp-remote` through a literal `${N8N_MCP_TOKEN}` header placeholder that is expanded from the environment, so the token stays out of process arguments.
- The Documenso proxy passes `DOCUMENSO_API_KEY` as a `--api-key` argument. The comment in the script says the SDK version it pins has no other way to receive the key, so the key is visible in `ps`. Revisit this when a newer SDK reads the environment.
- `redact-secrets.sh` runs as a PostToolUse hook for the `Bash` matcher only and rewrites output that matches known token shapes (for example `sk-`, `ghp_`, `AKIA`, and `Bearer` values) or `password=`, `token=`, or `api_key=` assignments. It does not cover other tools.

## Adding or rotating a secret

1. **Store the value in the login Keychain.** Use one entry per secret, with the service set to the variable name and the account set to your login user:

   ```bash
   security add-generic-password -a "$USER" -s N8N_API_KEY -w
   ```

   Running with `-w` and no value makes `security` prompt for the value, so it does not reach shell history. To replace an existing value, add `-U`.

2. **Check it without printing it.** Use `secrets.py --get NAME` or `--check`. To check the length of a stored value, pipe the output of `security find-generic-password ... -w` to `wc -c`.

3. **Mind long values.** The interactive prompt silently truncates values longer than 128 characters. The enrollment machine setup records a case where a 267-character API key was stored as 128 characters. For long values, read the value with `read -s` and pipe it to `security add-generic-password -w "$KEY"`, then verify the length with `tr -d '\n' | wc -c`.

4. **Do not add it to the legacy `.env`.** The legacy iCloud `.env` file is being retired. Its migrated entries keep a comment where the value used to be. New secrets belong in the Keychain.

5. **Register the name.** A new variable that skills should discover needs an entry in `KNOWN_SECRETS` in `secrets.py` and in the CLI list in `secrets.js`. A Python-side 1Password fallback also needs a `VAULT_MAP` entry. If a service getter should expose it, add it to `SECRETS` in `secrets.js` and to `SecretsAccessor` if Python needs it.

6. **Update the proxies together.** If an MCP proxy needs the new variable, extend its loop of variable names in the same way as the existing ones. Change the proxy, `secrets.js`, and `SECRETS-SETUP.md` together so the order stays the same.

7. **Keep values out of the repository.** Secret values, sheet IDs and other operational identifiers that are not in committed docs, and webhook URLs must not appear in committed files, in the wiki, or in chat. Only variable names belong in docs. The root `.gitignore` ignores FreshService credential files (`*.freshservice.env`, `.freshservice.env`) and does not contain a general `.env` pattern. Do not rely on it for other `.env` files.

8. **Expect the security scan to fail on new findings.** `.gitleaksignore` is a baseline of historical findings reviewed in October 2026. Its header states that only the listed fingerprints are covered, so any new secret-shaped string in a commit still fails `security-scan`. Do not add a fingerprint to the baseline to silence a real credential. Remove the credential and rotate it.

## Machine profiles and unattended runs

- **Login Keychain availability.** A launchd or scheduled task can read the login Keychain only while the owning user is logged in. A locked screen is fine, but a logged-out session is not. The Mac mini's scheduled enrollment runs therefore require the enrollment operator account to be logged in. See the [enrollment automation](../architecture/enrollment-automation.md) page.
- **Operator and admin profiles.** The enrollment setup stores the webhook token and URL (`ENROLLMENT_NOTIFY_TOKEN`, `ENROLLMENT_NOTIFY_URL`) in the Keychain on operator machines. Admin machines also store `N8N_HOST` and `N8N_API_KEY`. These two enrollment names are not in the `KNOWN_SECRETS` lists, but the generic `getSecret` and `get_secret` functions resolve any name. The enrollment docs also say the webhook URL must never be committed.
- **Documentation drift.** `SECRETS-SETUP.md` ("How it works") and the productivity README describe `~/.config/psd-productivity/.env` as the second lookup step, and `SECRETS-SETUP.md` places 1Password last. Neither loader reads that `~/.config` path, and the `pdf-to-markdown` converter's error message points users there too. The code order is environment, Keychain, then the iCloud `.env`. Treat the `~/.config` instructions as a documentation bug and fix either the docs or the loaders rather than relying on that location.

## Tests and verification

No focused unit test exercises the lookup chain in either loader. The practical checks are the CLI modes: `secrets.py --check` or `--list`, the `secrets.js` CLI, and the load smoke test in the [quickstart](../quickstart.md). The `worktree-create` test covers only the `.env` symlink that the WorktreeCreate hook creates, not secret resolution. When you change the chain, verify it by running the CLI with the variable set in the environment, set only in the Keychain, and absent everywhere. Confirm that no value appears in the output.

## Related pages

- [Productivity plugin architecture](../architecture/productivity-plugin.md) for the skill-level view, the `BaseApiClient` convention, and the input-handling rules.
- [Opt-in MCP plugins](../integrations/mcp-plugins.md) for how the n8n and Documenso proxies launch their servers and the token-exposure trade-offs.
- [Coding system hooks](../architecture/coding-system.md) for the PostToolUse redaction hook and the WorktreeCreate `.env` symlink.
- [Enrollment automation](../architecture/enrollment-automation.md) for the unattended Keychain constraint and webhook credential handling.
- [CI and automation](../operations/ci-and-automation.md) for the `security-scan` gate that enforces the gitleaks baseline.

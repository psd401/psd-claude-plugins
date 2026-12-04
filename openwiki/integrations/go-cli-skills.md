---
type: Integration
title: Vendored Go CLIs (parentsquare, class-intercom) and binary distribution
description: "How the parentsquare-pp-cli and classintercom-pp-cli Go CLIs are vendored under their skills, why binaries are never committed, how ensure-binary.sh fetches them from GitHub Releases, the tag-triggered release workflows, draft-only safety rules and the Go test/lint commands."
tags: [go, parentsquare, class-intercom, cli, release, mcp, printing-press]
openwiki:
  roles: [integration, delivery]
  change_kinds: [cli, release, binary-distribution]
  source_paths:
    - plugins/psd-productivity/skills/parentsquare/scripts/ensure-binary.sh
    - plugins/psd-productivity/skills/class-intercom/scripts/ensure-binary.sh
    - plugins/psd-productivity/skills/parentsquare/cli/
    - plugins/psd-productivity/skills/class-intercom/cli/
    - .github/workflows/parentsquare-cli-release.yml
    - .github/workflows/classintercom-cli-release.yml
  symbols: [ensure-binary.sh, VERSION, TAG, create-draft]
  test_paths:
    - plugins/psd-productivity/skills/parentsquare/cli/internal/cli/root_test.go
    - plugins/psd-productivity/skills/class-intercom/cli/internal/cli/root_test.go
    - plugins/psd-productivity/skills/class-intercom/cli/internal/client/client_test.go
    - plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/tools_test.go
  invariants:
    - Compiled binaries are never committed; they are fetched per platform from a GitHub Release.
    - VERSION in ensure-binary.sh must match the release tag classintercom-cli-vX / parentsquare-cli-vX.
    - Write commands create only unsent drafts (state forced to save_draft); they never publish, schedule or notify.
  validation_commands:
    - "cd plugins/psd-productivity/skills/parentsquare/cli && go vet ./... && go test ./..."
    - "cd plugins/psd-productivity/skills/class-intercom/cli && go vet ./... && go test ./..."
verified:
  - by: openwiki/0.9.0
    at: 2026-11-30T08:01:48.026Z
sources:
  - id: openwiki-source-2da8525bad71927a9355d316
    resource: repo://.github/workflows/classintercom-cli-release.yml
  - id: openwiki-source-f8cffe8370a6f1fe0dc9ba8f
    resource: repo://.github/workflows/parentsquare-cli-release.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-529483437861a4d0d541e1d6
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/go.mod
  - id: openwiki-source-f1d92982c4bc8b76cbabcfc3
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/auth.go
  - id: openwiki-source-4237a989a766b8ef30dbae30
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/create_draft.go
  - id: openwiki-source-9a5d28644a8a20086e6d5f36
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/feedback.go
  - id: openwiki-source-336af665ccc264b64601ce62
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/root_test.go
  - id: openwiki-source-be0723ef15fac1bde62a731c
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/cobratree/walker.go
  - id: openwiki-source-bbb9f40c2cba258364cb0034
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/tools_test.go
  - id: openwiki-source-5fa01e9527b0a72bc364815a
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/tools.go
  - id: openwiki-source-7d53e6a47d22dd1c3a823c5d
    resource: repo://plugins/psd-productivity/skills/class-intercom/scripts/ensure-binary.sh
  - id: openwiki-source-67e190e00e4b3489a68d212d
    resource: repo://plugins/psd-productivity/skills/class-intercom/SKILL.md
  - id: openwiki-source-2adefdffcd487e91f9c6d0b6
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/go.mod
  - id: openwiki-source-8cbced30c1168a86cc476c23
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/auth.go
  - id: openwiki-source-181ccbd3ce753b89a86478b6
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/deliver.go
  - id: openwiki-source-4e00f6a2d967e8268adf26ae
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/feedback.go
  - id: openwiki-source-b3f44b161cd0747b6d3f3f0d
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/post_create_draft.go
  - id: openwiki-source-17a926edc876a817ee84dfa1
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/root_test.go
  - id: openwiki-source-efbc0e5df672cdedd976628f
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/cobratree/shellout_test.go
  - id: openwiki-source-08d0d30e0a62c05538cb3eef
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/cobratree/walker.go
  - id: openwiki-source-70e5d1bbef8d0e33377e4740
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/tools_test.go
  - id: openwiki-source-33dbc570af90b391be951383
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/mcp/tools.go
  - id: openwiki-source-1fa962c93cf8f193c7957848
    resource: repo://plugins/psd-productivity/skills/parentsquare/scripts/ensure-binary.sh
  - id: openwiki-source-7748f8b4a11341e46ed74fff
    resource: repo://plugins/psd-productivity/skills/parentsquare/SKILL.md
generated: { by: "openwiki/0.9.0", at: "2026-11-30T08:01:48.026Z" }
---

# Vendored Go CLIs: `parentsquare` and `class-intercom`

Two [psd-productivity](../architecture/productivity-plugin.md) skills wrap self-contained Go CLIs generated with CLI Printing Press from the live web apps and hand-extended for PSD. Each skill directory contains `SKILL.md` (the user-facing surface), `scripts/ensure-binary.sh` (binary resolver), and `cli/` (a Go module, `parentsquare-pp-cli` / `classintercom-pp-cli`, with `go.mod` toolchain `go1.26.5` and a cobra command tree). Each CLI also builds a second binary, `*-pp-mcp`, that exposes the command tree over MCP (see [MCP plugins](./mcp-plugins.md)).

## Design

- **Read-focused, with one platform write.** ParentSquare reads rosters, directories, calendars, notification analytics and sync data for district `998` (PSD). Class Intercom reads the content feed, channels, social feed, moderation, reports and tasks. The only command that writes to either platform is `create-draft`, which is dry-run unless `--confirm` is passed and always creates an unsent draft (see [Draft-only write path](#draft-only-write-path)). Two other commands send data elsewhere, and both are operator-configured rather than platform writes: `feedback` POSTs to the URL in `PARENTSQUARE_FEEDBACK_ENDPOINT` / `CLASSINTERCOM_FEEDBACK_ENDPOINT` (only with `--send` or the auto-send setting), and the `--deliver webhook:<url>` sink POSTs command output to any `http://` or `https://` URL.
- **Auth is the user's browser session.** Both SKILL.md files document the same flow: install `pycookiecheat` once, be logged into the site in Chrome, then run `auth login --chrome`. The CLI shells out to that tool to read the session cookie.
- **Agent-friendly flags** on every command: `--json`, `--csv`, `--compact`, `--agent`, `--dry-run`, `--select`. Framework commands include a local SQLite mirror (`sync`), `search`, `doctor`, `which` and `agent-context`.
- **MCP exposure skips the write.** The MCP walker drops commands annotated `mcp:hidden`, and `create-draft` carries that annotation in both CLIs, so MCP clients cannot invoke it.
- **Generated tree.** Each `cli/AGENTS.md` treats the tree as generated output: systemic fixes belong upstream in Printing Press, and local edits should stay narrow. Release bookkeeping (`CHANGELOG.md`, `.printing-press-release.json`, `var version`) is not hand-bumped.
- **Local patches on vendored output.** `internal/mcp/tools.go` in both CLIs sizes the `out` map in the single-array MCP envelope as `len(obj)` with no `+6` headroom, because CodeQL flagged the old form as `go/allocation-size-overflow`. Both `go.mod` files pin `github.com/klauspost/compress` at `v1.18.7`. A regeneration from Printing Press would overwrite these edits, so re-check them after any re-vendor.

## Binary distribution

```mermaid
sequenceDiagram
  participant U as Skill user
  participant E as ensure-binary.sh
  participant C as Cache dir
  participant R as GitHub Release
  U->>E: BIN=$(bash scripts/ensure-binary.sh)
  E->>C: cached binary for VERSION?
  alt cached
    C-->>U: path
  else not cached
    E->>R: download <name>-pp-cli-OS-ARCH[.exe].gz for TAG
    alt download ok
      R-->>C: gunzip, chmod +x
      C-->>U: path
    else offline and Go present
      E->>E: go build ./cmd/<name>-pp-cli from vendored source
      E-->>U: path
    else neither
      E-->>U: error, exit 1
    end
  end
```

*Stdout carries only the binary path; diagnostics go to stderr so callers can capture it with `BIN="$(...)"`.*

Each skill's `scripts/ensure-binary.sh` has the same structure and differs only in its name-derived constants:

- `VERSION="v1.0.2"` is pinned in the script, with a comment to bump it together with the GitHub Release tag. `TAG` is `<name>-cli-${VERSION}`, so the release must be tagged `parentsquare-cli-v1.0.2` or `classintercom-cli-v1.0.2`.
- The cache is `${XDG_CACHE_HOME:-$HOME/.cache}/<name>-pp-cli/<VERSION>/`. A cached executable for the current VERSION is returned immediately with no network access. Bumping VERSION therefore forces a fresh fetch.
- The OS is mapped from `uname -s` (Darwin to `darwin`, Linux to `linux`, MINGW/MSYS/CYGWIN/Windows_NT to `windows`, anything else to `linux`). The architecture maps `arm64` and `aarch64` to `arm64` and everything else to `amd64`.
- The download is `curl -fsSL` of `<name>-pp-cli-OS-ARCH[.exe].gz`, then `gunzip`. Any failure falls through to the fallback.
- The fallback runs `CGO_ENABLED=0 go build` inside the vendored `cli/` directory when a `go` binary is on the PATH. It requires Go 1.26.5 or newer, per the script's message. If neither path works the script exits 1 with a message pointing at GitHub Releases and the Go install page.

**Platform gap.** The release workflows publish only `darwin/arm64`, `linux/amd64` and `windows/amd64`. Because the resolver maps every non-ARM architecture to `amd64`, an Intel Mac requests a `darwin-amd64` asset that is never published; Linux arm64 and Windows on arm64 likewise request assets that do not exist. Those users reach the Go fallback or the exit-1 error.

**Integrity.** The script does not verify a checksum or signature on the downloaded asset. The only check is that the download succeeds and gunzips cleanly, and a cached file is trusted if it is executable.

## Release workflows

`.github/workflows/classintercom-cli-release.yml` and `.github/workflows/parentsquare-cli-release.yml` are structurally identical and differ only in the module directory and binary name:

- **Triggers.** A push of a tag matching `classintercom-cli-v*` or `parentsquare-cli-v*`, or a manual `workflow_dispatch` with a required `tag` input.
- **Build.** Runs in the CLI directory on `ubuntu-latest` with Go `1.26.x`. Each target is built with `CGO_ENABLED=0 go build -ldflags "-s -w"` for `./cmd/<name>-pp-cli`, producing `darwin/arm64`, `linux/amd64` and `windows/amd64` (the last with `.exe`), then gzipped.
- **Publish.** `gh release create "$TAG" dist/*.gz` with `GH_TOKEN` from `secrets.GITHUB_TOKEN`, under `permissions: contents: write`. Release titles and notes name the target platforms and the ensure-binary consumer. The step only creates a release; it has no edit or overwrite option, so a tag is published once through this workflow.
- **Hardening.** Checkout runs with `persist-credentials: false`, and `setup-go` runs with `cache: false`, so a poisoned dependency cache cannot reach the published binaries.
- **No tests.** The release workflow builds and publishes but does not run `go test` or `go vet`. Those run only in CI (see [Validation](#validation)).

Binaries are not committed to the repository. The skill directories contain only `cmd/` source for the two binaries, and `.gitignore` has no binary-specific rule, so the convention rests on the release-based design rather than on an ignore pattern.

## Draft-only write path

`create-draft` is the only write command in either CLI. Both implementations force the post into an unsent state and then send a POST; neither has a publish, schedule or send path. The gate is the same in both: `if !confirm || dryRunOK(flags)` prints a JSON preview and returns without creating anything. Only `--confirm` without the global `--dry-run` reaches the POST.

| Aspect | `parentsquare` (`post_create_draft.go`) | `class-intercom` (`create_draft.go`) |
|---|---|---|
| Forced field | `publish_option: "DRAFT"` | `state: "save_draft"` |
| Recipients | all `include_parents/staff/students/guests` set to `"0"` | no destinations (`destination_ids` empty); schedule fields ignored in draft state |
| Endpoint | `POST /api/v2/districts/{id}/feeds` | `POST /api/compose-v2/submit_new` |
| CSRF token | `<meta name="csrf-token">` from `GET /districts/{id}` | `<meta name="csrf-token">` from `GET /app/dashboard` (no cache) |
| Network in dry-run | the CSRF page is fetched **before** the dry-run gate, so a preview still makes one authenticated GET | no request; the client is created only after the gate |
| Post-success message | "review and post it from ParentSquare > Drafts" | "review and post it from Class Intercom" |

Class Intercom additionally generates a fresh v4 `assignment_id` locally for each draft, matching the composer, and builds a ProseMirror `doc` that mirrors the plain message text.

<!-- openwiki: mermaid parse failed and this diagram was converted to a text fence so it does not break rendering. Fix the diagram source and restore the mermaid fence. Parser error: Heuristic: a semicolon inside a label breaks rendering; rephrase the label. -->
```text
flowchart TD
  A[create-draft invoked] --> B{--confirm given and no global --dry-run?}
  B -- no --> C[print JSON preview to stdout, nothing created]
  B -- yes --> D[build body with forced draft fields]
  D --> E[fetch CSRF token from the site]
  E --> F[POST to the feed or compose endpoint]
  F --> G[print response; stderr says the post is a DRAFT]
```

Note that the ParentSquare preview differs from the diagram because its CSRF GET happens before the gate.

The safety property is enforced only in code. No test in either CLI asserts the forced `publish_option` or `state` value; the test files in the repository cover other behavior (see [Validation](#validation)). Any change to these commands should be reviewed for the forced fields, the zeroed recipients and the dry-run gate together.

## Change navigation

| Intent | Do |
|---|---|
| Ship a CLI change | change `cli/`, push tag `<name>-cli-vX.Y.Z`, then bump `VERSION` in the matching `ensure-binary.sh` to the same version. The release must exist first, or users fall back to a Go build (which needs Go 1.26.5+) or fail. |
| Add a command | cobra file under `cli/internal/cli/`, register it in `root.go`. Keep the drafts-only rule for any write, and annotate hidden writes with `mcp:hidden`. `which_test.go` and `root_test.go` cover registry and usage behavior. |
| Change MCP exposure | `cli/internal/mcp/tools.go` and `cobratree/*`. Tests: `tools_test.go` and `cobratree/shellout_test.go`. |
| Change the platform matrix | edit the `build` calls in the release workflow and the `OS`/`ARCH` mapping in `ensure-binary.sh` together, so the requested asset names exist. |

## Validation

The CI workflow `.github/workflows/psd-ci.yml` runs, on pull requests, the following for both CLI directories:

- lint: `gofmt -l .` must print nothing, then `go vet ./...`.
- test: `go test ./...`.

Run them locally from each `cli/` directory:

```bash
cd plugins/psd-productivity/skills/parentsquare/cli && gofmt -l . && go vet ./... && go test ./...
cd plugins/psd-productivity/skills/class-intercom/cli && gofmt -l . && go vet ./... && go test ./...
```

The tests cover the CLI's support code rather than the write path. The `parentsquare` and `class-intercom` CLIs both include `root_test.go` (usage errors and exit codes), `sync_hint_test.go` and `sync_numeric_id_test.go` (sync staleness hints and large integer IDs), and `which_test.go` (command ranking). The `class-intercom` client tests cover the client, and both `tools_test.go` files cover MCP behavior such as read-only query validation and bounded response sizes. No test covers the `create-draft` request body or the draft-only guarantee.

Tagged releases do not run these checks; the release workflows only build and publish. See [CI and automation](../operations/ci-and-automation.md) for the surrounding pipeline.

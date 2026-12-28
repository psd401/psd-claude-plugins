---
type: Integration
title: Vendored Go CLIs (parentsquare, class-intercom) and binary distribution
description: "How the parentsquare-pp-cli and classintercom-pp-cli Go CLIs are vendored under their psd-productivity skills, why binaries are never committed, how ensure-binary.sh fetches them per platform from GitHub Releases, the tag-triggered release workflows, the draft-only create-draft rule and its gap in the generic import command, and the gofmt, go vet and go test commands CI runs."
tags: [go, parentsquare, class-intercom, cli, release, mcp, printing-press, binary-distribution, draft-safety]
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
    - .github/workflows/psd-ci.yml
  symbols: [ensure-binary.sh, VERSION, TAG, create-draft, newCreateDraftCmd, newImportCmd]
  test_paths:
    - plugins/psd-productivity/skills/parentsquare/cli/internal/cli/root_test.go
    - plugins/psd-productivity/skills/class-intercom/cli/internal/cli/root_test.go
    - plugins/psd-productivity/skills/class-intercom/cli/internal/client/client_test.go
    - plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/tools_test.go
  invariants:
    - Compiled binaries are never committed; ensure-binary.sh fetches them per platform from a GitHub Release, and builds from the vendored source only as a fallback.
    - VERSION in each ensure-binary.sh must match the release tag <name>-cli-vX.Y.Z that the release workflow publishes.
    - create-draft forces state="save_draft" (ClassIntercom) or publish_option="DRAFT" with all recipient includes set to 0 (ParentSquare); neither publishes or notifies.
    - The generic import command also issues POST requests with caller-supplied bodies and is not covered by the draft-only rule.
  validation_commands:
    - "cd plugins/psd-productivity/skills/parentsquare/cli && test -z \"$(gofmt -l .)\" && go vet ./... && go test ./..."
    - "cd plugins/psd-productivity/skills/class-intercom/cli && test -z \"$(gofmt -l .)\" && go vet ./... && go test ./..."
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-2da8525bad71927a9355d316
    resource: repo://.github/workflows/classintercom-cli-release.yml
  - id: openwiki-source-f8cffe8370a6f1fe0dc9ba8f
    resource: repo://.github/workflows/parentsquare-cli-release.yml
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-fde2e1d2c659479e2212ab03
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/.goreleaser.yaml
  - id: openwiki-source-529483437861a4d0d541e1d6
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/go.mod
  - id: openwiki-source-4237a989a766b8ef30dbae30
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/create_draft.go
  - id: openwiki-source-e0e9866c0ef7e4badede9b64
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/import.go
  - id: openwiki-source-336af665ccc264b64601ce62
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/cli/root_test.go
  - id: openwiki-source-caaf7917f643024904351717
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/cobratree/classify.go
  - id: openwiki-source-be0723ef15fac1bde62a731c
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/cobratree/walker.go
  - id: openwiki-source-5fa01e9527b0a72bc364815a
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/internal/mcp/tools.go
  - id: openwiki-source-311802ab98ed5fbbe80fd11c
    resource: repo://plugins/psd-productivity/skills/class-intercom/cli/Makefile
  - id: openwiki-source-7d53e6a47d22dd1c3a823c5d
    resource: repo://plugins/psd-productivity/skills/class-intercom/scripts/ensure-binary.sh
  - id: openwiki-source-2adefdffcd487e91f9c6d0b6
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/go.mod
  - id: openwiki-source-c72d276c7725891fb5a0bad2
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/import.go
  - id: openwiki-source-b3f44b161cd0747b6d3f3f0d
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/post_create_draft.go
  - id: openwiki-source-17a926edc876a817ee84dfa1
    resource: repo://plugins/psd-productivity/skills/parentsquare/cli/internal/cli/root_test.go
  - id: openwiki-source-1fa962c93cf8f193c7957848
    resource: repo://plugins/psd-productivity/skills/parentsquare/scripts/ensure-binary.sh
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# Vendored Go CLIs: `parentsquare` and `class-intercom`

Two [psd-productivity](../architecture/productivity-plugin.md) skills wrap self-contained Go CLIs generated with CLI Printing Press from the live web apps and hand-extended for PSD. Each skill directory contains `SKILL.md` (the user-facing surface), `scripts/ensure-binary.sh` (binary resolution), and `cli/` (the Go module). The modules are `parentsquare-pp-cli` and `classintercom-pp-cli`. Both declare `go 1.27` with `toolchain go1.27.4` in `go.mod`, and both use a cobra command tree.

## Responsibilities

- **Read-focused surface.** ParentSquare covers rosters, directories, calendars, notification analytics (district id `998` for PSD), and sync, totals and data-health checks. Class Intercom covers the content feed, channels, the social feed, moderation, reports, and tasks.
- **Draft-only write.** The intended write is `create-draft`. It is implemented in `create_draft.go` (Class Intercom) and `post_create_draft.go` (ParentSquare). Details and the open gap are in the safety section below. Do not change either command to publish, schedule, or notify.
- **Authentication uses the user's browser session.** ParentSquare reads a Chrome session through `auth login --chrome`, and Class Intercom has its own `auth` command. The write path first fetches a CSRF token from an authenticated app page, using the same session. Credentials are never stored in the repository or documented here.
- **Agent-facing flags on every command**, including `--json`, `--csv`, `--compact`, `--agent`, `--dry-run`, and `--select`. Framework commands that the MCP walker skips include `search`, `doctor`, `which`, and `agent-context`. `sync` (which populates the local SQLite store) is not in that list.
- **A second binary, `*-pp-mcp`,** exposes the command tree as MCP tools (see the MCP section below).

## Source layout and generation rules

Each `cli/` directory contains an `AGENTS.md` that treats the tree as generated output. Systemic fixes belong upstream in Printing Press, and local edits should stay narrow. Do not hand-bump `CHANGELOG.md`, `.printing-press-release.json`, or `var version` for release bookkeeping. The changelog files state that they are maintained by release automation.

Local edits to vendored output are overwritten by a re-vendor from Printing Press, so dependency bumps and other patches must be re-checked after regeneration. The parentsquare and class-intercom `go.mod` files currently pin `klauspost/compress` at `v1.20.3` as an indirect dependency.

## Binary distribution

Binaries are not stored in git. Each skill's `ensure-binary.sh` resolves the binary on first use and caches it.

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
    alt download and gunzip ok
      R-->>C: gunzip, chmod +x
      C-->>U: path
    else download fails and Go present
      E->>E: CGO_ENABLED=0 go build ./cmd/<name>-pp-cli in cli/
      E-->>U: path
    else neither
      E-->>U: error, exit 1
    end
  end
```

*Stdout carries only the binary path. Diagnostics go to stderr so callers can capture the result with `BIN="$(ensure-binary.sh)"`.*

What `ensure-binary.sh` does, identically in both skills:

- Pins `VERSION="v1.0.3"` and derives `TAG="<name>-cli-${VERSION}"`. The download repository is `psd401/psd-claude-plugins`.
- Caches the binary under `${XDG_CACHE_HOME:-$HOME/.cache}/<name>-pp-cli/<VERSION>/`. A cached executable is returned without any network call.
- Maps `uname -s` to `darwin`, `linux`, or `windows`, and `uname -m` to `arm64` or `amd64`. The asset name is `<name>-pp-cli-<os>-<arch>[.exe].gz`.
- On download failure, falls back to a `go build` inside `cli/` with `CGO_ENABLED=0`. This fallback needs Go 1.27.4 or newer. The fallback build does not inject a version string. If neither the download nor Go is available, it prints an error that names the URL and exits 1.

Each skill has its own copy of the script under `plugins/psd-productivity/skills/<skill>/scripts/`, and it builds from that skill's own `cli/` directory.

## Release workflows

`.github/workflows/classintercom-cli-release.yml` and `.github/workflows/parentsquare-cli-release.yml` are structurally identical except for the names. Each runs on:

- a push of a tag matching `classintercom-cli-v*` or `parentsquare-cli-v*`, or
- a manual `workflow_dispatch` with a required `tag` input.

The job runs on `ubuntu-latest` with `contents: write` permission, and it:

1. checks out the repository with `persist-credentials: false`,
2. sets up Go `1.27.x` (`go-version` at line 34 of each workflow, unlike CI, which relies on the `go.mod` toolchain) with dependency caching disabled, to avoid cache poisoning of published binaries,
3. cross-builds with `CGO_ENABLED=0 go build -ldflags "-s -w"` for `darwin/arm64`, `linux/amd64`, and `windows/amd64` (`.exe`), then gzips each binary, and
4. runs `gh release create "$TAG" dist/*.gz` with `GH_TOKEN` from the workflow token.

The release workflows only build and publish. They do not run `gofmt`, `go vet`, or `go test`; those run in the pull-request CI described below. The `.goreleaser.yaml` files in each `cli/` directory describe a broader matrix (adding `arm64` Linux and Windows, and an MCP binary). No workflow runs GoReleaser, so the published assets contain only the three `-pp-cli` binaries and no `-pp-mcp` binary.

Releasing a CLI change is a two-step, manually coordinated process:

1. Push the tag `<name>-cli-vX.Y.Z`, so the release exists.
2. Set `VERSION` in the matching `ensure-binary.sh` to the same version.

If step 2 happens before the release exists, the download fails and users fall back to a source build, which needs Go installed. The header comments of both workflows state that `VERSION` must be kept in sync with the tag. Nothing in these workflows enforces that.

## Draft-only safety rule

The rule is enforced in Go code, not only in documentation.

**Class Intercom `create-draft`** (`internal/cli/create_draft.go`):

- Builds the body with `"state": "save_draft"`, marked as forced, and posts it to `/api/compose-v2/submit_new`. The `schedule` block carries composer defaults, which the code states are ignored while the state is `save_draft`.
- Requires `--message` and at least one `--channel` UUID. It is a dry run unless `--confirm` is passed, and `--dry-run` also short-circuits the call.
- Fetches a CSRF token from `/app/dashboard` (`<meta name="csrf-token">`) and sends it in the `X-CSRF-Token` header.

**ParentSquare `create-draft`** (`internal/cli/post_create_draft.go`):

- Builds the feed with `"publish_option": "DRAFT"` and sets `include_parents`, `include_staff`, `include_students`, and `include_guests` to `"0"`, then posts to `/api/v2/districts/{id}/feeds`.
- Takes the district id as a positional argument. It is a dry run unless `--confirm` is passed.
- Reads the CSRF token from `meta[name="csrf-token"]` on `/districts/{id}`.

Both commands print a `created DRAFT` message and tell the user to review and post from the vendor UI. Neither has a publish or send path.

Two things the rule does not cover:

- **MCP exposure.** Both `create-draft` commands carry the annotation `mcp:hidden: "true"`. The MCP walker skips hidden commands, so draft creation is not exposed as an MCP tool.
- **Generic `import`.** The `import <resource>` command in both CLIs (`internal/cli/import.go`) reads a JSONL file and calls `c.Post(path, body)` with path `"/" + resource` for every line. The body is whatever the caller supplies. It is not forced to a draft state, and it sends real requests unless `--dry-run` is passed. The command is not hidden, so the MCP walker registers it as a shell-out tool. Treat `import` as a second write path that the draft-only invariant does not protect. Do not describe these CLIs as having only one write command.

No Go test in the repository exercises `create-draft` or the `save_draft` and `DRAFT` values. The safety behavior is verified by reading the code, not by a unit test.

## MCP exposure

The `*-pp-mcp` binary builds its tools from the cobra tree and typed endpoint tools:

- Typed endpoint tools in `internal/mcp/tools.go` cover the list and read endpoints for each CLI. The Class Intercom typed endpoint tools are all `GET` operations (list and read endpoints), plus `search`, `sql`, and `context`.
- `internal/mcp/cobratree/walker.go` registers the remaining user-facing commands as shell-out tools. It skips hidden commands, endpoint commands, and framework commands. Framework commands are the ones listed in `frameworkCommands` in `classify.go`, such as `auth`, `doctor`, `which`, and `sql`.
- Commands annotated `mcp:read-only` are registered with a read-only hint. `import` is not annotated.

## Build and test

Run the same checks as CI from each `cli/` directory:

```bash
cd plugins/psd-productivity/skills/parentsquare/cli   # or .../class-intercom/cli
test -z "$(gofmt -l .)"
go vet ./...
go test ./...
```

`psd-ci.yml` runs only on `pull_request` (lines 3-4) and delegates to a SHA-pinned reusable workflow (line 10). It does not install a Go toolchain: its `install-command` only runs `go version` on the runner (lines 15-19). The toolchain under test is the one named in each module's `go.mod` (`toolchain go1.27.4`, line 5), which the Go command fetches on its own. The `lint-command` input (lines 20-24) loops over both CLI directories, runs `gofmt -l .` in each and fails when it prints any file, then runs `go vet ./...` in the same directory, and finally runs `shellcheck --severity=error` over all tracked `*.sh` files. The `test-command` input (starting at line 28) runs `go test ./...` in each CLI directory (lines 29-30), alongside the other suites in the repository.

The `Makefile` in each `cli/` directory also defines `build`, `test`, and `lint` targets, where `lint` runs `golangci-lint run`. CI does not run `golangci-lint`.

Focused tests that matter for this topic:

- `internal/cli/root_test.go`: classifies Cobra and pflag usage errors so they exit with code 2, and keeps prose errors from being misclassified.
- `internal/cli/which_test.go`: covers the `which` capability lookup.
- `internal/cli/sync_hint_test.go` and `sync_numeric_id_test.go`: cover sync behavior.
- `internal/client/client_test.go`, `client_verify_short_circuit_test.go`, and `tls_verify_test.go`: cover the HTTP client, including the verify-mode short-circuit for mutating verbs.
- `internal/mcp/tools_test.go` and `internal/mcp/cobratree/shellout_test.go`: cover MCP tool registration and shell-out behavior.

## Change navigation

| Intent | Do |
|---|---|
| Ship a CLI change | Change `cli/`, run the checks above, push tag `<name>-cli-vX.Y.Z`, then set `VERSION` in the matching `ensure-binary.sh` to the same version. |
| Add a command | Add a cobra file under `cli/internal/cli/` and register it in `root.go`. Keep the draft-only rule for any write, and decide whether it should carry `mcp:hidden`. |
| Change the draft-only rule | Edit `create_draft.go` or `post_create_draft.go`. Add a unit test first, because none exists today. Re-check the generic `import` path. |
| Change MCP exposure | Edit `cli/internal/mcp/tools.go` or `cobratree/*`. Tests are `tools_test.go` and `shellout_test.go`. |

For the surrounding plugin, see [Productivity plugin](../architecture/productivity-plugin.md). For how these checks run in CI, see [CI and automation](../operations/ci-and-automation.md).

#!/usr/bin/env bash
# worktree-create.sh — WorktreeCreate hook
#
# A WorktreeCreate hook REPLACES Claude Code's own worktree creation: the hook
# must create the worktree and print its absolute path on stdout, and nothing
# else. Empty stdout fails with "hook succeeded but returned no worktree path";
# any other stdout is read as the path. All human-readable output goes to stderr.
#
# Input (stdin JSON): { "name": "<worktree name>", "cwd": "<session cwd>", ... }
#
# Behavior:
#   - Creates <main checkout>/.claude/worktrees/<name> on branch worktree-<name>
#     from HEAD (reuses the branch if it exists, reuses the folder only if it
#     is already a worktree of this repository, refuses any other folder).
#   - Symlinks the main checkout's .env into the worktree, if one exists.

set -euo pipefail

log() { echo "worktree-create: $*" >&2; }

input=$(cat)

if ! command -v jq >/dev/null 2>&1; then
  log "jq is required but not installed"
  exit 1
fi

name=$(printf '%s' "$input" | jq -r '.name // empty')
cwd=$(printf '%s' "$input" | jq -r '.cwd // empty')

if [ -z "$name" ]; then
  log "no worktree name in hook input"
  exit 1
fi

# Reject names that would escape .claude/worktrees.
case "$name" in
  /* | . | ./* | */. | */./* | .. | ../* | */.. | */../*)
    log "refusing unsafe worktree name: $name"
    exit 1
    ;;
esac

if [ -n "$cwd" ]; then
  cd "$cwd"
fi

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  log "not inside a git repository: $(pwd)"
  exit 1
fi

# Main checkout, even when called from inside a linked worktree.
# Resolve the main checkout, even when called from inside a linked worktree
# and whatever the git dir is called (e.g. --separate-git-dir).
common_dir=$(git rev-parse --path-format=absolute --git-common-dir)
git_dir=$(git rev-parse --path-format=absolute --git-dir)
top=$(git rev-parse --show-toplevel)
if [ "$git_dir" = "$common_dir" ]; then
  # Called from the main checkout itself.
  root=$top
else
  case "$top" in
    */.claude/worktrees/*) root=${top%%/.claude/worktrees/*} ;;
    # Linked worktree elsewhere: git's own record of the main working tree.
    *) root=$(git worktree list --porcelain | sed -n '1s/^worktree //p') ;;
  esac
fi
if [ -z "$root" ] || [ ! -d "$root" ]; then
  log "could not resolve the main checkout"
  exit 1
fi

dir="$root/.claude/worktrees/$name"
branch="worktree-$name"

if [ -e "$dir" ]; then
  # Reuse only a worktree of THIS repository; refuse anything else.
  existing=$(git -C "$dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
  existing_top=$(git -C "$dir" rev-parse --path-format=absolute --show-toplevel 2>/dev/null || true)
  if [ "$existing" = "$common_dir" ] && [ "$(cd "$existing_top" 2>/dev/null && pwd -P)" = "$(cd "$dir" && pwd -P)" ]; then
    log "reusing existing worktree $dir"
  else
    log "refusing: $dir exists and is not a worktree of this repository"
    exit 1
  fi
else
  mkdir -p "$(dirname "$dir")"
  if git -C "$root" show-ref --verify --quiet "refs/heads/$branch"; then
    git -C "$root" worktree add "$dir" "$branch" >&2
  else
    git -C "$root" worktree add -b "$branch" "$dir" HEAD >&2
  fi
fi

if [ -f "$root/.env" ] && [ ! -e "$dir/.env" ]; then
  if ln -s "$root/.env" "$dir/.env"; then
    log "symlinked .env into worktree"
  else
    log "warning: failed to symlink .env"
  fi
fi

printf '%s\n' "$dir"

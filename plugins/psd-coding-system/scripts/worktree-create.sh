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
#     from HEAD (reuses the branch if it exists, reuses the folder if it is
#     already a worktree).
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
  /* | .. | ../* | */.. | */../*)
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
common_dir=$(git rev-parse --path-format=absolute --git-common-dir)
if [ "$(basename "$common_dir")" = ".git" ]; then
  root=$(dirname "$common_dir")
else
  root=$(git rev-parse --show-toplevel)
fi

dir="$root/.claude/worktrees/$name"
branch="worktree-$name"

if [ -d "$dir" ] && git -C "$dir" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  log "reusing existing worktree $dir"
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

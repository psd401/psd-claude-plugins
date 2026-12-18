// Tests for the WorktreeCreate hook (worktree-create.sh).
// Contract: on success stdout is exactly the absolute worktree path plus a
// newline, and nothing else; on failure stdout is empty and the exit code is
// non-zero. Claude Code reads stdout as the worktree path, so any stray
// output breaks every worktree session.
import { afterAll, beforeAll, describe, expect, test } from "bun:test";
import { spawnSync } from "node:child_process";
import { existsSync, lstatSync, mkdirSync, mkdtempSync, realpathSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const SCRIPT = join(import.meta.dir, "worktree-create.sh");
const GIT_ENV = {
  ...process.env,
  GIT_AUTHOR_NAME: "t",
  GIT_AUTHOR_EMAIL: "t@example.invalid",
  GIT_COMMITTER_NAME: "t",
  GIT_COMMITTER_EMAIL: "t@example.invalid",
};

let base;

const git = (cwd, ...args) => {
  const r = spawnSync("git", args, { cwd, env: GIT_ENV, encoding: "utf8" });
  if (r.status !== 0) throw new Error(`git ${args.join(" ")}: ${r.stderr}`);
  return r.stdout.trim();
};

const makeRepo = (name, gitDirName) => {
  const repo = join(base, name);
  mkdirSync(repo);
  if (gitDirName) {
    git(repo, "init", "-q", `--separate-git-dir=${join(base, gitDirName)}`);
  } else {
    git(repo, "init", "-q");
  }
  writeFileSync(join(repo, "a"), "x\n");
  git(repo, "add", "a");
  git(repo, "commit", "-qm", "init");
  return repo;
};

const run = (input) => {
  const r = spawnSync("bash", [SCRIPT], { input: JSON.stringify(input), env: GIT_ENV, encoding: "utf8" });
  return { code: r.status, stdout: r.stdout, stderr: r.stderr };
};

beforeAll(() => {
  base = realpathSync(mkdtempSync(join(tmpdir(), "wt-hook-")));
});

afterAll(() => {
  rmSync(base, { recursive: true, force: true });
});

describe("worktree-create.sh", () => {
  test("creates the worktree and prints only its path", () => {
    const repo = makeRepo("r1");
    writeFileSync(join(repo, ".env"), "K=1\n");
    const r = run({ name: "t1", cwd: repo });
    const expected = join(repo, ".claude/worktrees/t1");
    expect(r.code).toBe(0);
    expect(r.stdout).toBe(`${expected}\n`);
    expect(git(expected, "branch", "--show-current")).toBe("worktree-t1");
    expect(lstatSync(join(expected, ".env")).isSymbolicLink()).toBe(true);
  });

  test("reuses an existing worktree of the same repo", () => {
    const repo = makeRepo("r2");
    expect(run({ name: "t", cwd: repo }).code).toBe(0);
    const r = run({ name: "t", cwd: repo });
    expect(r.code).toBe(0);
    expect(r.stdout).toBe(`${join(repo, ".claude/worktrees/t")}\n`);
  });

  test("called from inside a linked worktree, nests under the main checkout", () => {
    const repo = makeRepo("r3");
    const first = run({ name: "a", cwd: repo }).stdout.trim();
    const r = run({ name: "b", cwd: first });
    expect(r.code).toBe(0);
    expect(r.stdout).toBe(`${join(repo, ".claude/worktrees/b")}\n`);
  });

  test("non-.git git dir still resolves the main checkout", () => {
    const repo = makeRepo("r4", "r4-gitdir");
    const first = run({ name: "a", cwd: repo }).stdout.trim();
    expect(first).toBe(join(repo, ".claude/worktrees/a"));
    const r = run({ name: "b", cwd: first });
    expect(r.code).toBe(0);
    expect(r.stdout).toBe(`${join(repo, ".claude/worktrees/b")}\n`);
  });

  test("refuses a plain folder at the target path", () => {
    const repo = makeRepo("r5");
    mkdirSync(join(repo, ".claude/worktrees/plain"), { recursive: true });
    const r = run({ name: "plain", cwd: repo });
    expect(r.code).not.toBe(0);
    expect(r.stdout).toBe("");
  });

  test("refuses an unrelated clone at the target path", () => {
    const repo = makeRepo("r6");
    const other = makeRepo("r6-other");
    mkdirSync(join(repo, ".claude/worktrees"), { recursive: true });
    git(base, "clone", "-q", other, join(repo, ".claude/worktrees/clone"));
    const r = run({ name: "clone", cwd: repo });
    expect(r.code).not.toBe(0);
    expect(r.stdout).toBe("");
  });

  test.each(["", ".", "./x", "x/.", "..", "../x", "x/..", "x/../y", "/abs"])(
    "rejects unsafe name %p with empty stdout",
    (name) => {
      const repo = join(base, "r7");
      if (!existsSync(repo)) makeRepo("r7");
      const r = run({ name, cwd: repo });
      expect(r.code).not.toBe(0);
      expect(r.stdout).toBe("");
    },
  );

  test("fails outside a git repository with empty stdout", () => {
    const dir = join(base, "not-git");
    mkdirSync(dir);
    const r = run({ name: "t", cwd: dir });
    expect(r.code).not.toBe(0);
    expect(r.stdout).toBe("");
  });
});

---
name: git-workflow
description: Use Git safely and reviewably — small atomic commits, clear messages, branch hygiene, conflict resolution, and recovery from mistakes without losing work. Use when committing, branching, merging, rebasing, or rescuing a repository state.
---

# Git Workflow

Git history is a communication tool and a safety net. Commit so that a
future reader (often you) can understand, review, and if needed revert
each change independently.

## When to use

- Committing, branching, merging, or opening a pull request.
- Resolving merge/rebase conflicts.
- Recovering from a bad commit, detached HEAD, or accidental deletion.
- Not for: choosing a team-wide branching strategy — follow the repo's
  existing convention and document deviations.

## Workflow

1. **Check state before acting.** `git status`, current branch, and
   `git diff` (staged and unstaged). Know exactly what you are about to
   commit; never commit blind with `git add .` in a dirty tree you haven't
   inspected.
2. **Commit atomically.** One logical change per commit: a fix, a feature
   slice, a refactor step. If the message needs "and", split it. Stage
   selectively (`git add -p`) when a file mixes concerns.
3. **Write messages that explain why.** Imperative subject ≤ ~72 chars
   ("Fix token expiry check using local time"), blank line, body covering
   motivation, approach, and anything surprising. The diff shows *what*;
   the message must supply *why*.
4. **Branch for work, keep branches short-lived.** Branch from the current
   mainline, name it for the change, rebase or merge mainline in
   frequently, and delete after merge. Long-lived branches are merge
   conflicts compounding interest.
5. **Never rewrite shared history.** Rebase/amend freely on your own
   unpushed branch; once others may have pulled it, fix forward with new
   commits. Force-push only to your own branch, with `--force-with-lease`.
6. **Resolve conflicts by understanding both sides.** Read the conflicting
   hunks and the commits behind them; a conflict means two intents collided,
   not that one side is garbage. After resolving, build and test — a clean
   textual merge can still be semantically broken.
7. **Keep secrets and junk out.** `.gitignore` for build artifacts, env
   files, and editor noise from day one. A committed secret is compromised
   forever: rotate it, don't just delete the file.
8. **Recover calmly.** Almost nothing committed is lost: `git reflog`
   finds abandoned commits, `git stash` shelves work, `git restore`/
   `git reset --soft` undo safely. Prefer reversible commands; treat
   `reset --hard` and `clean -fd` as loaded weapons requiring a status
   check and a named target.
9. **Verify before pushing.** Tests pass, diff reviewed by you first,
   commit list reads as a coherent story (`git log --oneline`).

## Checklist

- [ ] `git status`/`git diff` inspected before staging
- [ ] Commits atomic; each revertible on its own
- [ ] Messages: imperative subject, body explains why
- [ ] Branch short-lived, based on current mainline
- [ ] No shared-history rewrites; force-push only with lease, own branch
- [ ] Conflicts resolved by intent, then build + tests run
- [ ] No secrets/artifacts committed; `.gitignore` current
- [ ] Tests green and self-reviewed diff before push/PR

## Anti-patterns

- **"wip", "fix", "stuff" commits** — history that communicates nothing
  when you need it most (bisecting a regression).
- **The mega-commit** — feature + refactor + formatting across 40 files;
  unreviewable and unrevertible.
- **Committing generated files and binaries** — bloats the repo forever;
  generate them in build/CI instead.
- **Force-pushing main** — rewriting everyone's base to fix your mistake;
  revert with a new commit instead.
- **Panic commands** — `reset --hard` / `clean -fd` / deleting `.git` to
  "start over" when reflog would have saved the work.

## Verification

- `git log --oneline` for the branch reads as a clear story of the change.
- The tree is clean after committing (`git status`), and tests pass on the
  exact commit being pushed.
- For recovery operations: the rescued work is confirmed present (diff or
  file check) before any destructive cleanup.

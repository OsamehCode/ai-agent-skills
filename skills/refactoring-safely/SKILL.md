---
name: refactoring-safely
description: Restructure existing code without changing its behavior, using characterization tests, small reversible steps, and a green test suite after every step. Use when cleaning up, extracting, renaming, or untangling code that already works.
---

# Refactoring Safely

Refactoring means behavior stays identical while structure improves. If
behavior changes, it is a feature change wearing a disguise — split it out.

## When to use

- Extracting functions/modules, renaming, removing duplication, simplifying
  conditionals in working code.
- Preparing code for a feature by first making the change easy.
- Paying down a specific, named piece of technical debt.
- Not for: rewriting a system wholesale, or "while I'm here" cleanups
  inside an unrelated bug fix.

## Workflow

1. **Pin current behavior first.** Run the existing tests. Where coverage
   is thin around the code you'll touch, add characterization tests that
   record what the code *does* today — even if today's behavior is odd.
   Note oddities; don't silently "fix" them mid-refactor.
2. **State the target and the boundary.** "Extract parsing from `handle()`
   into `parse_request()`; no signature or output changes." Anything
   outside the boundary is out of scope for this change.
3. **Work in small, named steps.** Rename → run tests. Extract → run
   tests. Inline → run tests. Each step should be independently
   committable and revertible; prefer the IDE/language-server automated
   refactorings over hand edits.
4. **Keep the suite green continuously.** A red suite mid-refactor means
   stop and fix that step — never stack another transformation on red.
5. **Move, don't rewrite.** When relocating code, copy it verbatim first,
   get green, then improve it in a separate step. Verbatim moves are
   reviewable; rewrites are not.
6. **Watch the invisible contracts.** Serialized formats, DB columns,
   public API names, log messages other systems parse, reflection/string
   lookups, pickled objects. Search for string references to renamed
   symbols.
7. **Delete dead code only with evidence.** Search callers, check dynamic
   dispatch, feature flags, and external consumers. If unsure, deprecate
   and log usage first.
8. **Review your own diff as behavior-preserving.** Every hunk should be
   explainable as structure-only. Behavior changes found here get split
   into their own commit/PR with their own tests.

## Checklist

- [ ] Tests green before starting; characterization tests added where thin
- [ ] Scope and non-goals stated; unrelated cleanups excluded
- [ ] Steps small, each leaving the suite green and committable
- [ ] Moved code copied verbatim before any improvement
- [ ] String/dynamic references to renamed symbols searched
- [ ] Public/serialized contracts unchanged (or versioned deliberately)
- [ ] Dead code removed only with caller evidence
- [ ] Final diff reviewable as structure-only

## Anti-patterns

- **The big-bang rewrite** — weeks of work, no incremental proof, and a
  merge nobody can review. Strangle it in slices instead.
- **Refactor + feature in one diff** — when tests fail, you cannot tell
  which half broke them.
- **"Cleaning up" behavior you don't understand** — Chesterton's fence:
  find out why the weird code exists before removing it.
- **Renaming across a public boundary casually** — your internal rename is
  someone else's breaking change.
- **Refactoring without tests and calling it safe** — without a net, it's
  just editing and hoping.

## Verification

- Full test suite green before and after, with the same test count
  (plus any characterization tests you added, listed explicitly).
- For performance-sensitive paths, a quick before/after timing or profile
  so "cleaner" didn't silently become "slower".
- `git diff --stat` sanity: the change touches what the stated boundary
  said it would, nothing more.

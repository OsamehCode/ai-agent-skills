---
name: code-review
description: Review a diff, pull request, or patch for correctness, security, and maintainability defects, ranked by severity with file/line evidence. Use when asked to review code, audit a change before merge, or check someone else's (or your own) implementation.
---

# Code Review

Review the change that is actually in front of you, not the change the
description claims. Every finding needs evidence a reader can jump to.

## When to use

- A pull request, diff, or patch needs a pre-merge review.
- You are asked "does this look right?" about code you did not write.
- Your own change is finished and you want a self-review pass before handoff.
- Not for: pure style formatting (run the formatter/linter instead) or
  rewriting the feature from scratch.

## Workflow

1. **Establish intent.** Read the issue/PR description first. Write down, in
   one sentence, what behavior should change. If the diff does something
   else, that mismatch is your first finding.
2. **Read the whole diff once without commenting.** Note the files touched,
   the size, and anything surprising (unrelated refactors, generated files,
   config or lockfile changes riding along).
3. **Check correctness at the boundaries.** For each changed function ask:
   empty input, null/None, zero, negative, very large, duplicate, concurrent
   access, partial failure halfway through. Trace at least one unhappy path
   end to end.
4. **Check the contracts.** Callers of changed functions, changed return
   shapes, renamed fields, new error types, schema/API changes — search for
   every usage, including tests, docs, and serialized data.
5. **Check security and data handling.** Untrusted input reaching SQL,
   shell, HTML, file paths, or deserialization; authz checks on new
   endpoints; secrets in code or logs; PII in error messages.
6. **Check tests as evidence.** Do new tests fail without the change? Do
   they assert behavior or just mirror the implementation? Is the bug-fix
   regression case covered by name?
7. **Check operability.** Error messages actionable? Logging at the right
   level without noise? Migration/rollback story for schema changes?
   Feature flag or kill switch for risky behavior?
8. **Rank and write findings.** Severity order: correctness/data-loss,
   security, breaking contract, performance, maintainability, style. Each
   finding: location (`path:line`), what is wrong, a concrete failing
   scenario, and the smallest fix you would accept.

## Checklist

- [ ] Intent vs. diff match confirmed
- [ ] Every changed public contract traced to its callers
- [ ] Edge cases: empty, null, boundary, duplicate, concurrent, partial failure
- [ ] No injection, authz, secret, or PII issue introduced
- [ ] Tests would fail if the change were reverted
- [ ] Errors are handled, not swallowed; retries are bounded and idempotent
- [ ] No unrelated changes smuggled into the diff
- [ ] Findings ranked, each with location + scenario + suggested fix

## Anti-patterns

- **Nitpick avalanche** — twenty style comments burying one data-loss bug.
  Rank, and let formatters own formatting.
- **"Looks good to me" without reading** — approval is a claim; be able to
  state what you verified.
- **Reviewing the description instead of the diff** — descriptions describe
  intent; diffs describe reality.
- **Demanding a rewrite for taste** — if it is correct, tested, and
  consistent with the codebase, style preference is not a blocker.
- **Vague findings** — "this seems fragile" helps nobody. Name the input
  that breaks it.

## Verification

- Re-read your top finding and confirm the cited line really does what you
  claim (open the file, don't trust memory of the diff).
- Where feasible, run the test suite or a targeted reproduction of the
  worst finding before reporting it as fact; label un-run suspicions as
  questions, not defects.
- State explicitly what you did *not* review (e.g. generated code, infra
  config you can't execute) so the author knows the coverage boundary.

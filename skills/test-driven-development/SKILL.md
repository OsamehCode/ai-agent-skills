---
name: test-driven-development
description: Implement a feature or bug fix test-first with a strict red-green-refactor loop, writing the failing test before the code. Use when building new behavior, fixing a bug that needs a regression test, or when correctness must be demonstrated rather than asserted.
---

# Test-Driven Development

The test is the specification. If you cannot write the test, you do not yet
understand the requirement.

## When to use

- New feature or behavior change with a definable expected outcome.
- Bug fix: the failing test *is* the reproduction.
- Refactoring risky code that lacks coverage (characterization tests first).
- Not for: throwaway prototypes, pure visual tweaks, or exploratory spikes —
  but promote spike code to TDD before it ships.

## Workflow

1. **State the behavior in one sentence.** "Given X, when Y, then Z."
   If the sentence has an "and", split it into separate tests.
2. **RED — write one failing test.** Arrange/Act/Assert. Name it after the
   behavior (`test_expired_token_is_rejected`), not the implementation.
   Use realistic data; assert on observable outcomes, not internals.
3. **Run it and watch it fail for the right reason.** A failure due to a
   typo, import error, or missing fixture proves nothing. The assertion
   itself must fail.
4. **GREEN — write the smallest code that passes.** Hard-coding is allowed
   for exactly one test; the second test will force the real logic. Resist
   building the general solution early.
5. **Refactor with the test as a safety net.** Remove duplication, name
   things properly, simplify — re-running the test after each small step.
   Never refactor and add behavior in the same step.
6. **Repeat, widening the cases.** Happy path, then boundaries (empty,
   zero, max, duplicate), then error paths (invalid input, dependency
   failure, timeout). One behavior per cycle.
7. **Keep tests fast and isolated.** No network, no wall-clock, no shared
   mutable state, no test-order dependence. Fake at the boundary you own;
   don't mock what you don't own without a contract test.
8. **Finish by running the whole suite**, not just your new tests.

## Checklist

- [ ] Each test failed before the code that makes it pass existed
- [ ] Failure was the assertion, not a setup/import error
- [ ] Test names describe behavior; one behavior per test
- [ ] Assertions check outcomes, not implementation details
- [ ] Boundaries and error paths covered, not only the happy path
- [ ] No network/clock/order dependence; suite runs in seconds
- [ ] Refactoring done under green, in separate steps from new behavior
- [ ] Full suite green at the end

## Anti-patterns

- **Tests written after, to match the code** — they encode the bug as the
  specification and can never catch it.
- **Testing the mock** — asserting your fake returns what you told it to
  return proves nothing about the real code.
- **One giant test** — when it fails, you learn that "something" broke.
  Split until each failure localizes the cause.
- **Coverage theater** — executing lines without asserting outcomes.
  A test with no meaningful assertion is documentation, not a test.
- **Sleeping in tests** — `sleep(2)` for async work is flaky by design;
  poll a condition with a timeout or inject a fake clock.

## Verification

- Temporarily break the implementation (invert a condition, return a
  constant) and confirm the new tests actually fail — mutation spot-check.
- Run the suite twice, and ideally in shuffled order, to expose hidden
  state coupling.
- Report real numbers: tests added, total passing, runtime.

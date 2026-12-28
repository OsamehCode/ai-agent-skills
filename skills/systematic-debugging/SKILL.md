---
name: systematic-debugging
description: Diagnose a bug, failing test, crash, or wrong output by reproducing it first, forming one hypothesis at a time, and fixing the root cause. Use whenever something is broken and the cause is not already proven.
---

# Systematic Debugging

Guessing is the slowest debugging method there is. Reproduce, bisect,
hypothesize, test — in that order.

## When to use

- A test fails, a program crashes, output is wrong, or behavior differs
  between environments.
- A bug report says "sometimes" or "only in production".
- Your first fix attempt did not work (stop and restart from step 1).
- Not for: known, already-diagnosed one-line fixes with a failing test in
  hand — just fix those.

## Workflow

1. **Reproduce before touching code.** Get the smallest command, input, or
   test that reliably shows the failure. Record exact output, versions,
   and environment. If you cannot reproduce it, gather more data (logs,
   timestamps, inputs) instead of editing code.
2. **Shrink the reproduction.** Remove inputs, flags, and code paths until
   removing anything else makes the bug disappear. The minimal case usually
   names the guilty component.
3. **Read the error literally.** The full traceback, the first error (not
   the cascade), the exact values in the message. Check the obvious:
   wrong file, stale build, wrong branch, missing env var, timezone,
   encoding.
4. **Form one falsifiable hypothesis.** "X happens because Y; if so,
   changing Z / logging W will show …". Write it down before testing it.
5. **Test the hypothesis with the cheapest probe.** A print/log at the
   boundary, a debugger breakpoint, `git bisect` for regressions, toggling
   one flag. Change one variable at a time.
6. **Find the root cause, not the symptom.** Ask "why" until the answer is
   a code/config/data fact you can change. A null check that hides why the
   value is null is a symptom patch.
7. **Fix minimally, then widen.** Apply the smallest fix at the root cause.
   Then search for the same bug pattern elsewhere in the codebase.
8. **Prove it.** Re-run the original reproduction (now passes), add a
   regression test that fails without the fix, and run the surrounding
   test suite.

## Checklist

- [ ] Failure reproduced locally with a recorded command and output
- [ ] Reproduction minimized
- [ ] First/root error identified, not just the final cascade
- [ ] One hypothesis tested at a time; results recorded
- [ ] Root cause stated in one sentence, backed by evidence
- [ ] Fix is at the root cause and as small as possible
- [ ] Same pattern searched for elsewhere
- [ ] Regression test added; original repro + suite pass

## Anti-patterns

- **Shotgun debugging** — changing three things, seeing green, learning
  nothing; one of the changes is now an unexplained liability.
- **Fixing by folklore** — "restarting / clearing cache / reinstalling
  fixed it" without knowing why means it will be back.
- **Debugging in your head** — if you have stared for 20 minutes without
  new data, add instrumentation instead.
- **Trusting stale artifacts** — old `.pyc`, cached build, wrong container,
  un-reloaded config. Verify what is actually running.
- **Blaming the framework/library first** — possible, but prove your own
  inputs are correct before filing that theory.

## Verification

- The original failing command now passes, shown with real output — not
  "should work now".
- The new regression test fails when the fix is temporarily reverted.
- No other tests regressed; if some were already failing, say which and
  show they failed before your change too.

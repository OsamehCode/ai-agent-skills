---
name: documentation-writing
description: Write or revise technical documentation — READMEs, guides, API references, runbooks — that a newcomer can actually follow, with tested examples. Use when documenting a project, feature, or procedure, or fixing docs that users keep tripping over.
---

# Documentation Writing

Documentation succeeds when a reader completes their task without asking
you. Write for the person who arrives tired, in a hurry, and missing your
context.

## When to use

- A new project/feature needs a README, guide, or reference.
- Users keep asking questions the docs supposedly answer.
- Writing a runbook someone will follow at 3 a.m. during an incident.
- Not for: marketing copy or internal design debates (use an RFC/ADR).

## Workflow

1. **Name the reader and their job.** "A Python developer evaluating this
   library" vs. "an operator restarting the service". One document, one
   primary reader, one job. Split documents that serve two jobs.
2. **Lead with what and why, then how.** First screen: what this is, who
   it's for, what it does not do, and the fastest path to a working
   example. Readers decide in seconds whether they're in the right place.
3. **Structure by task, not by internals.** Headings are the questions
   readers bring ("Install", "Configure", "Troubleshoot X"), in the order
   they bring them. Reference material (flags, fields, endpoints) goes in
   tables they can scan.
4. **Show, don't just tell.** Every concept gets a minimal runnable
   example with real output. Commands are copy-pasteable, complete
   (including setup), and state prerequisites and versions up front.
5. **Test every example by running it.** Paste your own commands into a
   clean environment exactly as written. Docs with one broken command
   teach readers to distrust all of them.
6. **Document failure, not only success.** Common errors with exact
   messages, what they mean, and the fix. Limits, quotas, and known
   sharp edges stated plainly instead of discovered in production.
7. **Write plainly.** Short sentences, active voice, defined terms,
   no unexplained acronyms. Say "run", not "execute the invocation of".
   Cut any sentence that doesn't help the reader act or decide.
8. **Keep one source of truth.** Link to the canonical page instead of
   copying content that will drift. Version docs with the code they
   describe; delete or archive stale pages rather than leaving traps.
9. **Close the loop.** A feedback path (issue link), last-verified date
   for runbooks, and changelog entries users can actually parse.

## Checklist

- [ ] Reader and their job named; document serves one primary job
- [ ] First screen: what, who for, non-goals, fastest working example
- [ ] Headings organized by reader tasks, scannable tables for reference
- [ ] Examples complete, copy-pasteable, prerequisites stated
- [ ] Every command/example actually run in a clean environment
- [ ] Common errors, limits, and sharp edges documented with fixes
- [ ] Plain language; terms defined; filler cut
- [ ] No duplicated content that can drift; stale pages removed
- [ ] Feedback path and version/last-verified info present

## Anti-patterns

- **The wall of features** — a README that lists capabilities but never
  shows the first command to run.
- **Documenting the code structure instead of the user's task** —
  "the `utils` module contains…" helps nobody finish anything.
- **Untested examples** — pseudo-code presented as runnable, output that
  was never produced. Readers copy, it fails, trust dies.
- **Happy-path only** — no errors, no limits, no "this doesn't work when…".
- **Docs written once, never revisited** — undated instructions for
  version 1 haunting version 4 users.

## Verification

- A person (or a fresh session) unfamiliar with the project follows the
  doc start-to-finish without outside help; note every stumble.
- All links resolve, all commands run, all outputs match reality.
- Search the docs for the old name/flag/behavior after any rename — zero
  stale hits.

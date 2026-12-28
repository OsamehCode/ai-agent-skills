---
name: prompt-engineering
description: Design, test, and iterate prompts for LLM features — clear instructions, structured output, examples, and evaluation against a fixed test set. Use when building an LLM-powered feature, fixing unreliable model output, or comparing prompts/models.
---

# Prompt Engineering

A prompt is code: version it, test it against fixed cases, and change one
thing at a time. "It worked in the playground once" is not a result.

## When to use

- Building an LLM feature (extraction, classification, generation, agent).
- Model output is inconsistent, malformed, or wrong in patterned ways.
- Comparing prompts, models, or sampling settings for a task.
- Not for: problems better solved deterministically — parsing, math, and
  exact lookups belong in code, with the model only where judgment helps.

## Workflow

1. **Define the task contract first.** Inputs, exact output shape (schema
   if structured), what "correct" means, and failure behavior (refuse,
   empty, escalate). If a human couldn't grade the output, the model
   can't reliably produce it.
2. **Build a small eval set before tuning.** 20–100 representative inputs
   with expected outputs or grading criteria, including edge and
   adversarial cases. Every prompt change is scored against this set —
   never against memory of a few chats.
3. **Write instructions like a spec, not a wish.** Role, task, constraints,
   output format, and what to do when unsure. Be explicit about length,
   tone, language, and forbidden content. Put the most important
   constraints where the model will see them, and repeat critical format
   rules near the end.
4. **Show examples (few-shot) for format and judgment.** 2–5 examples
   covering typical and tricky cases, formatted exactly as the desired
   output. Examples teach what paragraphs of instruction cannot — and
   inconsistent examples teach inconsistency.
5. **Demand structured output for machine consumption.** JSON schema /
   function calling / constrained formats over "please reply in JSON".
   Validate the output in code; on failure, retry with the error fed back
   or fall back gracefully — never parse hopefully with regex alone.
6. **Separate instructions from untrusted data.** User/document content is
   data, not instructions: delimit it clearly, instruct the model to treat
   it as content, and never let retrieved text override system rules.
   Assume prompt injection will be attempted.
7. **Tune sampling deliberately.** Temperature near 0 for extraction/
   classification; higher only where variety is the point. Pin model
   version where the provider allows; record model + parameters with
   every eval run.
8. **Iterate by failure category.** Score the eval set, cluster failures
   (format, reasoning, missing info, refusal), fix the biggest cluster
   with one change, re-score. Keep prompts in version control with the
   eval results that justified each change.
9. **Budget cost and latency.** Prompt length, output length, retries, and
   model choice are product decisions: measure tokens and latency per
   request on the eval set, and use the smallest model that passes.

## Checklist

- [ ] Task contract: inputs, output schema, correctness, failure behavior
- [ ] Fixed eval set (incl. edge/adversarial) built before tuning
- [ ] Instructions explicit: role, constraints, format, uncertainty policy
- [ ] Few-shot examples consistent and covering tricky cases
- [ ] Structured output enforced and validated in code, with fallback
- [ ] Untrusted content delimited; injection treated as expected
- [ ] Temperature/model version chosen deliberately and recorded
- [ ] Changes scored by failure category, one at a time, versioned
- [ ] Token cost and latency measured per request

## Anti-patterns

- **Tuning by anecdote** — adjusting the prompt until one chat looks good
  while silently breaking ten others.
- **"Be accurate / don't hallucinate" as a strategy** — exhortation is not
  grounding; provide sources, constrain output, and verify in code.
- **Parsing free text with fragile regex** — if code consumes it, use a
  schema; if a human consumes it, say so.
- **Stuffing everything into one mega-prompt** — decompose: classify,
  extract, then generate, each step testable on its own.
- **Trusting model self-reports** — "confidence: 95%" from the model is
  generated text, not a calibrated probability.

## Verification

- Eval-set score reported per prompt/model version, with the set version
  named; improvements are numbers, not impressions.
- Malformed-output and injection cases in the eval set pass (validated,
  retried, or safely refused).
- A fresh run of the eval harness reproduces the recorded scores within
  sampling noise.

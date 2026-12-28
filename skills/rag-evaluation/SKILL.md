---
name: rag-evaluation
description: Evaluate a retrieval-augmented generation system with separate retrieval and generation metrics, a grounded test set, and failure analysis. Use when building or tuning RAG, changing chunking/embeddings/prompts, or claiming answer quality improved.
---

# RAG Evaluation

A RAG system has two places to fail: it can retrieve the wrong context, or
generate a bad answer from the right context. Measure them separately or
you will tune blind.

## When to use

- Building a RAG pipeline or changing chunking, embeddings, reranking,
  top-k, or the generation prompt/model.
- Comparing two RAG configurations or vendors.
- Answering "is it actually good enough to ship?"
- Not for: evaluating a standalone LLM with no retrieval component.

## Workflow

1. **Build a grounded evaluation set first.** 50–200 real questions with
   known answers and the source passages that support them, drawn from
   actual user needs — including unanswerable questions whose correct
   behavior is "I don't know". Freeze it; version changes to it.
2. **Measure retrieval alone.** Recall@k and precision@k (or MRR/nDCG)
   against the labeled supporting passages. If the right chunk isn't in
   the context, no prompt will save the answer.
3. **Measure generation given retrieval.** Faithfulness/groundedness (is
   every claim supported by the retrieved text?), answer correctness vs.
   the reference, and citation accuracy (do cited sources actually contain
   the claim?). Human review on a sample beats trusting an LLM judge alone;
   if you use a judge, validate it against human labels first.
4. **Classify every failure.** Retrieval miss, retrieval noise (right chunk
   buried), generation ignored context, generation hallucinated beyond
   context, stale/wrong source document, question out of scope. Count by
   category — the biggest bucket is your next fix.
5. **Tune one knob at a time.** Chunk size/overlap, embedding model,
   hybrid (BM25 + vector) search, reranker, top-k, prompt. Re-run the full
   eval set each time and record config + scores together.
6. **Watch the trade-offs.** Larger top-k raises recall but adds noise and
   cost; bigger chunks preserve context but dilute embeddings. Report
   latency and token cost per query alongside quality.
7. **Test the edges.** Empty results, contradictory sources, very long
   documents, tables/code in sources, non-English queries if users write
   them, and prompt injection inside retrieved documents (the corpus is
   untrusted input).
8. **Guard against eval-set overfitting.** Keep a held-out slice you rarely
   look at; refresh questions periodically from real usage; never tune
   prompts against individual eval answers verbatim.
9. **Gate releases on the eval.** A config change ships only if retrieval
   and generation metrics hold or improve on the frozen set; record the
   run with the release.

## Checklist

- [ ] Frozen, versioned eval set with reference answers + supporting passages
- [ ] Unanswerable/out-of-scope questions included
- [ ] Retrieval metrics (recall@k etc.) measured separately
- [ ] Faithfulness, correctness, and citation accuracy measured
- [ ] LLM judge (if used) validated against human labels
- [ ] Failures classified and counted by category
- [ ] One variable changed per experiment; config + scores recorded
- [ ] Latency and per-query cost reported with quality
- [ ] Injection/contradiction/empty-result edges tested

## Anti-patterns

- **Vibes-based evaluation** — trying three questions in a demo and
  declaring it works.
- **Only end-to-end scores** — a single "answer quality" number cannot tell
  you whether to fix chunking or the prompt.
- **Evaluating on questions generated from the chunks** — synthetic
  questions that mirror chunk wording inflate retrieval scores; mix in
  real user phrasing.
- **Raising top-k to hide bad retrieval** — more noise, more cost, same
  root cause.
- **No "I don't know" path** — a system forced to answer will hallucinate
  confidently on out-of-scope questions.

## Verification

- Re-running the eval on the same config reproduces scores within judge/
  sampling noise (temperature pinned where possible).
- Spot-check 10 answers manually: claims traced to cited passages.
- The eval report names the config, dataset version, and date — a score
  without those is not comparable to anything.

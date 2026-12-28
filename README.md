<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:000000,100:1a1a1a&height=180&section=header&text=ai-agent-skills&fontSize=48&fontColor=ffffff&animation=fadeIn" alt="ai-agent-skills" width="100%" />

<a href="https://readme-typing-svg.demolab.com">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=18&pause=1000&color=D4D4D4&center=true&vCenter=true&width=700&lines=14+production-grade+Agent+Skills;SKILL.md+packs+for+AI+coding+agents;List%2C+validate%2C+and+install+with+one+CLI;Stdlib-only+Python+%E2%80%94+no+dependencies" alt="14 production-grade Agent Skills for AI coding agents" />
</a>

<br/>

<img src="https://img.shields.io/badge/Python-3.11%2B-000000?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+" />
<img src="https://img.shields.io/badge/License-MIT-1a1a1a?style=for-the-badge" alt="MIT License" />
<img src="https://img.shields.io/badge/Skills-14-333333?style=for-the-badge" alt="14 skills" />
<img src="https://img.shields.io/badge/Dependencies-Stdlib%20only-000000?style=for-the-badge" alt="Dependencies: standard library only" />
<img src="https://img.shields.io/badge/Status-Early%20development-333333?style=for-the-badge" alt="Status: early development" />

</div>

---

## Overview

**ai-agent-skills** is a pack of 14 production-grade **Agent Skills** for AI
coding agents, plus a small standard-library-only Python CLI to list,
inspect, validate, and install them.

An Agent Skill is a folder containing a `SKILL.md` file: YAML frontmatter
(`name` + `description`, where the description states *when to use* the
skill so an agent can decide to load it) followed by Markdown instructions.
This repository uses that generic `SKILL.md` format, so the skills work with
any coding agent that supports Agent Skills — check your tool's
documentation for the directory it loads skills from (`.agents/skills/` is a
common convention and is this CLI's default install target).

Every skill here follows the same structure — **When to use**, **Workflow**
(numbered steps), **Checklist**, **Anti-patterns**, **Verification** — and is
written to be genuinely usable, not filler: concrete steps, failure modes,
and a way to prove the work is done. The pack is in **early development**;
the skills and CLI work and are covered by tests, and no adoption or quality
claims beyond that are made.

## The skills

| Skill | What it covers |
|---|---|
| [`code-review`](skills/code-review/SKILL.md) | Review a diff/PR for correctness, security, and maintainability, findings ranked with evidence |
| [`systematic-debugging`](skills/systematic-debugging/SKILL.md) | Reproduce first, one hypothesis at a time, fix the root cause |
| [`test-driven-development`](skills/test-driven-development/SKILL.md) | Red-green-refactor loop with tests that actually prove behavior |
| [`refactoring-safely`](skills/refactoring-safely/SKILL.md) | Restructure working code without changing behavior |
| [`security-review`](skills/security-review/SKILL.md) | Injection, authz/IDOR, secrets, SSRF, deserialization — as exploit scenarios |
| [`api-design`](skills/api-design/SKILL.md) | Resources, error shapes, pagination, idempotency, versioning |
| [`database-migrations`](skills/database-migrations/SKILL.md) | Expand/migrate/contract, batched backfills, locking, rollback |
| [`ml-experiment-tracking`](skills/ml-experiment-tracking/SKILL.md) | Reproducible runs: versioned data/code, baselines, honest metrics |
| [`computer-vision-pipeline`](skills/computer-vision-pipeline/SKILL.md) | Data checks, leakage-safe splits, augmentation, train/serve parity |
| [`rag-evaluation`](skills/rag-evaluation/SKILL.md) | Retrieval and generation measured separately, failure taxonomy |
| [`documentation-writing`](skills/documentation-writing/SKILL.md) | Docs a newcomer can follow, with examples that are actually run |
| [`git-workflow`](skills/git-workflow/SKILL.md) | Atomic commits, branch hygiene, conflicts, safe recovery |
| [`performance-profiling`](skills/performance-profiling/SKILL.md) | Measure first, fix the hot path, prove it with before/after numbers |
| [`prompt-engineering`](skills/prompt-engineering/SKILL.md) | Prompts as code: eval sets, structured output, injection awareness |

## Quickstart

From a local checkout of this repository:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
```

List the bundled skills:

```bash
python -m ai_agent_skills list
```

Validate every bundled skill (frontmatter, name/directory match, required
sections):

```bash
python -m ai_agent_skills validate
```

Real output:

```text
OK    api-design
OK    code-review
OK    computer-vision-pipeline
OK    database-migrations
OK    documentation-writing
OK    git-workflow
OK    ml-experiment-tracking
OK    performance-profiling
OK    prompt-engineering
OK    rag-evaluation
OK    refactoring-safely
OK    security-review
OK    systematic-debugging
OK    test-driven-development

14/14 skill(s) valid
```

Install selected skills into your project's `.agents/skills/` directory:

```bash
python -m ai_agent_skills install code-review systematic-debugging
# or everything:
python -m ai_agent_skills install --all
```

Installing refuses to overwrite skills that already exist (all-or-nothing:
if any selected skill conflicts, nothing is copied). Re-run with `--force`
to overwrite deliberately, and `--target DIR` to install somewhere else.

No install step is strictly required — without `pip install`, run the CLI
from the repository root with `PYTHONPATH=src python -m ai_agent_skills list`,
or copy skill folders manually:

```bash
mkdir -p .agents/skills
cp -r /path/to/ai-agent-skills/skills/code-review .agents/skills/
```

## CLI reference

| Command | What it does |
|---|---|
| `ai-agent-skills list` | List bundled skills with their descriptions |
| `ai-agent-skills show <name>` | Print one skill's full `SKILL.md` |
| `ai-agent-skills validate [name ...]` | Validate named skills, or all of them |
| `ai-agent-skills install <name ...>` | Copy skills into `.agents/skills/` |
| `ai-agent-skills install --all` | Install every bundled skill |
| `ai-agent-skills --skills-dir DIR <command>` | Operate on a different skills directory |

`install` also accepts `--target DIR` and `--force`. The skills directory
can also be set with the `AI_AGENT_SKILLS_DIR` environment variable. The
console script `ai-agent-skills` and `python -m ai_agent_skills` are
equivalent. Exit codes: `0` success, `1` validation failure / unknown skill
/ install conflict.

> Note: the CLI finds the bundled `skills/` folder from a repository
> checkout (editable install or `PYTHONPATH=src`). It is not packaged as a
> standalone PyPI distribution; for other layouts, point `--skills-dir` at
> a `skills/` folder or copy skill folders manually as shown above.

## What validation checks

- `SKILL.md` exists in the skill directory
- YAML frontmatter is present and terminated
- `name` is non-empty, kebab-case, ≤ 64 characters, and matches the
  directory name
- `description` is non-empty and ≤ 1024 characters
- The body contains `## When to use`, `## Workflow`, `## Checklist`,
  `## Anti-patterns`, and `## Verification` sections

The frontmatter parser is intentionally minimal (flat `key: value` pairs,
quoted scalars, `>`/`|` block scalars) so the package needs **zero runtime
dependencies** — no PyYAML.

## Repository layout

```text
skills/<name>/SKILL.md      the 14 skills (the actual product)
src/ai_agent_skills/        CLI + discovery/validation/install logic
tests/                      pytest suite (offline, no network)
.github/workflows/ci.yml    CI: Python 3.11 + 3.12, validate + pytest
```

## Development

```bash
pip install -e ".[test]"
python -m pytest -q
python -m ai_agent_skills validate
```

The test suite covers the frontmatter parser, validation pass/fail cases,
install copy + duplicate detection + `--force`, list/show/validate CLI
behavior, and a guarantee that every bundled skill validates and states
when to use it.

## Author

**Osameh Zabihizadeh** — Software Engineer at Vision Vanguard, based in
Qeshm, Iran. Working on AI/machine learning, computer vision, and LLM-based
agents.

- GitHub: [github.com/OsamehCode](https://github.com/OsamehCode)
- LinkedIn: [linkedin.com/in/osameh-zabihizadeh](https://www.linkedin.com/in/osameh-zabihizadeh)

## License

MIT — see [LICENSE](LICENSE).

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:000000,100:1a1a1a&height=120&section=footer" alt="" width="100%" />

</div>

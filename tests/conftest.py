"""Shared fixtures: a factory for synthetic skill directories."""

from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
BUNDLED_SKILLS = REPO_ROOT / "skills"

VALID_BODY = """# Demo

## When to use

When testing.

## Workflow

1. Do the thing.

## Checklist

- [ ] Done

## Anti-patterns

- Skipping tests.

## Verification

Run the tests.
"""


def write_skill(
    root: Path,
    name: str = "demo-skill",
    *,
    frontmatter: str | None = None,
    body: str = VALID_BODY,
) -> Path:
    """Create ``root/<name>/SKILL.md`` and return the skill directory."""
    skill_dir = root / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    if frontmatter is None:
        frontmatter = (
            f"name: {name}\n"
            "description: A demo skill. Use when testing the validator."
        )
    text = f"---\n{frontmatter}\n---\n\n{body}" if frontmatter else body
    (skill_dir / "SKILL.md").write_text(text, encoding="utf-8")
    return skill_dir


@pytest.fixture()
def skills_root(tmp_path: Path) -> Path:
    """A temp skills/ directory containing two valid skills."""
    root = tmp_path / "skills"
    write_skill(root, "alpha-skill")
    write_skill(root, "beta-skill")
    return root

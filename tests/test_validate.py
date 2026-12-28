"""Validation tests, including that every bundled skill is valid."""

from __future__ import annotations

from pathlib import Path

from ai_agent_skills import discover_skills, validate_skill, validate_skills
from conftest import BUNDLED_SKILLS, VALID_BODY, write_skill

EXPECTED_SKILLS = {
    "api-design",
    "code-review",
    "computer-vision-pipeline",
    "database-migrations",
    "documentation-writing",
    "git-workflow",
    "ml-experiment-tracking",
    "performance-profiling",
    "prompt-engineering",
    "rag-evaluation",
    "refactoring-safely",
    "security-review",
    "systematic-debugging",
    "test-driven-development",
}


def test_valid_skill_passes(tmp_path: Path) -> None:
    skill_dir = write_skill(tmp_path)
    result = validate_skill(skill_dir)
    assert result.ok, result.errors


def test_missing_skill_file_fails(tmp_path: Path) -> None:
    empty = tmp_path / "empty-skill"
    empty.mkdir()
    result = validate_skill(empty)
    assert not result.ok
    assert any("SKILL.md" in error for error in result.errors)


def test_missing_frontmatter_fails(tmp_path: Path) -> None:
    skill_dir = write_skill(tmp_path, frontmatter="")
    result = validate_skill(skill_dir)
    assert not result.ok
    assert any("frontmatter" in error for error in result.errors)


def test_name_mismatch_with_directory_fails(tmp_path: Path) -> None:
    skill_dir = write_skill(
        tmp_path,
        "demo-skill",
        frontmatter="name: other-name\ndescription: Use when testing.",
    )
    result = validate_skill(skill_dir)
    assert not result.ok
    assert any("does not match directory" in error for error in result.errors)


def test_non_kebab_case_name_fails(tmp_path: Path) -> None:
    skill_dir = write_skill(
        tmp_path,
        "Demo_Skill",
        frontmatter="name: Demo_Skill\ndescription: Use when testing.",
    )
    result = validate_skill(skill_dir)
    assert not result.ok
    assert any("kebab-case" in error for error in result.errors)


def test_empty_description_fails(tmp_path: Path) -> None:
    skill_dir = write_skill(
        tmp_path, frontmatter="name: demo-skill\ndescription:"
    )
    result = validate_skill(skill_dir)
    assert not result.ok
    assert any("description" in error for error in result.errors)


def test_missing_required_section_fails(tmp_path: Path) -> None:
    body = VALID_BODY.replace("## Verification", "## Wrap-up")
    skill_dir = write_skill(tmp_path, body=body)
    result = validate_skill(skill_dir)
    assert not result.ok
    assert any("Verification" in error for error in result.errors)


def test_all_bundled_skills_present_and_valid() -> None:
    skills = discover_skills(BUNDLED_SKILLS)
    assert {skill.path.name for skill in skills} == EXPECTED_SKILLS
    assert len(skills) >= 12
    results = validate_skills(skills_dir=BUNDLED_SKILLS)
    failures = {r.name: r.errors for r in results if not r.ok}
    assert failures == {}


def test_every_bundled_skill_has_a_when_to_use_description() -> None:
    for skill in discover_skills(BUNDLED_SKILLS):
        assert skill.description, skill.name
        assert "use when" in skill.description.lower(), skill.name

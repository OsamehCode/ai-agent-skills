"""Frontmatter parser tests."""

from __future__ import annotations

from ai_agent_skills import parse_frontmatter


def test_parses_name_and_description() -> None:
    frontmatter, body = parse_frontmatter(
        "---\nname: code-review\ndescription: Review code. Use when merging.\n---\n\n# Hi\n"
    )
    assert frontmatter == {
        "name": "code-review",
        "description": "Review code. Use when merging.",
    }
    assert "# Hi" in body


def test_no_frontmatter_returns_empty_and_original_text() -> None:
    text = "# Just a heading\n\nNo frontmatter here.\n"
    frontmatter, body = parse_frontmatter(text)
    assert frontmatter == {}
    assert body == text


def test_unterminated_frontmatter_is_not_frontmatter() -> None:
    frontmatter, _ = parse_frontmatter("---\nname: x\ndescription: y\n")
    assert frontmatter == {}


def test_quoted_values_are_unquoted() -> None:
    frontmatter, _ = parse_frontmatter(
        "---\nname: \"quoted-skill\"\ndescription: 'Single quoted.'\n---\nbody\n"
    )
    assert frontmatter["name"] == "quoted-skill"
    assert frontmatter["description"] == "Single quoted."


def test_block_scalar_description_is_folded() -> None:
    frontmatter, _ = parse_frontmatter(
        "---\nname: folded\ndescription: >\n  First part\n  second part.\n---\nbody\n"
    )
    assert frontmatter["description"] == "First part second part."


def test_value_containing_colon_is_kept() -> None:
    frontmatter, _ = parse_frontmatter(
        "---\nname: x\ndescription: Use when: reviewing code.\n---\nbody\n"
    )
    assert frontmatter["description"] == "Use when: reviewing code."

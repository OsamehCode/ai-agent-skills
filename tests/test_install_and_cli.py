"""Install, list/show, and CLI behavior tests (no network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_agent_skills import SkillError, discover_skills, get_skill, install_skills
from ai_agent_skills.cli import main
from conftest import BUNDLED_SKILLS


def test_discover_and_get_skill(skills_root: Path) -> None:
    skills = discover_skills(skills_root)
    assert [skill.path.name for skill in skills] == ["alpha-skill", "beta-skill"]
    assert get_skill("alpha-skill", skills_root).description
    with pytest.raises(SkillError, match="unknown skill"):
        get_skill("nope", skills_root)


def test_missing_skills_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(SkillError, match="not found"):
        discover_skills(tmp_path / "absent")


def test_install_copies_skill_into_target(skills_root: Path, tmp_path: Path) -> None:
    target = tmp_path / ".agents" / "skills"
    installed = install_skills(["alpha-skill"], target, skills_dir=skills_root)
    assert installed == [target / "alpha-skill"]
    copied = (target / "alpha-skill" / "SKILL.md").read_text(encoding="utf-8")
    assert "name: alpha-skill" in copied


def test_install_duplicate_is_refused_and_nothing_copied(
    skills_root: Path, tmp_path: Path
) -> None:
    target = tmp_path / ".agents" / "skills"
    install_skills(["alpha-skill"], target, skills_dir=skills_root)
    with pytest.raises(SkillError, match="already installed"):
        install_skills(
            ["alpha-skill", "beta-skill"], target, skills_dir=skills_root
        )
    # All-or-nothing: beta was not copied by the refused install.
    assert not (target / "beta-skill").exists()


def test_install_force_overwrites(skills_root: Path, tmp_path: Path) -> None:
    target = tmp_path / ".agents" / "skills"
    install_skills(["alpha-skill"], target, skills_dir=skills_root)
    marker = target / "alpha-skill" / "SKILL.md"
    marker.write_text("stale", encoding="utf-8")
    install_skills(["alpha-skill"], target, skills_dir=skills_root, force=True)
    assert "name: alpha-skill" in marker.read_text(encoding="utf-8")


def test_install_requires_a_selection(skills_root: Path, tmp_path: Path) -> None:
    with pytest.raises(SkillError, match="no skills selected"):
        install_skills([], tmp_path / "out", skills_dir=skills_root)


def test_cli_list_and_show(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--skills-dir", str(BUNDLED_SKILLS), "list"]) == 0
    out = capsys.readouterr().out
    assert "code-review" in out
    assert "14 skill(s)" in out

    assert main(["--skills-dir", str(BUNDLED_SKILLS), "show", "git-workflow"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("---\nname: git-workflow")


def test_cli_show_unknown_skill_fails(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--skills-dir", str(BUNDLED_SKILLS), "show", "nope"]) == 1
    assert "unknown skill" in capsys.readouterr().err


def test_cli_validate_bundled_skills(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--skills-dir", str(BUNDLED_SKILLS), "validate"]) == 0
    assert "14/14 skill(s) valid" in capsys.readouterr().out


def test_cli_install_all_then_duplicate_then_force(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    target = tmp_path / ".agents" / "skills"
    base = ["--skills-dir", str(BUNDLED_SKILLS), "install"]
    assert main([*base, "--all", "--target", str(target)]) == 0
    assert len(list(target.iterdir())) == 14
    capsys.readouterr()

    assert main([*base, "--all", "--target", str(target)]) == 1
    assert "already installed" in capsys.readouterr().err

    assert main([*base, "code-review", "--target", str(target), "--force"]) == 0
    assert "installed" in capsys.readouterr().out

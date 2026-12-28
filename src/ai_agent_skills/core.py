"""Core logic for discovering, validating, and installing Agent Skills.

A *skill* is a directory containing a ``SKILL.md`` file whose YAML
frontmatter declares at least ``name`` and ``description``.  This module is
standard-library only: the frontmatter parser intentionally understands just
the small subset of YAML that skill files use (``key: value`` pairs, quoted
scalars, and ``>`` / ``|`` block scalars), so the package needs no PyYAML
dependency.
"""

from __future__ import annotations

import os
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

#: Environment variable that overrides where bundled skills are looked up.
SKILLS_DIR_ENV = "AI_AGENT_SKILLS_DIR"

#: Headings every skill in this pack must contain (matched case-insensitively
#: against ``##`` headings in the Markdown body).
REQUIRED_SECTIONS: tuple[str, ...] = (
    "When to use",
    "Workflow",
    "Checklist",
    "Anti-patterns",
    "Verification",
)

_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)

MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024


class SkillError(Exception):
    """Raised for user-facing errors such as an unknown skill name."""


@dataclass(frozen=True)
class Skill:
    """A single discovered skill directory."""

    name: str
    description: str
    path: Path  # directory containing SKILL.md

    @property
    def skill_file(self) -> Path:
        """Path to this skill's ``SKILL.md`` file."""
        return self.path / "SKILL.md"


@dataclass
class ValidationResult:
    """Outcome of validating one skill directory."""

    name: str
    path: Path
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True when the skill passed every check."""
        return not self.errors


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Split Markdown *text* into ``(frontmatter, body)``.

    The frontmatter must start on the first line with ``---`` and end with a
    second ``---`` line.  Returns ``({}, text)`` when there is no complete
    frontmatter block.  Only flat ``key: value`` pairs are understood;
    values may be single/double quoted or use a ``>``/``|`` block scalar
    whose indented continuation lines are folded with spaces.
    """
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, text

    frontmatter: dict[str, str] = {}
    i = 1
    while i < end:
        line = lines[i]
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line or line[0] in " \t":
            continue  # not a top-level key; minimal parser skips it
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if value in (">", "|", ">-", "|-", ">+", "|+"):
            parts: list[str] = []
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                if lines[i].strip():
                    parts.append(lines[i].strip())
                i += 1
            value = " ".join(parts)
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key:
            frontmatter[key] = value

    body = "\n".join(lines[end + 1 :])
    return frontmatter, body


def default_skills_dir() -> Path:
    """Locate the bundled ``skills/`` directory.

    Search order: the ``AI_AGENT_SKILLS_DIR`` environment variable, a
    ``skills/`` directory under the current working directory, then the
    ``skills/`` directory at the root of this repository checkout (found by
    walking up from this file, which works for editable installs).
    """
    env = os.environ.get(SKILLS_DIR_ENV)
    if env:
        return Path(env).expanduser()
    cwd_candidate = Path.cwd() / "skills"
    if cwd_candidate.is_dir():
        return cwd_candidate
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "skills"
        if candidate.is_dir():
            return candidate
    return cwd_candidate  # let the caller report it as missing


def discover_skills(skills_dir: Path | None = None) -> list[Skill]:
    """Return every skill under *skills_dir*, sorted by directory name.

    A directory counts as a skill when it contains a ``SKILL.md`` file.
    Skills whose frontmatter is missing or malformed are still returned
    (with empty fields) so that ``validate`` can report on them; use
    :func:`validate_skill` to check them properly.
    """
    root = skills_dir if skills_dir is not None else default_skills_dir()
    if not root.is_dir():
        raise SkillError(
            f"skills directory not found: {root} "
            f"(pass --skills-dir or set {SKILLS_DIR_ENV})"
        )
    skills: list[Skill] = []
    for child in sorted(root.iterdir(), key=lambda p: p.name):
        skill_file = child / "SKILL.md"
        if child.is_dir() and skill_file.is_file():
            frontmatter, _ = parse_frontmatter(
                skill_file.read_text(encoding="utf-8", errors="replace")
            )
            skills.append(
                Skill(
                    name=frontmatter.get("name", "").strip() or child.name,
                    description=frontmatter.get("description", "").strip(),
                    path=child,
                )
            )
    return skills


def get_skill(name: str, skills_dir: Path | None = None) -> Skill:
    """Return the skill called *name*, raising :class:`SkillError` if absent."""
    for skill in discover_skills(skills_dir):
        if skill.path.name == name or skill.name == name:
            return skill
    available = ", ".join(s.path.name for s in discover_skills(skills_dir)) or "none"
    raise SkillError(f"unknown skill: {name!r} (available: {available})")


def validate_skill(skill_dir: Path) -> ValidationResult:
    """Validate one skill directory and return all problems found.

    Checks: ``SKILL.md`` exists; frontmatter is present; ``name`` is
    non-empty, kebab-case, at most 64 characters, and matches the directory
    name; ``description`` is non-empty and at most 1024 characters; and the
    body contains every heading in :data:`REQUIRED_SECTIONS`.
    """
    result = ValidationResult(name=skill_dir.name, path=skill_dir)
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        result.errors.append("missing SKILL.md")
        return result

    text = skill_file.read_text(encoding="utf-8", errors="replace")
    frontmatter, body = parse_frontmatter(text)
    if not frontmatter:
        result.errors.append("missing or unterminated YAML frontmatter")
        return result

    name = frontmatter.get("name", "").strip()
    if not name:
        result.errors.append("frontmatter 'name' is missing or empty")
    else:
        if name != skill_dir.name:
            result.errors.append(
                f"frontmatter name {name!r} does not match directory {skill_dir.name!r}"
            )
        if not _NAME_RE.match(name):
            result.errors.append(f"name {name!r} is not kebab-case (a-z, 0-9, hyphens)")
        if len(name) > MAX_NAME_LENGTH:
            result.errors.append(f"name is longer than {MAX_NAME_LENGTH} characters")

    description = frontmatter.get("description", "").strip()
    if not description:
        result.errors.append("frontmatter 'description' is missing or empty")
    elif len(description) > MAX_DESCRIPTION_LENGTH:
        result.errors.append(
            f"description is longer than {MAX_DESCRIPTION_LENGTH} characters"
        )

    headings = {h.strip().lower() for h in _HEADING_RE.findall(body)}
    for section in REQUIRED_SECTIONS:
        if section.lower() not in headings:
            result.errors.append(f"missing required section: ## {section}")
    return result


def validate_skills(
    names: list[str] | None = None, skills_dir: Path | None = None
) -> list[ValidationResult]:
    """Validate the named skills, or every bundled skill when *names* is empty."""
    if names:
        targets = [get_skill(name, skills_dir).path for name in names]
    else:
        targets = [skill.path for skill in discover_skills(skills_dir)]
    return [validate_skill(path) for path in targets]


def install_skills(
    names: list[str],
    target_dir: Path,
    *,
    skills_dir: Path | None = None,
    force: bool = False,
) -> list[Path]:
    """Copy the named skills into *target_dir*; return installed paths.

    The whole skill directory is copied, so any future ``references/`` or
    ``scripts/`` files travel with the ``SKILL.md``.  If any destination
    already exists and *force* is false, nothing is copied and a
    :class:`SkillError` lists every conflict — installs are all-or-nothing
    so a half-updated skills folder is never left behind.
    """
    if not names:
        raise SkillError("no skills selected (name at least one skill or use --all)")
    selected = [get_skill(name, skills_dir) for name in names]

    destinations = [target_dir / skill.path.name for skill in selected]
    conflicts = [dest for dest in destinations if dest.exists()]
    if conflicts and not force:
        listing = ", ".join(str(c) for c in conflicts)
        raise SkillError(
            f"already installed: {listing} (re-run with --force to overwrite)"
        )

    target_dir.mkdir(parents=True, exist_ok=True)
    installed: list[Path] = []
    for skill, dest in zip(selected, destinations, strict=True):
        if dest.exists():
            if dest.is_dir():
                shutil.rmtree(dest)
            else:
                dest.unlink()
        shutil.copytree(skill.path, dest)
        installed.append(dest)
    return installed

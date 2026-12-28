"""ai-agent-skills: a pack of Agent Skills plus a small installer/validator."""

from .core import (
    REQUIRED_SECTIONS,
    Skill,
    SkillError,
    ValidationResult,
    discover_skills,
    get_skill,
    install_skills,
    parse_frontmatter,
    validate_skill,
    validate_skills,
)

__version__ = "0.1.0"

__all__ = [
    "REQUIRED_SECTIONS",
    "Skill",
    "SkillError",
    "ValidationResult",
    "__version__",
    "discover_skills",
    "get_skill",
    "install_skills",
    "parse_frontmatter",
    "validate_skill",
    "validate_skills",
]

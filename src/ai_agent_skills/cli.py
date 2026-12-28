"""Command-line interface for ai-agent-skills.

Commands: ``list``, ``show``, ``validate``, and ``install``.  Run
``python -m ai_agent_skills --help`` for the full reference.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import (
    SkillError,
    discover_skills,
    get_skill,
    install_skills,
    validate_skills,
)

DEFAULT_TARGET = Path(".agents") / "skills"


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="ai-agent-skills",
        description="List, inspect, validate, and install Agent Skills (SKILL.md packs).",
    )
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=None,
        help="directory containing skill folders (default: bundled skills/)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list bundled skills with their descriptions")

    show = sub.add_parser("show", help="print one skill's SKILL.md")
    show.add_argument("name", help="skill name, e.g. code-review")

    validate = sub.add_parser(
        "validate", help="validate skills (all of them when no name is given)"
    )
    validate.add_argument("names", nargs="*", help="skill names to validate")

    install = sub.add_parser(
        "install", help="copy skills into a target .agents/skills directory"
    )
    install.add_argument("names", nargs="*", help="skill names to install")
    install.add_argument(
        "--all", action="store_true", help="install every bundled skill"
    )
    install.add_argument(
        "--target",
        type=Path,
        default=DEFAULT_TARGET,
        help=f"install destination (default: {DEFAULT_TARGET})",
    )
    install.add_argument(
        "--force",
        action="store_true",
        help="overwrite skills that are already installed",
    )
    return parser


def _cmd_list(skills_dir: Path | None) -> int:
    skills = discover_skills(skills_dir)
    if not skills:
        print("no skills found")
        return 0
    width = max(len(s.path.name) for s in skills)
    for skill in skills:
        print(f"{skill.path.name:<{width}}  {skill.description}")
    print(f"\n{len(skills)} skill(s)")
    return 0


def _cmd_show(name: str, skills_dir: Path | None) -> int:
    skill = get_skill(name, skills_dir)
    print(skill.skill_file.read_text(encoding="utf-8"), end="")
    return 0


def _cmd_validate(names: list[str], skills_dir: Path | None) -> int:
    results = validate_skills(names or None, skills_dir)
    failed = 0
    for result in results:
        if result.ok:
            print(f"OK    {result.name}")
        else:
            failed += 1
            print(f"FAIL  {result.name}")
            for error in result.errors:
                print(f"      - {error}")
    print(f"\n{len(results) - failed}/{len(results)} skill(s) valid")
    return 1 if failed else 0


def _cmd_install(args: argparse.Namespace) -> int:
    names = list(args.names)
    if args.all:
        names = [s.path.name for s in discover_skills(args.skills_dir)]
    installed = install_skills(
        names, args.target, skills_dir=args.skills_dir, force=args.force
    )
    for dest in installed:
        print(f"installed {dest}")
    print(f"\n{len(installed)} skill(s) installed into {args.target}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns a process exit code."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "list":
            return _cmd_list(args.skills_dir)
        if args.command == "show":
            return _cmd_show(args.name, args.skills_dir)
        if args.command == "validate":
            return _cmd_validate(args.names, args.skills_dir)
        if args.command == "install":
            return _cmd_install(args)
    except SkillError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 2  # pragma: no cover - argparse enforces the command set


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

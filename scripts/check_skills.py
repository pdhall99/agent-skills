#!/usr/bin/env python3
"""Check skill frontmatter, local Markdown links and the instructions' length.

The frontmatter checks follow the Agent Skills specification
(https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx).
The link checks cover every tracked Markdown file in the repository.
The instructions must fit the smallest instruction setting they are pasted into.

Exit with status 1 and print one line per problem if any check fails.
"""

from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml

MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024
MAX_COMPATIBILITY_LENGTH = 500
INSTRUCTIONS = Path("instructions/AGENTS.md")
# ChatGPT's custom instructions on paid plans, the smallest of the settings.
MAX_INSTRUCTIONS_LENGTH = 5000
ALLOWED_FIELDS = frozenset(
    {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
)
NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

FENCE_PATTERN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN_PATTERN = re.compile(r"(`+).+?\1")
INLINE_LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)")
REFERENCE_DEFINITION_PATTERN = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
SCHEME_PATTERN = re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*:")
HEADING_PATTERN = re.compile(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$")


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML loader that rejects duplicate mapping keys."""


def _construct_unique_mapping(
    loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False
) -> dict[Any, Any]:
    keys = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in keys:
            raise yaml.constructor.ConstructorError(
                None, None, f"duplicate key {key!r}", key_node.start_mark
            )
        keys.add(key)
    return loader.construct_mapping(node, deep=deep)


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


def check_skill(skill_dir: Path) -> list[str]:
    """Return the frontmatter problems in one skill directory."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{skill_dir}: missing SKILL.md"]

    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?\n)---\n", text, re.DOTALL)
    if match is None:
        return [f"{skill_md}: must start with YAML frontmatter between --- lines"]
    try:
        frontmatter = yaml.load(match.group(1), Loader=UniqueKeyLoader)
    except yaml.YAMLError as exc:
        problem = " ".join(str(exc).split())
        return [f"{skill_md}: invalid YAML frontmatter: {problem}"]
    if not isinstance(frontmatter, dict):
        return [f"{skill_md}: frontmatter must be a YAML mapping"]

    problems = [
        f"{skill_md}: unknown frontmatter field {key!r}"
        for key in sorted(map(str, frontmatter.keys() - ALLOWED_FIELDS))
    ]

    name = frontmatter.get("name")
    if not isinstance(name, str) or not name:
        problems.append(f"{skill_md}: 'name' must be a non-empty string")
    else:
        if len(name) > MAX_NAME_LENGTH:
            problems.append(
                f"{skill_md}: 'name' must be at most {MAX_NAME_LENGTH} characters"
            )
        if NAME_PATTERN.fullmatch(name) is None:
            problems.append(
                f"{skill_md}: 'name' must be lower-case letters, digits and single"
                " hyphens, not starting or ending with a hyphen"
            )
        if name != skill_dir.name:
            problems.append(
                f"{skill_md}: 'name' {name!r} must match the directory name"
                f" {skill_dir.name!r}"
            )

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        problems.append(f"{skill_md}: 'description' must be a non-empty string")
    elif len(description) > MAX_DESCRIPTION_LENGTH:
        problems.append(
            f"{skill_md}: 'description' must be at most {MAX_DESCRIPTION_LENGTH}"
            f" characters, got {len(description)}"
        )

    if "compatibility" in frontmatter:
        compatibility = frontmatter["compatibility"]
        if not isinstance(compatibility, str) or not compatibility:
            problems.append(f"{skill_md}: 'compatibility' must be a non-empty string")
        elif len(compatibility) > MAX_COMPATIBILITY_LENGTH:
            problems.append(
                f"{skill_md}: 'compatibility' must be at most"
                f" {MAX_COMPATIBILITY_LENGTH} characters, got {len(compatibility)}"
            )

    for field in ("license", "allowed-tools"):
        if field in frontmatter and not isinstance(frontmatter[field], str):
            problems.append(f"{skill_md}: {field!r} must be a string")

    if "metadata" in frontmatter:
        metadata = frontmatter["metadata"]
        if not isinstance(metadata, dict) or not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in metadata.items()
        ):
            problems.append(
                f"{skill_md}: 'metadata' must map string keys to string values"
                " (quote values such as \"1.0\")"
            )

    return problems


def prose_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield numbered lines outside fenced code blocks, without code spans."""
    fence: str | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE_PATTERN.match(line)
        if fence is None:
            if match:
                fence = match.group(1)
                continue
            yield number, CODE_SPAN_PATTERN.sub("", line)
        elif match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(
            fence
        ):
            fence = None


def heading_anchors(text: str) -> set[str]:
    """Return the anchors GitHub generates for a Markdown file's headings."""
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in prose_lines(text):
        match = HEADING_PATTERN.match(line)
        if match is None:
            continue
        heading = re.sub(r"[*_`]|<[^>]+>", "", match.group(1))
        heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        slug = "".join(
            character
            for character in heading.lower()
            if character in "-_ " or unicodedata.category(character)[0] in "LN"
        ).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def link_targets(text: str) -> Iterator[tuple[int, str]]:
    """Yield the line number and target of each link in Markdown text."""
    for number, line in prose_lines(text):
        for match in INLINE_LINK_PATTERN.finditer(line):
            yield number, match.group(1)
        definition = REFERENCE_DEFINITION_PATTERN.match(line)
        if definition:
            yield number, definition.group(1)


def check_links(root: Path, tracked: set[str]) -> list[str]:
    """Return the broken local links in the tracked Markdown files."""
    tracked_dirs = {
        parent.as_posix() for path in tracked for parent in Path(path).parents
    }
    anchors: dict[str, set[str]] = {}
    problems = []
    for source in sorted(path for path in tracked if path.endswith(".md")):
        text = (root / source).read_text(encoding="utf-8")
        for number, raw_target in link_targets(text):
            target = raw_target.removeprefix("<").removesuffix(">")
            if SCHEME_PATTERN.match(target):
                continue
            path_part, _, fragment = target.partition("#")
            path_part = unquote(path_part.partition("?")[0])
            if path_part.startswith("/"):
                resolved = Path(path_part.lstrip("/"))
            elif path_part:
                resolved = Path(source).parent / path_part
            else:
                resolved = Path(source)
            relative = Path(*_normalise(resolved.parts)).as_posix()
            location = f"{source}:{number}"
            if relative.startswith("../"):
                problems.append(f"{location}: link {target!r} leaves the repository")
                continue
            if relative not in tracked and relative not in tracked_dirs:
                problems.append(f"{location}: link target {target!r} does not exist")
                continue
            if fragment and relative.endswith(".md"):
                if relative not in anchors:
                    anchors[relative] = heading_anchors(
                        (root / relative).read_text(encoding="utf-8")
                    )
                if unquote(fragment).lower() not in anchors[relative]:
                    problems.append(
                        f"{location}: link {target!r} names no heading in {relative}"
                    )
    return problems


def _normalise(parts: tuple[str, ...]) -> list[str]:
    result: list[str] = []
    for part in parts:
        if part in ("", "."):
            continue
        if part == ".." and result and result[-1] != "..":
            result.pop()
        else:
            result.append(part)
    return result or ["."]


def main() -> int:
    """Run all checks from the repository root and report the problems."""
    root = Path(
        subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()
    )
    tracked = set(
        subprocess.run(
            ["git", "ls-files", "-z"],
            capture_output=True,
            check=True,
            cwd=root,
            text=True,
        ).stdout.split("\0")
    ) - {""}

    problems: list[str] = []
    for skill_dir in sorted((root / "skills").iterdir()):
        if skill_dir.is_dir():
            problems.extend(
                problem.replace(f"{root}/", "", 1)
                for problem in check_skill(skill_dir)
            )
    problems.extend(check_links(root, tracked))
    length = len((root / INSTRUCTIONS).read_text(encoding="utf-8"))
    if length > MAX_INSTRUCTIONS_LENGTH:
        problems.append(
            f"{INSTRUCTIONS}: must be at most {MAX_INSTRUCTIONS_LENGTH} characters,"
            f" got {length}"
        )

    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

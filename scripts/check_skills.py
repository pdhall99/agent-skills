"""Check skills, evaluations, Markdown and the instructions' length.

The frontmatter checks follow the Agent Skills specification
(https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx).
Skill checks also cover the conventions in `agent-instruction-linting`: the
description's form, the level-one heading, the specification's recommended
length and the README's list of skills. Evaluation checks cover the structure
of each skill's `evals/eval_queries.json` and `evals/evals.json`.
The link and code block checks cover every tracked Markdown file in the repository.
The instructions must fit the smallest instruction setting they are pasted into.

Print one line per problem, and exit with status 1 if any check fails.
"""

import argparse
import json
import logging
import re
import subprocess
import sys
import unicodedata
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path
from types import TracebackType
from typing import Any, NoReturn
from urllib.parse import unquote

import yaml

__version__ = "0.1.0"

logger = logging.getLogger(__name__)

MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024
MAX_COMPATIBILITY_LENGTH = 500
INSTRUCTIONS = Path("instructions/AGENTS.md")
# ChatGPT's custom instructions on paid plans, the smallest of the settings.
MAX_INSTRUCTIONS_LENGTH = 5000
# The Agent Skills specification recommends keeping SKILL.md under 500 lines.
MAX_SKILL_LINES = 500
DESCRIPTION_TRIGGER = "Use this skill when"
# Shell commands use `shell`, as the instructions require.
OTHER_SHELL_LANGUAGES = frozenset({"bash", "console", "sh", "shell-session", "zsh"})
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
    elif DESCRIPTION_TRIGGER not in description:
        problems.append(f"{skill_md}: 'description' must say {DESCRIPTION_TRIGGER!r}")
    if re.search(r"^description: >-[ \t]*$", match.group(1), re.MULTILINE) is None:
        problems.append(
            f"{skill_md}: 'description' must be a folded scalar with its trailing"
            " newline stripped (>-)"
        )

    body = text[match.end() :].lstrip("\n")
    if not body.startswith("# "):
        problems.append(f"{skill_md}: must start with a level-one heading")
    lines = len(text.splitlines())
    if lines >= MAX_SKILL_LINES:
        problems.append(
            f"{skill_md}: must be under {MAX_SKILL_LINES} lines, got {lines}"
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
                ' (quote values such as "1.0")'
            )

    return problems + check_evals(skill_dir)


def _load_json(path: Path) -> tuple[Any, list[str]]:
    if not path.is_file():
        return None, [f"{path}: missing"]
    try:
        return json.loads(path.read_text(encoding="utf-8")), []
    except json.JSONDecodeError as exc:
        return None, [f"{path}: invalid JSON: {exc}"]


def _non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def check_evals(skill_dir: Path) -> list[str]:
    """Return the problems in one skill's evaluation files."""
    problems: list[str] = []

    path = skill_dir / "evals" / "eval_queries.json"
    queries, load_problems = _load_json(path)
    problems += load_problems
    if queries is not None:
        if not isinstance(queries, list) or not queries:
            problems.append(f"{path}: must be a non-empty list of queries")
        else:
            seen: set[str] = set()
            outcomes: set[bool] = set()
            for index, item in enumerate(queries):
                location = f"{path}: [{index}]"
                if not isinstance(item, dict):
                    problems.append(f"{location}: must be an object")
                    continue
                query = item.get("query")
                if not _non_empty_string(query):
                    problems.append(f"{location}: 'query' must be a non-empty string")
                else:
                    key = " ".join(str(query).lower().split())
                    if key in seen:
                        problems.append(f"{location}: duplicate query {query!r}")
                    seen.add(key)
                trigger = item.get("should_trigger")
                if not isinstance(trigger, bool):
                    problems.append(f"{location}: 'should_trigger' must be a boolean")
                else:
                    outcomes.add(trigger)
            if outcomes != {True, False}:
                problems.append(
                    f"{path}: must include queries that should and should not trigger"
                )

    path = skill_dir / "evals" / "evals.json"
    document, load_problems = _load_json(path)
    problems += load_problems
    if document is not None:
        if not isinstance(document, dict):
            return problems + [f"{path}: must be an object"]
        if document.get("skill_name") != skill_dir.name:
            problems.append(
                f"{path}: 'skill_name' must be {skill_dir.name!r},"
                f" got {document.get('skill_name')!r}"
            )
        cases = document.get("evals")
        if not isinstance(cases, list) or not cases:
            return problems + [f"{path}: 'evals' must be a non-empty list"]
        ids: set[object] = set()
        for index, case in enumerate(cases):
            location = f"{path}: evals[{index}]"
            if not isinstance(case, dict):
                problems.append(f"{location}: must be an object")
                continue
            case_id = case.get("id")
            if not isinstance(case_id, int) or isinstance(case_id, bool):
                problems.append(f"{location}: 'id' must be an integer")
            elif case_id in ids:
                problems.append(f"{location}: duplicate id {case_id}")
            ids.add(case_id)
            for field in ("prompt", "expected_output"):
                if not _non_empty_string(case.get(field)):
                    problems.append(f"{location}: {field!r} must be a non-empty string")
            files = case.get("files", [])
            if not isinstance(files, list) or not all(
                isinstance(file, str) for file in files
            ):
                problems.append(f"{location}: 'files' must be a list of paths")
                continue
            problems += [
                f"{location}: file {file!r} does not exist"
                for file in files
                if not (skill_dir / file).is_file()
            ]
    return problems


def check_readme(root: Path, skill_names: list[str]) -> list[str]:
    """Return the skills that the repository README does not link to."""
    readme = (root / "README.md").read_text(encoding="utf-8")
    return [
        f"README.md: must link to skills/{name}/SKILL.md"
        for name in skill_names
        if f"(skills/{name}/SKILL.md)" not in readme
    ]


def check_code_blocks(root: Path, tracked: set[str]) -> list[str]:
    """Return shell code blocks in tracked Markdown that do not use `shell`."""
    problems = []
    for source in sorted(path for path in tracked if path.endswith(".md")):
        fence: str | None = None
        text = (root / source).read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), start=1):
            match = FENCE_PATTERN.match(line)
            if match is None:
                continue
            marker = match.group(1)
            if fence is None:
                fence = marker
                words = line[match.end() :].split()
                if words and words[0].lower() in OTHER_SHELL_LANGUAGES:
                    problems.append(
                        f"{source}:{number}: use 'shell' rather than {words[0]!r}"
                        " for shell commands"
                    )
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
    return problems


def check_instructions(root: Path) -> list[str]:
    """Return a problem if the instructions are too long to paste into settings."""
    length = len((root / INSTRUCTIONS).read_text(encoding="utf-8"))
    if length > MAX_INSTRUCTIONS_LENGTH:
        return [
            f"{INSTRUCTIONS}: must be at most {MAX_INSTRUCTIONS_LENGTH} characters,"
            f" got {length}"
        ]
    return []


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
        elif (
            match
            and match.group(1)[0] == fence[0]
            and len(match.group(1)) >= len(fence)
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


def run(root: Path) -> list[str]:
    """Return the problems in the repository at `root`, one line each."""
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
    skill_dirs = sorted(path for path in (root / "skills").iterdir() if path.is_dir())
    for skill_dir in skill_dirs:
        problems.extend(
            problem.replace(f"{root}/", "", 1) for problem in check_skill(skill_dir)
        )
    problems.extend(check_readme(root, [path.name for path in skill_dirs]))
    problems.extend(check_links(root, tracked))
    problems.extend(check_code_blocks(root, tracked))
    problems.extend(check_instructions(root))
    logger.info("Checked %d skills and %d tracked files", len(skill_dirs), len(tracked))
    return problems


# --------------------------------------------------------------------------------------
# CLI
@dataclass(frozen=True, slots=True)
class Args:
    """The script's own arguments, named as in `add_arguments()`."""


def add_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the script's own command-line arguments: it has none."""


def run_cli(args: Args) -> None:
    """Check the repository containing the current directory and print the problems."""
    try:
        toplevel = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()
    except subprocess.CalledProcessError as exc:
        raise InputError(
            f"cannot determine the git working-tree root: {exc.stderr.strip() or exc}"
        ) from exc
    root = Path(toplevel)
    logger.info("Checking %s", root)
    problems = run(root)
    for problem in problems:
        print(problem)
    if problems:
        sys.exit(ExitCode.FAILURE)


# --------------------------------------------------------------------------------------
# Boilerplate: usually no need to edit below here.
class InputError(ValueError):
    """Supplied input is invalid."""


class ExitCode(IntEnum):
    OK = 0
    FAILURE = 1
    INPUT_ERROR = 2  # Also argparse's status for invalid arguments
    INTERRUPTED = 130  # Reserved for Ctrl-C; see exit_with()


def build_parser() -> argparse.ArgumentParser:
    """Construct the parser: the standard options, then the script's arguments."""
    parser = argparse.ArgumentParser(
        description=__doc__ or "",
        epilog=(
            "exit codes:\n"
            "  0    success\n"
            "  1    runtime failure\n"
            "  2    invalid input\n"
            "  130  interrupted by user (Ctrl-C)\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    verbosity_group = parser.add_mutually_exclusive_group()
    verbosity_group.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="increase verbosity (-v, -vv; -vvv includes libraries)",
    )
    verbosity_group.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="only show error output",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    add_arguments(parser)
    return parser


@dataclass(frozen=True, slots=True)
class LoggingOptions:
    verbose: int
    quiet: bool


def parse_args(argv: Sequence[str] | None = None) -> tuple[Args, LoggingOptions]:
    """Parse the command line into the script's `Args` and the logging options."""
    values = vars(build_parser().parse_args(argv))
    logging_options = LoggingOptions(
        verbose=values.pop("verbose"), quiet=values.pop("quiet")
    )
    # Every other argument goes to Args, so a mismatch with add_arguments() fails.
    return Args(**values), logging_options


def set_up_logging(*, verbosity: int, quiet: bool = False) -> None:
    """Configure the logging level."""
    if quiet:
        level = logging.ERROR
    else:
        level = {
            0: logging.WARNING,
            1: logging.INFO,
        }.get(verbosity, logging.DEBUG)

    root_level = level if quiet or verbosity >= 3 else logging.WARNING
    logging.basicConfig(
        level=root_level,
        format="%(levelname)s: %(message)s",
        stream=sys.stderr,
        force=True,
    )
    logger.setLevel(level)
    logging.captureWarnings(capture=True)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return its exit status."""
    try:
        args, logging_options = parse_args(argv=argv)
        set_up_logging(verbosity=logging_options.verbose, quiet=logging_options.quiet)
        run_cli(args)
        return ExitCode.OK
    except SystemExit as exc:  # argparse's exits, or sys.exit() in run()
        # Match Python: None is success, an int is the status, anything else is
        # printed and fails.
        if exc.code is None:
            return ExitCode.OK
        if isinstance(exc.code, int):
            return exc.code
        print(exc.code, file=sys.stderr)
        return ExitCode.FAILURE
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        return ExitCode.INTERRUPTED
    except InputError as exc:
        logger.error("%s", exc)
        return ExitCode.INPUT_ERROR
    except OSError as exc:
        logger.error("%s", exc, exc_info=logger.isEnabledFor(logging.DEBUG))
        return ExitCode.FAILURE
    except Exception:
        logger.exception("Fatal error")
        return ExitCode.FAILURE


def _silence_interrupt(
    exc_type: type[BaseException],
    exc: BaseException,
    tb: TracebackType | None,
) -> None:
    """Print uncaught exceptions as usual, except `KeyboardInterrupt`."""
    if not issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc, tb)


def exit_with(code: int) -> NoReturn:
    """Exit the process with the status returned by `main()`.

    For `ExitCode.INTERRUPTED`, exit the way Python does for an uncaught
    `KeyboardInterrupt`: by SIGINT on POSIX and with `STATUS_CONTROL_C_EXIT` on
    Windows. On POSIX, this lets a shell such as bash stop a loop that runs the
    script, which a plain exit code of 130 does not. 130 is reserved for this, so
    `sys.exit(130)` in `run()` is treated as an interruption too.
    """
    if code == ExitCode.INTERRUPTED:
        sys.excepthook = _silence_interrupt
        raise KeyboardInterrupt
    sys.exit(code)


if __name__ == "__main__":
    exit_with(main())

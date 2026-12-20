"""Tests for `scripts/check_skills.py`."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

import check_skills

FRONTMATTER = """---
name: demo-skill
description: >-
  Conventions for demonstrations.
  Use this skill when demonstrating.
---
"""
BODY = "\n# Demo skill\n\nDo the thing.\n"
QUERIES = [
    {"query": "Demonstrate the thing.", "should_trigger": True},
    {"query": "Bake a cake.", "should_trigger": False},
]
CASE: dict[str, Any] = {
    "id": 1,
    "prompt": "Do it.",
    "expected_output": "Done.",
    "files": [],
}
EVALS: dict[str, Any] = {"skill_name": "demo-skill", "evals": [CASE]}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, value: Any) -> None:
    write(path, json.dumps(value))


@pytest.fixture
def skill(tmp_path: Path) -> Path:
    """Create a skill directory that passes every check."""
    skill = tmp_path / "skills" / "demo-skill"
    write(skill / "SKILL.md", FRONTMATTER + BODY)
    write_json(skill / "evals" / "eval_queries.json", QUERIES)
    write_json(skill / "evals" / "evals.json", EVALS)
    return skill


def assert_problem(skill: Path, text: str) -> None:
    problems = check_skills.check_skill(skill)
    assert any(text in problem for problem in problems), problems


# Frontmatter, heading and length


def test_valid_skill_has_no_problems(skill: Path) -> None:
    assert check_skills.check_skill(skill) == []


def test_missing_skill_md_is_reported(skill: Path) -> None:
    (skill / "SKILL.md").unlink()
    assert_problem(skill, "missing SKILL.md")


@pytest.mark.parametrize("name", ["Demo-skill", "demo--skill", "-demo", "demo_skill"])
def test_name_must_be_lower_case_with_single_hyphens(skill: Path, name: str) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("name: demo-skill", f"name: {name}") + BODY,
    )
    assert_problem(skill, "lower-case letters, digits and single hyphens")


def test_name_must_match_the_directory(skill: Path) -> None:
    write(skill / "SKILL.md", FRONTMATTER.replace("demo-skill", "other-skill") + BODY)
    assert_problem(skill, "must match the directory name")


def test_unknown_field_is_reported(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("name: demo-skill", "name: demo-skill\nversion: '1'")
        + BODY,
    )
    assert_problem(skill, "unknown frontmatter field 'version'")


def test_duplicate_key_is_reported(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("name: demo-skill", "name: demo-skill\nname: again") + BODY,
    )
    assert_problem(skill, "duplicate key 'name'")


def test_description_must_be_within_the_limit(skill: Path) -> None:
    long = "x" * (check_skills.MAX_DESCRIPTION_LENGTH + 1)
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("Conventions for demonstrations.", long) + BODY,
    )
    assert_problem(skill, "'description' must be at most")


def test_description_must_say_when_to_use_the_skill(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("Use this skill when", "Use it when") + BODY,
    )
    assert_problem(skill, "'description' must say 'Use this skill when'")


def test_description_must_be_a_stripped_folded_scalar(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("description: >-", "description: >") + BODY,
    )
    assert_problem(skill, "folded scalar")


def test_compatibility_must_not_be_empty(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("description:", "compatibility: ''\ndescription:") + BODY,
    )
    assert_problem(skill, "'compatibility' must be a non-empty string")


def test_metadata_values_must_be_strings(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER.replace("description:", "metadata:\n  version: 1.0\ndescription:")
        + BODY,
    )
    assert_problem(skill, "'metadata' must map string keys to string values")


def test_body_must_start_with_a_level_one_heading(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER + BODY.replace("# Demo skill", "## Demo skill"),
    )
    assert_problem(skill, "must start with a level-one heading")


def test_skill_md_must_be_under_the_line_limit(skill: Path) -> None:
    write(
        skill / "SKILL.md",
        FRONTMATTER + BODY + "line\n" * check_skills.MAX_SKILL_LINES,
    )
    assert_problem(skill, "must be under 500 lines")


# Evaluation files


def test_missing_evals_file_is_reported(skill: Path) -> None:
    (skill / "evals" / "evals.json").unlink()
    assert_problem(skill, "evals.json: missing")


def test_queries_need_text_and_a_boolean_outcome(skill: Path) -> None:
    write_json(
        skill / "evals" / "eval_queries.json",
        [*QUERIES, {"query": "", "should_trigger": "yes"}],
    )
    assert_problem(skill, "'query' must be a non-empty string")
    assert_problem(skill, "'should_trigger' must be a boolean")


def test_duplicate_queries_are_reported_ignoring_case_and_spaces(skill: Path) -> None:
    duplicate = {"query": "demonstrate  the thing.", "should_trigger": True}
    write_json(skill / "evals" / "eval_queries.json", [*QUERIES, duplicate])
    assert_problem(skill, "duplicate query")


def test_queries_must_cover_both_outcomes(skill: Path) -> None:
    write_json(skill / "evals" / "eval_queries.json", QUERIES[:1])
    assert_problem(skill, "must include queries that should and should not trigger")


def test_skill_name_must_match_the_directory(skill: Path) -> None:
    write_json(skill / "evals" / "evals.json", {**EVALS, "skill_name": "other"})
    assert_problem(skill, "'skill_name' must be 'demo-skill'")


def test_cases_need_unique_ids_and_text(skill: Path) -> None:
    case = {**CASE, "prompt": " "}
    write_json(skill / "evals" / "evals.json", {**EVALS, "evals": [CASE, case]})
    assert_problem(skill, "duplicate id 1")
    assert_problem(skill, "'prompt' must be a non-empty string")


def test_listed_files_must_exist(skill: Path) -> None:
    case = {**CASE, "files": ["evals/files/input.txt"]}
    write_json(skill / "evals" / "evals.json", {**EVALS, "evals": [case]})
    assert_problem(skill, "file 'evals/files/input.txt' does not exist")
    write(skill / "evals" / "files" / "input.txt", "input")
    assert check_skills.check_skill(skill) == []


# Checks over the repository's tracked files


def link_problems(root: Path) -> list[str]:
    tracked = {
        path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
    }
    return check_skills.check_links(root, tracked)


def test_readme_must_link_to_every_skill(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "- [Demo](skills/demo-skill/SKILL.md)\n")
    assert check_skills.check_readme(tmp_path, ["demo-skill"]) == []
    assert check_skills.check_readme(tmp_path, ["demo-skill", "other-skill"]) == [
        "README.md: must link to skills/other-skill/SKILL.md"
    ]


def test_links_must_resolve_inside_the_repository(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "guide.md", "# Guide\n\n## Set up\n")
    write(
        tmp_path / "README.md",
        "[Guide](docs/guide.md)\n"
        "[Set up](docs/guide.md#set-up)\n"
        "[Missing](docs/missing.md)\n"
        "[Anchor](docs/guide.md#install)\n"
        "[Outside](../outside.md)\n"
        "[Web](https://example.com/missing.md)\n"
        "`[Code](docs/code-span.md)`\n"
        "```text\n[Fenced](docs/fenced.md)\n```\n",
    )
    assert link_problems(tmp_path) == [
        "README.md:3: link target 'docs/missing.md' does not exist",
        "README.md:4: link 'docs/guide.md#install' names no heading in docs/guide.md",
        "README.md:5: link '../outside.md' leaves the repository",
    ]


def test_shell_blocks_must_use_shell(tmp_path: Path) -> None:
    write(
        tmp_path / "guide.md",
        "```bash\nls\n```\n\n"
        "```shell\nls\n```\n\n"
        "````markdown\n```sh\nexample\n```\n````\n",
    )
    assert check_skills.check_code_blocks(tmp_path, {"guide.md"}) == [
        "guide.md:1: use 'shell' rather than 'bash' for shell commands"
    ]


def test_instructions_must_fit_the_settings_limit(tmp_path: Path) -> None:
    limit = check_skills.MAX_INSTRUCTIONS_LENGTH
    write(tmp_path / "instructions" / "AGENTS.md", "x" * limit)
    assert check_skills.check_instructions(tmp_path) == []
    write(tmp_path / "instructions" / "AGENTS.md", "x" * (limit + 1))
    assert check_skills.check_instructions(tmp_path) == [
        f"instructions/AGENTS.md: must be at most {limit} characters, got {limit + 1}"
    ]


# Command line


def git_repository(root: Path) -> None:
    """Make `root` a git repository that tracks the skill, a README and instructions."""
    write(root / "README.md", "- [Demo](skills/demo-skill/SKILL.md)\n")
    write(root / "instructions" / "AGENTS.md", "# Instructions\n")
    subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
    subprocess.run(["git", "add", "."], cwd=root, check=True)


def run_script(
    tmp_path: Path, *args: str, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    """Run the script in a separate process, as pre-commit and CI do.

    Git doesn't look for a repository above `tmp_path`, so the script never finds
    one that happens to contain pytest's temporary directories.
    """
    return subprocess.run(
        [sys.executable, check_skills.__file__, *args],
        capture_output=True,
        cwd=cwd or tmp_path,
        env={**os.environ, "GIT_CEILING_DIRECTORIES": str(tmp_path.parent)},
        text=True,
    )


def test_clean_repository_passes_silently(tmp_path: Path, skill: Path) -> None:
    git_repository(tmp_path)
    result = run_script(tmp_path, cwd=skill)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_problems_print_to_stdout_and_fail(tmp_path: Path, skill: Path) -> None:
    git_repository(tmp_path)
    write(tmp_path / "README.md", "[Missing](missing.md)\n")
    result = run_script(tmp_path)
    assert result.returncode == 1
    assert result.stdout.splitlines() == [
        "README.md: must link to skills/demo-skill/SKILL.md",
        "README.md:1: link target 'missing.md' does not exist",
    ]
    assert result.stderr == ""


def test_verbose_logs_to_stderr(tmp_path: Path, skill: Path) -> None:
    git_repository(tmp_path)
    result = run_script(tmp_path, "-v")
    assert (result.returncode, result.stdout) == (0, "")
    assert "INFO: Checked 1 skills and 5 tracked files" in result.stderr


def test_outside_a_repository_is_an_input_error(tmp_path: Path) -> None:
    result = run_script(tmp_path)
    assert (result.returncode, result.stdout) == (2, "")
    assert "cannot determine the git working-tree root" in result.stderr

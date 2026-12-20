"""Tests for `scripts/check_skills.py`."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_skills.py"
_spec = importlib.util.spec_from_file_location("check_skills", SCRIPT)
assert _spec is not None and _spec.loader is not None
check_skills = importlib.util.module_from_spec(_spec)
sys.modules["check_skills"] = check_skills
_spec.loader.exec_module(check_skills)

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
EVALS: dict[str, Any] = {
    "skill_name": "demo-skill",
    "evals": [{"id": 1, "prompt": "Do it.", "expected_output": "Done.", "files": []}],
}


class SkillTestCase(unittest.TestCase):
    """Base class providing a temporary directory with one valid skill."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.skill = self.root / "skills" / "demo-skill"
        (self.skill / "evals").mkdir(parents=True)
        self.write_skill(FRONTMATTER + BODY)
        self.write_json("evals/eval_queries.json", QUERIES)
        self.write_json("evals/evals.json", EVALS)

    def write_skill(self, text: str) -> None:
        (self.skill / "SKILL.md").write_text(text, encoding="utf-8")

    def write_json(self, relative: str, value: Any) -> None:
        (self.skill / relative).write_text(json.dumps(value), encoding="utf-8")

    def problems(self) -> list[str]:
        return list(check_skills.check_skill(self.skill))

    def assert_problem(self, text: str) -> None:
        problems = self.problems()
        self.assertTrue(
            any(text in problem for problem in problems),
            f"no problem containing {text!r} in {problems!r}",
        )


class CheckSkillTest(SkillTestCase):
    def test_valid_skill_has_no_problems(self) -> None:
        self.assertEqual(self.problems(), [])

    def test_missing_skill_md_is_reported(self) -> None:
        (self.skill / "SKILL.md").unlink()
        self.assert_problem("missing SKILL.md")

    def test_name_must_be_lower_case_with_single_hyphens(self) -> None:
        for name in ("Demo-skill", "demo--skill", "-demo", "demo_skill"):
            with self.subTest(name=name):
                self.write_skill(
                    FRONTMATTER.replace("name: demo-skill", f"name: {name}") + BODY
                )
                self.assert_problem("lower-case letters, digits and single hyphens")

    def test_name_must_match_the_directory(self) -> None:
        self.write_skill(FRONTMATTER.replace("demo-skill", "other-skill") + BODY)
        self.assert_problem("must match the directory name")

    def test_unknown_field_is_reported(self) -> None:
        self.write_skill(
            FRONTMATTER.replace("name: demo-skill", "name: demo-skill\nversion: '1'")
            + BODY
        )
        self.assert_problem("unknown frontmatter field 'version'")

    def test_duplicate_key_is_reported(self) -> None:
        self.write_skill(
            FRONTMATTER.replace("name: demo-skill", "name: demo-skill\nname: again")
            + BODY
        )
        self.assert_problem("duplicate key 'name'")

    def test_description_must_be_within_the_limit(self) -> None:
        long = "x" * (check_skills.MAX_DESCRIPTION_LENGTH + 1)
        self.write_skill(
            FRONTMATTER.replace("Conventions for demonstrations.", long) + BODY
        )
        self.assert_problem("'description' must be at most")

    def test_description_must_say_when_to_use_the_skill(self) -> None:
        self.write_skill(
            FRONTMATTER.replace("Use this skill when", "Use it when") + BODY
        )
        self.assert_problem("'description' must say 'Use this skill when'")

    def test_description_must_be_a_stripped_folded_scalar(self) -> None:
        self.write_skill(
            FRONTMATTER.replace("description: >-", "description: >") + BODY
        )
        self.assert_problem("folded scalar")

    def test_compatibility_must_not_be_empty(self) -> None:
        self.write_skill(
            FRONTMATTER.replace("description:", "compatibility: ''\ndescription:")
            + BODY
        )
        self.assert_problem("'compatibility' must be a non-empty string")

    def test_metadata_values_must_be_strings(self) -> None:
        self.write_skill(
            FRONTMATTER.replace(
                "description:", "metadata:\n  version: 1.0\ndescription:"
            )
            + BODY
        )
        self.assert_problem("'metadata' must map string keys to string values")

    def test_body_must_start_with_a_level_one_heading(self) -> None:
        self.write_skill(FRONTMATTER + BODY.replace("# Demo skill", "## Demo skill"))
        self.assert_problem("must start with a level-one heading")

    def test_skill_md_must_be_under_the_line_limit(self) -> None:
        self.write_skill(FRONTMATTER + BODY + "line\n" * check_skills.MAX_SKILL_LINES)
        self.assert_problem("must be under 500 lines")


class CheckEvalsTest(SkillTestCase):
    def test_missing_evals_file_is_reported(self) -> None:
        (self.skill / "evals" / "evals.json").unlink()
        self.assert_problem("evals.json: missing")

    def test_queries_need_text_and_a_boolean_outcome(self) -> None:
        self.write_json(
            "evals/eval_queries.json",
            [*QUERIES, {"query": "", "should_trigger": "yes"}],
        )
        self.assert_problem("'query' must be a non-empty string")
        self.assert_problem("'should_trigger' must be a boolean")

    def test_duplicate_queries_are_reported_ignoring_case_and_spaces(self) -> None:
        duplicate = {"query": "demonstrate  the thing.", "should_trigger": True}
        self.write_json("evals/eval_queries.json", [*QUERIES, duplicate])
        self.assert_problem("duplicate query")

    def test_queries_must_cover_both_outcomes(self) -> None:
        self.write_json("evals/eval_queries.json", QUERIES[:1])
        self.assert_problem("must include queries that should and should not trigger")

    def test_skill_name_must_match_the_directory(self) -> None:
        self.write_json("evals/evals.json", {**EVALS, "skill_name": "other"})
        self.assert_problem("'skill_name' must be 'demo-skill'")

    def test_cases_need_unique_ids_and_text(self) -> None:
        case = {"id": 1, "prompt": " ", "expected_output": "Done.", "files": []}
        self.write_json("evals/evals.json", {**EVALS, "evals": [*EVALS["evals"], case]})
        self.assert_problem("duplicate id 1")
        self.assert_problem("'prompt' must be a non-empty string")

    def test_listed_files_must_exist(self) -> None:
        case = {**EVALS["evals"][0], "files": ["evals/files/input.txt"]}
        self.write_json("evals/evals.json", {**EVALS, "evals": [case]})
        self.assert_problem("file 'evals/files/input.txt' does not exist")
        (self.skill / "evals" / "files").mkdir()
        (self.skill / "evals" / "files" / "input.txt").write_text("input")
        self.assertEqual(self.problems(), [])


class RepositoryTest(unittest.TestCase):
    """Checks that run over the repository's tracked files."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def write(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def link_problems(self) -> list[str]:
        tracked = {
            path.relative_to(self.root).as_posix()
            for path in self.root.rglob("*")
            if path.is_file()
        }
        return list(check_skills.check_links(self.root, tracked))

    def test_readme_must_link_to_every_skill(self) -> None:
        self.write("README.md", "- [Demo](skills/demo-skill/SKILL.md)\n")
        self.assertEqual(check_skills.check_readme(self.root, ["demo-skill"]), [])
        self.assertEqual(
            check_skills.check_readme(self.root, ["demo-skill", "other-skill"]),
            ["README.md: must link to skills/other-skill/SKILL.md"],
        )

    def test_links_must_resolve_inside_the_repository(self) -> None:
        self.write("docs/guide.md", "# Guide\n\n## Set up\n")
        self.write(
            "README.md",
            "[Guide](docs/guide.md)\n"
            "[Set up](docs/guide.md#set-up)\n"
            "[Missing](docs/missing.md)\n"
            "[Anchor](docs/guide.md#install)\n"
            "[Outside](../outside.md)\n"
            "[Web](https://example.com/missing.md)\n"
            "`[Code](docs/code-span.md)`\n"
            "```text\n[Fenced](docs/fenced.md)\n```\n",
        )
        self.assertEqual(
            self.link_problems(),
            [
                "README.md:3: link target 'docs/missing.md' does not exist",
                "README.md:4: link 'docs/guide.md#install' names no heading in"
                " docs/guide.md",
                "README.md:5: link '../outside.md' leaves the repository",
            ],
        )

    def test_shell_blocks_must_use_shell(self) -> None:
        self.write(
            "guide.md",
            "```bash\nls\n```\n\n"
            "```shell\nls\n```\n\n"
            "````markdown\n```sh\nexample\n```\n````\n",
        )
        self.assertEqual(
            check_skills.check_code_blocks(self.root, {"guide.md"}),
            ["guide.md:1: use 'shell' rather than 'bash' for shell commands"],
        )

    def test_instructions_must_fit_the_settings_limit(self) -> None:
        limit = check_skills.MAX_INSTRUCTIONS_LENGTH
        self.write("instructions/AGENTS.md", "x" * limit)
        self.assertEqual(check_skills.check_instructions(self.root), [])
        self.write("instructions/AGENTS.md", "x" * (limit + 1))
        self.assertEqual(
            check_skills.check_instructions(self.root),
            [
                f"instructions/AGENTS.md: must be at most {limit} characters,"
                f" got {limit + 1}"
            ],
        )


if __name__ == "__main__":
    unittest.main()

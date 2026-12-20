# Contributing

This is a personal collection, so this guide is for maintaining it rather than for outside contributions: pull requests from others aren't accepted.

## Contents

- [Repository layout](#repository-layout)
- [Changing skills](#changing-skills)
- [Checks and tests](#checks-and-tests)
- [Evaluation](#evaluation)

## Repository layout

- `skills/`: one directory per skill, each with its `SKILL.md`, any `references/`, and `evals/` for its evaluation cases
- `instructions/`: `AGENTS.md`, the instructions for every assistant and agent, and a `README.md` that explains them
- `scripts/check_skills.py`: checks the skills, links and code blocks (`hatch run check-skills`), with its tests in `scripts/tests/`
- `AGENTS.md`: instructions for agents working on this repository
- `pyproject.toml`: the Hatch environments and the tools' settings; the repository isn't a Python package
- `.pre-commit-config.yaml`: the repository's pre-commit hooks
- `.markdownlint-cli2.yaml`: the markdownlint settings
- `.github/workflows/ci.yml`: the `CI` workflow, which runs the tests and the hooks

## Changing skills

### Naming branches

Make each change on a branch named `<type>/<short-description>`, such as `docs/readme-layout`.
`<type>` is the [Conventional Commits](https://www.conventionalcommits.org/) type of the change's main purpose: `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `refactor`, `revert`, `style` or `test`.
`<short-description>` is a short lower-case kebab-case summary.

### Writing skills

Follow the [writing conventions](skills/agent-instruction-linting/references/writing-agent-instructions.md) when authoring agent instructions.

When adding a skill, add it to the lists in the [README](README.md); the checks fail until it is listed.

## Checks and tests

Development needs [uv](https://docs.astral.sh/uv/) and [Hatch](https://hatch.pypa.io/) 1.18 or later.
[`pyproject.toml`](pyproject.toml) defines the Hatch environments and the tools' settings; the repository isn't a Python package.

Run the checks and tests with Hatch, from anywhere in the clone:

```shell
hatch run pre-commit:install  # Run the hooks on each commit
hatch run pre-commit:ci  # Run all the hooks on every file
hatch test  # Run the check script's tests
hatch test --all  # Run them on every supported Python, as CI does
```

The checks include [`scripts/check_skills.py`](scripts/check_skills.py), which checks each skill's frontmatter against the [Agent Skills specification](https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx), checks each skill's description, heading, length and evaluation files, checks that the README lists every skill, checks local links and shell code blocks in Markdown files, and checks that `instructions/AGENTS.md` stays within 5,000 characters.
Its tests are in [`scripts/tests/`](scripts/tests/).
Markdown files are also checked with [markdownlint](https://github.com/DavidAnson/markdownlint), configured in [`.markdownlint-cli2.yaml`](.markdownlint-cli2.yaml).
Python files are linted and formatted with [Ruff](https://docs.astral.sh/ruff/) and type-checked with [Pyrefly](https://pyrefly.org/).
The `CI` workflow runs the tests on every supported Python and all the hooks.

## Evaluation

Each skill contains `evals/eval_queries.json` for activation queries and `evals/evals.json` for output quality cases.
Follow the [evaluation guidance](skills/agent-instruction-linting/references/writing-agent-instructions.md#evaluation).
Use disposable environments or simulated operations for cases involving file changes or repository creation.
Keep generated run artefacts in a `<skill>-workspace/` directory alongside a working copy of the skill outside this repository.
Summarise evaluation results in the relevant pull request.

### When to evaluate

Match the effort to the change:

- For every change, run the [checks](#checks-and-tests).
- When a description changes, spot-check activation in Claude Code with two or three of the skill's activation queries and one that should not trigger it.
- When a description is substantially reworded, or a skill seems to load too rarely, run the full activation evaluation.
- When deciding whether a skill or a rule is worth keeping, compare output quality with and without the skill.

If a skill often fails to load, consider moving its essential rules into the [instructions](instructions/AGENTS.md), which are always loaded, and keeping the skill for longer reference material.

In the pull request summary, list the queries spot-checked and whether the skill loaded.
For full evaluations, give the model, the number of runs per query, the trigger rates and the pass rates with and without the skill.

### Running evaluations with Claude Code

Copy the skill to a working directory outside this repository, because the evaluations write files beside the skill and into the working directory's `.claude/` folder:

```shell
mkdir -p ~/skill-evals/.claude/skills
cp -r skills/python-docstring-conventions ~/skill-evals/.claude/skills/
cd ~/skill-evals
```

Each run uses your Claude Code sign-in and counts towards your usage.

#### Spot check

Start `claude` in the working directory, where the skill is installed as a project skill, and give it each query as a new conversation.
The transcript shows whether Claude loaded the skill.

#### Full activation evaluation

The full evaluation uses Anthropic's [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) skill on macOS or Linux.
Remove the skill from `.claude/skills/` first, because the evaluation offers it to Claude itself.
With `SKILL_CREATOR` set to the skill-creator directory, run:

```shell
mv .claude/skills/python-docstring-conventions .
PYTHONPATH="$SKILL_CREATOR" python3 -m scripts.run_eval \
  --eval-set python-docstring-conventions/evals/eval_queries.json \
  --skill-path python-docstring-conventions \
  --runs-per-query 3 --verbose > activation.json
```

It runs each query through `claude -p` three times and records how often the skill is loaded.
It offers the description to Claude as a project command, which approximates how an installed skill is offered.

#### Output quality

Move the skill out of `.claude/skills/`, as for the full activation evaluation, so that the runs without the skill really go without it.
Then start `claude` in the working directory, with skill-creator available, and ask:

```text
Use the skill-creator skill to run the evals in python-docstring-conventions/evals/evals.json with and without the skill, and grade each output against its expected_output.
```

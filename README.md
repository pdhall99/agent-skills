# Agent skills

A personal collection of reusable, model-agnostic agent skills for PD Hall.
Some skills assume his repositories or writing conventions; adapt them before reusing them elsewhere.

## Skills

- [Agent instruction linting](skills/agent-instruction-linting/SKILL.md)
- [Python project creation](skills/python-project-creation/SKILL.md)
- [Python script creation](skills/python-script-creation/SKILL.md)

## Usage

Each directory under `skills/` is a self-contained skill conforming to the [Agent Skills specification](https://agentskills.io/specification).
Install or make the directory available to your agent using the mechanism supported by its harness.
The Python script creation skill requires authenticated access to the private `python-script-template` repository or a supplied checkout.

## Development

Install and configure pre-commit:

```shell
uv tool install pre-commit
pre-commit install
```

Run all configured checks with:

```shell
pre-commit run --all-files
```

Follow the [writing conventions](skills/agent-instruction-linting/references/writing-agent-instructions.md) when authoring agent instructions.

## Evaluation

Each skill contains `evals/eval_queries.json` for activation queries and `evals/evals.json` for output quality cases.
Follow the [evaluation guidance](skills/agent-instruction-linting/references/writing-agent-instructions.md#evaluation).
Use disposable environments or simulated operations for cases involving file changes or repository creation.
Keep generated run artefacts in a `<skill>-workspace/` directory alongside a working copy of the skill outside this repository.
Summarise evaluation results in the relevant pull request.

# Agent skills

A collection of reusable, model-agnostic agent skills.

## Skills

- [Agent instruction linting](skills/agent-instruction-linting/SKILL.md)
- [Python project creation](skills/python-project-creation/SKILL.md)

## Usage

Each directory under `skills/` is a self-contained skill conforming to the [Agent Skills specification](https://agentskills.io/specification).
Install or make the directory available to your agent using the mechanism supported by its harness.

## Development

Install and configure pre-commit:

```sh
uv tool install pre-commit
pre-commit install
```

Run all configured checks with:

```sh
pre-commit run --all-files
```

Follow the [writing conventions](skills/agent-instruction-linting/references/writing-agent-instructions.md) when authoring agent instructions.

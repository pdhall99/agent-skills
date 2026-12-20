# agent-skills

[![CI](https://img.shields.io/github/actions/workflow/status/pdhall99/agent-skills/ci.yml?branch=main)](https://github.com/pdhall99/agent-skills/actions/workflows/ci.yml)

A collection of reusable, model-agnostic agent skills.

This repository holds PD Hall's skills for agents: skills for tasks such as creating Python projects and scripts, and skills recording the conventions for code, tests, docstrings and documentation.
It also holds the instructions used with every assistant and agent.
Some skills assume his repositories or writing conventions; adapt them before reusing them elsewhere.

## Table of contents

- [Installation](#installation)
- [Usage](#usage)
- [Acknowledgements](#acknowledgements)
- [Contributing](#contributing)
- [License](#license)

## Installation

Each directory under `skills/` is a self-contained skill conforming to the [Agent Skills specification](https://agentskills.io/specification), so each can be installed on its own.
Make a skill's directory available to your agent using the mechanism supported by its harness.
For example, for Claude Code, copy it into `~/.claude/skills/`:

```shell
git clone https://github.com/pdhall99/agent-skills.git
cp -r agent-skills/skills/python-docstring-conventions ~/.claude/skills/
```

To get the latest versions, run `git pull` in the clone and copy the skills again.

The Python script creation skill requires authenticated access to the private `python-script-template` repository or a supplied checkout.

## Usage

Agents load a skill when a task matches its description, so most need no prompting; you can also ask for one by name.

### Skills

- [Agent instruction linting](skills/agent-instruction-linting/SKILL.md): validating, formatting and reviewing agent instructions, such as `AGENTS.md` and `SKILL.md` files.
- [Python project creation](skills/python-project-creation/SKILL.md): scaffolding typed Python libraries and packages from [python-project-template](https://github.com/pdhall99/python-project-template).
- [Python script creation](skills/python-script-creation/SKILL.md): creating Python scripts and command-line interfaces from the private python-script-template repository.

### Conventions

- [Python code conventions](skills/python-code-conventions/SKILL.md): API design, typing, structure, dependencies, logging, command-line interfaces, error messages and exceptions.
- [Python test conventions](skills/python-test-conventions/SKILL.md): test structure, scope, names, parametrisation, fixtures and assertions.
- [Python docstring conventions](skills/python-docstring-conventions/SKILL.md): Google-style docstrings in Markdown, with the [detailed rules and examples](skills/python-docstring-conventions/references/docstring-style.md).
- [Python validation conventions](skills/python-validation-conventions/SKILL.md): naming and implementing validation, parsing, coercion and normalisation helpers and domain types, with a [reference implementation](skills/python-validation-conventions/references/example/) and [rationale](skills/python-validation-conventions/references/rationale.md).
- [Documentation conventions](skills/documentation-conventions/SKILL.md): concept, architecture and task-oriented documentation and examples.
- [README conventions](skills/readme-conventions/SKILL.md): README structure, content and voice.
- [Collaboration conventions](skills/collaboration-conventions/SKILL.md): branches, commits, pull requests, issues, reviews and the definition of done.

### Instructions

The [instructions](instructions/AGENTS.md) apply to all work and conversations rather than to a particular kind of task, so they are not a skill.
They cover precedence, writing, Markdown, comments, TODOs, reporting checks, feedback and rigour.
They are short enough to paste unchanged into each tool's instruction settings; the [instructions page](instructions/README.md) lists where, and explains the rules with examples.

## Acknowledgements

This repository is developed with assistance from AI coding tools.
All skills and code in the repository are reviewed by [@pdhall99](https://github.com/pdhall99), who takes responsibility for their quality and maintenance.

## Contributing

This repository is a personal collection, so pull requests and feature requests aren't accepted.
Bug reports are welcome as [issues](https://github.com/pdhall99/agent-skills/issues).
You're welcome to fork it and adapt it to your own conventions.

See [CONTRIBUTING.md](CONTRIBUTING.md) for notes on maintaining this repository.

## License

[MIT © PD Hall](LICENSE)

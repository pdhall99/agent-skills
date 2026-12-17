# Writing agent instructions

## Mental model

| Component | Loading | Purpose |
|---|---|---|
| AGENTS.md | Automatically within its scope, where supported | Persistent context, constraints and conventions. |
| SKILL.md | Metadata at discovery; instructions on demand | Reusable knowledge and procedures for a class of tasks. |
| User prompt | Per request | Requirements for a particular task. |

## Writing style

- Use the imperative for instructions and the declarative for facts.
- Use direct imperatives for requirements, "prefer" to rank acceptable alternatives and "by default" to specify behaviour in the absence of more specific guidance.
- State conditions and exceptions explicitly.
- Use consistent terminology.
- Refer to the person requesting work as the user.
- Avoid ambiguous pronouns, unnecessary personas and model-specific language.
- By default, use British English and put each sentence of Markdown prose on its own line, with a blank line between paragraphs.
  Keep headings and table rows on one line, indent list continuations and preserve code, quotations and literal examples.
  Match the spelling and wrapping conventions of existing files when editing them.

## Principles

- Include information the agent needs but cannot readily discover or infer.
- Explain non-obvious constraints where the rationale informs decisions.
- Avoid redundant documentation and generic advice.
- Maintain a single source of truth for each requirement.
  Direct the agent to authoritative documentation, schemas or tool interfaces rather than duplicating them.
- Provide concrete examples where they clarify requirements.
  Distinguish required features from illustrative details.
- Grant discretion where judgement is useful.
- Be prescriptive where errors are costly or irreversible.
  Specify when to stop or ask the user.
- Avoid conflicting instructions across files.
  Make intended overrides explicit and ensure the harness supports them.

## Skills

- Follow the [Agent Skills specification](https://agentskills.io/specification).
- Use specific noun phrases for skill names, such as `code-review`, `python-project-creation` and `personal-background`.
- Begin skill descriptions with a noun phrase describing what the skill provides.
  The phrase should read naturally when preceded by "This skill provides".
  Follow it with an instruction of the form "Use this skill when ...".
  Include relevant terms the user is likely to use and specify exclusions where useful.
  Use a folded YAML scalar with the trailing newline stripped (`>-`).
- Give each skill a coherent scope.
  Avoid combining unrelated knowledge or tasks.
- Keep essential instructions in `SKILL.md` and move substantial supporting material into `references/`, `scripts/` or `assets/` as appropriate.
  Use relative paths and specify when to consult each resource.
- Specify non-obvious environmental requirements and dependencies.

## Structure

Use the following sections where applicable.
Omit sections that would be empty, redundant or unnecessary.

```markdown
# Title

Purpose and scope, if not already apparent.

## Context

Relevant facts, definitions and reference material.

## Requirements

Constraints, preferences, defaults and exceptions.

## Inputs

Information and resources needed.
Instructions for resolving missing information.

## Procedure

Ordered steps and decision criteria.

## Output

Required deliverables, content and format.

## Verification

Checks, acceptance criteria and responses to failures.
```

Use numbered lists for ordered procedures and bullet lists for unordered requirements.
For skills, precede the title with the required YAML frontmatter:

```yaml
---
name: skill-name
description: >-
  Knowledge, instructions or resources provided by the skill.
  Use this skill when the relevant conditions apply.
---
```

## Enforcement

Prefer the following mechanisms, in order:

1. Enforce constraints by construction.
2. Enforce requirements through automated checks.
3. Implement deterministic procedures as scripts.
4. Provide natural-language instructions.

Where a check or script exists, specify when to run it rather than restating its logic.

## Evaluation

- Identify representative tasks and success criteria before writing extensive instructions.
- Establish a baseline without the instructions.
- For skills, test both intended and unintended activation.
- Test across the intended models and harnesses.
- Compare behaviour, outcomes and cost against the baseline.
- Repeat evaluations where variability could affect conclusions.
- Refine instructions based on observed failures.
- Remove instructions that provide no meaningful benefit.

## Examples

These examples use a hypothetical Python project with Ruff and mypy configured as pre-commit hooks, pytest run separately, and Griffe available as a development dependency.
Project names, paths and tool choices are illustrative.

### Wording

| Avoid | Prefer |
|---|---|
| You are an expert Python developer. | Omit. |
| The agent should use uv. | Use uv. |
| We like dataclasses. | Prefer dataclasses to dictionaries for internal records with a fixed schema. |
| Be careful with backwards compatibility. | Ask the user before making breaking changes to the public API. |
| Usually update the changelog. | By default, add a changelog entry for user-visible changes. |
| Always include type annotations. | Enforce using automated checks. |
| Always write high-quality code. | Omit or define specific requirements. |

### AGENTS.md

Include persistent, project-specific facts and instructions.
Refer to automated checks rather than duplicating their rules.

```markdown
# Project conventions

The public API is defined in `src/example/__init__.py`.

Prefer standard library modules to third-party dependencies.
Ask the user before introducing a runtime dependency.

Use `uv` to manage the environment.
After modifying code, run `uv run pre-commit run --all-files` and `uv run pytest`.
Fix failures introduced by the changes and report unrelated failures.
Do not weaken or bypass checks to make them pass.

By default, add a changelog entry under `Unreleased` for user-visible changes.
```

### SKILL.md

Move specialised knowledge and repeatable procedures into skills.
Delegate mechanical checks to tools and retain instructions for interpreting their results.

```markdown
---
name: python-api-review
description: >-
  Criteria and procedures for assessing Python public APIs for consistency, usability and backwards compatibility.
  Use this skill when reviewing changes to public functions, classes or modules.
---

# Python API review

## Procedure

1. Identify the affected public interfaces.
2. Identify the compatibility baseline.
   By default, use the latest published release tag.
3. Run `uv run griffe check example --against <baseline>` with the selected Git reference.
   Review each reported break.
4. Examine changes to documented behaviour that Griffe cannot detect.
5. Assess naming, signatures, return types and exception behaviour.
6. Check whether tests cover the documented behaviour.

## Output

Report findings in descending order of severity.
For each finding, identify the location, explain the problem and recommend a change.
```

### User prompt

Keep task-specific requirements in the request itself.
Override defaults explicitly when appropriate.

> Review PR #42 for public API design issues.
> Compare against the target branch rather than the latest release.
> Do not modify any files.

## Further reading

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude: skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [OpenAI: Skills](https://openai.com/academy/skills/)

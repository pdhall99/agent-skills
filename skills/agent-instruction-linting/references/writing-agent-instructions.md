# Writing agent instructions

## Mental model

| Component | Loading | Purpose |
| --- | --- | --- |
| AGENTS.md | Automatically within its scope, where supported | Persistent context, constraints and conventions. |
| SKILL.md | Metadata at discovery; content on demand | Reusable knowledge, instructions and resources. |
| User prompt | Per request | Requirements for a particular task. |

## Writing style

- Use the imperative for instructions and the declarative for facts.
- Use direct imperatives for requirements, "prefer" to rank acceptable alternatives and "by default" to specify behaviour in the absence of more specific guidance.
- State conditions and exceptions explicitly.
- Use consistent terminology and refer to the person requesting work as the user.
- Avoid ambiguous pronouns, unnecessary personas and model-specific language.
- By default, use British English and put each sentence of Markdown prose on its own line, with a blank line between paragraphs.
  Keep headings and table rows on one line, indent list continuations and preserve code, quotations and literal examples.
  Match the spelling and wrapping conventions of existing files when editing them.
- Use `shell` for portable shell commands, `bash` for Bash-specific syntax and `console` for terminal transcripts.
  Omit shell prompts from examples intended to be copied and executed.

## Principles

- Include information the agent needs but cannot readily discover or infer.
- Explain non-obvious constraints where the rationale informs decisions.
- Maintain a single source of truth for each requirement.
  Refer to authoritative documentation, schemas and tool interfaces rather than duplicating them.
- Omit redundant documentation and generic advice.
- Use examples where they clarify instructions.
  Distinguish illustrative details from requirements.
- Grant discretion where judgement is useful.
  Be prescriptive where errors are costly or irreversible, and specify when to stop or ask the user.
- Avoid conflicting instructions.
  Make intended overrides explicit and ensure the harness supports them.

## Skills

- Follow the [Agent Skills specification](https://agentskills.io/specification).
- Use specific noun phrases for skill names, such as `code-review`, `python-project-creation` and `personal-background`.
- Begin descriptions with a noun phrase that reads naturally after "This skill provides".
  Follow it with "Use this skill when ..." and include relevant terms the user is likely to use.
  Specify exclusions where useful.
  Use a folded YAML scalar with the trailing newline stripped (`>-`).
- Give each skill a coherent scope.
  Keep essential content in `SKILL.md` and move substantial supporting material into `references/`, `scripts/` or `assets/` as appropriate.
- Keep skills self-contained.
  Use relative paths for bundled resources, specify when to consult them and document non-obvious dependencies.

## Structure

Start with a level-one heading, preceded by YAML frontmatter for skills.
Use additional headings only where they improve navigation or comprehension.
Prefer the suggested headings where they fit, but use subject-specific headings where they are more informative.
A simple instruction file may need only a title and a list of steps; an informational skill may contain only declarative content.

Use the following sections where applicable, omitting any that are unnecessary.

```markdown
# Title

Purpose and scope, if not apparent.

## Context

Relevant facts, definitions and references.

## Requirements

Constraints, preferences, defaults and exceptions.

## Inputs

Information and resources needed, including how to resolve missing information.

## Instructions

Steps and decision criteria.

## Output

Required deliverables, content and format.

## Verification

Checks, acceptance criteria and responses to failures.

## Examples

Illustrative inputs, outputs or scenarios.
```

Use numbered lists for ordered steps and bullet lists for unordered instructions.
Include error handling in the relevant steps or verification instructions unless it warrants a separate section.

## Enforcement

Prefer the following mechanisms, in order:

1. Enforce constraints by construction.
2. Enforce requirements through automated checks.
3. Implement non-trivial deterministic steps as scripts.
4. Provide natural-language instructions.

Where a check or script exists, specify when to run it rather than restating its logic.

## Evaluation

- Identify representative tasks and success criteria before writing extensive instructions.
- For skills, test both intended and unintended activation.
  Follow the [description optimisation](https://agentskills.io/skill-creation/optimizing-descriptions) and [output evaluation](https://agentskills.io/skill-creation/evaluating-skills) guides for organising test cases.
- Compare behaviour, outcomes and cost against a baseline without the instructions, across the intended models and harnesses.
  Repeat evaluations where variability could affect conclusions.
- Refine instructions based on observed failures and remove those that provide no meaningful benefit.

## Examples

The following project names, paths and tool choices are illustrative.

### Wording

| Avoid | Prefer |
| --- | --- |
| You are an expert Python developer. | Omit. |
| The agent should use uv. | Use uv. |
| We like dataclasses. | Prefer dataclasses to dictionaries for internal records with a fixed schema. |
| Be careful with backwards compatibility. | Ask the user before making breaking changes to the public API. |
| Usually update the changelog. | By default, add a changelog entry for user-visible changes. |
| Always include type annotations. | Enforce using automated checks. |
| Always write high-quality code. | Omit or define specific requirements. |

### AGENTS.md

```markdown
# Project conventions

The public API is defined in `src/example/__init__.py`.

Prefer standard library modules to third-party dependencies.
Ask the user before introducing a runtime dependency.

Use `uv` to manage the environment.
After modifying code, run `uv run pre-commit run --all-files` and `uv run pytest`.
Fix failures introduced by the changes and report unrelated failures.
Do not weaken or bypass checks to make them pass.
```

### SKILL.md

```markdown
---
name: python-api-review
description: >-
  Criteria and instructions for assessing Python public APIs for consistency, usability and backwards compatibility.
  Use this skill when reviewing changes to public functions, classes or modules.
---

# Python API review

1. Identify the affected public interfaces and the compatibility baseline.
   By default, use the latest published release tag.
2. Run `uv run griffe check example --against <baseline>` with the selected Git reference.
   Review each reported break.
3. Examine changes to documented behaviour that Griffe cannot detect.
4. Assess naming, signatures, return types and exception behaviour.
5. Check whether tests cover the documented behaviour.
6. Report findings in descending order of severity.
   For each finding, identify the location, explain the problem and recommend a change.
```

### User prompt

> Review PR #42 for public API design issues.
> Compare against the target branch rather than the latest release.
> Do not modify any files.

## Further reading

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude: skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Claude: how to create skills](https://claude.com/resources/articles/how-to-create-skills-key-steps-limitations-and-examples)
- [OpenAI: Skills](https://openai.com/academy/skills/)

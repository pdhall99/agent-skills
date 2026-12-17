---
name: agent-instruction-linting
description: >-
  Criteria and instructions for validating, formatting and reviewing agent instructions.
  Use this skill when checking, formatting or improving AGENTS.md, SKILL.md, CLAUDE.md, GEMINI.md, .github/copilot-instructions.md, Cursor rules or other agent instruction files.
---

# Agent instruction linting

Apply the conventions in [Writing agent instructions](references/writing-agent-instructions.md).

## Requirements

- Distinguish specification violations, style violations and substantive problems.
- Preserve the intended meaning of instructions when formatting.
- By default, report findings without modifying files.
- When asked to format instructions, make formatting changes only and report substantive problems separately.
- Respect applicable repository conventions and more specific user requirements.
- Do not run checks that modify files unless those modifications are authorised.
  Use a temporary copy if necessary.

## Instructions

1. Identify the instruction format, scope and applicable specification.
2. Run applicable configured automated checks within the requested scope.
   For skills, use a compatible specification validator if available; otherwise, check the metadata and structure against the [Agent Skills specification](https://agentskills.io/specification).
   Check that local file references resolve.
3. Check the writing style and structure against the writing conventions.
4. Identify ambiguous, redundant, conflicting or unnecessarily restrictive instructions.
5. Identify requirements that could be enforced mechanically and information that could instead be obtained from authoritative sources.
6. Apply requested changes, retaining the intended requirements unless the user has asked for substantive revision.
7. Revalidate modified files and check that formatting changes preserve meaning.

## Output

Report findings in descending order of importance.
For each finding, identify the location, explain the problem and recommend a change.
Distinguish definite violations from matters of judgement.
Summarise any changes made and report checks that could not be performed.

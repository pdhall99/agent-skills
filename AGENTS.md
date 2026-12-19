# Agent instructions

Follow the [writing conventions](skills/agent-instruction-linting/references/writing-agent-instructions.md) when adding or editing agent instructions.

Keep each skill self-contained so that its directory can be distributed independently of the repository.

## Conventions

The conventions skills and [general conventions](instructions/AGENTS.md) describe reusable conventions rather than project-specific architecture or vocabulary.
A general preference for small value objects belongs here.
A rule that one particular project uses a specific domain term belongs in that project's own documentation.

Give each convention a single owner: a convention belongs to one skill or to the general conventions, not to several.
Repeat a convention in a skill only where the skill needs it to stand alone, without the general conventions or another skill.

Use examples when a rule could reasonably be interpreted in more than one way.
Prefer examples that show both the desired form and a plausible form to avoid.
Examples should illustrate the rule without introducing unrelated stylistic choices.

Keep the conventions small enough to remain useful.
Add a new rule when it captures a recurring preference or prevents repeated discussion.
Avoid documenting one-off decisions as general style rules.

## Checks

After modifying files, run `pre-commit run --all-files`.
Fix failures introduced by the changes and report unrelated failures.
Do not weaken or bypass checks to make them pass.

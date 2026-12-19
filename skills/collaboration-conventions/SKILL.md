---
name: collaboration-conventions
description: >-
  Conventions for repository changes, covering branches, commits, pull requests, issues, reviews, mechanical changes, refactors and the definition of done.
  Use this skill when creating or naming a branch, committing, writing a commit message, opening or describing a pull request, raising a follow-up issue, reviewing a change or deciding whether a change is ready.
  Do not use it for Git or GitHub command usage on its own.
---

# Collaboration conventions

## Requirements

- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Treat **must**, **always**, **do not** and **never** as hard requirements, **prefer** and **avoid** as strong defaults that may be overridden when another choice is materially clearer or simpler, and **may** as explicitly optional.
- Do not apply a convention mechanically when doing so would make the result less clear or conflict with a more specific project rule.

## Principles

Repository changes should be easy to review, easy to reason about, and explicit about what was or was not verified.
Prefer small coherent changes over broad mixed-purpose cleanup.

## Branches

Use a dedicated branch for a change when the repository workflow expects pull requests or isolated review.
Keep the branch focused on one coherent piece of work.
Do not add unrelated cleanup merely because the branch is already open.

Name a branch `<type>/<short-description>`, where `<type>` is the Conventional Commits type of the change's main purpose and `<short-description>` is a short lower-case kebab-case summary, such as `fix/booklet-rotation` or `docs/source-geometry-guide`.
Use one of `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `refactor`, `revert`, `style` or `test` as the type.
These prefixes apply to branch names; the commit subject conventions below are unchanged.

A project may intentionally allow direct commits to `main` for small or owner-driven repositories.
Follow the repository's local workflow or explicit maintainer instruction.

## Commits

Use imperative commit subjects.

Prefer:

```text
Simplify backend resource lifetime
Add source geometry guide
Fix booklet rotation
```

Do not force conventional-commit prefixes unless the project explicitly uses them.
A plain imperative subject is sufficient when it describes the change clearly.

Keep commits coherent.
Avoid mixing unrelated behavioural changes, mechanical renames, formatting changes, and cleanup when they can be separated naturally.

## Pull requests

Keep pull requests narrowly scoped.
A good pull request should make the intended change and its non-goals obvious to a reviewer.

Use a clear description.
The following sections are useful defaults when they fit the change:

```md
## Summary

Describe what changed and why.

## Behaviour

Describe user-visible or semantic behaviour, including important things that intentionally did not change.

## Scope

Call out relevant non-goals or boundaries when they prevent ambiguity.

## Checks

List checks that were actually run and their result.
```

Not every pull request needs every section.
Prefer a short accurate description over mechanically filling headings with redundant text.

Use one sentence per Markdown source line in pull request and issue prose.

## Issues

Use issues to capture meaningful follow-up work that should remain visible after the current change.
Prefer a focused follow-up issue over expanding an otherwise coherent pull request with unrelated work.
Do not create placeholder issues merely to reserve a number or simulate planning structure.

Issue descriptions should state the problem or desired outcome clearly enough that the work can be understood without reconstructing the conversation that created it.

## Reviews

Review the behavioural contract and architecture as well as the local diff.
Distinguish correctness problems from optional cleanup or personal taste.
Prefer concrete suggestions tied to readability, maintainability, behaviour, or an established style rule.

When a documentation or naming exercise reveals a small architectural seam, prefer the smallest change that makes the model clearer.
Do not turn review polish into a speculative redesign without a demonstrated need.

## Mechanical changes

Keep purely mechanical reorganisations, formatting changes, and renames free of behavioural edits where practical.
A mechanical change should be mechanically reviewable.
If a behaviour change becomes necessary to complete a mechanical change safely, keep it minimal and explain why it is needed.

## Refactors and cutovers

When replacing an implementation, establish behavioural parity before deleting the old path when practical.
Once the new path is established, remove obsolete compatibility scaffolding rather than maintaining two implementations indefinitely without a requirement.

## Definition of done

Before declaring a code change complete, confirm that relevant tests and documentation are updated and that applicable project checks pass.
If some checks cannot be run in the current environment, record that limitation rather than overstating verification.

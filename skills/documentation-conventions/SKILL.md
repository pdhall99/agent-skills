---
name: documentation-conventions
description: >-
  Conventions for project documentation, covering concept, architecture, task-oriented and reference documentation, terminology, diagrams and examples.
  Use this skill when writing, restructuring or reviewing project documentation, such as concept guides, architecture overviews, how-to guides or documentation examples, or when deciding what documentation a code change needs.
  Do not use it for Python docstrings or README files.
---

# Documentation conventions

## Requirements

- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Treat **must**, **always**, **do not** and **never** as hard requirements, **prefer** and **avoid** as strong defaults that may be overridden when another choice is materially clearer or simpler, and **may** as explicitly optional.
- Do not apply a convention mechanically when doing so would make the result less clear or conflict with a more specific project rule.

## Principles

Documentation should help readers form a correct mental model of the software.
Prefer precise terminology, explicit semantics, and concrete examples over broad marketing language.
Describe the system as it exists today.
Do not imply that planned capabilities already exist.

## Documentation layers

Keep different documentation purposes distinct when that improves clarity.

Use concept documentation to define important domain terms and relationships.
Use architecture documentation to explain layers, boundaries, ownership, and data flow.
Use task-oriented guides to explain how to accomplish a goal.
Use API reference to document callable interfaces and public types.
Use examples to demonstrate representative usage rather than to substitute for missing conceptual documentation.

## Concepts

Define important domain terminology explicitly.
Distinguish concepts that are easy to conflate.
Prefer one canonical term for one concept within a project.
When a term is intentionally overloaded by the wider domain, state the project's more precise usage.

Use diagrams when they make relationships easier to understand.
Prefer simple text, ASCII, or Unicode diagrams when they communicate the structure clearly.

## Architecture

Explain the major layers and the responsibilities of each layer.
Show the main pipeline or data flow when the system has one.
Call out deliberate separations between concepts that might otherwise look redundant.
Document current boundaries and known unmodelled areas without turning the architecture guide into a speculative roadmap.

## Examples

Examples should use the current public API directly.
Avoid compatibility forms, obsolete names, or internal construction paths unless the example is specifically about internals.
Keep examples focused on the concept they are intended to demonstrate.
Do not add unrelated configuration merely to make an example look realistic.

## Public API documentation

Document the supported public API rather than every importable implementation detail.
Do not maintain manual member inventories that documentation tooling can discover reliably.

## Documentation changes

Update relevant documentation when a code change alters public semantics, terminology, behaviour, or architecture.
Treat documentation changes as part of the implementation rather than as optional follow-up work when the change affects users or maintainers.

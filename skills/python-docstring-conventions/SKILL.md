---
name: python-docstring-conventions
description: >-
  Conventions for Google-style Python docstrings written in Markdown, covering summary lines, sections, classes, attributes, properties, dataclasses, Pydantic models, exceptions and when to document raised exceptions.
  Use this skill when writing, editing or reviewing Python docstrings or module, class, function, method, property or constant documentation in Python source.
  Do not use it for project documentation outside Python source.
---

# Python docstring conventions

Use Google-style docstrings for Python APIs, following the detailed rules and examples in [Python docstring style](references/docstring-style.md).
Consult that reference whenever a step below needs interpretation, and for classes, dataclasses, Pydantic models, exceptions, `Raises:` sections and overloads.

## Requirements

- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Treat **must**, **always**, **do not** and **never** as hard requirements, **prefer** and **avoid** as strong defaults that may be overridden when another choice is materially clearer or simpler, and **may** as explicitly optional.
- Do not apply a convention mechanically when doing so would make the result less clear or conflict with a more specific project rule.
- Do not create a second local docstring style unless a project has a concrete reason to override these conventions.

## Instructions

When adding or editing a docstring, apply these rules in order:

1. Decide whether the object needs a docstring at all.
2. Use triple double quotes.
3. Put the summary on one physical source line.
4. Keep the summary text itself to at most 80 characters.
5. End the summary with terminal punctuation.
6. Use **imperative mood** for functions and methods.
7. Use noun-style descriptions for classes, properties, attributes, and modules.
8. Describe exceptions as error conditions, never as `Raised when ...`.
9. Put a blank line between the summary and any body or sections.
10. Use Markdown code spans and cross-references; never use Sphinx roles.
11. Let annotations provide types.
12. Let signatures provide ordinary default values.
13. Put primary class documentation on the class, not `__init__`.
14. Omit class-level `Args:` only when constructor inputs are effectively identical to documented public attributes; otherwise make `Args:` exhaustive.
15. Put all public non-property instance state under `Attributes:`.
16. When constructor inputs and public state differ meaningfully, include complete `Args:` and complete `Attributes:` even when some entries repeat.
17. Document public class/module constants at their definitions.
18. Document methods, classmethods, and staticmethods on the methods themselves.
19. Document properties on the properties themselves.
20. Use function section order `Args:` → `Returns:`/`Yields:` → `Raises:`.
21. Treat normative constraints such as `Must ...`, `Must not ...`, explicit ranges, and explicit allowed-value sets as documented preconditions.
22. Do not infer preconditions from merely descriptive argument text.
23. Use `Yields:` for synchronous and asynchronous generators.
24. Use `Raises:` for supported failures that can occur despite satisfying documented preconditions.
25. Do not normally document exceptions caused solely by violating an explicit documented precondition.
26. Document a precondition-violation exception when the exception itself is intentionally part of the public API.
27. Do not repeat inherited method documentation unless the override changes the contract.
28. Do not add boilerplate docstrings to conventional dunder methods or private helpers.
29. Use Pydantic `Field(description=...)` only when schema-level documentation is needed.
30. Prefer concise semantic documentation over exhaustive or repetitive documentation.

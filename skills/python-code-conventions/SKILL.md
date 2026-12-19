---
name: python-code-conventions
description: >-
  Conventions for designing and writing Python code, covering API design, naming, imports and typing, functions, classes, paths, configuration, separation of concerns, dependencies, logging, command-line interfaces, error messages and exception classes.
  Use this skill when writing, refactoring or reviewing Python code, or when choosing exception types or wording error messages.
  Do not use it for docstrings, tests or the naming of validation and conversion helpers.
---

# Python code conventions

## Requirements

- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Treat **must**, **always**, **do not** and **never** as hard requirements, **prefer** and **avoid** as strong defaults that may be overridden when another choice is materially clearer or simpler, and **may** as explicitly optional.
- Do not apply a convention mechanically when doing so would make the result less clear or conflict with a more specific project rule.

## Principles

Prefer designs that make responsibilities and data flow easy to understand.
Prefer the simplest abstraction that expresses the current requirement cleanly.
Keep abstractions narrow and give each one a clear responsibility.
Do not design speculative generality for capabilities that do not yet exist.

## API design

Keep the public API deliberately small.
Export the concepts users are expected to rely on rather than every importable implementation detail.
Internal modules may remain importable without being treated as stable public API.
Declare `__all__` where it adds clarity to the intended public surface, especially in package re-export modules.
Do not add `__all__` mechanically where it would not clarify anything.
Before `1.0`, prefer improving, renaming, or removing a public API directly rather than preserving compatibility without clear value.
After `1.0`, deprecate a public API explicitly before removing it.
Provide a useful migration path and allow a reasonable deprecation period rather than maintaining obsolete aliases indefinitely.

Prefer names that describe what a value or object represents.
Use established domain terminology consistently.
Avoid names based only on incidental implementation details or current usage sites.
Avoid overloaded terms when a more precise domain term exists.
Rename internal concepts before a first public release when a clearer name materially improves the model.
Do not retain compatibility aliases before a first public release unless they provide clear value.

## Imports and typing

Use absolute imports for project code.
Avoid relative imports between project modules.

Prefer modern built-in generic forms such as `list[str]`, `dict[str, int]`, and `tuple[str, ...]`.
Prefer union syntax such as `X | None` and `A | B` over `Optional[X]` and `Union[A, B]`.
Do not use legacy aliases such as `typing.List`, `typing.Dict`, or `typing.Tuple` in modern Python code.

Use type annotations for public interfaces and non-trivial internal boundaries.
Prefer precise domain types over unstructured containers when the distinction matters to correctness or readability.
Prefer `Protocol` when an interface matters but shared implementation or nominal inheritance does not.
Use an abstract base class when nominal identity, shared implementation, or enforced inheritance is genuinely part of the design.
Use enums when a value comes from a small meaningful closed set and strings or integers would obscure the domain.
Prefer `StrEnum` when enum values need a stable string representation across serialisation, configuration, command-line, or other text-oriented boundaries.
Use an ordinary `Enum` when string interoperability is not part of the contract.

## Functions and methods

If a helper naturally belongs with a nearby object, make it a method on that object.
A helper belongs naturally with an object when it primarily expresses behaviour or invariants of that object's data.
When no object is a natural owner, prefer an ordinary module-level function.
Do not create a class merely to provide a namespace for stateless helpers.

Prefer keyword arguments at call sites when parameter names add semantic meaning.
Positional arguments are reasonable when their meaning is conventional and immediately obvious.

Prefer small functions with one clear purpose.
Extract a helper when doing so clarifies a concept, removes meaningful duplication, or isolates a reusable decision.
Do not extract a helper merely to make a short readable function appear smaller.

## Classes and data

Prefer small value objects when a concept has meaningful identity, invariants, or behaviour.
Prefer composition and ordinary functions over inheritance when polymorphism is not genuinely required.
Avoid inheritance used only to share a small amount of implementation.

Prefer immutable values where practical.
For Python value objects, prefer `@dataclass(frozen=True, slots=True)` unless mutability, inheritance, dynamic attributes, or another representation is materially more appropriate.

Keep invariants close to the object that owns them.
Validate at boundaries where invalid state can first enter the model.
Avoid repeatedly revalidating an invariant that a trusted type already guarantees.

Use `assert` for tests and internal invariants that represent programmer assumptions.
Do not use `assert` to validate caller input, external data, configuration, or expected runtime failures.
Use explicit validation and exceptions for conditions that must still be checked when Python assertions are disabled.

## Paths

Prefer `pathlib.Path` over `os.path` for new filesystem code.
Accept path-like inputs when that improves interoperability, but normalise them at a clear boundary rather than mixing several path representations throughout the implementation.
Use string paths only where an external API specifically requires them.

## Configuration

Prefer typed configuration objects over loose dictionaries once configuration is non-trivial.
A dataclass is a good default when typed storage and straightforward validation are sufficient.
Use a validation or schema library such as Pydantic when its additional validation, parsing, or schema capabilities are genuinely needed rather than merely for convenience.

Read environment variables at the application or configuration boundary.
Convert external string values into typed configuration once and pass that configuration into the rest of the system.
Avoid scattered `os.environ` or `os.getenv` access deep inside domain or library code.

## Separation of concerns

Separate independent concerns when doing so produces clearer concepts and boundaries.
Do not combine policy, geometry, persistence, rendering, or external-system details merely because one workflow currently uses them together.
Keep backend-specific or framework-specific objects at clear boundaries when the core domain does not require them.

Keep filesystem, network, database, and other external side effects behind narrow boundaries where practical.
Prefer domain logic that accepts ordinary typed values and returns ordinary typed values without performing unrelated I/O.
Use small adapters, functions, or protocols to isolate side effects when that materially improves testability or replaceability.
Do not introduce an abstraction around a side effect merely for ceremony when a narrow function already provides a clear boundary.

Accept small, readable duplication when the alternative is a premature or misleading abstraction.
Consolidate repeated code when the repeated code represents the same concept and should evolve together.

## Dependencies

Prefer the Python standard library when it provides a clear, maintainable solution.
Prefer fewer dependencies, especially for small pieces of functionality.
Do not avoid a well-maintained dependency when implementing the same capability locally would add substantial complexity, maintenance burden, or risk.
Treat dependency decisions as engineering trade-offs rather than dependency count as an absolute goal.

## Logging

Include useful logging throughout substantive code so important operations, decisions, recoveries, and failures are observable.
Do not add log messages merely to narrate obvious control flow.

Create a module-level logger with:

```python
import logging

logger = logging.getLogger(__name__)
```

Library code must never configure logging handlers.
Library code should not take ownership of application-wide logging configuration.
Leave handler, formatter, and output-destination configuration to the consuming application or executable entry point.

Use logging levels according to the significance of the event.
Use debug logging for detailed diagnostic context, informational logging for meaningful lifecycle events, warning logging for unexpected but recoverable conditions, and error or exception logging for failures that need attention.
Avoid unnecessarily noisy logging in tight loops or routine low-level operations.

## Command-line interfaces

Keep a command-line interface as a thin adapter over the Python API.
The CLI layer may parse arguments, validate CLI-specific syntax, format user-facing output, and translate failures into exit status.
Core business logic should live in reusable Python functions and objects rather than in command handlers.
Prefer testing domain behaviour through the Python API and adding focused CLI tests for argument handling and presentation behaviour.

## Tooling

Follow the repository formatter, linter, and type checker when configured.
Do not hand-format code in ways that fight the configured tooling.

## Errors

### Principles

Error messages should be concise, specific, and useful to the person who can act on them.
Prefer messages that identify the failing location, state the expected condition, and show the actual value.

### Validation errors

Use this as the default shape for validation errors:

```text
{location}: expected {expected}, got {actual}
```

For example:

```python
raise ValueError(
    f"value: expected a finite JSON-serializable float, got {value!r}"
)
```

The template is a default rather than an absolute requirement.
Do not force it when another form is materially clearer.

### Locations

Use a semantic location that identifies the failing value precisely.
Prefer the name used by the caller or domain model rather than an internal temporary variable.

Simple locations are often parameter or attribute names:

```text
page_number: expected a positive integer, got 0
```

Nested locations are encouraged when they make the failure easier to find:

```text
pages[2].page_ref.document_ref: expected DocumentRef('source'), got DocumentRef('other')
```

Use indexing and field notation consistently when describing nested structures.

### Expected values

Describe the semantic constraint rather than merely repeating a Python type when the constraint is richer than the type.

Prefer:

```text
scale: expected a positive finite number, got -1.0
```

rather than:

```text
scale: expected float, got -1.0
```

Use ranges and allowed sets when they are the clearest expression of the contract.

For example:

```text
index: expected a value in [0, 4), got 4
mode: expected one of {'strict', 'repair'}, got 'loose'
```

### Actual values

Use `repr()`-style formatting, usually via `!r`, when it makes the actual value unambiguous.
This is especially useful for strings, `None`, enums, identifiers, and structured values.

For type errors, reporting the actual type name may be clearer than printing a large value.
For example:

```text
config: expected a mapping, got list
```

### Relational errors

Use the standard template when a relational failure still has a natural location, expectation, and actual value.

For example:

```text
specs: expected page counts totalling 12, got 10
```

Do not distort a genuinely relational error merely to manufacture a single actual value.
A direct sentence may be clearer when the failure concerns the relationship between several values.

### Operational errors

Operational failures such as missing files, unavailable resources, or external-service errors do not need to use the validation template.
State what operation failed and include the context needed to act on the failure.

### Multiple validation failures

When an object can report several independent validation failures meaningfully at once, preserving multiple diagnostics may be better than failing at the first problem.
Keep each individual diagnostic concise and consistent.

### Exception classes

Prefer standard built-in exception types for ordinary validation and programming errors.
Use `ValueError`, `TypeError`, `KeyError`, and other built-ins when they describe the failure category adequately.

Introduce a custom exception when callers need to distinguish a domain failure programmatically from other failures.
A custom exception is especially useful when callers are expected to catch a stable domain category or when the exception carries meaningful structured state.
Do not create a custom exception merely to give an ordinary validation failure a more specific message.

Treat a public custom exception as part of the API contract.
Choose its name and inheritance so callers can handle it at the appropriate level of specificity.
Do not rely on prose alone to distinguish error categories that callers are expected to handle differently.

# Python docstring style

Use **Google-style docstrings** for Python APIs.

This guide defines project-specific conventions on top of the generic Google Python docstring style.
Where this guide is silent, follow the Google style.

These rules are intended to be followed consistently by both humans and coding agents.

## Core principles

- Document the **public API**, not the implementation.
- Document semantics, constraints, units, side effects, normalisation, coercion, and other non-obvious behaviour.
- Let signatures and type annotations carry information they already express clearly.
- Do not duplicate information merely to fill a docstring section.
- Omit sections that add no useful information.
- Write docstrings in **Markdown**, while using Google-style section headings such as `Args:`, `Returns:`, `Yields:`, `Raises:`, and `Attributes:`.
- Keep class docstrings useful on their own in `help(Class)`, IPython/Jupyter `Class?`, and generated mkdocstrings documentation.

## Summary lines

Every docstring starts with a concise summary on one physical source line.

The summary:

- should not exceed 80 characters of **summary text**, excluding indentation and the surrounding `"""`;
- must also respect the project's ordinary source-code line-length rules;
- ends with a period, question mark, or exclamation point;
- is followed by a blank line before additional prose or sections.

Use triple double quotes:

```python
"""Return the current annotation state."""
```

### Grammatical style

Use these forms consistently.

**Functions and methods:** imperative mood.

```python
"""Load a dataset."""
"""Return the current document."""
"""Create a session from a JSONL dataset."""
```

Do not use third-person indicative summaries:

```python
"""Loads a dataset."""
```

**Classes:** a noun phrase describing what an instance represents.

```python
"""A half-open interval over a sequence."""
"""An annotation session for a dataset."""
```

Avoid redundant wording such as:

```python
"""A class representing an annotation session."""
```

**Properties and attributes:** a noun phrase describing the value.

```python
"""The identifier of the current document."""
"""The area of the rectangle."""
```

**Exceptions:** a concise description of the represented error condition.

```python
"""A scheme name cannot be resolved."""
"""A tag sequence fails strict validation."""
```

Do not use `Raised when ...` in exception class docstrings.

**Modules:** a concise noun phrase describing the module's purpose or contents.

```python
"""Public exception hierarchy for spanwend."""
"""Annotation-session orchestration."""
```

Avoid boilerplate such as `This module contains ...` unless it adds useful meaning.

## Formatting and wording

Use complete, grammatical descriptions with normal punctuation.

```python
Args:
    path: Dataset to load.
    limit: Maximum number of records to return.
```

Use Python spellings for Python values:

```text
`True`
`False`
`None`
```

Prefer:

```python
enabled: If `True`, enable overlapping spans.
```

over:

```python
enabled: If true, enable overlapping spans.
```

Do not normally restate defaults already visible in the signature:

```python
def load(*, strict: bool = True) -> None:
```

Prefer:

```python
strict: Whether to reject malformed records.
```

over:

```python
strict: Whether to reject malformed records. Defaults to `True`.
```

Mention the default only when its behavioural significance is not obvious from the signature.

## Markdown and cross-references

Docstring prose uses Markdown, not reStructuredText.

Use Markdown code spans for Python names and values:

```python
"""Write the current state to `output_path`."""
```

Do not use reStructuredText/Sphinx roles:

```python
"""Write the state using :meth:`save`."""
"""Return a :class:`Document`."""
"""Use :mod:`spanwend.validation`."""
```

### API cross-references

Use an mkdocstrings Markdown cross-reference when a generated hyperlink is useful:

```python
"""Resume a session with [`from_jsonl`][spanmark.AnnotationSession.from_jsonl]."""
```

Use the fully qualified identifier used by the generated API documentation.

For an ordinary local mention where a hyperlink adds little value, prefer a simple code span:

```python
"""Behave like `save` followed by close."""
```

Cross-references should therefore be **intentional**, not automatic.

Do not use Sphinx roles such as:

- `:meth:`
- `:func:`
- `:class:`
- `:mod:`
- `:attr:`

Use single backticks for ordinary Markdown code spans.
Use longer backtick delimiters only when the content itself contains a backtick.

## Modules

Public modules should normally have a short module docstring describing their purpose.

```python
"""Public validation API."""
```

Do not maintain manual inventories of functions or classes in the module docstring.
Public members document themselves and are discovered by the documentation generator.

Module-level behaviour that materially affects use of the API may be explained in additional prose.

## Classes

The **class docstring is the primary documentation for a class as a public API**.

This applies to:

- ordinary Python classes;
- dataclasses;
- Pydantic models;
- classes with handwritten constructors;
- classes with generated constructors.

### `__init__`

Do not add separate `__init__` docstrings to project-owned classes.

Put caller-relevant initialisation semantics in the class docstring instead.

```python
class Parser:
    """A parser for tagged sequences.

    Args:
        scheme: Scheme used to interpret the input tags.

    Attributes:
        diagnostics: Diagnostics produced by the most recent parse.
    """
    def __init__(self, scheme: str) -> None:
        ...
```

An `__init__` docstring is appropriate only when maintaining an external or inherited API whose documentation must specifically remain attached to `__init__`, or when a required tool explicitly depends on it.

Do not duplicate the same documentation at both class and `__init__` level.

### Constructor arguments

A class-level `Args:` section is optional, but when present it is **exhaustive**.
List every constructor parameter that callers can supply, other than `self`, in signature order.
Do not use `Args:` for only the subset of parameters with unusual behaviour.

When the constructor inputs and public instance attributes are effectively the same API — the same concepts under the same names with substantially the same meanings — omit `Args:` and document them once under `Attributes:`.
The constructor signature already shows that those values are inputs.

A simple value object therefore usually needs no `Args:` section:

```python
@dataclass(frozen=True, slots=True)
class Span:
    """A half-open interval over a sequence.

    Attributes:
        start: Inclusive start offset.
        end: Exclusive end offset.
    """

    start: int
    end: int
```

Do not write duplicate sections when the two interfaces are completely redundant:

```python
Args:
    start: Inclusive start offset.
    end: Exclusive end offset.

Attributes:
    start: Inclusive start offset.
    end: Exclusive end offset.
```

When the constructor input API and resulting public state differ meaningfully, document **both interfaces completely**.
This includes differences caused by constructor-only inputs, different names, derived attributes, normalisation, preprocessing, aliases, coercion, or one input initialising several pieces of public state.

For example:

```python
class Customer:
    """A customer profile.

    Args:
        raw_name: Customer name before normalization.
        email: Customer email address.
        active: Whether the customer is active.

    Attributes:
        name: Normalized customer name.
        email: Customer email address.
        active: Whether the customer is active.
    """

    def __init__(
        self,
        raw_name: str,
        email: str,
        active: bool = True,
    ) -> None:
        ...
```

Here `email` and `active` are intentionally repeated.
Once `Args:` is needed because the input and state APIs are not completely redundant, completeness and predictable section semantics take precedence over avoiding repetition.

Do not move only the exceptional constructor parameters into prose as a substitute for complete `Args:` documentation.

### Attributes

Use class-level `Attributes:` for **public, non-property instance state**.

Describe the meaning of the resulting attribute, not merely the input used to initialise it.

```python
class Job:
    """A background job.

    Attributes:
        name: Human-readable job name.
        status: Current execution status.
        attempts: Number of execution attempts made so far.
    """
```

An attribute does not need to correspond to a constructor argument.

Do not list:

- private implementation attributes;
- properties;
- class-level constants or `ClassVar` values.

### When `Args:` and `Attributes:` share a name

When a class has both `Args:` and `Attributes:`, each section is complete independently.
A same-named concept therefore appears in both sections when it is both a constructor parameter and public instance state.

Use different descriptions when construction and resulting state have meaningfully different semantics:

```python
class Client:
    """A client for a remote service.

    Args:
        endpoint: Endpoint used for the initial connection.

    Attributes:
        endpoint: Endpoint currently used for requests.
    """
```

If a shared name has substantially identical semantics in both interfaces, repeating the same concise description is acceptable.

Omit `Args:` only when the constructor inputs as a whole are effectively identical to the documented public attributes.
Do not omit individual entries from either section merely to reduce duplication.

## Class and module constants

Public class-level constants and `ClassVar` values are not instance attributes and therefore do not belong in the class-level `Attributes:` section.

When a public constant needs explanation, document it at its definition:

```python
class Session:
    """An annotation session."""
    AUTOSAVE_LIMIT: ClassVar[int] = 1_000_000
    """The autosave size threshold in bytes."""
```

Use the same pattern for public module-level constants:

```python
DEFAULT_TIMEOUT = 5.0
"""The default network timeout in seconds."""
```

Do not add documentation to self-explanatory private constants merely for completeness.

## Methods

Methods document themselves.

This applies equally to:

- instance methods;
- `@classmethod`s;
- `@staticmethod`s;
- asynchronous methods.

Do not list methods manually in the class docstring.

```python
class Span:
    """A half-open interval over a sequence."""

    @classmethod
    def from_length(cls, start: int, length: int) -> "Span":
        """Create a span from a start offset and length.

        Args:
            start: Inclusive start offset.
            length: Number of covered positions.
        """
        ...
```

A particularly important method may be mentioned briefly in class prose when doing so explains intended usage:

```python
"""A half-open interval over a sequence.

Use [`from_length`][package.Span.from_length] when input is expressed as a
start offset and length.
"""
```

The method still documents its own API.

## Functions and methods

Follow normal Google-style sections where they add useful information.

Use the following core section order:

1. `Args:`
2. `Returns:` or `Yields:`
3. `Raises:`

For classes, use:

1. `Args:` when needed;
2. `Attributes:` when needed;
3. `Raises:` when construction has interface-relevant failure modes.

Long explanatory prose comes before these sections.

### `Args:`

When an `Args:` section is present, make it exhaustive.
For functions and methods, list every caller-supplied parameter in signature order.
For class-level constructor documentation, list every caller-supplied constructor parameter in signature order.
Do not use a partial `Args:` section to document only unusual parameters.

Document:

- meaning;
- constraints;
- units;
- accepted special values;
- non-obvious coercion or normalisation;
- significant side effects on mutable inputs.

Do not repeat annotated types.

```python
def load(path: Path, retries: int = 3) -> bytes:
    """Load a file.

    Args:
        path: File to load.
        retries: Maximum number of retry attempts.
    """
```

For `*args` and `**kwargs`, use their actual parameter names as required by generic Google style.

### Explicit preconditions

An `Args:` description defines an **explicit precondition** when it uses normative wording that directly constrains valid caller input.

Typical forms include:

```python
length: Number of positions. Must be non-negative.
labels: Labels to use. Must contain at least one unique value.
mode: Parsing mode. Must be one of `strict` or `repair`.
path: Input path. Must not refer to a directory.
```

Equivalent unambiguous normative wording also counts, for example:

```python
index: Zero-based index in the range `[0, len(items))`.
```

Descriptions that merely identify or characterise an argument do **not** automatically define a precondition:

```python
name: Registered scheme name.
path: JSONL input dataset.
label: Annotation label.
```

Do not infer an undocumented precondition merely because a description suggests what valid values will usually look like.

This distinction is used when deciding what belongs in `Raises:`.

### `Returns:`

Describe the semantics of the result when they are not already adequately expressed by the summary and return annotation.

A `Returns:` section may be omitted when the summary already says everything useful:

```python
def current_user() -> User:
    """Return the currently authenticated user."""
```

Do not add a `Returns:` section for a function that only returns `None`.

Treat a tuple as one return value:

```python
def dimensions() -> tuple[int, int]:
    """Return the image dimensions.

    Returns:
        A `(width, height)` pair measured in pixels.
    """
```

Do not document tuple elements as separate return values.

### `Yields:`

Use `Yields:` instead of `Returns:` for any generator API, including:

- synchronous generators;
- generator methods;
- asynchronous generators returning `AsyncIterator` or `AsyncGenerator`.

Describe each value produced by iteration:

```python
def users() -> Iterator[User]:
    """Iterate over active users.

    Yields:
        Each active user in database order.
    """
```

The same rule applies to an asynchronous generator:

```python
async def events() -> AsyncIterator[Event]:
    """Iterate over incoming events.

    Yields:
        Each event as it becomes available.
    """
```

Do not describe a generator merely as returning a generator or iterator object when the useful API contract is what it yields.

### `Raises:`

Document exceptions that form part of normal, caller-relevant use of the API.

The mechanical rule is:

1. If failure can occur for input that satisfies all **explicitly documented preconditions**, document that failure when it is part of the supported public contract.
2. If failure occurs solely because the caller violated an **explicit precondition** documented in `Args:` or surrounding prose, do not normally duplicate that failure under `Raises:`.
3. Document such a precondition violation anyway only when the exception itself is intentionally part of the API — for example, callers are expected to catch a particular custom exception or the exception conveys information beyond "the argument was invalid."

For example:

```python
def resolve_scheme(name: str) -> Scheme:
    """Resolve a scheme by name.

    Args:
        name: Registered scheme name.

    Returns:
        The resolved scheme.

    Raises:
        UnknownSchemeError: If no registered scheme has the requested name.
    """
```

`name: Registered scheme name.` describes the argument but does not state that the caller must provide a name that is already known to resolve.
Resolution failure is therefore a normal API outcome and belongs in `Raises:`.

By contrast:

```python
def from_length(start: int, length: int) -> Span:
    """Create a span from a start offset and length.

    Args:
        start: Inclusive start offset.
        length: Number of covered positions. Must be non-negative.
    """
```

does not also need:

```python
Raises:
    ValueError: If `length` is negative.
```

because `Must be non-negative` is an explicit precondition and the `ValueError` merely reports its violation.

Do not use `Raises:` as an inventory of every exception the implementation might produce.

The same rules apply to constructor-related `Raises:` sections on class docstrings.

## Properties

Document properties on the property itself.

Do not duplicate properties under class-level `Attributes:`.

Describe the value as an attribute rather than describing the getter operation:

```python
@property
def area(self) -> float:
    """The area of the rectangle."""
```

Prefer this over:

```python
"""Return the area of the rectangle."""
```

Public properties should have docstrings unless their meaning is completely self-evident and no useful documentation can be added.

## Dataclasses

Use the same class-level rules as for ordinary classes.

```python
@dataclass(frozen=True, slots=True)
class Diagnostic:
    """A problem found while analyzing a sequence.

    Attributes:
        index: Index at which the problem was detected.
        message: Human-readable description of the problem.
    """

    index: int
    message: str
```

Generated constructors do not receive separate documentation.

When a dataclass constructor differs meaningfully from its public instance state, use complete `Args:` and `Attributes:` sections.
An `InitVar` is one common reason for the two interfaces to differ.

```python
@dataclass
class User:
    """A normalized user identity.

    Args:
        raw_name: User name before normalization.

    Attributes:
        name: Normalized user name.
    """

    raw_name: InitVar[str]
    name: str = field(init=False)

    def __post_init__(self, raw_name: str) -> None:
        self.name = raw_name.strip()
```

If all generated constructor parameters correspond directly to same-named public fields with the same meanings, omit `Args:` and document those fields under `Attributes:` only.

## Pydantic models

Use the same class-level rules as for ordinary classes and dataclasses.

```python
class User(BaseModel):
    """A registered user.

    Attributes:
        name: Display name shown to other users.
        active: Whether the account is active.
    """

    name: str
    active: bool = True
```

Document the validated model state under `Attributes:`.

When the caller-facing model input API differs materially from the validated public state, use complete `Args:` and `Attributes:` sections.
Differences may arise from:

- aliases;
- coercion;
- preprocessing;
- constructor-only concepts.

If the input API and validated public state are effectively identical, omit `Args:` and document the fields under `Attributes:` only.

### `Field(description=...)`

Pydantic `Field(description=...)` is schema documentation.

Use it when a description needs to appear in generated JSON Schema, OpenAPI, or another schema consumer.

```python
class User(BaseModel):
    """A registered user.

    Attributes:
        display_name: Name displayed to other users.
    """

    display_name: str = Field(
        description="Name displayed to other users.",
    )
```

Duplication between `Attributes:` and `Field(description=...)` is acceptable when both Python API documentation and generated schemas need the same information.

Do not use `Field(description=...)` merely as a substitute for Python API documentation.

## Exceptions

Exception class docstrings describe the error condition represented by the exception.

Prefer:

```python
class UnknownSchemeError(SpanwendError, ValueError):
    """A scheme name cannot be resolved."""
```

over:

```python
class UnknownSchemeError(SpanwendError, ValueError):
    """Raised when a scheme name cannot be resolved."""
```

Likewise, prefer:

```python
class SpanwendError(Exception):
    """An error reported by spanwend."""
```

over:

```python
"""Base class for errors raised by spanwend."""
```

The inheritance hierarchy already communicates that it is a base class.

Public state carried by an exception belongs under `Attributes:`:

```python
class InvalidTagSequenceError(SpanwendError, ValueError):
    """A tag sequence fails strict validation.

    Attributes:
        diagnostics: Complete deterministic validation diagnostics.
    """
```

## Overridden methods

Do not add a docstring merely to repeat an inherited contract.

If an override preserves the parent method's documented behaviour, inherited documentation is sufficient where tooling supports it.

Add a docstring when the override materially changes, narrows, or extends the public contract:

```python
@override
def close(self) -> None:
    """Close the resource after pending writes have completed."""
```

Do not write boilerplate such as:

```python
"""See base class."""
```

## Protocol and special methods

Standard protocol methods and dunder methods do not need docstrings when their behaviour is conventional and already clear from the class documentation.

Examples include:

```python
__enter__
__exit__
__iter__
__aiter__
__len__
__repr__
```

Document a special method only when its public behaviour is non-obvious or materially differs from normal protocol expectations.

Do not add docstrings merely because a coding agent encounters an undocumented dunder method.

## Overloads

Do not duplicate the same docstring on individual `@overload` declarations.

Document the public callable once, normally on its implementation.

The docstring should explain meaningful differences between overload forms when those differences are not obvious from their signatures.

## Private helpers

Private functions, methods, classes, and attributes do not require docstrings merely for completeness.

Add a private docstring when the object's contract or behaviour is non-obvious and the documentation genuinely helps maintainers.

Use code comments, rather than docstrings, for:

- implementation rationale;
- algorithmic details;
- invariants internal to the implementation;
- explanations of tricky code that callers do not need to know.

## Section selection

Do not create empty or redundant sections.

For example, prefer:

```python
def records(self) -> list[dict[str, Any]]:
    """Return the complete current annotated dataset."""
```

over:

```python
def records(self) -> list[dict[str, Any]]:
    """Return the complete current annotated dataset.

    Returns:
        The complete current annotated dataset.
    """
```

A short docstring is preferable to a mechanically complete but repetitive one.

## Tooling assumptions

The documentation stack uses:

- Google-style parsing;
- mkdocstrings/Griffe for Python API extraction;
- Markdown for docstring markup;
- Zensical for site generation.

Source docstrings must remain useful without the documentation site, particularly through `help(...)` and IPython/Jupyter introspection.

Do not rely on Sphinx/reStructuredText roles or on documentation-generator behaviour to supply information omitted from the class docstring.

---
name: python-validation-conventions
description: >-
  Conventions for naming and implementing validation, parsing, coercion and normalisation helpers and domain types in PD Hall's Python libraries, covering verb choice, contracts, annotations, runtime policies, error messages and tiers.
  Use this skill when writing, changing or reviewing public functions, classes or constructors in PD Hall's Python libraries, and when writing, naming or reviewing functions that check, parse, coerce, normalise or convert values, or domain types whose constructors enforce invariants, in those libraries.
  Do not use it for libraries that use a third-party validation library such as Pydantic or attrs validators.
---

# Python validation API conventions

Normative conventions for naming and implementing validation, parsing, coercion and normalisation code in PD Hall's Python libraries.
No third-party validation libraries are used.

## Requirements

- Apply these conventions to PD Hall's Python libraries: repositories owned by `pdhall99`, or projects whose `.copier-answers.yml` gives a `_src_path` naming `python-project-template`.
  For any other library, do not apply them unless the user asks; follow the library's own conventions instead.
- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Apply every rule here as a requirement, without exceptions.
  There are no recommendations.
- If a case is not covered, ask the user rather than improvising.

Rules are numbered so that code review can cite them ("violates V3").
The reasons for the main design choices are in [Rationale](references/rationale.md).
Consult it when a rule's purpose affects how to apply it.

Examples target Python 3.11+.

---

## 1. Choosing the verb

The verb follows from the function's signature and behaviour.
Walk these questions in order; **the first match decides the verb**.

```text
1. Returns bool, answering a question about its arguments?
     "would parse_x / coerce_x accept this?"         → is_valid_<x>
     "does it contain / possess something?"          → has_<x>
     "is an operation permitted or possible now?"    → can_<x>
     otherwise                                       → is_<x>

2. Creates or changes external state (filesystem, registry, cache)
   until a condition holds?                          → ensure_<x>

3. Checks without constructing — returns None, or returns its argument unchanged?
     a. checks a relationship between two or more values     → validate_<aggregate>, returns None
     b. checks one value against a numbers.* ABC             → validate_<x>, returns None
     c. checks one value                                     → require_<x>, returns the same object

4. Returns a view or wrapper that shares state with its input?   → as_<x>

5. Return annotation equals parameter annotation (T -> T)?       → normalize_<x>
   (IntLike counts as int and FloatLike as float; see A3)

6. Sole input type is str, bytes, or str | bytes?                → parse_<x>

7. Cannot raise TypeError or ValueError for any argument
   that satisfies its annotation?                                → to_<x>

8. Otherwise                                                     → coerce_<x>
```

**V1.** A function is named for its outermost caller-visible contract.
What it does internally does not affect its name.
For example, `coerce_timeout()` may call `parse_duration()` and `require_positive()`.

**V2.** A `str -> str` function is `normalize_` (step 5), even if it rejects some inputs.
If the function should be called `parse_`, make it return a domain type (§4).

**V3.** `require_` must return the identical object it received (`result is value`).
If the function ever returns a different object, step 3 does not apply to it.

**V4.** A single-value check is always `require_`, even when the caller ignores the return value.
The only single-value `validate_` helpers are runtime checks against `numbers.*` ABCs (step 3b), because no accurate static return type exists for them (§5, A3).

### Choosing the noun

**V5.** The noun names what is being checked or produced:

| Kind | Form | Examples |
| --- | --- | --- |
| a type | the type's name | `require_int`, `require_date`, `is_path` |
| a property | adjective phrase | `require_positive`, `require_finite`, `require_non_empty` |
| a concept | noun | `parse_date`, `normalize_mass_ratio`, `coerce_timeout` |
| a relationship | the aggregate's noun | `validate_date_range`, `validate_bounds` |
| a relationship (predicate) | relationship adjective | `is_ordered` |

**V6.** Negated properties always use `non_`: `non_negative`, `non_empty`.
Never `not_`, `nonneg` or `nonempty`.

**V7.** `is_valid_<x>` asks whether a value would be accepted by `parse_<x>` / `coerce_<x>` / `X.parse`.
`is_<x>` asks whether a value already *is* an `x` or has property `x`.

### Worked classifications

| Function | Signature | Step | Why |
| --- | --- | --- | --- |
| `is_valid_email` | `str -> bool` | 1 | would `parse_email` accept it? |
| `ensure_directory` | `Path -> Path` | 2 | creates the directory |
| `validate_date_range` | `date, date -> None` | 3a | relationship |
| `validate_real` | `object -> None` | 3b | `numbers.Real` check |
| `validate_integral` | `object -> None` | 3b | `numbers.Integral` check |
| `require_int` | `object -> int` | 3c | same object, narrowed |
| `require_directory` | `Path -> Path` | 3c | same object; no side effects |
| `as_readonly` | `dict[K, V] -> Mapping[K, V]` | 4 | `MappingProxyType` shares state |
| `normalize_email` | `str -> str` | 5 | T -> T |
| `normalize_hostname` | `str -> str` | 5 | T -> T, even though it rejects input (V2) |
| `normalize_path` | `Path -> Path` | 5 | `expanduser().resolve()` |
| `normalize_int` | `IntLike -> int` | 5 | T -> T via the scalar alias (A3) |
| `normalize_float` | `FloatLike -> float` | 5 | T -> T via the scalar alias (A3) |
| `normalize_mass_ratio` | `FloatLike -> float` | 5 | T -> T via the scalar alias (A3) |
| `parse_date` | `str -> date` | 6 | text representation |
| `to_path` | `str \| os.PathLike[str] -> Path` | 7 | cannot fail |
| `coerce_date` | `date \| str -> date` | 8 | union, can fail |
| `coerce_mass_ratio` | `float \| Decimal \| Fraction -> float` | 8 | union, can fail |
| `coerce_timeout` | `float \| timedelta \| str -> timedelta` | 8 | union, can fail |

---

## 2. Contract of each verb

| Verb | Returns | On failure | Additional rules |
| --- | --- | --- | --- |
| `is_` `has_` `can_` | `bool` | `False` for in-domain input | P1, P2 |
| `ensure_` | the established thing, or `None` | raises | only for side effects |
| `validate_` | `None` | `TypeError` / `ValueError` | only steps 3a and 3b |
| `require_` | the identical object | `TypeError` / `ValueError` | V3; exactly one value argument |
| `as_` | a view sharing state | `TypeError` only | no copying |
| `normalize_` | canonical `T` | `TypeError` / `ValueError` | C1 |
| `parse_` | semantic value | `TypeError` / `ValueError` | C1 |
| `to_` | converted value | `TypeError` only (out-of-annotation input) | C1 |
| `coerce_` | canonical value | `TypeError` / `ValueError` | C1, C2 |

**P1.** A predicate's parameter annotations declare its domain.
For in-domain input it returns `False` on a negative answer and must not raise `ValueError`.
For out-of-domain input it may raise `TypeError`.

**P2.** When both `is_valid_<x>` and `parse_<x>` (or `X.parse`) exist, the predicate must be implemented by calling the parser and catching `ValueError`.
When both `is_<x>` and `require_<x>` exist, the requirement must be implemented using the predicate.
Each rule has one implementation.

**P3.** A predicate whose parameter is `object` and which tests a type must return `TypeIs[T]`.
Libraries that support Python older than 3.13 use `TypeGuard[T]` instead.

```python
def is_path(value: object) -> TypeIs[Path]:
    return isinstance(value, Path)
```

**C1.** Conversions establish that the input belongs to the accepted type domain, convert to the canonical representation, then apply value-level checks to that canonical value (see `normalize_mass_ratio` in the [reference implementation](references/example/_validation.py)).

**C2.** `coerce_` must raise `TypeError` for an input type outside its accepted set, and `ValueError` for an accepted type with an unacceptable value.

---

## 3. Forbidden names

| Don't use | Use instead |
| --- | --- |
| `check_`, `verify_`, `assert_` | `require_` or `validate_` |
| `validate_*` returning `bool` | `is_*` / `is_valid_*` |
| `require_*` that converts | `normalize_` / `to_` / `coerce_` |
| `require_*` with two or more value arguments | `validate_<aggregate>` |
| `ensure_*` without side effects | `require_` |
| `sanitize_`, `clean_` | `normalize_` |
| `convert_`, `cast_`, `make_`, `get_` (for conversions) | the verb from §1 |
| `try_parse_*`, `*_or_none` | `is_valid_*`, or catch `ValueError` at the call site |
| `to_*` that can raise `ValueError` | `coerce_` or `parse_` |

**N1.** The `assert` statement must not be used to validate arguments or external data, because it is removed under `python -O`.
It is allowed only in tests and for internal invariants that indicate bugs.

---

## 4. Domain types

**D1.** If two or more values jointly represent one concept that has an invariant (a date range, a pair of bounds, a probability distribution), and that invariant would otherwise be enforced in more than one place, they must be represented as a domain type (usually a frozen dataclass).
The type's constructor enforces the invariant, so construction succeeds only for valid states.
Values that merely travel together are not a domain concept, however often they are passed as a pair.

**D2.** Once a concept has a domain type:

- its checks live in `__init__` / `__post_init__`;
- parsing from `str` is the classmethod `X.parse(text)`;
- other incoming conversions are classmethods `X.from_<source>(...)`;
- outgoing conversions are methods `x.to_<target>()`;
- no free `validate_x`, `require_x`, `normalize_x` or `parse_x` exist for that concept.

**D3.** Only two kinds of free function may exist alongside a domain type: `is_valid_<x>`, implemented via `X.parse` (P2), and `coerce_<x>`, which serves a public boundary that accepts a union and must delegate to the type's constructors.

**D4.** Domain type constructors carry the same obligations as tier-2 helpers (T2): full type checks followed by value checks.

**D5.** A relationship check is a free `validate_<aggregate>` in two cases: the values form one concept but the invariant is enforced in only one place (once a second place needs it, D1 applies), or the values are separate concepts that merely have to agree, such as `references` and `predictions` of equal length.
The second case stays a free function no matter how many places use it.

**D6.** Domain-type fields are annotated with canonical types (`int`, `float`), never scalar aliases.
Conversion from an alias happens before construction, in a tier-2 helper or a `from_` classmethod.

---

## 5. Annotations

**A1.** A parameter annotation states what the library promises to accept.
A value that merely happens to work at runtime is unsupported.

**A2.** A return annotation states what the caller receives on success.

**A3. Numbers.** Every library accepts NumPy integer and floating scalars.
Numeric parameters at a boundary (public functions, tier-2 helpers and `from_` classmethods) must be annotated with the scalar aliases `IntLike` and `FloatLike`, never with bare `int` or `float`.
Below the boundary everything is canonical: return annotations, stored values (including domain-type fields, D6), tier-1 property helpers such as `require_positive`, and implementation functions (T5) all use `int` or `float`.
The aliases are defined once per library, exactly as in [`_typing.py`](references/example/_typing.py), and NumPy is imported only under `TYPE_CHECKING`, so they never add a runtime dependency.

`numbers.*` ABCs must not appear in annotations.
At runtime, `normalize_int` and `normalize_float` establish the type domain through `validate_integral()` and `validate_real()`, which accept anything registered with `numbers.Integral` or `numbers.Real`.
Values that pass those checks but are outside the annotation (e.g. `Fraction`) are defensive tolerance, not supported API: callers must not rely on them and docstrings must not promise them.
If further numeric types are deliberately supported, they must appear in the annotation, which makes the operation `coerce_` (e.g. `coerce_mass_ratio(value: FloatLike | Decimal | Fraction) -> float`).
Arrays, including 0-d arrays, are not scalars, and scalar helpers reject them with `TypeError`.

**A4.** Do not list a subclass alongside its base (write `date`, not `date | datetime`).
Subclasses the function accepts or rejects are documented in the docstring.

**A5.** Helper parameters are never `Optional` (see G5).

---

## 6. Global runtime policies

**G1. Type before value.** A helper that accepts arbitrary input first establishes the type (raising `TypeError`) and then checks the value (raising `ValueError`).

**G2. Meaning-changing subclasses are rejected by type helpers.** `bool` and `numpy.bool_` are rejected wherever an integer or real number is expected.
(`numpy.bool_` is not a subclass of `bool`, but it is not registered with the `numbers` ABCs either, so the A3 checks already exclude it.)
`datetime` is rejected wherever `date` is expected.
Conversions (`coerce_`) may accept these subclasses explicitly.
When a new such pair is found, report it to the user so that this list can be extended.

**G3. Floats.** Tier-2 numeric `normalize_` and `coerce_` helpers reject NaN and ±inf via `require_finite`.
A concept that admits infinity says so in its name or docstring, and still rejects NaN.
Every comparison in a float check must be written so that NaN fails: `if not value > 0:`, never `if value <= 0:`.

**G4. Overflow.** Converting to `float` can raise `OverflowError` (e.g. `float(10**400)`).
Conversions must wrap it in `ValueError`.

**G5. None.** Helpers never accept `None`.
Optional arguments are handled at the call site:

```python
timeout = None if timeout is None else coerce_timeout(timeout)
```

**G6. Stored collections.** A caller-supplied collection that the library stores must be copied into an immutable type (`tuple`, `frozenset`).
The helper that makes the copy is a conversion, named by §1.

---

## 7. Errors

E1–E4 apply to validation helpers and domain-type constructors.
Within that scope, they take precedence over general error-message and exception conventions.

**E1.** Helpers raise only `TypeError` and `ValueError`.
Use `TypeError` when the value's type is outside the accepted set, and `ValueError` when the type is acceptable but the value is not.
No custom exception classes.

**E2.** Lower-level exceptions (from `int()`, `date.fromisoformat()`, `float()`, …) must be caught and re-raised as E1 exceptions with the standard message, chained with `raise ... from exc`.

**E3.** Message formats:

```text
TypeError     f"{name}: expected {expected}, got {type(value).__name__}"
ValueError    f"{name}: expected {constraint}, got {reprlib.repr(value)}"
relationship  f"{name}: {what is wrong, with values via reprlib.repr}"
```

`expected` is a type name, such as `int` or `Path`, or a lower-case noun phrase, such as "a positive number"; `constraint` is a lower-case noun phrase, such as "an ISO 8601 date".
A `TypeError` message never includes the value's repr.
`reprlib.repr` is always used for values because it truncates long ones.

**E4.** Helpers for sensitive values (passwords, tokens, keys) omit the `got …` clause.

---

## 8. Tiers and placement

**T1. Tier 1: generic building blocks.** These are named after a type or property (`require_int`, `require_date`, `normalize_float`, `require_positive`) and take a **required** keyword-only `name: str`.
Type helpers either establish a type (`require_int`, `require_date`, `validate_integral`, `validate_real`) or establish it and convert to the canonical type (`normalize_int`, `normalize_float`).
Property helpers assume the type has already been established and must not re-check it.

**T2. Tier 2: domain helpers.** These are named after a concept (`parse_date`, `normalize_mass_ratio`, `coerce_timeout`) and take a keyword-only `name: str` whose **default** is the concept's usual parameter name.
They must be safe to call on arbitrary input, so they perform full type checks followed by value checks.

**T3.** Helpers live in a private module (`_validation.py`).
Tier-1 helpers are never exported.
A tier-2 helper is exported only when it is deliberately part of the public API.
It is then documented and versioned like any other public function.

**T4.** Every public function and constructor validates or converts all of its arguments on entry, before doing any other work, and from then on works only with canonical values.

**T5.** Implementation functions below a validated public or domain boundary accept canonical values and must not redundantly re-check them, whatever their names.
Validation helpers themselves (tier 1 and tier 2, with or without a leading underscore) are exempt.
When a public function needs another public function's behaviour, it calls the implementation function below that function's boundary rather than the public wrapper.

### Reference implementations

The reference implementation in [`references/example/`](references/example/) shows representative tier-1 and tier-2 helpers and domain types, and passes strict type checking with Pyrefly.
Consult it when implementing helpers or domain types.
The package name `example` is illustrative.

## Quick reference

| Verb | Use when | Returns |
| --- | --- | --- |
| `is_` / `has_` / `can_` | answering a question | `bool` |
| `is_valid_` | "would the parser accept this?" | `bool` |
| `ensure_` | establishing external state | the established thing |
| `validate_` | relationship, or `numbers.*` ABC check | `None` |
| `require_` | checking one value | the same object |
| `as_` | a view sharing state | view |
| `normalize_` | `T -> T` | canonical `T` |
| `parse_` | `str` / `bytes -> T` | semantic value |
| `to_` | conversion that cannot fail | converted value |
| `coerce_` | any other conversion | canonical value |

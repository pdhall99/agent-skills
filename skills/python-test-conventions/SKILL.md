---
name: python-test-conventions
description: >-
  Conventions for structuring, naming and writing Python tests with pytest, covering test scope, parametrisation, fixtures, assertions and public API tests.
  Use this skill when writing, organising, renaming or reviewing Python tests, and when changing behaviour or fixing bugs in Python code, which normally needs test updates.
  Do not use it for running a project's test suite or diagnosing test failures.
---

# Python test conventions

## Requirements

- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Treat **must**, **always**, **do not** and **never** as hard requirements, **prefer** and **avoid** as strong defaults that may be overridden when another choice is materially clearer or simpler, and **may** as explicitly optional.
- Do not apply a convention mechanically when doing so would make the result less clear or conflict with a more specific project rule.

## Principles

Tests should make intended behaviour easy to understand and regressions easy to diagnose.
Prefer tests that describe observable behaviour over tests coupled unnecessarily to implementation details.

## Test structure

Mirror the structure of the source package under the test directory where practical.
Keep tests for a source module in the corresponding test module.
Cross-cutting public API, integration, or workflow tests may live outside the mirrored structure when they do not naturally belong to one source module.

## Test scope

Test one main behaviour per test.
Several assertions are appropriate when they jointly establish that one behaviour.
Split a test when its assertions could fail for meaningfully independent reasons or describe separate behaviours.

Prefer focused regression tests for important boundaries and previously discovered bugs.
When fixing a bug, add a test that would have failed before the fix when practical.

## Parametrisation

Use `pytest.mark.parametrize` when the same behaviour should be exercised across a meaningful set of inputs.
Parametrise dimensions that genuinely share one behavioural contract.
Avoid parametrisation that hides materially different scenarios behind one dense test matrix.

Prefer:

```python
@pytest.mark.parametrize("rotation", Rotation)
def test_transform_round_trips(rotation: Rotation) -> None:
    ...
```

Avoid copying the same test body into several nearly identical tests when parametrisation would make the shared contract clearer.

## Test names

Use descriptive `test_<subject>_<behaviour>` names.
Name the behaviour or outcome rather than the implementation steps taken to reach it.
Include important conditions in the name when they distinguish the scenario.

Prefer:

```python
def test_landscape_sheet_preserves_asymmetric_bleed() -> None:
    ...
```

Avoid vague names such as `test_sheet`, `test_case_1`, or `test_works`.

## Test prose

Avoid test docstrings and comments when the test name, setup, and assertions already explain the behaviour.
Use a comment only when the reason for an unusual fixture, input, assertion, or sequence is not evident from the test itself.
Comments should explain why rather than narrating the test steps.

## Fixtures and helpers

Use fixtures for shared setup when they improve readability or lifecycle management.
Do not move simple setup into a fixture merely to reduce line count.
Use small test helpers when they make domain setup or assertions substantially clearer.
Keep test helpers local to the narrowest useful scope.

## Assertions

Prefer direct assertions over elaborate custom assertion machinery unless repeated domain-specific diagnostics justify a helper.
Assert the important behavioural result rather than every intermediate value.
Use exact assertions when the contract is exact.

## Public API tests

Use public API tests when the intended export surface is important to the project.
Treat deliberate public API snapshots as a contract rather than as incidental import coverage.

## Refactors and replacements

Once the cutover is complete, remove obsolete compatibility tests rather than teaching both implementations indefinitely.
Keep mechanical test moves or renames separate from behavioural changes where practical.

## Definition of done

A code change should normally include relevant test updates before it is considered ready for review.

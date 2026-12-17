---
name: python-project-creation
description: >-
  A workflow for creating Python projects from a Cookiecutter template using uv.
  Use this skill when scaffolding a new Python project, package or library from a template.
---

# Python project creation

Use Cookiecutter to generate the project from the template rather than reproducing the template manually.

## Inputs

- The template's Git URL or local directory and, optionally, a Git revision.
  Use the user's preferred Python project template when its location is known; otherwise, ask the user for it.
- The intended project and destination directory.

## Procedure

1. Obtain the template at the requested revision, or its current default branch if no revision is specified for a remote template.
   Use a temporary checkout for a remote template.
   Do not modify an existing local checkout.
2. Read `cookiecutter.json` and the relevant template documentation, including any human-readable prompts in `__prompts__`.
   Identify the public parameters, their meanings, defaults, valid choices and dependencies.
   Leave private variables and derived defaults to Cookiecutter unless the template documents otherwise.
3. Select values based on the user's requirements.
   Prefer the effective defaults, including applicable Cookiecutter user configuration, unless there is a reason to override them.
   Ask the user to resolve consequential ambiguities, including missing project identifiers.
4. Check that the intended destination is appropriate and will not overwrite an existing project.
   Only run templates the user trusts.
   Review any hooks for side effects before running them, and ask the user before performing actions outside the requested scope.
5. Generate the project non-interactively from the same local template checkout inspected in step 2.

   ```sh
   uv tool run cookiecutter --no-input --output-dir <parent-directory> <template-directory> key=value ...
   ```

   Replace the placeholders with the actual directory paths and selected parameter overrides, passing each `key=value` as a single argument.
   Pass only parameter overrides defined by the template, and do not use overwrite or skip-existing options.
6. Inspect the generated project and run the initial verification checks documented by the template or generated project.
   Do not bypass failing checks or modify unrelated files.

## Output

Report the generated project path, template revision if available, selected non-default parameters and the results of verification.

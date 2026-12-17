---
name: python-project-creation
description: >-
  A workflow for creating Python projects using the user's python-project-template repository.
  Use this skill when creating or scaffolding a new Python project, package or library for the user.
---

# Python project creation

Use [python-project-template](https://github.com/pdhall99/python-project-template), which uses Copier.
Do not reproduce the template manually.

## Procedure

1. Obtain an up-to-date clone of the template repository without modifying any existing checkout.
   Read its README for the current creation and setup workflow.
2. Identify the template revision to use.
   By default, use the latest released version, following Copier's normal version selection; use an unreleased revision only if requested or no release exists.
   Read `copier.yml` at that revision for the questions, descriptions, defaults, choices, conditions and validators.
3. Determine the destination and answers from the user's requirements.
   Prefer the template defaults where appropriate and leave computed answers to Copier.
   Ask the user to resolve consequential ambiguities and supply missing required answers.
   Do not duplicate the template's parameter definitions or invent additional parameters.
4. Check that the destination is an absolute path and does not contain an existing project.
   Generate the files non-interactively using the template repository as the Copier source and the revision inspected in step 2.
   Run from the template clone, using its pinned Copier version:

   ```sh
   hatch run copier copy --vcs-ref <ref> --defaults -d key=value ... gh:pdhall99/python-project-template <destination>
   ```

   Replace the placeholders with the actual revision, destination and required answers or overrides.
5. If the user wants a GitHub repository as well, use the template's documented `hatch run new-project` command from the clone with the generated project's absolute path.
   Confirm any unspecified repository owner and visibility before creating or pushing a repository.
   Follow the README's instructions for resuming a failed setup rather than recreating the project.
6. Inspect the generated project and run the appropriate checks documented in its contributor guide.
   Report failures without bypassing checks.

## Output

Report the project path, template revision, selected answers, any GitHub repository created and the results of verification.

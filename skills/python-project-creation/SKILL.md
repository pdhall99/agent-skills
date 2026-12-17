---
name: python-project-creation
description: >-
  Instructions for creating Python projects using the user's python-project-template repository.
  Use this skill when creating or scaffolding a new Python project, package or library for the user.
---

# Python project creation

1. Obtain an up-to-date clone of [python-project-template](https://github.com/pdhall99/python-project-template) without modifying any existing checkout.
   Read its README for the current creation and setup instructions.
2. Select the template revision, using the latest release by default.
   Read `copier.yml` at that revision for the questions, descriptions, defaults, choices, conditions and validators.
3. Determine the destination and answers from the user's requirements.
   Prefer the template defaults and leave computed answers to Copier.
   Ask the user to resolve consequential ambiguities and provide missing required answers.
4. Ensure the destination is an absolute path to a new or empty directory.
   Run Copier non-interactively from the template clone, using its pinned Copier version:

   ```sh
   hatch run copier copy --vcs-ref <ref> --defaults -d key=value ... gh:pdhall99/python-project-template <destination>
   ```

   Replace the placeholders with the inspected revision, destination and required answers or overrides.
5. If the user wants a GitHub repository, use the documented `hatch run new-project` command from the template clone with the generated project's absolute path.
   Confirm any unspecified repository owner and visibility before creating or pushing a repository.
   Follow the README's instructions when resuming a failed setup.
6. Run the appropriate checks documented in the generated project's contributor guide.
   Report the project path, template revision, selected answers, any GitHub repository created and the results of the checks.

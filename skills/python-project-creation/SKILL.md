---
name: python-project-creation
description: >-
  Instructions for scaffolding typed Python libraries and packages using PD Hall's python-project-template repository.
  Use this skill when scaffolding a new Python library or distributable package, including a packaged command-line tool, or when explicitly asked to create a project using this template.
  Do not use it for standalone scripts, unpackaged command-line tools, additions to existing projects, web applications or services unless the template is requested.
---

# Python project creation

1. Check that Git is available and clone [python-project-template](https://github.com/pdhall99/python-project-template) into a temporary directory without modifying any existing checkout.
   Read its README and check the prerequisites for the requested actions, including the required Hatch version and GitHub CLI authentication if creating a GitHub repository.
   Stop and report any missing prerequisites.
   Follow the repository's current documentation if it differs from the instructions below.
2. Select the template revision, using the latest release by default.
   Read `copier.yml` at that revision for the questions, descriptions, defaults, choices, conditions and validators.
3. Determine the destination and answers from the user's requirements.
   Prefer the template defaults and leave computed answers to Copier.
   Use the template's author name, email and GitHub owner defaults unless the user or context indicates that different details are needed.
   If the user or context indicates that the project is for someone other than PD Hall, confirm any missing author name, email and GitHub owner before generation.
   State the selected author and owner details before generation; do not require confirmation solely because the user's identity is unknown.
   Resolve the GitHub owner before generation because it determines the generated files and repository destination.
   Ask the user to resolve consequential ambiguities, including whether to use the library template for other kinds of project, and to provide missing required answers.
4. Ensure the destination is an absolute path to a new or empty directory.
   Run Copier non-interactively from the template clone, using its pinned Copier version:

   ```shell
   hatch run copier copy --vcs-ref <ref> --defaults -d key=value ... gh:pdhall99/python-project-template <destination>
   ```

   Replace the placeholders with the inspected revision, destination and required answers or overrides.
   Pass each answer as one argument, quoting YAML values where necessary (e.g. `-d 'keywords=["a", "b"]'`).
5. If the user wants a GitHub repository, use the documented `hatch run new-project` command from the template clone with the generated project's absolute path.
   Confirm the visibility if unspecified, using `--private` for a private repository.
   Follow the README's instructions when resuming a failed setup.
   Distinguish unexpected failures from settings the README documents as unavailable on the repository's GitHub plan; report the latter without retrying or weakening the settings.
   Report any remaining manual setup, including the PyPI trusted publisher if applicable.
6. Run the appropriate checks documented in the generated project's contributor guide.
   Report the project path, template revision, selected answers, any GitHub repository created and the results of the checks.

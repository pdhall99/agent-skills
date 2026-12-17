---
name: python-script-creation
description: >-
  Instructions for creating Python scripts and command-line interfaces using PD Hall's python-script-template repository.
  Use this skill when writing a new standalone Python script, a utility script within a project or a CLI for a Python library or package, including YAML-configured scripts, or when explicitly asked to use this template.
  Do not use it for package scaffolding alone, illustrative code snippets or ordinary changes to existing scripts or CLIs unless the template is requested.
---

# Python script creation

1. Check access to the private [python-script-template](https://github.com/pdhall99/python-script-template) repository and the tools required to retrieve and verify the template.
   Use an authenticated checkout in a temporary directory, obtained using configured Git credentials or `gh repo clone`, or use a supplied checkout without modifying it.
   By default, use the current revision of the repository's default branch.
   Read its README and follow the documentation at the selected revision if it differs from the instructions below.
   Check that `uv` is available for standalone scripts or that the required project environment tools are available for scripts and CLIs within a project.
   Stop and report missing prerequisites or inability to obtain the template rather than reconstructing it from memory.
2. Inspect any destination project's conventions and select the appropriate starting point:
   - By default, use `script.py` for a script or CLI with command-line arguments.
   - Use `examples/config-standalone/script.py` for a script driven by a YAML configuration file.
   - Use `examples/config-runner/` when configuration-driven scripts should share CLI infrastructure.
     Copy `runner.py` alongside the scripts or into the appropriate package and adapt the example scripts.
3. Copy or adapt the selected template files to the requested destination.
   Do not overwrite existing files unless the user has requested their modification.
   Do not copy the template's repository-level `LICENSE` into the destination or replace the project's licence.
   For third-party reuse, include the template's copyright and permission notices in the copied source or accompanying notices.
4. Adapt the script's documentation, core logic and argument or configuration definitions to the user's requirements, following the README.
   Preserve the template's common CLI infrastructure where compatible with the project's existing CLI architecture.
   Prefer the standard library where suitable.
   For standalone scripts, retain the template shebang and executable permissions where supported, and keep inline script metadata consistent with the required Python version and runtime dependencies.
   Within a project, follow its dependency, environment, import and CLI conventions.
   Retain inline script metadata and the standalone shebang only if the project uses them or the user requests them.
   For a packaged CLI, configure the entry point using the project's packaging conventions and follow the template README's entry-point guidance to preserve its exit behaviour.
   For configuration-driven scripts, provide an example configuration matching the adapted model.
   When adapting an existing script, preserve its behaviour and interface unless the user requests changes.
5. Verify help and version output, representative successful execution and invalid input handling using `uv run <script>` for standalone scripts or the project's usual invocation for project scripts and CLIs.
   Use disposable test data for operations with side effects.
   Run any applicable project checks and report failures or checks that could not be performed.
6. Report the created or modified files, template revision, invocation examples and verification results.

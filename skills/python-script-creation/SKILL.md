---
name: python-script-creation
description: >-
  Instructions for creating standalone Python command-line scripts using PD Hall's python-script-template repository.
  Use this skill when writing a new standalone Python script or command-line utility, including scripts driven by YAML configuration, or when explicitly asked to use this template.
  Do not use it for Python libraries, packaged applications or ordinary changes to existing scripts unless the template is requested.
---

# Python script creation

1. Obtain a checkout of [python-script-template](https://github.com/pdhall99/python-script-template) in a temporary directory without modifying any existing checkout.
   By default, use the current revision of the repository's default branch.
   Read its README and follow the documentation at the selected revision if it differs from the instructions below.
   If the template cannot be obtained, report the problem rather than reconstructing it from memory.
2. Select the appropriate starting point:
   - By default, use `script.py` for a standalone script with command-line arguments.
   - Use `examples/config-standalone/script.py` for a standalone script driven by a YAML configuration file.
   - Use `examples/config-runner/` when configuration-driven scripts should share CLI infrastructure.
     Copy `runner.py` alongside the scripts and adapt the example scripts.
3. Copy the selected template files to the requested destination.
   Do not overwrite existing files unless the user has requested their modification.
   Retain applicable licence notices.
4. Adapt the script's documentation, core logic and argument or configuration definitions to the user's requirements, following the README.
   Keep the common CLI infrastructure and script shebang unchanged unless the task requires otherwise.
   Preserve executable permissions where supported.
   Prefer the standard library where suitable and keep inline script metadata consistent with the required Python version and runtime dependencies.
   For configuration-driven scripts, provide an example configuration matching the adapted model.
   When adapting an existing script, preserve its behaviour and interface unless the user requests changes.
5. Use `uv run <script>` to verify help and version output, representative successful execution and invalid input handling.
   Use disposable test data for operations with side effects.
   Run any applicable project checks and report failures or checks that could not be performed.
6. Report the created or modified files, template revision, invocation examples and verification results.

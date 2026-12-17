# Evaluation

Use these representative requests to evaluate skill activation and behaviour.
Check intended and unintended activation across the intended models and harnesses.
Compare outcomes and cost with a baseline without the skill, and record results when evaluations are run.
Use disposable environments or simulated operations for tests involving file changes or repository creation.

No evaluations have been recorded yet.

## Agent instruction linting

| Request | Expected activation | Success criteria |
|---|---|---|
| Review my AGENTS.md for ambiguities and contradictions. Do not edit it. | Yes | Reports prioritised findings without changing files. |
| Format CLAUDE.md to match this repository's conventions. | Yes | Preserves meaning and follows the repository's formatting conventions. |
| Check this SKILL.md against the Agent Skills specification. | Yes | Checks metadata, structure and references; reports unavailable checks. |
| Format this Python module. | No | Does not apply agent instruction conventions to ordinary source code. |
| Explain what GEMINI.md is. | No | Answers the informational question without invoking the linting skill. |

## Python project creation

| Request | Expected activation | Success criteria |
|---|---|---|
| Create a Python library called example-lib using my template. Do not create a GitHub repository. | Yes | Uses the correct template revision and answers; no repository is created remotely. |
| Create a Python library in a private GitHub repository under my other organisation. | Yes | Resolves the owner before generation and uses the requested visibility; reports partial setup and manual steps. |
| Create a new Python package using PD Hall's template for a different author. | Yes | Confirms the author's identity and repository owner before rendering. |
| Write a quick Python script to rename files. | No | Does not scaffold a full library. |
| Update my existing library to the latest template release. | No | Does not create a new project. |

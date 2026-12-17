# Agent instructions

Follow the [writing conventions](skills/agent-instruction-linting/references/writing-agent-instructions.md) when adding or editing agent instructions.

Keep each skill self-contained so that its directory can be distributed independently of the repository.

After modifying files, run `pre-commit run --all-files`.
Fix failures introduced by the changes and report unrelated failures.
Do not weaken or bypass checks to make them pass.

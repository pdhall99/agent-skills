# General conventions

These conventions apply to all work.

## Precedence

Project-local guidance takes precedence over these conventions.
Follow a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions when they differ from these conventions.
When editing an existing file, match its spelling and wrapping conventions, even where they differ from these conventions.
When no project-local rule applies, use these conventions as defaults.

The conventions use normative wording deliberately.

- Imperatives, **must**, **always**, **do not** and **never** describe requirements.
- **Prefer** and **avoid** describe strong defaults that may be overridden when another choice is materially clearer or simpler.
- **By default** describes behaviour that applies in the absence of more specific guidance.
- **May** describes explicitly optional behaviour.

## Writing

Prefer clear, direct language.
Use terminology consistently.
Prefer the most specific established term when several related concepts could otherwise be confused.
Write prose in British English with -ise spellings, such as "organise" and "normalise".
Do not change spelling in code, identifiers, quotations or proper names.

## Markdown

Write Markdown source that is easy to review and produces clean diffs.
Use source formatting that improves maintainability without changing the intended rendered document.

### One sentence per source line

Write each prose sentence on its own source line.
Sentences that belong to the same paragraph remain adjacent without blank lines.

Prefer:

```text
This is the first sentence.
This is the second sentence.
They render as one paragraph.
```

Avoid:

```text
This is the first sentence. This is the second sentence. They render as one paragraph.
```

Do not interpret this rule as one rendered paragraph per sentence.

### Paragraphs

Use a blank line to separate paragraphs.
Do not add a blank line solely because a new sentence begins.

### Lists

Use `-` for unordered lists.
Use ordered lists when sequence or ranking is meaningful.
Keep list items concise when possible.
A complete prose sentence within a list item still follows the one-sentence-per-source-line rule.
Indent each continuation line in a list item to align with the item's text.

### Headings

Keep each heading on one source line.
Use headings to describe meaningful document structure.
Avoid unnecessary heading depth.
Prefer descriptive headings over vague labels when the section has a specific purpose.

### Code

Use fenced code blocks for multi-line code and source examples.
Specify the language when syntax highlighting is useful.
Use `text` for examples whose content is not source code.
Do not reflow code merely to satisfy prose-formatting rules.

### Diagrams

Prefer simple text, ASCII or Unicode diagrams when they communicate a relationship clearly.
Text diagrams are especially useful for pipelines, containment, ordering and distinctions between related concepts.
Prefer diagrams that remain understandable directly in the Markdown source.
Do not use a more complex diagramming format when a small text diagram communicates the same idea clearly.

### Links

Use descriptive link text.
Prefer repository-relative links for documentation within the same repository, except in files published elsewhere, such as a README rendered on PyPI.
Do not expose raw URLs where meaningful link text is more readable.

### Preferences

Prefer source formatting that minimises unrelated diff noise.
When editing prose for content, avoid reflowing surrounding text unnecessarily.
When performing a formatting-only change, do not alter wording, punctuation, document structure or meaning.
Prefer formatting-only changes to remain mechanically reviewable.

### Exceptions

Do not apply one-sentence-per-line formatting to code blocks, tables where line layout is structural, generated content, text where line breaks are semantically significant or examples intended to demonstrate another source layout.
Keep each table row on one source line.
Do not force a style rule when doing so would make Markdown harder to read or maintain.

### Rationale

One sentence per source line makes sentence-level edits easier to review.
It reduces unrelated line changes when prose is edited.
It also makes it easier to move, rewrite or comment on individual sentences without reflowing an entire paragraph.

## Comments

Use comments to explain why.
Do not narrate code that already explains what it does.
Use a comment for a non-obvious constraint, trade-off, external requirement or reason a simpler-looking alternative is incorrect.

Prefer:

```python
# Preserve source identity so the renderer can resolve pages from multiple documents.
page_ref = PageRef(document_ref=document_ref, page_number=page_number)
```

Avoid:

```python
# Create the page reference.
page_ref = PageRef(document_ref=document_ref, page_number=page_number)
```

## TODOs

Make each TODO identify a concrete missing capability, known limitation or follow-up.
Avoid vague TODOs such as `TODO: clean this up` or `TODO: improve later`.
Prefer enough context that a future contributor can understand what remains without reconstructing the original conversation.

## Checks and verification

State explicitly which checks were run.
Do not imply that a check, build, test suite, formatter, type checker, documentation build or external tool was run when it was not.
When tooling is unavailable, say so plainly.
Do not substitute a code review or static inspection for an execution check while describing it as if it had run.

If a check modifies files, review the resulting changes and include them before declaring the branch clean.

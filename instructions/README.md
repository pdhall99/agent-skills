# Instructions

[`AGENTS.md`](AGENTS.md) is one set of instructions for every assistant and agent: how to write, how to format Markdown, how to handle comments, TODOs and checks, and how to give feedback.
It is kept short so that the same text fits in every tool's instruction settings.
This page explains the rules and gives examples, for people reading or changing them.

## Where to use them

Use the whole of `AGENTS.md`, unchanged, in each place:

| Tool | Where |
| --- | --- |
| Claude, including Claude Code cloud sessions | Personal preferences in Claude's settings |
| ChatGPT | Custom instructions in ChatGPT's settings |
| Codex CLI, app and IDE extension | `~/.codex/AGENTS.md` |
| Claude Code on your own computer | `~/.claude/CLAUDE.md` |

After changing `AGENTS.md`, update every copy.
Keep it within the smallest limit among these settings, currently 5,000 characters for ChatGPT's custom instructions on paid plans.

A repository can also include the instructions in its own `AGENTS.md`, so that they reach people and agents working there without these settings.
Project-local guidance takes precedence, so the instructions are safe to use in other people's repositories.

## Precedence

Rules state requirements unless their wording says otherwise.
"Prefer" and "avoid" rank alternatives, "by default" sets behaviour for when nothing more specific applies, and "may" marks something optional.

## One sentence per source line

One sentence per source line makes sentence-level edits easier to review.
It reduces unrelated line changes when prose is edited, and makes it easier to move, rewrite or comment on individual sentences without reflowing a paragraph.

Sentences of one paragraph stay adjacent, so they still render as one paragraph:

```text
This is the first sentence.
This is the second sentence.
They render as one paragraph.
```

rather than:

```text
This is the first sentence. This is the second sentence. They render as one paragraph.
```

The rule is about source lines, not rendered paragraphs: do not add a blank line just because a new sentence begins.

## Diagrams

Text diagrams are especially useful for pipelines, containment, ordering and distinctions between related concepts.
They stay readable in the Markdown source and in a diff.

## Comments

A comment explains why the code is as it is:

```python
# Preserve source identity so the renderer can resolve pages from multiple documents.
page_ref = PageRef(document_ref=document_ref, page_number=page_number)
```

rather than narrating what it does:

```python
# Create the page reference.
page_ref = PageRef(document_ref=document_ref, page_number=page_number)
```

## TODOs

A TODO such as `TODO: clean this up` or `TODO: improve later` tells a future contributor nothing.
Say what is missing or limited, and enough about why that someone can pick it up later.

## Checks

Reporting a check that did not run, or presenting a read-through as a test run, makes a change look better verified than it is.
Saying plainly what ran, and what could not, lets a reviewer decide what still needs checking.

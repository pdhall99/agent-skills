---
name: readme-conventions
description: >-
  Conventions for the structure, content and voice of PD Hall's Python project READMEs published on GitHub and PyPI, including a fixed section skeleton and checks before publishing.
  Use this skill when writing, restructuring or reviewing a project README, its one-line description or its Quickstart.
  Do not use it for other project documentation or for READMEs of repositories that are not projects, such as collections of notes.
---

# README conventions

PD Hall's rules for writing a project README.
They follow [standard-readme](https://github.com/RichardLitt/standard-readme) where it has an opinion, and the [Google developer documentation style guide](https://developers.google.com/style) for voice.

## Requirements

- Apply these conventions to PD Hall's projects: repositories owned by `pdhall99`, or projects whose `.copier-answers.yml` gives a `_src_path` naming `python-project-template`.
  For any other project, do not apply them unless the user asks; follow the project's own conventions instead.
- Follow more specific project-local guidance, such as a repository's `CONTRIBUTING.md`, architecture documentation, established terminology and explicit local conventions, where it differs from these conventions.
- Treat imperatives and **must**, **always**, **do not** and **never** as requirements, **prefer** and **avoid** as strong defaults that may be overridden when another choice is materially clearer or simpler, **by default** as behaviour that applies in the absence of more specific guidance, and **may** as explicitly optional.

## Skeleton

Every project uses the same sections, in this order, so readers learn where to look and the fixed sections never need rethinking.

1. Title (H1): the package name.
2. Badges: CI, PyPI, Python versions, runtime dependencies (if none), License.
3. One-line description.
4. Short description: one paragraph.
5. Image, if the output is visual.
6. Table of contents.
7. Background (optional).
8. Installation.
9. Usage.
10. Documentation (if the project has a docs site).
11. Citation (if the project is scientific).
12. Compatibility and versioning.
13. Acknowledgements.
14. Contributing.
15. License.

Installation, Compatibility and versioning, Acknowledgements, Contributing and License are boilerplate shared across projects; change them only when every project changes.

## Rules

### 1. One line says what it is

The line under the title is one sentence, starting with a verb or a noun phrase: "Compute…", "Convert between…", "A lightweight … widget for…".
It is word for word the GitHub "About" text and `description` in `pyproject.toml`, followed by a full stop.

### 2. One paragraph says what it does and what sets it apart

Third person, present tense: "spanwend preserves…", "RochePath computes…".
Name the capabilities a reader would search for, and the one or two things that distinguish the project from the alternatives.
No motivation here; that goes in Background.

### 3. Show the output, if it is visual

A screenshot or figure goes straight after the short description, with alt text that describes what it shows.
Use an absolute URL (`https://raw.githubusercontent.com/<owner>/<repo>/main/...`) so it also shows on PyPI.
Keep the script that made a generated figure in the repository.

### 4. Background says why the project exists

Background answers "why does this exist?", not "who is it for?":

- the problem;
- why existing tools don't solve it, or don't solve it conveniently;
- intellectual debts: the methods, papers or projects it builds on.

One to three short paragraphs.
Omit Background when the short description already makes the motivation obvious.

### 5. Usage starts with one runnable path

Open Usage with a Quickstart: the main path through the package, in a few small steps.
Each step is one imperative sentence ("Create…", "Select…", "Draw…") followed by a short example.
Examples are `pycon` doctests, run by the test suite, so they never go stale.
Round printed floats.

After the Quickstart, add at most a handful of short sections for the main variations or the shape of the API, such as a table of functions or objects.

### 6. Voice: third person for the software, imperative or "you" for the reader

- What the software does: third person.
  "`encode()` raises `UnrepresentableError` when…"
- What the reader does: imperative.
  "Select a surface by…"
- Where an imperative is awkward: "you".
  "If you need exact outlines, pass `Reference()`."
- Never "we", "our", "the user" or "one".

Present tense, active voice.
No "simply", "just", "easily" or "powerful".

### 7. Reference material lives elsewhere

Parameter tables, edge cases, internals, conventions and design notes go in the docs, and the README links to them.
Links use absolute URLs so they work on PyPI.
Write maths with Unicode symbols or words rather than LaTeX, because PyPI does not render maths.

A project without a docs site is the exception: its README is the documentation, so reference sections follow Usage.
Even then, internals that a reader doesn't need in order to use the package (storage formats, locking, caching) go in a separate document.

### 8. Generated text stays generated

Numbers that change with each release, such as accuracy bounds or timings, are generated into the README between markers and checked in CI, never written by hand.

## Checks before publishing

- The one-line description matches GitHub and `pyproject.toml`, apart from its closing full stop.
- Every example runs as a doctest.
- Every link and image is absolute and resolves.
- The README reads well on PyPI as well as GitHub.
- Usage fits on a couple of screens.

## Sources

- Prana et al. (2019), [Categorizing the content of GitHub README files](https://arxiv.org/abs/1802.06997): READMEs usually cover what a project is and how to use it, but often omit its purpose and status.
- Venigalla and Chimalakonda (2022), [An empirical study on correlation between readme content and project popularity](https://arxiv.org/abs/2206.10772), and Wang, Wang and Chen (2023), [Study the correlation between the readme file of GitHub projects and their popularity](https://petertsehsun.github.io/papers/jss_2023_readme.pdf): lists, links, images and frequent updates go with popularity.
  These are correlations, not causes.
- [standard-readme](https://github.com/RichardLitt/standard-readme): section order, and Background as motivation and intellectual provenance.
- [Google developer documentation style guide](https://developers.google.com/style/person): second person for the reader, third person for the software, imperative for instructions.
- [Diátaxis](https://diataxis.fr): tutorials, how-to guides, reference and explanation as separate kinds of documentation; a README holds a little explanation and a short tutorial, and points to the rest.

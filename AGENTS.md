# Agent instructions

## Setup and checks

`mise` pins the base tools in `.mise.toml`; a project adds its own in
`.config/mise/conf.d/project.toml`. First-time setup is `mise install`: it
installs the tools, the packages of `package.json` and the git hooks. In a new
repository and after a change to either config, run `mise lock` and commit
`mise.lock`, `.mise/locks/` and a project-config lock if it exists. The
`pre-commit` hook checks the locks and rejected update hunks, lints the agent
files with agnix and fixes the typos of a commit, the `commit-msg` hook checks
every commit message with typos, commitlint and Vale, the `pre-push` hook the
pushed Markdown with Vale and its web links with lychee. Valid words of the
project go to `.vale/styles/config/vocabularies/Project/accept.txt`; Base
belongs to the template. Valid words that typos flags go to `.typos.toml`,
links that lychee cannot check to `.lycheeignore`. Run `mise run lint` before
you hand over a change; it needs the network for the links. `mise run fmt`
fixes what the tools can fix by themselves.

## Rules

Change requests, commit messages and the lint rules: `CONTRIBUTING.md`. How
to run and operate the project: `DEVELOPMENT.md`.

## Template files

Copier generates the project from the template in `_src_path` of
`.copier-answers.yml`. `.template-manifest.toml` lists the class of every file:
change managed files in the template repository, not here; `mise run
lint:template` checks them. Update with `mise x -- copier update --defaults
--trust --conflict rej`. Never edit `.copier-answers.yml` by hand.

## Decisions

When to propose an ADR and how to write one:
[docs/adr/AGENTS.md](docs/adr/AGENTS.md).

## Project

<!-- Below is the project's own part: template updates never change it. -->

### Layout

This repository is tpl-generic, a Copier template that generates projects and
a project of itself. [README.md](README.md) has the commands.

| Path | Becomes |
| --- | --- |
| `/` | the template and its own project: `copier.yml`, the docs, the tests and the lint configs |
| `template/` | a generated project |

Every question in `copier.yml` needs a default: projects update with
`--defaults`. Files in `template/` ending in `.jinja` are rendered with `{{ }}`
and `{% %}` and lose the suffix; other files are copied as they are. Foreign
`{{` in a `.jinja` file, such as a Helm template, goes in
`{% raw %}…{% endraw %}`. Who owns which file of a project:
[CONTRIBUTING.md](CONTRIBUTING.md#file-ownership).

### Tools

Python, glab, git-cliff and the test task are project additions in
`.config/mise/conf.d/project.toml`; Copier 9.19.1, pytest and yamllint also come
from `uv.lock`, commitlint from `bun.lock`. After a change to either mise
config, run `mise lock` and commit its locks. Run the tests (no CI runs them)
with `mise run test`. Deliberate typos go to `tests/testdata/`.

`lint` does not see what only a project gets: files ending in `.jinja`. The
tests render projects from the working tree, uncommitted changes included, and
lint them. A trial project by hand takes `mise.lock` and `.mise/locks/` from
here:

```bash
dst="$(mktemp -d)/project"
uv run --locked copier copy --vcs-ref HEAD --defaults . "$dst"
cp mise.lock "$dst"/
cp -R .mise "$dst"/
cd "$dst" && git init -q && git add -A && mise trust && mise run lint
```

### Agent rules of the projects

Rules of this template for the agents of its projects go to
`template/AGENTS.md.jinja`, above the `Project` heading: a project writes only
below it. A rule of an option goes under `{% if %}` of its answer, as the
Decisions section under `adr`.

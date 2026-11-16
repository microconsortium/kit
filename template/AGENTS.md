# Agent instructions

## Tools

`mise` pins the tools in `mise.toml`. First-time setup is `mise install`: it
installs the tools, the packages of `package.json` and the git hooks. The
`pre-commit` hook fixes the typos of a commit, the `commit-msg` hook checks
every commit message with typos, commitlint and Vale, the `pre-push` hook the
pushed Markdown with Vale. Valid words that typos flags go to `_typos.toml`,
those of Vale to `.vale/styles/config/vocabularies/Repo/accept.txt`. Run
`mise run lint` before you hand over a change; `mise run fmt` fixes what the
tools can fix by themselves.

## Rules

Change requests, commit messages and the lint rules: `CONTRIBUTING.md`.
Decisions that are hard to reverse: `docs/adr/AGENTS.md`, when the project
has one.

## Template files

Copier generates the project from the template in `_src_path` of
`.copier-answers.yml`. The README of the template lists the files that come
from it: change them in the template repository, not here. Never edit
`.copier-answers.yml` by hand.

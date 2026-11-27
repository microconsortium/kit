# Agent instructions

This repository is a Copier template created from
[`microconsortium/templates/tpl`](https://gitlab.com/microconsortium/templates/tpl): it
generates projects. [README.md](README.md) has the commands and the notes of
this template.

## Layout

| Path | Becomes |
| --- | --- |
| `/` | the template itself: `copier.yml` with the questions, the docs, the lint configs |
| `template/` | a generated project |

`copier.yml` has three YAML documents: the first two include the settings and
the questions from tpl, the third belongs to this template. Every question
needs a default: projects update with `--defaults`.

Files in `template/` ending in `.jinja` are rendered with `{{ }}` and `{% %}`
and lose the suffix; other files are copied as they are. Foreign `{{` in a
`.jinja` file, such as a Helm template, goes in `{% raw %}…{% endraw %}`.

## Tools

`mise` pins the tools in `mise.toml`; first-time setup is `mise install`: the
tools, the packages of `package.json` and the git hooks. Tools come only from
`mise.lock`: in a new repository and after a change to `mise.toml`, run
`mise lock` and commit it. The `pre-commit` hook checks `mise.lock`, lints the
Markdown, the YAML and the agent files of a commit and fixes its typos, the
`commit-msg` hook checks the message with typos, commitlint and Vale, the
`pre-push` hook the pushed Markdown with Vale and its web links with lychee.
Words typos takes for typos go to `_typos.toml` through a change request to
tpl. Before you hand over a change, run `mise run lint`, which needs the
network for the links; `mise run fmt` fixes what the tools can fix by
themselves.

`lint` does not see what only a project gets: files ending in `.jinja`. After a
change in `template/`, generate a trial project from the working tree, with
the uncommitted changes and the default answers, and lint it. It has the tools
of this template, so it takes `mise.lock` from here:

```bash
dst="$(mktemp -d)/project"
uvx copier@9.19.1 copy --vcs-ref HEAD --defaults . "$dst"
cp mise.lock "$dst"/
cd "$dst" && git init -q && git add -A && mise trust && mise run lint
```

## Files from tpl

These files come from tpl and change only through a change request to
`microconsortium/templates/tpl`; `copier update -a .copier-answers.tpl.yml --defaults`
brings their new versions:

- here: `copier/`, `CODEOWNERS`, `AGENTS.md`, `mise.toml`, `.gitignore`,
  `.lefthook.yml`, `package.json`, `commitlint.config.mjs`, `.rumdl.toml`,
  `.yamllint.yml`, `.yamlfmt.yml`, `_typos.toml`, `.vale.ini`, `.vale/`,
  `lychee.toml`, `.agnix.toml`, `cliff.toml`, `.gitlab-ci.yml`;
- in `template/`: `.editorconfig`, `.gitattributes`, `.gitignore`,
  `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml`, `mise.toml`, `.lefthook.yml`,
  `package.json`, `commitlint.config.mjs`, `AGENTS.md.jinja`, `CODEOWNERS.jinja`,
  `SECURITY.md`, `CONTRIBUTING.md.jinja`, `LICENSE.jinja`, `_typos.toml.jinja`,
  `.vale.ini`, `.vale/`, `lychee.toml`, `.agnix.toml`.

Never edit `.copier-answers.tpl.yml` by hand. Everything else, `copier.yml` and
`README.md` included, belongs to this template.

## Agent rules of the projects

Rules of this template for the agents of its projects go to
`AGENTS.project.md.jinja`, next to `copier.yml`: the project `AGENTS.md` ends
with its text, rendered with the answers of the project. The file belongs to
this template; leave it out when there is nothing to add.

## Commits

Conventional Commits, by the rules in `template/CONTRIBUTING.md.jinja`.

## Releases

Versions are `vX.Y.Z` tags. git-cliff computes them from the squash commits by
`cliff.toml`: the `release-preview` CI job shows the next version and its notes
in every pipeline, the `release` job on `main` creates the tag and the release.
Leave the tags to that job: never create, move or delete one by hand. The
[Versioning](https://gitlab.com/microconsortium/templates/tpl/-/blob/main/CONTRIBUTING.md#versioning)
rules of tpl apply, with the projects in place of the templates:

- **Public API**: what the projects rely on — question names, types, choices
  and defaults, the answers file, `_subdirectory`, `_templates_suffix`, the
  paths of project files, `_min_copier_version`.
- **Breaking**: a project needs manual work after `copier update`. Mark it with
  `!` in the title and a `BREAKING CHANGE:` footer that says what the projects
  do. An update from tpl takes `!` only when the projects need manual work.

A merge request becomes one squash commit: its title is the commit header, its
description the body, and nothing lints them. The next version and its notes,
locally:

```bash
mise x -- git-cliff --offline --bumped-version
mise x -- git-cliff --offline --unreleased
```

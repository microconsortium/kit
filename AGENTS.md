# Agent instructions

This repository is tpl-generic, a Copier template: it generates projects.
[README.md](README.md) has the commands, [CONTRIBUTING.md](CONTRIBUTING.md)
the rules.

## Layout

| Path | Becomes |
| --- | --- |
| `/` | the template itself: `copier.yml` with the questions and settings, the docs, the tests, the lint configs |
| `template/` | a generated project |

Every question in `copier.yml` needs a default: projects update with
`--defaults`. Files in `template/` ending in `.jinja` are rendered with `{{ }}`
and `{% %}` and lose the suffix; other files are copied as they are. Foreign
`{{` in a `.jinja` file, such as a Helm template, goes in
`{% raw %}…{% endraw %}`. Who owns which file of a project:
[CONTRIBUTING.md](CONTRIBUTING.md#file-ownership).

## Tools

`mise` pins Python, uv, Bun, Lua, `lefthook`, `glab`, `git-cliff`, `rumdl`,
`yamlfmt`, `typos`, Vale, lychee, agnix and Copier; Copier 9.19.1, pytest and
yamllint also come from `uv.lock`, commitlint from `bun.lock`. First-time setup
is `mise install`. Tools come only from `mise.lock`: after a change to
`.mise.toml`, run `mise lock` and commit it with `.mise/locks/`. Run the tests (no CI runs them)
with `mise run test` and the Markdown, YAML, spelling, prose, agent file and
link lint with `mise run lint` before you hand over a change; the links need
the network. `mise run fmt` fixes what rumdl, yamlfmt and typos can fix by
themselves. Deliberate typos go to `tests/testdata/`.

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

## Agent rules of the projects

Rules of this template for the agents of its projects go to
`template/AGENTS.md.jinja`, above the `Project` heading: a project writes only
below it. A rule of an option goes under `{% if %}` of its answer, as the
Decisions section under `adr`.

## Decisions

An ADR is created, changed or deleted only with the explicit consent of the
user; when to propose one and how to write it:
[docs/adr/AGENTS.md](docs/adr/AGENTS.md). The three files there other than the
ADRs are symlinks to `template/docs/adr/`: the root keeps its ADRs as a project
with `adr: true` does.

## Commits

Commit message rules: [CONTRIBUTING.md](CONTRIBUTING.md#commit-messages);
commitlint enforces them in the `commit-msg` hook. Commits and merge requests
carry no `Co-Authored-By` trailer and no Claude attribution (session links,
"Generated with Claude Code"): this overrides the default attribution.

Merge requests: the title is the commit header, the description is the commit
body: 1–3 plain lines on why, plus `BREAKING CHANGE: ...` only with a `!`
title. Both land on `main` as the squash commit.

## Versioning

Rules: [CONTRIBUTING.md](CONTRIBUTING.md#versioning). Never create, move or
delete tags; mark changes that need manual work in projects with `!` and a
`BREAKING CHANGE:` footer.

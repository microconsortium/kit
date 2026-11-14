# tpl-generic

Copier template for projects, created from
[`microconsortium/templates/tpl`](https://gitlab.com/microconsortium/templates/tpl).
This README is a seed: the branch owns it after the first render.

Every project gets the shared files of tpl: editor and git settings, the
contribution and security rules, the Markdown and YAML lint, the `mise` tasks
and the git hooks. The stack of the branch goes into its own files in
`template/`.

## Create a project

```bash
uvx copier@9.19.1 copy \
  https://gitlab.com/microconsortium/templates/tpl-generic.git my-project
```

## Update a project

```bash
cd my-project
uvx copier@9.19.1 update --defaults
```

## Update this branch from tpl

The `-a` flag is required: without it Copier looks for `.copier-answers.yml`
and fails with `Template not found`. `check-update` exits with 2 when a new tpl
release exists.

```bash
uvx copier@9.19.1 check-update -a .copier-answers.tpl.yml --quiet; echo $?
uvx copier@9.19.1 update -a .copier-answers.tpl.yml --defaults
```

## Lint

`mise` pins the tools in `mise.toml`, which comes from tpl. `mise install` sets
them up with the packages of `package.json` and the git hooks; the first run
writes `mise.lock` and `bun.lock`, which are committed. The `pre-commit` hook
runs `lint` on a commit, the `commit-msg` hook checks the message with
commitlint by the rules of `commitlint.config.mjs`.

```bash
mise run lint
mise run fmt
```

- `lint` checks the Markdown and the YAML of the branch: rumdl by the rules in
  `template/.rumdl.toml`, which `.rumdl.toml` extends, then yamlfmt and
  yamllint by `.yamlfmt.yml` and `.yamllint.yml`. `template/` has the same
  files for the projects; all of them come from tpl.
- `fmt` fixes what the tools can fix by themselves; what yamllint finds after
  it is fixed by hand.

Markdown and YAML that only become files in a project, `*.md.jinja` and
`*.yml.jinja`, are checked in a trial project: [AGENTS.md](AGENTS.md) has the
commands.

## File ownership

| Path | Owner |
| --- | --- |
| `.copier-answers.tpl.yml` | `copier update` only |
| `copier/`, `CODEOWNERS`, `AGENTS.md`, `mise.toml`, `.gitignore`, `.lefthook.yml`, `package.json`, `commitlint.config.mjs`, `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml` | tpl: change them through a change request to `microconsortium/templates/tpl` |
| `template/.editorconfig`, `.gitattributes`, `.gitignore`, `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml`, `mise.toml`, `.lefthook.yml`, `package.json`, `commitlint.config.mjs`, `AGENTS.md`, `CODEOWNERS.jinja`, `SECURITY.md`, `CONTRIBUTING.md.jinja`, `docs/adr/0000-template.md`, `LICENSE.jinja` | tpl |
| `copier.yml`, `README.md`, `template/README.md.jinja` | this branch (seed files) |
| everything else in `template/` | this branch |

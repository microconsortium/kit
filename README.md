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

## Markdown

rumdl checks the Markdown of the branch and of its projects by the rules in
`template/.rumdl.toml`; `.rumdl.toml` extends it. Both files come from tpl.

```bash
uvx rumdl@0.3.4 check .
uvx rumdl@0.3.4 fmt .
```

## YAML

yamlfmt formats and yamllint checks the YAML of the branch and of its projects by the rules in `.yamlfmt.yml` and
`.yamllint.yml`; `template/` has the same two files for the projects. All four come from tpl. The first two lines
check, the third fixes the layout; what yamllint finds after it is fixed by hand. yamlfmt takes no paths: its config
lists them.

```bash
mise x aqua:google/yamlfmt@0.21.0 -- yamlfmt -lint
uvx yamllint@1.38.0 --strict .
mise x aqua:google/yamlfmt@0.21.0 -- yamlfmt
```

YAML that only becomes YAML in a project, `*.yml.jinja`, is checked in a generated project.

## File ownership

| Path | Owner |
| --- | --- |
| `.copier-answers.tpl.yml` | `copier update` only |
| `copier/`, `CODEOWNERS`, `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml` | tpl: change them through a change request to `microconsortium/templates/tpl` |
| `template/.editorconfig`, `.gitattributes`, `.gitignore`, `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml`, `mise.toml`, `.lefthook.yml`, `AGENTS.md`, `CODEOWNERS.jinja`, `SECURITY.md`, `CONTRIBUTING.md.jinja`, `docs/adr/0000-template.md`, `LICENSE.jinja` | tpl |
| `copier.yml`, `README.md`, `template/README.md.jinja` | this branch (seed files) |
| everything else in `template/` | this branch |

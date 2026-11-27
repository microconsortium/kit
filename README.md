# tpl-generic

Copier template for projects, created from
[`microconsortium/templates/tpl`](https://gitlab.com/microconsortium/templates/tpl).
This README is a seed: the template owns it after the first render.

Every project gets the shared files of tpl: editor and git settings, the
contribution and security rules, the Markdown, YAML, spelling, prose, agent file
and link lint, the `mise` tasks and the git hooks. The stack of the template
goes into its own files in `template/`.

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

## Update this template from tpl

The `-a` flag is required: without it Copier looks for `.copier-answers.yml`
and fails with `Template not found`. `check-update` exits with 2 when a new tpl
release exists.

```bash
uvx copier@9.19.1 check-update -a .copier-answers.tpl.yml --quiet; echo $?
uvx copier@9.19.1 update -a .copier-answers.tpl.yml --defaults
mise lock
```

An update can change the tools in `mise.toml`; `mise lock` records them in
`mise.lock`, which installs read and never change.

## Lint

`mise` pins the tools in `mise.toml`, which comes from tpl, and installs them
only from `mise.lock`: in a new template `mise lock` writes it. `mise install`
sets them up with the packages of `package.json` and the git hooks; its first
run writes `bun.lock`. Both lock files are committed. The `pre-commit` hook
checks that `mise.lock` covers `mise.toml`, runs `lint` on a commit and fixes
its typos, the `commit-msg` hook checks the message with typos, Vale and
commitlint by the rules of `commitlint.config.mjs`, the `pre-push` hook the
pushed Markdown with Vale and its web links with lychee.

```bash
mise run lint
mise run fmt
```

- `lint` checks the Markdown and the YAML of the template: rumdl by the rules in
  `template/.rumdl.toml`, which `.rumdl.toml` extends, then yamlfmt and
  yamllint by `.yamlfmt.yml` and `.yamllint.yml`. `template/` has the same
  files for the projects; all of them come from tpl. typos checks the spelling
  of every tracked file by `_typos.toml`, which comes from tpl. Vale checks the
  prose of the Markdown by `.vale.ini`, with the packages `vale sync`
  downloads; it fails on errors only. lychee checks the web links of the
  Markdown by `lychee.toml`, which comes from tpl, and needs the network.
  agnix checks the agent files by `.agnix.toml`, which comes from tpl, on
  every commit too; warnings fail, and on Intel macOS it skips.
- `fmt` fixes what the tools can fix by themselves; what yamllint finds after
  it is fixed by hand.

Markdown and YAML that only become files in a project, `*.md.jinja` and
`*.yml.jinja`, are checked in a trial project: [AGENTS.md](AGENTS.md) has the
commands.

## Releases

The CI jobs of `.gitlab-ci.yml` release the template: `release-preview` shows
the next version and its notes in every pipeline, `release` on `main` tags
`vX.Y.Z` and publishes the release. git-cliff computes both from the squash
commits by `cliff.toml`; the rules are in [AGENTS.md](AGENTS.md#releases).

```bash
mise x -- git-cliff --offline --bumped-version
mise x -- git-cliff --offline --unreleased
```

## File ownership

| Path | Owner |
| --- | --- |
| `.copier-answers.tpl.yml` | `copier update` only |
| `copier/`, `CODEOWNERS`, `AGENTS.md`, `mise.toml`, `.gitignore`, `.lefthook.yml`, `package.json`, `commitlint.config.mjs`, `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml`, `_typos.toml`, `.vale.ini`, `.vale/`, `lychee.toml`, `.agnix.toml`, `cliff.toml`, `.gitlab-ci.yml` | tpl: change them through a change request to `microconsortium/templates/tpl` |
| `template/.editorconfig`, `.gitattributes`, `.gitignore`, `.rumdl.toml`, `.yamllint.yml`, `.yamlfmt.yml`, `mise.toml`, `.lefthook.yml`, `package.json`, `commitlint.config.mjs`, `AGENTS.md`, `CODEOWNERS.jinja`, `SECURITY.md`, `CONTRIBUTING.md.jinja`, `LICENSE.jinja`, `_typos.toml.jinja`, `.vale.ini`, `.vale/`, `lychee.toml`, `.agnix.toml` | tpl |
| `copier.yml`, `README.md`, `template/README.md.jinja` | this template (seed files) |
| everything else in `template/` | this template |

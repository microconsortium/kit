# tpl-generic

Copier template for microconsortium projects. This README is a seed: the
template owns it after the first render.

Every project gets the files any project needs, whatever the language: editor
and git settings, the contribution and security rules, the Markdown, YAML,
spelling, prose, agent file and link lint, the `mise` tasks and the git hooks.
How to change the template: [CONTRIBUTING.md](CONTRIBUTING.md).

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

## Questions

Every question has a default, so `--defaults` keeps the answers of a project
and gives a new question its default.

| Question | Default | Gives the project |
| --- | --- | --- |
| `project_slug` | `my-project` | the name of the repository: a-z, 0-9 and hyphens |
| `project_title` | `project_slug` | the heading of `README.md` and `CONTRIBUTING.md` |
| `project_description` | empty | the sentence under the heading of `README.md` |
| `owner_team` | `@microconsortium/templates` | the owner in `CODEOWNERS` |
| `license` | `Apache-2.0` | `LICENSE`: Apache-2.0, MIT, or none without the file |
| `adr` | `false` | architecture decision records: `docs/adr/` and the Decisions section of `AGENTS.md` |

An update changes an answer with `--data`:

```bash
uvx copier@9.19.1 update --defaults --data adr=true   # adds docs/adr/
uvx copier@9.19.1 update --defaults --data adr=false  # removes it
```

`adr=false` removes the three files of the template from `docs/adr/`:
`0000-template.md`, `README.md` and `AGENTS.md`, also when the project changed
them. The ADRs of the project stay; delete them by hand if they should go too.

## Who changes what

| Files in a project | Changed by |
| --- | --- |
| `.copier-answers.yml` | `copier update` only |
| `DEVELOPMENT.md`, the ADRs in `docs/adr/`, the part under the `Project` heading of `AGENTS.md` and `CONTRIBUTING.md`, the words and paths at the end of `.typos.toml`, the vocabulary Repo of Vale, `.lycheeignore`, files the template does not ship | the project |
| everything else the template ships: the configs, the hooks, `.mise.toml`, `CODEOWNERS`, `LICENSE`, `SECURITY.md`, `0000-template.md`, `README.md` and `AGENTS.md` of `docs/adr/`, the rest of `AGENTS.md` and `CONTRIBUTING.md` | the template team, through a merge request here |

## Lint and tests

`mise` pins the tools in `.mise.toml` and installs them only from `mise.lock`.
`mise install` sets them up with the packages of `package.json` and the git
hooks; its first run writes `bun.lock`. Copier, pytest and yamllint come from
`uv.lock`. The `pre-commit` hook checks that `mise.lock` covers `.mise.toml`,
runs `lint` on a commit and fixes its typos, the `commit-msg` hook checks the
message with typos, Vale and commitlint by the rules of
`.commitlintrc.mjs`, the `pre-push` hook the pushed Markdown with Vale and
its web links with lychee.

```bash
mise run test
mise run lint
mise run fmt
```

- `test` renders projects from the working tree and lints them, since `lint`
  does not see what only a project gets: files ending in `.jinja`. No CI runs
  the tests.
- `lint` checks the Markdown, the YAML, the spelling, the prose, the agent
  files and the web links of the template; the links need the network.
- `fmt` fixes what the tools can fix by themselves; what yamllint finds after
  it is fixed by hand.

## Releases

The CI jobs of `.gitlab-ci.yml` release the template: `release-preview` shows
the next version and its notes in every pipeline, `release` on `main` tags
`vX.Y.Z` and publishes the release. git-cliff computes both from the squash
commits by `.cliff.toml`; the rules are in
[CONTRIBUTING.md](CONTRIBUTING.md#versioning).

```bash
mise x -- git-cliff --offline --bumped-version
mise x -- git-cliff --offline --unreleased
```

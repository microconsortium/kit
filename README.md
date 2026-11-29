# tpl-generic

Copier template for microconsortium projects. A project README is a seed:
template updates leave it unchanged.

Every project gets the files any project needs, whatever the language: editor
and git settings, the contribution and security rules, the Markdown, YAML,
spelling, prose, agent file and link lint, the `mise` tasks and the git hooks.
How to change the template: [CONTRIBUTING.md](CONTRIBUTING.md).

## Create a project

```bash
uv run --locked copier copy \
  https://gitlab.com/microconsortium/templates/tpl-generic.git my-project
```

## Update a project

```bash
cd my-project
mise x -- copier update --defaults --trust --conflict rej
```

`--trust` runs the template migrations. With `--conflict rej`, an unaccepted
hunk leaves the file valid and writes the hunk to `<file>.rej`. Resolve it
before committing: the `pre-commit` hook rejects tracked or staged `.rej` files
and conflict markers.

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

A recopy with `adr=true` creates the seed files of `docs/adr/`; an update does
not create or restore seeds. `adr=false` removes the Decisions section of
`AGENTS.md` but keeps `docs/adr/`:

```bash
mise x -- copier recopy --overwrite --defaults --data adr=true
mise x -- copier update --defaults --trust --conflict rej --data adr=false
```

Delete the ADRs by hand if they should go too.

## Who changes what

`.template-manifest.toml` assigns every file of a project to `managed`,
`reference`, `composite`, `migrated` or `seed`; only Copier changes the service
file `.copier-answers.yml`. The classes and their owners are in
[CONTRIBUTING.md](CONTRIBUTING.md#file-ownership).

`README.md`, `DEVELOPMENT.md` and `docs/adr/**` are seeds: an update neither
changes them nor restores them after deletion. The project settings
`.config/mise/conf.d/project.toml` and the Project Vale vocabulary are seeds
too. Deleting a seed is an opt-out; `copier recopy --overwrite` creates it
again. `package.json`, `.typos.toml` and `.gitignore` are migrated: the project
owns them after creation, and later template changes arrive through
migrations. `mise run lint:template` diffs managed files against the template
version pinned in `.copier-answers.yml`.

## Lint and tests

`mise` pins the tools in `.mise.toml` and installs them only from `mise.lock`.
`mise install` sets them up with the packages of `package.json` and the git
hooks; its first run writes `bun.lock`. Copier is pinned in both `mise.lock`
and `uv.lock`; pytest and yamllint come from `uv.lock`. The `pre-commit` hook
checks that the mise locks cover the configs, rejects unfinished update hunks,
runs the lint on a commit and fixes its typos, the `commit-msg` hook checks the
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

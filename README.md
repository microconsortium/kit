# Kit

![Kit by microconsortium](docs/brand/svg/kit-readme-banner.svg)

Kit by microconsortium is a language-agnostic project foundation: lint, git
hooks, tasks and AI agent rules that stay current through template updates. A
project README is a seed: template updates leave it unchanged.

Every project gets the files any project needs, whatever the language. They
are editor and git settings, contribution and security rules, AI agent
integration (`mise hook-env`, `mise mcp` and the skills of `packslip:` tools),
`mise` tasks and git hooks. The lint covers Markdown, YAML, TOML, JSON, shell
scripts, spelling, prose and comments, agent files and links. How to change the
template: [CONTRIBUTING.md](CONTRIBUTING.md).

## Create a project

A new project needs git, uv and mise; uv brings the Python of Copier. Copier
creates the project and its git repository, `mise install` sets up the rest
from the locks. `--trust` lets Copier run the `git init` task:

```bash
uvx copier@9.19.1 copy --trust \
  https://gitlab.com/microconsortium/templates/kit.git my-project
cd my-project && mise trust && mise install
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
| `owner_team` | `@microconsortium` | the owner in `CODEOWNERS` |
| `license` | `Apache-2.0` | `LICENSE`: Apache-2.0, MIT, or none without the file |
| `adr` | `false` | architecture decision records: `docs/adr/`, `adrs.toml`, `lint:adrs`, `adrs` MCP and the Decisions section of `AGENTS.md` |
| `meta` | `false` | a meta-repository: `[bootstrap.repos]` in `.mise.toml`, clones in `repos/` isolated by `.miserc.toml`, their tasks as `//repos/<name>:<task>`, `repos:*` tasks and the Meta-repository section of `AGENTS.md` |
| `git_host` | `none` | `gitlab` or `github`: `glab` or `gh` in `.config/mise/conf.d/`, the description template of a change request and the section of the host in `AGENTS.md` and `CONTRIBUTING.md` |
| `comment_width` | `80` | the most characters in a comment line |
| `comment_lines` | `4` | the most lines in a run of line comments |
| `comment_block_lines` | `15` | the most lines in a block comment or docstring |
| `comment_words` | `30` | the most words in a comment paragraph |
| `comment_sentence_words` | `20` | the most words in a comment sentence |

A recopy with `adr=true` creates the seed files of `docs/adr/`; an update does
not create or restore seeds. `adr=false` removes the Decisions section of
`AGENTS.md` but keeps `docs/adr/`:

```bash
mise x -- copier recopy --overwrite --defaults --trust --data adr=true
mise x -- copier update --defaults --trust --conflict rej --data adr=false
```

Delete the ADRs by hand if they should go too.

`meta=true` in an update adds `repos/`, its mise configs and the sections of
`AGENTS.md` and `CODEOWNERS`; the example of `[bootstrap.repos]` comes only with
a new `.mise.toml`, a seed. Add the repositories to `.mise.toml` by hand:

```bash
mise x -- copier update --defaults --trust --conflict rej --data meta=true
```

`git_host` in an update adds the files of the host and removes those of
another one; run `mise lock` after it for the new CLI:

```bash
mise x -- copier update --defaults --trust --conflict rej --data git_host=gitlab
mise lock
```

The `comment_*` limits go to the Vale rules of `.vale/styles/Base/` and to
the Prose limits of `CONTRIBUTING.md`. Another limit comes with an update:

```bash
mise x -- copier update --defaults --trust --conflict rej --data comment_width=100
```

## Who changes what

Every file of a project belongs to `managed`, `reference`, `composite`,
`migrated` or `seed`; only Copier changes `.copier-answers.yml`. The classes and
their owners are in [CONTRIBUTING.md](CONTRIBUTING.md#file-ownership).

`.config/mise/managed.mjs` lists the `managed` files and their hashes.
`mise run lint:managed` checks them offline, and `mise run lint:template` diffs
them against the template version pinned in `.copier-answers.yml`.

`README.md`, `DEVELOPMENT.md`, `docs/adr/**`, `.mise.toml`, `.lefthook.yml`,
`.commitlintrc.mjs`, `.yamllint.yml`, `.oxlintrc.json`, `.mcp.json`,
`.codex/config.toml`, `opencode.json` and the Project Vale vocabulary are seeds:
an update neither changes them nor restores them after deletion. Deleting a
seed is an opt-out; `copier recopy --overwrite` creates it again.
`package.json`, `.typos.toml` and `.gitignore` are migrated: the project owns
them after creation, and later template changes arrive through migrations.

## Lint

`mise` pins the tools in `.config/mise/conf.d/kit.toml` and installs them
only from `.config/mise/mise.lock`. `mise install` sets them up with the
packages of `package.json` and the git hooks; its first run writes `bun.lock`.
Copier is pinned in both `.config/mise/mise.lock` and `uv.lock`; yamllint comes
from `uv.lock`. The `pre-commit` hook
checks that the mise locks cover the configs, rejects unfinished update hunks,
runs the lint on a commit and fixes its typos. The `commit-msg` hook checks the
message with typos, Vale and commitlint by the rules of `.commitlintrc.mjs`.
The `pre-push` hook checks the Markdown and the comments of the pushed files
with Vale and their web links with lychee.

```bash
mise run lint
mise run fmt
```

- `lint` checks Markdown (`rumdl`), YAML (`yamlfmt`, `yamllint`), TOML
  (`tombi`), JS (`oxlint`), JSON/JS formatting (`oxfmt`), shell scripts
  (`shfmt`, `ShellCheck`), spelling (`typos`), prose (`Vale`), agent files
  (`agnix`), ADRs (`adrs`, when enabled), managed files and web links
  (`lychee`, needs the network).
- `fmt` fixes what the formatters can fix (`rumdl`, `yamlfmt`, `tombi`,
  `oxfmt`, `shfmt`, `typos`); remaining findings from `yamllint`, `oxlint`,
  `ShellCheck`, `Vale`, `agnix` or `adrs` are fixed by hand.

## Releases

The CI jobs of `.gitlab-ci.yml` release the template: `prepare` shows
the next version and its notes in every pipeline, `release` on `main` tags
`vX.Y.Z` and publishes the release. git-cliff computes both from the squash
commits by `.cliff.toml`; the rules are in
[CONTRIBUTING.md](CONTRIBUTING.md#versioning).

```bash
mise x -- git-cliff --offline --bumped-version
mise x -- git-cliff --offline --unreleased
```

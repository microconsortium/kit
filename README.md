# kit

![kit by microconsortium](docs/brand/svg/kit-readme-banner.svg)

AI-native project foundation by microconsortium: the harness for reliable
coding agents, with AGENTS.md, skills, linters and git hooks for every stack.

kit is a project template. One command creates a new repository from it, with
everything a project needs before its first line of code, whatever the
language. From then on, checks guard every commit, and one more command brings
in each new version of kit.

```mermaid
flowchart LR
    kit[kit] -- create --> project[Your project]
    project -- commit --> checks{Checks}
    checks -- pass --> history[(Git history)]
    kit -. update .-> project
```

## What you get

- **Rules for coding agents.** `AGENTS.md` and skills tell every agent how to
  work in the project. Claude Code, Codex and OpenCode also get a config that
  gives them its tools: you choose which agents.
- **Checks before every commit.** Git hooks check the formatting, the spelling,
  secrets and the commit message. A push also checks the prose and the links.
- **The same tools for everyone.** mise installs every tool in the version the
  project pins, on every machine.
- **Rules for people.** Contribution and security rules, code owners, a license
  and editor settings.
- **Updates that keep your work.** A new version of kit changes only what
  belongs to kit.

## Quick start

kit runs on macOS and Linux; on Windows, use WSL.

### Install three programs

| Program | What it does |
| --- | --- |
| [git](https://git-scm.com/downloads) | keeps the history of the project |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | runs Copier, the program that creates a project from a template |
| [mise](https://mise.jdx.dev/getting-started.html) | installs the other tools of the project in their pinned versions |

With [Homebrew](https://brew.sh): `brew install git uv mise`.

### Create the project

```bash
uvx copier copy --trust gl:microconsortium/kit my-project
```

Copier asks the [questions](#questions) about the project: Enter keeps the
default. `--trust` lets kit run `git init` in the new folder.

### Install the tools

```bash
cd my-project
mise trust
mise lock
mise install
```

`mise trust` lets mise read the settings of the folder. `mise lock` records the
version and the checksum of every tool: the first time, it downloads them and
takes several minutes. `mise install` installs the tools and the git hooks. If
`mise lock` says that a dependency graph is unavailable, run it again after
`mise install`.

### Make the first commit

```bash
git add -A
git commit -m "chore: create the project from kit"
```

The git hooks check the commit: once it passes, the project is ready. Every
commit message follows the [rules](CONTRIBUTING.md#commit-messages), as in
`type: what the change does`.

If a step fails, `mise doctor project` names what is missing and the command
that fixes it.

## Everyday commands

| To | Run |
| --- | --- |
| check the whole project | `mise run lint` |
| fix what the tools can fix by themselves | `mise run fmt` |
| find what is missing in the setup | `mise doctor project` |

## Update a project

```bash
mise x -- copier update --defaults --trust --conflict rej
mise lock
mise install
```

Copier brings in the new versions of kit and keeps your answers. A change that
clashes with your edits goes to a `.rej` file beside its file: apply it by hand
and delete the `.rej` file. The hooks reject a commit while one is left.
`mise lock` and `mise install` then set up the tools of the new version. What
each version changes: [releases](https://gitlab.com/microconsortium/kit/-/releases).

| Files | Who changes them |
| --- | --- |
| with the line `Managed by kit: change it there` or in `.config/mise/managed.sha256` | kit only: a change goes [to kit](CONTRIBUTING.md), and the hooks reject edits here |
| `AGENTS.md`, `CONTRIBUTING.md`, `CODEOWNERS` | both: you write only under the `Project` heading |
| the rest, such as `README.md` and `.mise.toml` | you: an update never overwrites them |

Only Copier changes `.copier-answers.yml`. The details:
[file ownership](CONTRIBUTING.md#file-ownership).

## Questions

| Question | Default | Gives the project |
| --- | --- | --- |
| `project_slug` | the name of the folder | the name of the repository: a-z, 0-9 and hyphens |
| `project_title` | the slug | the title of `README.md` and `CONTRIBUTING.md` |
| `project_description` | empty | the sentence under the title of `README.md` |
| `owner_team` | `@microconsortium` | who approves changes: the owner in `CODEOWNERS` |
| `license` | `Apache-2.0` | `Apache-2.0`, `MIT`, or `none` for no license file |
| `adr` | `false` | records of architecture decisions in `docs/adr/` |
| `meta` | `false` | a meta-repository: it clones other repositories into `repos/` and runs their tasks |
| `git_host` | `none` | `gitlab` or `github`: the command-line tool of the host and the rules of its merge requests |
| `renovate` | `false` | asked with `gitlab`: a bot that opens merge requests with new versions every night, in this repository and, with `meta`, in those of `[bootstrap.repos]` |
| `renovate_updates` | both | asked with `renovate`, what the bot updates: `template` by the releases of kit, `dependencies` of the project |
| `renovate_automerge` | `none` | asked when the bot updates the dependencies, what it merges by itself once CI passes: `patch`, or `minor` with the patches and the weekly lock files |
| `renovate_major` | `true` | asked with it: merge requests for major versions; `false` keeps each in the Dependency Dashboard until a tick there |
| `agents` | all four | the config of each coding agent: `claude-code`, `codex` and `opencode`; `antigravity` has none and adds only the checks of its files. `AGENTS.md` and the skills come with every answer |
| `languages` | none | strict tools: `python` with uv, Ruff, ty, complexipy, tach and deptry; `typescript` with Bun, Node.js, oxlint, tsc and knip; `css` with Bun, Node.js and Stylelint, for SCSS too |
| `python_version` | `3.14` | asked with `python`: `3.12` to `3.15`, the Python of mise, whose lock pins the patch, and the first `requires-python` |
| `line_length` | `120` | hidden: the characters in a line, `80` to `200`, for the editors, Ruff, oxfmt and the checks of Markdown, YAML, TOML and JSON |
| `release_age_hours` | `24` | hidden: the hours, `0` to `168`, before mise, uv, Bun and Renovate take a new release: most malicious ones are gone by then |
| `comment_width` and four more `comment_*` | `80`, `3`, `10`, `25`, `15` | hidden: the limits of code comments: characters a line, lines a run, lines a block, words a paragraph, words a sentence |
| `markdown_sentence_words` and five more `markdown_*` | `15`, `40`, `25`, `12`, `40`, `800` | hidden: the limits of Markdown: words a sentence, a paragraph, a list item and a table cell, characters a heading, words a file |

Copier does not ask the hidden questions and takes their defaults. `--data`
sets one, as in `--data line_length=100`. `--ask` brings them back:
`--ask line_length` or `--ask 'comment_*'` for all five. The default of a limit
is also its least value.

Everything else comes with a strict value already set. The configs that belong
to you, such as `.ruff.toml` or `.oxlintrc.jsonc`, can override a rule; the rest changes only in kit.

### Create without questions

`--defaults` asks nothing, for scripts and coding agents; `--data` gives the
answers that differ:

```bash
uvx copier copy --trust --defaults --data 'languages=[python]' gl:microconsortium/kit my-project
```

### Keep your own defaults

Answers that repeat in your projects go to the
[settings of Copier](https://copier.readthedocs.io/en/stable/settings/):
`~/.config/copier/settings.yml` on Linux,
`~/Library/Application Support/copier/settings.yml` on macOS.

```yaml
defaults:
  owner_team: "@my-team"
  git_host: gitlab
```

They replace the defaults of kit in new projects. An update keeps the answers
a project already has. Only an answer that the new version rejects, such as an
owner without `@`, goes back to the default: look at the diff of
`.copier-answers.yml`.

### Change an answer

Add `--data` to the [update](#update-a-project):

```bash
mise x -- copier update --defaults --trust --conflict rej --data license=MIT
```

- `adr=true` needs a recopy: only it creates `docs/adr/`. A recopy overwrites
  your files too, such as `README.md`: commit first, then `git diff` shows them
  and `git restore <file>` brings yours back.

  ```bash
  mise x -- copier recopy --overwrite --defaults --trust --data adr=true
  ```

- `adr=false` keeps `docs/adr/`: delete it by hand if the records should go.

- After a new `line_length`, `mise run fmt` rewraps your files; long lines of
  YAML are by hand.

- A new `release_age_hours` reaches only mise by itself. `uv.toml` and
  `bunfig.toml` are yours: change the time there by hand, then run `uv lock`. A
  Python project from before `uv.toml` creates it with one line,
  `exclude-newer = "24 hours"`. With more than 24 hours, the first
  `bun install` can refuse a fresh package of kit: run it once with
  `--minimum-release-age 86400`, and `bun.lock` keeps the version.

- `meta=true` needs your repositories in `[bootstrap.repos]` of `.mise.toml`,
  added by hand.

- `renovate=true` needs `.config/gitlab/kit.yml` in the `include` of your
  `.gitlab-ci.yml`, then the accounts and the schedule of `Update bot` in
  `CONTRIBUTING.md` of the project. Where to turn it on:

  | You want | Turn it on in |
  | --- | --- |
  | a bot for one repository | that repository |
  | one bot for a group | the meta-repository, with `meta=true` |
  | one bot, apart from the public repositories | a private meta-repository |

- `renovate_updates=[dependencies]` stops the releases of kit, and so new
  versions of the lint tools and of the bot: update by hand. `[template]` stops
  the rest. The next run closes the untouched merge requests of what you turned
  off. With `meta=true`, this holds for every repository of the bot.

- `renovate_automerge=patch` or `minor` needs tests in the pipeline and two
  settings of GitLab in every repository of the bot: see `Update bot` in
  `CONTRIBUTING.md` of the project. A release of kit, a major version and a
  minor one before 1.0 always wait for a person.

- `agents=[claude-code]` names every agent to keep. The update deletes what kit
  owns of the others, such as `.claude/settings.json`. The rest is yours, so
  delete it by hand: `.codex/` of Codex, `opencode.json` of OpenCode, `.mcp.json`
  and what is left in `.claude/` of Claude Code.

- An agent that you add to `agents` needs a recopy, as only it creates the files
  that are yours, and the lines of Claude Code in `.gitignore`:

  ```bash
  mise x -- copier recopy --overwrite --defaults --trust --data 'agents=[claude-code,codex]'
  ```

- `python_version=3.15` reaches only mise by itself. `requires-python` and the
  images are yours: follow `Python version` in `CONTRIBUTING.md` of the project.

- `languages=[python]` needs a recopy too, with `python_version` if not
  `3.14`: only it creates `pyproject.toml`, the configs `.ruff.toml`, `ty.toml`,
  `uv.toml`, `.complexipy.toml` and `tach.toml` and the Python lines of
  `.gitignore`. Then `uv lock` writes the first `uv.lock`.
  For the code you already have, follow `Python code from before kit` in
  `CONTRIBUTING.md` of the project.

  ```bash
  mise x -- copier recopy --overwrite --defaults --trust --data 'languages=[python]'
  ```

- `languages=[typescript]` needs a recopy too: only it creates `package.json`,
  `tsconfig.json`, `bunfig.toml`, `.oxlintrc.jsonc`, `.knip.jsonc` and the Bun
  and Node.js lines of `.mise.toml`. It overwrites the ones you have: take your
  packages and options back from `git diff`. Then `mise lock` and `bun install`
  write the locks. For the code you already have, follow
  `TypeScript code from before kit` in `CONTRIBUTING.md` of the project.

- `languages=[css]` needs a recopy too: only it creates `.stylelintrc.yml` and,
  without `typescript`, `package.json`, `bunfig.toml` and the Bun and Node.js
  lines of `.mise.toml`. In a project that has them, take yours back from
  `git diff` and run
  `bun add --dev postcss-scss stylelint stylelint-scss`. Then `mise lock` and
  `bun install` write the locks. For the styles you already have, follow
  `CSS code from before kit` in `CONTRIBUTING.md` of the project. Name every
  language in the answer: `languages=[typescript,css]`.

## Learn more

- [CONTRIBUTING.md](CONTRIBUTING.md): how to change kit and its checks.
- [Releases](docs/releases.md): how kit numbers and publishes its versions.
- [Architecture decisions](docs/adr/README.md): why kit works the way it does.
- [DEVELOPMENT.md](DEVELOPMENT.md): how to give the tools to other coding
  agents.
- [SECURITY.md](SECURITY.md): how to report a vulnerability.
- [Issues](https://gitlab.com/microconsortium/kit/-/issues): questions, bugs and
  ideas.
- [Apache-2.0](LICENSE): the license of kit.

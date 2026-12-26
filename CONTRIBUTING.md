# Contributing to kit

## Change requests

Every change goes to the default branch through a change request: a merge
request or a pull request, whichever the git host calls it. CI must pass and
reviewers must resolve every thread before the merge.
A new merge request starts with the rules of
`.gitlab/merge_request_templates/Default.md`; `glab` of mise works with merge
requests from the shell.

## Commit messages

[Conventional Commits](https://www.conventionalcommits.org/), lowercase types:

```text
type(optional scope): description
```

- **Types**: `feat` · `fix` · `refactor` · `perf` · `style` · `test` · `docs` ·
  `build` · `ops` · `chore`
- **Subject line**: at most 70 characters
- **Description**: in English, in the imperative mood ("add", not "added"),
  starting with a lowercase letter, no trailing dot
- **Scope**: optional context in parentheses, lowercase Latin letters and digits
- **Breaking changes**: `!` before the colon, `BREAKING CHANGE:` in the footer
- **Attribution**: no `Co-Authored-By` trailers and no Claude attribution

The `commit-msg` hook checks these rules and the style with Vale, by
`[COMMIT_EDITMSG]` of `.vale.ini`, and the spelling with typos. Rules of this
project go to the Vale style `.vale/styles/Project/`. Without the Vale
packages, which `mise deps` downloads, the hook rejects the commit.

git runs no `commit-msg` hook in a rebase, so the `pre-push` hook checks the
messages of the pushed commits again with `lint:commits`. For old commits from
before these rules, push once with `LEFTHOOK_EXCLUDE=commits`.

## Setup

[mise](https://mise.jdx.dev) pins the base tools in
`.config/mise/conf.d/kit.toml`, which comes from the template, and installs
them only from `.config/mise/mise.lock`. Project tools and tasks go to
`.mise.toml`. In a new project, and after a change to either config, `mise lock`
writes the locks. `mise install` installs the tools, the Vale packages and
the git hooks. Commit `.config/mise/mise.lock`, `.config/mise/locks/` and, when
`.mise.toml` adds tools or skills, `mise.lock`, and `.mise/locks/` for its PyPI
and npm tools:

```bash
mise lock  # in a new project or after a change to a mise config
mise install
```

`mise lock` also locks Copier and its Python dependencies in
`.config/mise/locks/`. Copier runs on its own Python of mise, outside the
shell. `mise lock` can write that graph only once this Python is installed:
when it says the graph is unavailable, run `mise install` and `mise lock`
again.

mise takes no release younger than 24 hours, by
`.config/mise/conf.d/release-age.toml`: most malicious ones are gone by then.
An exact version does not wait, except of a PyPI tool: there `mise lock` says
that the graph is unavailable until the time is over, and
`mise lock --minimum-release-age 0s` skips the wait once. The hidden answer
`release_age_hours` of Copier sets the time.

`mise doctor project` checks the setup: the tools, the packages, the Vale
styles and the git hooks. A check that fails names the command that fixes it.

To put the installed tools on `PATH`, follow
[Activate mise in your shell](https://mise.jdx.dev/shell-setup.html) and check
with `mise doctor`. Without activation, run tools via `mise run` or
`mise x --`. `mise completion <shell> --install` adds tab completion for
commands, flags, tools and tasks.

Your own settings of mise go to `mise.local.toml`. git ignores every local
config of mise, `*.local.toml`, such as `.config/mise/config.local.toml`.

`mise lsp` is a language server for the mise configs and no other TOML file.
An editor that runs it for TOML marks unknown keys, wrong values, unknown tasks
and cycles as you type, and completes keys and tool names. Leave the format to
tombi: `mise lsp` formats in the style of `mise fmt`, which differs from tombi
and reorders keys.

mise installs tools only through the backends in `enable_backends` of
`kit.toml`. A project that needs another backend, such as `npm`, sets the
whole list in `[settings]` of `.mise.toml`: its list replaces the base one.

mise checks every download against the checksum in the lock. When the release
of a tool, such as uv or rumdl, has attestations, mise checks them on every
download too: `locked_verify_provenance` in `kit.toml`. Without it, mise
trusts a lock entry that records them, and an edited lock could swap the tool.
A tool without attestations has only its checksum: in a lock diff, check where
its URL points.

`mise run` and `mise x` download the Vale packages again when `.vale.ini` or
`kit.toml` change: the `[deps]` provider `vale` of `kit.toml`, which
`mise deps --list` shows. It runs in CI too; a job that does not need it passes
`--no-deps`. A failed `vale sync` stops nothing, and the next mise command
tries again.

A tool of the `packslip:` backend can bring agent skills; every other skill
has its entry in `[skills]` of `.mise.toml`. `mise skills add <URL>` adds a
skill from GitHub: it fetches the skill, writes the entry and locks it. An own
skill lives in `.agents/skills/<name>`, the dir of the open standard, with the
entry `source = "path:.agents/skills/<name>"`. `lint:skills` fails on an own
skill without its entry, on an entry with another path and on `[skills]` in
another config. Read a skill before you declare it: agents act on its
instructions.

A skill from another git server, such as GitLab, has a `git::` source, and git
fetches it with your own access. The directory of the skill follows `//`:

```bash
mise skills add 'git::ssh://git@gitlab.com/group/skills.git//skills/review'
```

`mise skills add` takes no commit younger than 24 hours. For
a fresh skill that you trust, pass `--minimum-release-age 0s`.

`mise install` links the skills into each dir of `skills.dirs`:
`.agents/skills` and `.claude/skills`, which Claude Code reads. The links hold
absolute paths and stay local: git ignores them, never commit them. After a
move of the project, `mise skills sync` links them again. A file of one agent
goes to git only when no open standard covers it.

`mise lock` pins a
declared skill from git to a commit in `mise.lock`; when it says that the
lockfile cannot record skills, run `mise lock --upgrade` once. The new format
locks every dependency of a PyPI tool, and only a wheel can be locked: a tool
released only as source no longer installs. A skill with `ref` follows its
branch or tag; with `version`, such as `"latest"` or `"2"`, it follows the
GitHub releases, so a `git::` source takes only `ref`. `mise outdated` lists the
skills an upgrade would move, and `mise skills upgrade` moves them, by default
to a release or commit older than 24 hours; commit
`mise.lock` after it.

`mise audit --no-global` checks the tools of the configs here, without your
global ones, against the known vulnerabilities in OSV.dev. It needs the
network and fails on any advisory, also one that no version fixes yet.

The `pre-commit` hook checks the mise locks and configs, rejected update hunks
and conflict markers. It runs the checks below on the Markdown, the YAML and the
agent files of a commit and fixes only typos with one correction. Project jobs
go to `.lefthook.yml`; local hook overrides go to `.lefthook-local.yml`. The
jobs of `pre-commit` run at once, so a job that runs mise passes `--no-deps`:
two `vale sync` at once break each other.

git runs a hook with the `PATH` of its caller, such as an editor or an agent of
another folder. So `lefthook: mise exec -- lefthook` in `.lefthook.yml` picks
the lefthook of this checkout. lefthook reads this key from no extended file.

lefthook merges `.config/lefthook/kit.yml` over `.lefthook.yml`, field by
field. A job of `.lefthook.yml` named like a base job can add fields, such as
`skip` or `exclude`, but the `glob` and `run` of the base win. Only
`.lefthook-local.yml` overrides both. So the glob of a base job takes every
file type of its task: to check more files, widen the task in `.mise.toml`, as
in [Lint](#lint).

## Lint

`lint` checks the tracked files, `fmt` fixes what the tools can fix by
themselves:

```bash
mise run lint
mise run fmt
```

Each tool has its own task, `lint:<tool>`, and `fmt:<tool>` where it can fix
by itself, such as `mise run lint:rumdl`; `lint` and `fmt` run all of them.
A `lint:<tool>` that needs no network keeps its result: with the same files,
configs, task and tools, mise replays the log of its last pass.
`mise run --force lint` runs every task anyway, and `mise run -c lint` goes on
after a failure. Every lint task that needs no network has the tag `offline`:
`mise run --tag offline` runs all but `lint:lychee` and `lint:template`, which
stop after 5 minutes. `mise tasks log <task>` shows the output of the last run
of a task.

A line has at most 120 characters in every tool, by the `line_length` answer of
Copier. `copier update --data line_length=100` changes it in all configs at
once; `mise run fmt` then rewraps the files, and long lines of YAML are by hand.

- **Markdown**: rumdl, by the rules in `.rumdl.toml`. A single exception goes
  in a comment on the line before it: `<!-- rumdl-disable-next-line MD013 -->`.
- **YAML**: yamlfmt formats and ryl checks, by the rules in `.yamlfmt.yml`
  and `.ryl.toml`. What ryl finds after `fmt` you fix by hand. A single
  exception goes in a comment at the end of the line, rules separated by
  spaces: `# ryl disable-line rule:line-length`.
- **TOML**: tombi, by the rules in `tombi.toml` and the JSON schema of each
  file: its `#:schema` line or the SchemaStore catalog. tombi caches the
  schemas for a day; offline it uses them at any age, and a schema it never
  fetched fails `lint:tombi`.
- **Spelling**: typos, on every tracked file and file name, by the rules and
  the words of this project in `.typos.toml`. A single exception goes in a
  comment at the end of the line:
  `# spellchecker:disable-line`, or `<!-- spellchecker:disable-line -->` in
  Markdown.
- **Prose**: Vale, on the tracked Markdown and the comments of code and
  configs, by `.vale.ini`, the rules in `.vale/styles/Base/` and what
  `vale sync` downloads. Errors block the `pre-push` hook; the rest only shows.
  Project words go to `.vale/styles/config/vocabularies/Project/accept.txt`;
  the rest belongs to the template, see [Prose limits](#prose-limits).
- **Links**: lychee, on the web links of the tracked Markdown, by
  `lychee.toml`; it needs the network. The `pre-push` hook checks the pushed
  Markdown; offline, push with `LEFTHOOK_EXCLUDE=lychee`. rumdl checks local
  links. A 403 or a 429 passes, and `.lycheecache` keeps passes for a day.
  `.lycheeignore` lists the links that lychee cannot check.
- **Agent files**: agnix, on `AGENTS.md`, `CLAUDE.md`, skills, hooks and MCP
  configs, by `.agnix.toml`, with `--strict`: warnings fail like errors. It
  checks the whole tree on every commit, without the paths in `exclude` of
  `.agnix.toml`: agnix reads git-ignored files too. `agnix explain AS-012`
  shows a rule. agnix has no build for Intel macOS, where `lint:agnix` skips.
- **One source for agents**: `lint:agents` fails on a tracked file of one
  agent that `.config/agents/forbidden` lists: `CLAUDE.md`, `GEMINI.md`,
  `.cursorrules`, Copilot instructions and the like, and every skill dir but
  `.agents/skills`. Each agent ranks such a
  file against `AGENTS.md` its own way, and Claude Code skips `AGENTS.md` next
  to a `CLAUDE.md`. `mise doctor project` warns of a local `CLAUDE.local.md`
  or `AGENTS.override.md`, which hide `AGENTS.md` too.
- **Skills**: `lint:skills` fails on an own skill without its entry in
  `[skills]` of `.mise.toml`, on an entry with another path and on `[skills]`
  in another config.
- **Git hooks**: lefthook merges a job of `.lefthook.yml` into the base job
  of `.config/lefthook/kit.yml` with its name. `lint:lefthook` fails on such a
  job, on a setting that changes a base hook and without the key that runs the
  lefthook of mise; changes for one machine go to `.lefthook-local.yml`.
- **Commit messages**: `lint:commits` checks the messages of the commits that
  no remote branch holds, by the rules of the `commit-msg` hook. In CI it does
  nothing: the commits are pushed already.
- **Shell**: shfmt formats and ShellCheck checks the tracked `*.sh` files, by
  `.shellcheckrc`.
- **mise configs**: `lint:mise` runs `mise tasks validate` on the tasks of
  this project and `mise config explain` on its mise configs. It fails on a
  cycle, an unknown task, a broken glob, an empty script or a key that mise
  does not read, warnings included.
- **Managed files**: `lint:managed` checks the `managed` files offline in
  `pre-commit` with `sha256sum --check` against `.config/mise/managed.sha256`,
  which kit renders for the answers of this project. `lint:template` renders
  the template pinned in `.copier-answers.yml` with Copier and diffs them, the
  Vale rules without a hash included. It needs access to the template
  repository and does not run in the `pre-commit` hook.

The lasting rule changes come from the template. `.typos.toml`, `.gitignore`,
the Project vocabulary and style and `.lycheeignore` belong to this project.

A project changes the files of a tool in `.mise.toml`: a block of the task
without `run` and `extends` keeps the command. `vars.files` replaces the
`git ls-files` patterns of the tracked files. `sources` adds globs to what the
result depends on: a file type missing there reruns nothing when it changes.
`vars.sources` has no effect here. A block with `sources` needs `outputs = []`,
or the task fails, and `!@gitignore` at the end, which excludes only from the
globs before it.

```toml
[tasks."lint:rumdl"]
vars.files = "'*.md' '*.mdx'"
sources = ["**/*.mdx", "!@gitignore"]
outputs = []
```

A lint task of the project that needs no network takes `tags = ["offline"]`;
one that extends the `cached` template of `kit.toml` has the tag already.

### Comments

People and coding agents take a comment as a fact about the code, so a false
comment costs more than a missing one.

- **Only what the code cannot say**: a reason, a constraint from outside or a
  trap in an obvious simplification. Delete a comment that repeats the code.
- **Only the current code**: no earlier version ("no longer", "now uses") and
  no trace of the task or the review. This history goes to the commit message.
- **Fixed in the same change**: a change that makes a comment false fixes or
  deletes it.

### Prose limits

Vale reads comments as prose. It reads them in the languages it has a grammar
for, and in YAML, TOML, shell, Dockerfile, Makefile, ignore files, INI, HCL,
Nix, SQL and the other files of `.vale.ini`. Directives such as
`# shellcheck disable` are not prose, and trailing comments of a file without
a grammar go unchecked.

| Text | Limit |
| --- | --- |
| Comment line | 80 characters; a link, `# syntax=` and `# check=` pass |
| Run of line comments | 4 lines |
| Block comment or docstring | 15 lines |
| Comment paragraph | 30 words |
| Comment sentence | 20 words |
| Markdown paragraph | 100 words |
| Markdown sentence | 30 words |
| List item | 50 words |
| Table cell | 30 words |
| Heading | 60 characters |
| Document | 5000 words |

A `TODO` names its issue: `TODO(#123):`, `TODO(group/project#123):` or
`TODO(KEY-123):`. `FIXME`, `XXX`, `HACK` and `KLUDGE` fail, as do wordy phrases
such as `in order to` and filler such as `note that`. Text that a chatbot left
behind fails too, such as `:contentReference[oaicite:0]`. Commented-out code
and banner lines only warn.

Comments at the ends of adjacent lines, aligned in one column, read as one
comment; a blank line splits them. A file has no exceptions: shorten the
text or move the details to the docs. The comment limits are the `comment_*`
answers of Copier: `copier update --data comment_width=100` changes one, for
the whole project. The first `vale sync` downloads the code grammars of this
Vale version from its release.

## Template updates

The `lint` job of `.config/gitlab/kit.yml` runs `mise run -c lint` in every
merge request. `.gitlab-ci.yml` includes it and belongs to the project.

Copier generates this project. Only `copier update` changes
`.copier-answers.yml`. `.config/mise/managed.sha256` lists the `managed` paths.
Change managed files in the template repository, not here; `lint:managed` and
`lint:template` catch local edits.

```bash
mise x -- copier update --defaults --trust --conflict rej
```

`--trust` runs migrations. An update from a version before the required stop
of the template fails before it changes a file and names the release to update
to first. An unaccepted hunk leaves the file valid and writes
`<file>.rej`; resolve it before committing. The `pre-commit` hook rejects
tracked or staged `.rej` files and conflict markers.

`AGENTS.md` and this file end with a part of the project, under the comment of
the `Project` heading. `CODEOWNERS` has the same rule between `# Project` and
`# Managed by kit`.
Project mise settings go to `.mise.toml`, lefthook jobs to `.lefthook.yml`,
commit message rules to `.vale/styles/Project/`, and Vale words to the
Project vocabulary. `README.md`, `DEVELOPMENT.md`,
`docs/adr/**` and those project configs are seeds:
updates leave them unchanged and do not restore them after deletion. Use
`copier recopy --overwrite` to create a seed again.
`.mise.toml`, `.typos.toml`, `.gitignore` and `.lefthook.yml` are migrated: the
project owns them, and template changes arrive only through migrations.

## Project

<!-- Below is the project's own part: template updates never change it. -->

### Layout

| Path | Becomes |
| --- | --- |
| `/` | the template and a project of itself: `copier.yml`, the docs, the release CI |
| `template/` | a generated project |

The root is a project of a released kit. Its managed files and the text above
a `Project` marker change only with the update after a release
([Publishing](docs/releases.md#publishing)), so a new rule goes to `template/`
alone. `copier.yml`, `copier/`, `pyproject.toml`, `uv.toml`, `uv.lock`, `.cliff.toml`
and `.gitlab-ci.yml` never reach a project. Why Copier:
[ADR 0001](docs/adr/0001-copier.md).

### Options

[Options](docs/options.md) says which value deserves a question of
`copier.yml`. A question:

- has a default that keeps what projects had before it, so an update with
  `--defaults` changes nothing in them; another default needs `!`;
- keeps its files in `template/`, with an `_exclude` entry for the other
  answers, guarded by `is not defined` for the old version on an update, or by
  `is defined` when that version had the files;
- puts its text in shared files under `{% if %}`, with no blank lines left
  without it;
- is renamed or removed only with `!` and a migration of the answers.

An agent of `agents` brings its project config, and its name goes to `tools` of
`.agnix.toml`. The default lists the agents from before the question, so a new
one stays out of it. An `_exclude` entry of an agent is guarded by `is defined`:
an old version without the question rendered the files of every agent. What
holds for any agent, such as `.config/agents/forbidden`, has no condition.

A language of `languages` brings `.config/mise/conf.d/<language>.toml`, the
base configs of its tools and its seeds. A framework or a platform is a stack,
a template of its own. Why:
[ADR 0002](docs/adr/0002-options.md), [ADR 0003](docs/adr/0003-stacks.md).

### File ownership

Every rendered path but `.copier-answers.yml`, which only Copier changes, has
one class ([ADR 0004](docs/adr/0004-manifest.md)):

| Class | Who changes it | In kit |
| --- | --- | --- |
| [managed](docs/adr/0005-managed.md) | the template, on every update | a hash in `managed.sha256.jinja`, a line in `CODEOWNERS.jinja`, the header `Managed by kit: change it there` |
| [composite](docs/adr/0007-composite.md) | the template above the `Project` marker, the project below | `AGENTS.md`, `CONTRIBUTING.md`, `CODEOWNERS` |
| [seed](docs/adr/0008-seed.md) | the project; the template creates it once | an `_exclude` entry for `_copier_operation == 'update'` |
| [migrated](docs/adr/0009-migrated.md) | the project, and the template by migrations | the same entry: `.mise.toml`, `.typos.toml`, `.gitignore`, `.lefthook.yml` |
| [reference](docs/adr/0006-reference.md) | an external artifact with its own versions | none yet |

- **Hashes**: `mise run fmt:manifest` writes them. A path of only some answers
  stands under `{% if %}`, and `rendered()` hashes a file with an answer in it. The Vale rules with a
  `comment_*` or `markdown_*` answer have no hash: only `lint:template` checks them.
- **Includes before markers**: when a tool can extend a config, the base is a
  managed `.config/<tool>/kit.*` and the root config a seed. Template text next
  to a marker can conflict with the part of the project.
- **Locks**: kit ships none; `mise lock` writes them in the project.
- **CI**: a project on GitLab gets the `lint` job, a managed `.config/gitlab/kit.yml`, and `.gitlab-ci.yml`, a seed that
  includes it. With `renovate`, the same file has the job of the bot. Other hosts get no CI config. What belongs to one
  git host comes only with its `git_host` answer.

### Migrations

`_migrations` of `copier.yml` runs the scripts of `copier/migrations/`, and
`required_stop.py` before every update. A migration:

- has the version of the release that introduces it;
- uses only the Python standard library;
- takes any state of the files and runs twice without harm: it adds what is
  missing, and where the content differs, it warns on stderr and passes;
- changes `.mise.toml`, `.typos.toml`, `.gitignore` and `.lefthook.yml` line by
  line, never as a whole;
- lives until the next breaking release. That release deletes it, passes the
  newest deleted version to `required_stop.py` and names this stop in its
  `BREAKING CHANGE:` footer ([ADR 0010](docs/adr/0010-migration-lifetime.md)).

### Lint tasks

The lint here does not see what only a project gets, such as `.jinja` files:
`mise run test:project` checks a change in a [trial project](AGENTS.md#tools).

- **Names**: `lint:<tool>` checks and `fmt:<tool>` fixes, by the command of the
  tool. A task of no single tool is named for what it checks, as `lint:rej`.
  `lint` and `fmt` take in every such task.
- **Pairs**: each `fmt:<tool>` has a `lint:<tool>` that fails on what it would
  change.
- **Description**: `<Lint|Fix> <what> with <tool>`.
- **Templates**: an offline lint extends `cached` of `kit.toml`, a fix extends
  `tracked`. A lint has the tag `offline`, or a `timeout` when it needs the
  network.
- **Hooks**: a job has the name of its tool. In `pre-commit` the jobs run at
  once, so they call `mise run --no-deps`.
- **Renders**: `lint:manifest`, of kit only, gives every question each value
  and checks the hashes and both ends of `line_length` and
  `release_age_hours`.

### Linters

Every rule is on, as strict as the tool allows; one goes off only with its
reason in the config. The comments of the configs in `template/` have the
details. Beyond them:

- **Bumps**: Renovate opens one merge request for all the tools and one for
  their majors. New versions bring new findings: add `mise run fmt` and the
  fixes to its branch. `pyproject.toml` pins Copier and ryl a second time.
- **Rules of Renovate**: those of every project are in
  `template/.config/renovate/kit.json5.jinja`, by the
  `renovate_*` answers; `renovate-config` of GitLab CI validates each render.
  Those of kit alone, for the versions in `template/`, are in
  `.renovaterc.json5`. The bot runs in the meta-repository, so a new rule for
  all works there after its update.
- **Bumps by hand**: Renovate does not see the Python of Copier in `kit.toml`.
- **Python**: Ruff extends a managed base. ty, complexipy and tach read one
  file, a seed, so a change of their rules reaches only new projects. deptry
  reads only `pyproject.toml`, which holds no tool settings, and keeps its
  defaults.
- **TypeScript**: oxlint and tsc extend managed bases. knip reads one file, a
  seed. The base of oxlint also decides on the rules of React, which a project
  turns on with the plugin. The `$schema` lines of oxfmt, oxlint and knip name
  their versions: Renovate changes them in the same bump.
- **CSS**: Stylelint cannot turn on every rule at once, so its managed base names
  each one. A bump adds the new rules, on or off with a reason. The versions are
  in `package.json` of the project, the only place that a plugin loads from.
- **yamlfmt**: its options change no data, and a second run changes nothing.
  Check both before you change an option or the version.
- **typos**: its config in `template/` ends in `.jinja`, or typos would take it
  for the config of that folder.
- **Vale**: each rule of `Base/` has test cases, and `lint:vale` fails on a
  rule that fires in none. A new file type goes to the comment section of
  `.vale.ini` and to a view: without a view, Vale reads every line as prose.
- **Text of kit**: a Markdown file with it goes to the section of the `Kit*`
  rules, whose limits no answer changes.

### Merge requests

`main` takes only merge requests: squashed, fast-forwarded, with a green
pipeline and resolved threads. Each one is one logical change and becomes one
commit, from which git-cliff makes the version and the notes.

- **Title**: a commit header by [Commit messages](#commit-messages). Unfinished
  work gets the Draft status.
- **Description**: the commit body, required here: 1-3 lines of plain text on
  why, and `Closes #N` for an issue. With `!` in the title, it ends with
  `BREAKING CHANGE: <what projects do after copier update>`.
- **No lint**: the hooks check only commits, and only an unknown type fails
  `prepare`. A merge request of one commit lands with the message of that
  commit, so write it by the same rules.
- **Preview**: the `prepare` job prints the version and the release notes.
  GitLab does not rerun it after an edit of the title or the description: run
  the pipeline again.

Versions, pre-releases and publishing: [Releases](docs/releases.md).

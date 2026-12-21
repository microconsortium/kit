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

The `commit-msg` hook checks these rules with commitlint, by
`.config/commitlint/kit.mjs` and `.commitlintrc.mjs`, the spelling with
typos and the style with Vale.

## Setup

[mise](https://mise.jdx.dev) pins the base tools in
`.config/mise/conf.d/kit.toml`, which comes from the template, and installs
them only from `.config/mise/mise.lock`. Project tools and tasks go to
`.mise.toml`. In a new project, and after a change to either config, `mise lock`
writes the locks. `mise install` installs the tools, the packages of
`package.json` and the git hooks; its first run writes `bun.lock`. Commit
`.config/mise/mise.lock`, `.config/mise/locks/`, `bun.lock` and, when `.mise.toml`
adds tools or skills, `mise.lock`, and `.mise/locks/` for its PyPI and npm
tools:

```bash
mise lock  # in a new project or after a change to a mise config
mise install
```

`mise lock` also locks Copier and its Python dependencies in
`.config/mise/locks/`. Copier runs on its own Python of mise, outside the
shell. `mise lock` can write that graph only once this Python is installed:
when it says the graph is unavailable, run `mise install` and `mise lock`
again.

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

`mise run` and `mise x` install the packages and the Vale styles again when
`package.json`, `bun.lock`, `.vale.ini` or `kit.toml` change: the `[deps]`
providers `packages` and `vale` of `kit.toml`, which `mise deps --list`
shows. They run in CI too; a job that needs neither passes `--no-deps`. A
failed `vale sync` stops nothing, and the next mise command tries again.

A tool of the `packslip:` backend can bring agent skills; every other skill
has its entry in `[skills]` of `.mise.toml`. `mise skills add <URL>` adds a
skill from GitHub: it fetches the skill, writes the entry and locks it. An own
skill lives in `.agents/skills/<name>`, the dir of the open standard, with the
entry `source = "path:.agents/skills/<name>"`. `lint:skills` fails on an own
skill without its entry, on an entry with another path and on `[skills]` in
another config. Read a skill before you declare it: agents act on its
instructions.

`mise install` links the skills into each dir of `skills.dirs`:
`.agents/skills` and `.claude/skills`, which Claude Code reads. The links hold
absolute paths and stay local: git ignores them, never commit them. After a
move of the project, `mise skills sync` links them again. A file of one agent
goes to git only when no open standard covers it.

`mise lock` pins a
declared skill from GitHub to a commit in `mise.lock`; when it says that the
lockfile cannot record skills, run `mise lock --upgrade` once. The new format
locks every dependency of a PyPI tool, and only a wheel can be locked: a tool
released only as source no longer installs. A skill with `ref` follows its
branch or tag; with `version`, such as `"latest"` or `"2"`, it follows the
GitHub releases. `mise outdated` lists the skills an upgrade would move, and
`mise skills upgrade` moves them, by default to a release or commit that is a
day old; commit `mise.lock` after it.

`mise audit --no-global` checks the tools of the configs here, without your
global ones, against the known vulnerabilities in OSV.dev. It needs the
network and fails on any advisory, also one that no version fixes yet.

The `pre-commit` hook checks the mise locks and configs, rejected update hunks
and conflict markers. It runs the checks below on the Markdown, the YAML and the agent files
of a commit and fixes only typos with one correction. Project jobs go to
`.lefthook.yml`; local hook overrides go to `.lefthook-local.yml`. The jobs of
`pre-commit` run at once, so a job that runs mise passes `--no-deps`: two
`vale sync` at once break each other.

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
- **Shell**: shfmt formats and ShellCheck checks the tracked `*.sh` files, by
  `.shellcheckrc`.
- **mise configs**: `lint:mise` runs `mise tasks validate` on the tasks of
  this project and `mise config explain` on its mise configs. It fails on a
  cycle, an unknown task, a broken glob, an empty script or a key that mise
  does not read, warnings included.
- **Managed files**: `lint:managed` verifies `managed` file hashes offline in
  `pre-commit` against `.config/mise/managed.mjs`; `lint:template` renders the
  template pinned in `.copier-answers.yml` with Copier and diffs them.
  `lint:template` needs access to the template repository and does not run in
  the `pre-commit` hook.

The lasting rule changes come from the template. `.typos.toml`, `.gitignore`,
`package.json`, the Project vocabulary and `.lycheeignore` belong to this
project.

A project changes the files of a tool in `.mise.toml`: a block of the task
with only `vars` keeps the command. `vars.files` holds the `git ls-files`
patterns of the tracked files. `vars.sources` is one glob, with braces for
several, of what the result depends on: a file type missing there reruns
nothing when it changes.

```toml
[tasks."lint:rumdl"]
vars = { files = "'*.md' '*.mdx'", sources = "{**/*.md,**/*.mdx,.rumdl.toml}" }
```

A lint task of the project that needs no network takes `tags = ["offline"]`;
one that extends the `cached` template of `kit.toml` has the tag already.

### Prose limits

Vale reads comments as prose. It reads them in the languages it has a grammar
for, and in YAML, TOML, shell, Dockerfile, Makefile, ignore files, INI, HCL,
Nix, SQL and the other files of `.vale.ini`. Directives such as
`# shellcheck disable` are not prose, and trailing comments of a file without
a grammar go unchecked.

| Text | Limit |
| --- | --- |
| Comment line | 80 characters; a line with a link passes |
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
such as `in order to` and filler such as `note that`. Commented-out code and
banner lines only warn.

Comments at the ends of adjacent lines, aligned in one column, read as one
comment; a blank line splits them. A file has no exceptions: shorten the
text or move the details to the docs. The comment limits are the `comment_*`
answers of Copier: `copier update --data comment_width=100` changes one, for
the whole project. The first `vale sync` downloads the code grammars of this
Vale version from its release.

## Template updates

Copier generates this project. Only `copier update` changes
`.copier-answers.yml`. `.config/mise/managed.mjs` lists the `managed` paths.
Change managed files in the template repository, not here; `lint:managed` and
`lint:template` catch local edits.

```bash
mise x -- copier update --defaults --trust --conflict rej
```

`--trust` runs migrations. An unaccepted hunk leaves the file valid and writes
`<file>.rej`; resolve it before committing. The `pre-commit` hook rejects
tracked or staged `.rej` files and conflict markers.

`AGENTS.md` and this file end with a part of the project, under the comment of
the `Project` heading. `CODEOWNERS` has the same rule between `# Project` and `# Managed by kit`.
Project mise settings go to `.mise.toml`, lefthook jobs to `.lefthook.yml`,
commitlint rules to `.commitlintrc.mjs`, and Vale words to the Project
vocabulary. `README.md`, `DEVELOPMENT.md`,
`docs/adr/**` and those project configs are seeds: updates leave them unchanged
and do not restore them after deletion. Use `copier recopy --overwrite` to
create a seed again.
`package.json`, `.typos.toml` and `.gitignore` are migrated: the project owns
them, and template changes arrive only through migrations.

## Project

<!-- Below is the project's own part: template updates never change it. -->

### Layout

kit is a Copier template: it generates projects, and `copier update`
brings its new releases to them. Every project starts generic, whatever the
language. The repository has two levels:

| Path | Becomes |
| --- | --- |
| `/` | the template itself: `copier.yml`, the docs, the CI |
| `template/` | a project generated by the template |

`copier.yml` is one YAML document: the Copier settings, then the questions.
Every question has a default, so projects update with `--defaults`.
`_min_copier_version` is the oldest Copier that renders the template; `uv.lock`
and the mise lock pin the one this repository runs. The commands of the
[README](README.md) take any newer Copier. Why Copier:
[ADR 0001](docs/adr/0001-copier.md).

### Options

An option of a project is a question in `copier.yml` with a default, and the
files it adds stay in `template/`. An `_exclude` entry leaves them out without
the answer, guarded by `is not defined` for the old version on an update, as
`license` and `adr` do. The default keeps what projects had before the
question, so `--defaults` changes nothing in them.

A question is renamed or
removed only with `!` and a migration of the answers. Text that only an option
brings goes under `{% if %}` in the file of the template, with no blank lines
left without it. Why questions: [ADR 0002](docs/adr/0002-options.md); a
larger addition is a stack, a template of its own: [ADR 0003](docs/adr/0003-stacks.md).

### File ownership

A project is updated from the template with `copier update`. Every rendered
path belongs to exactly one of five classes. `.copier-answers.yml` is service
data outside the classes: only Copier changes it. Why the classes:
[ADR 0004](docs/adr/0004-manifest.md).

| Class | Owner and update behavior |
| --- | --- |
| `managed` | the template owns the whole file; a customization needs a question or an override file, not an edit in the project |
| `reference` | the project keeps a thin, versioned reference to an external artifact that owns the content |
| `composite` | the file combines a base of the template with a separate part or extension of the project |
| `migrated` | the project owns the file after creation; later changes of the template arrive through migrations, not a full render |
| `seed` | the template creates the file once; an update leaves it to the project |

- `template/.config/mise/managed.sha256.jinja` lists the managed paths and
  their hashes for `sha256sum`; a path of only some answers stands under
  `{% if %}`. A changed managed file needs its new hash there.
- Every managed file has the header `Managed by kit: change it there`
  where its format allows comments. `lint:template` renders the template at
  `_src_path` and `_commit` of the project and diffs every managed path. It
  needs access to that repository, belongs to `lint`, and does not run in the
  `pre-commit` hook. Why managed files: [ADR 0005](docs/adr/0005-managed.md).
- Seed and migrated paths have `_exclude` entries guarded by
  `_copier_operation == 'update'`, matching the manifest.
- An update neither changes nor restores a seed: deleting one is an opt-out.
  `copier recopy --overwrite` creates it again. Why seeds:
  [ADR 0008](docs/adr/0008-seed.md).
- `package.json`, `.typos.toml` and `.gitignore` are migrated. After creation,
  only the project and the migrations of the template change them. Why migrated
  files: [ADR 0009](docs/adr/0009-migrated.md).
- No reference files exist yet. Move content to an external versioned
  artifact when it has a second consumer, such as a stack; update the version
  of its reference by hand. Why references: [ADR 0006](docs/adr/0006-reference.md).
- `.config/mise/mise.lock`, its native dependency locks in `.config/mise/locks/`,
  and `bun.lock` are not shipped: `mise lock` and the first `mise install` write
  them, and the project commits them. A tool in `.mise.toml` adds `mise.lock`,
  and a PyPI or npm tool there its dependency locks in `.mise/locks/`, which the
  project commits too. Installs read the locks and never change them
  (`[tool_config] locked = true`); the `pre-commit` hook runs `mise lock --check`.
- The root is a project of kit itself, pinned in `.copier-answers.yml`.
  Its managed files are regular files, not symlinks, and `lint:template` checks
  them against that release. Project additions live in the composite and seed
  files like those of any other project.
- `copier.yml`, `copier/`, `template/`, `pyproject.toml`, `uv.lock`,
  `.cliff.toml` and `.gitlab-ci.yml` belong to the template alone and stay
  outside the project manifest.
- Projects get no CI config. A project names its git host only by the
  `git_host` answer: `gitlab` or `github` adds the CLI of the host in
  `.config/mise/conf.d/`, the description template of a change request and
  a section of `AGENTS.md` and `CONTRIBUTING.md`.
- Otherwise the template names GitLab only in its release files,
  `.gitlab-ci.yml` and `.cliff.toml` ([Releases](#releases)), and in its link
  in the project `README.md`. The root answers `git_host: gitlab` for the glab
  of its releases. The agnix backend `github:agent-sh/agnix`
  names where the tool comes from, not the host of the repository.

#### Composite files

The template owns the base and the project owns the separate part. An include
mechanism of the tool is preferred; a marker heading is used where the format
has no include.

| Base of the template | Part of the project |
| --- | --- |
| `AGENTS.md`, `CONTRIBUTING.md` above `## Project` | below the comment of `## Project` |
| `CODEOWNERS` above `# Project` | below `# Project` |
| `.vale/styles/config/vocabularies/Base/accept.txt` | `.vale/styles/config/vocabularies/Project/accept.txt`, a seed; `.vale.ini` enables both |

Template text goes above a marker: a
change next to it can still conflict with the part of the project. Why composite
files: [ADR 0007](docs/adr/0007-composite.md).

#### Migrations

`_migrations` in `copier.yml` runs scripts from `copier/migrations/` with
`{{ _copier_python }}` and the new template checkout. Every entry has the
version of the release that introduces it. Migrations run before and after the
merge as needed: an ownership split saves the project lines before Copier
applies the update and restores them afterwards.

- Use only the Python standard library: a project has no Python packages.
- Make every migration idempotent and tolerant of any file state. Add what is
  missing; if existing content differs, warn on stderr and do not fail.
- Change `package.json` through `json`, keeping an indent of 2 and a final
  newline. Change `.typos.toml` and `.gitignore` line by line, adding a line
  only when absent; never rewrite the whole TOML file.
- Exclude migrated paths under `update`, like seeds. After this transition,
  the template changes them only through a new migration.

Update commands use `--trust`, since migrations are code, and `--conflict rej`,
which keeps the file valid and leaves an unaccepted hunk in `<file>.rej`:

```bash
mise x -- copier update --defaults --trust --conflict rej
```

`lint:rej` and its `pre-commit` job reject tracked or staged `.rej` files and
lines starting with `<<<<<<<` or `>>>>>>>` in both the worktree and index.

### Template setup

[mise](https://mise.jdx.dev) pins Python, uv, Bun, lefthook, glab, git-cliff,
rumdl, yamlfmt, typos, Vale, lychee, agnix and Copier. Copier and ryl
also come from `uv.lock`; the pypi backend of mise locks Copier and its Python
dependencies through uv. commitlint comes from `bun.lock`, and it runs on Bun:
`bun --bun node_modules/.bin/commitlint`, without Node. Its config is `.mjs`,
so `package.json` needs no `"type": "module"`.

```bash
mise lock  # after a change to a mise config
mise install
```

`mise install` installs the tools from `.config/mise/mise.lock` and
`mise.lock`, then the packages of `bun.lock`, the Vale packages and the git
hooks. The packages and the Vale packages come from the `[deps]` providers
`packages` and `vale` of `kit.toml`: `mise run` and `mise x` install them
again when their sources change. Installs never change the lock files: after
a version bump in `.config/mise/conf.d/kit.toml` or `.mise.toml`, run
`mise lock`.
`uv run` installs Copier and ryl on first use, and lefthook updates the
hooks itself when `.lefthook.yml` changes.

A trial project from the working tree, without a release. `--vcs-ref HEAD`
takes the last commit together with uncommitted changes: Copier includes a
dirty local template automatically and warns with `DirtyLocalWarning`.

```bash
uv run --locked copier copy --trust --vcs-ref HEAD --defaults . /tmp/my-project
```

### Lint tasks

`mise run lint` checks and `mise run fmt` fixes, with one task per tool, here
and in the projects:

- `lint:<tool>` checks with the tool, `fmt:<tool>` fixes what the tool can fix
  by itself. `<tool>` is the name of its command, such as `rumdl` or `ryl`,
  and the task reads the config of that tool.
- Every `fmt:<tool>` has a `lint:<tool>` that fails on what it would change.
- The description says what the task checks, as `<Lint|Fix> <what> with
  <tool>`, so `mise tasks` shows it to someone who does not know the tool.
- `lint` and `fmt` depend on `lint:*` and `fmt:*`: a new task joins them
  without an edit, also one from `.config/mise/conf.d/`.
- `lint:template`, `lint:rej` and `lint:manifest` are exceptions named for
  what they check.
  `lint:template` uses Copier to compare managed files with the pinned template,
  needs access to its repository and is not in the `pre-commit` hook. `lint:rej`
  uses git to find unfinished update hunks and runs in `pre-commit`.
- `lint:manifest`, of kit only, runs `sha256sum --check` in renders that give
  every question each value, in `pre-commit` for `template/`.
- A task on tracked files extends a task template of `kit.toml`:
  `tracked` runs `vars.cmd` on the tracked files of the `git ls-files`
  patterns in `vars.files`, and `cached` keeps the result for the files of the
  glob `vars.sources`. An offline `lint:<tool>` extends `cached`;
  `fmt:<tool>` and `lint:lychee` extend `tracked`.
- A lint task that needs no network has the tag `offline`, from `cached` or
  its own `tags`, for `mise run --tag offline`. A task that needs the network
  has a `timeout`, so that a server that hangs stops it.
- Every task keeps the output of its last run for `mise tasks log`. The agent
  configs set `MISE_TASK_OUTPUT=summary`: a task that passes prints one line,
  a failure its whole output.
- A git hook job that runs a task has the name of its tool, so
  `LEFTHOOK_EXCLUDE=<tool>` skips it. A `pre-commit` job calls
  `mise run --no-deps`: the jobs run at once and need no packages.

### Markdown

[rumdl](https://rumdl.dev) 0.4.0 lints the Markdown here and in the projects,
with one set of rules:

| Config | Applies to | Content |
| --- | --- | --- |
| `template/.rumdl.toml` | projects | the rules |
| `.rumdl.toml` | this repository | extends the project config |

rumdl takes the nearest config for every file, so `template/*.md` is checked
here as the project files it becomes.

```bash
mise run lint:rumdl  # what the pre-commit hook runs
mise run fmt:rumdl   # fixes what rumdl can fix by itself
```

Both take the tracked files only. A single exception goes in a comment on the
line before it: `<!-- rumdl-disable-next-line MD013 -->`. The pin is in
`.config/mise/conf.d/kit.toml`. Its findings change even in patch releases,
so a bump is a
merge request of its own
with `mise run fmt` in it.

Every rule is on, opt-in ones included, with the house style pinned: ATX
headings, `-` lists, sentence case below the level 1 heading, 120 characters,
compact tables. A project does not relax a rule; a lasting exception goes
here. rumdl comes from `mise.lock` through the aqua backend, which checks the
checksums and the attestations of the release, and runs no code-block tools.

### YAML

[yamlfmt](https://github.com/google/yamlfmt) 0.21.0 formats and
[ryl](https://github.com/owenlamont/ryl) 0.30.0 checks the YAML here and in
the projects, with one set of rules: `template/.yamlfmt.yml` and
`template/.ryl.toml`. Neither tool takes the config of a parent directory,
so the root has its own managed copies, like every other project.

```bash
mise run lint:ryl       # what the pre-commit hook runs, after lint:yamlfmt
mise run fmt:yamlfmt    # fixes the layout; the rest of ryl is by hand
```

The tasks take the tracked files only. Answers files and lock files are
excluded: Copier and the package managers write them. YAML from `.yml.jinja`
files is checked after a render by `test_yaml_lint`.

The yamlfmt options are the combination that changes no data and is stable on a
second run: `include_document_start`, `pad_line_comments: 2`,
`retain_line_breaks_single`, `scan_folded_as_literal`, `drop_merge_tag`, paths
in doublestar mode. `trim_trailing_whitespace` and `strip_directives` stay off:
they change data. Recheck both properties before changing an option or bumping
yamlfmt.

ryl runs `--strict`, with the rules set to match yamlfmt, except `key-ordering`
(Copier asks the questions in file order) and `document-end` (yamlfmt removes
`...`).
yamlfmt ignores unknown keys silently: check a change with
`mise x -- yamlfmt -print_conf`. A single ryl exception goes at the end of
the line: `# ryl disable-line rule:line-length` (rules separated by spaces,
not commas). yamlfmt comes from `mise.lock` (checksum and signature checked by
aqua), ryl from `uv.lock` here and from `uvx` in the projects; both
versions are also in the project docs, which `test_tool_versions_pinned`
checks. A bump of either is a merge request of its own, with `mise run fmt` in
it.

### Spelling

[typos](https://github.com/crate-ci/typos) 1.53.0 checks the spelling of every
tracked file here and in the projects, file names included. The initial rules
are in `template/.typos.toml.jinja`; the rendered file is migrated, so the
project owns it and template changes arrive through migrations. The root owns
its rendered `.typos.toml` too.

```bash
mise run lint:typos  # all tracked files
mise run fmt:typos   # fixes what has one correction; file names stay
```

The pre-commit hook fixes the staged files the same way, then fails on what is
left; the commit-msg hook checks the message. typos takes the nearest
`.typos.toml` of a file, so keep only the one at the root; the project source is
`.jinja` so that typos does not take it for the config of `template/`. A single
exception goes in a comment at the end of the line: `#
spellchecker:disable-line`, or `<!-- spellchecker:disable-line -->` in Markdown;
`spellchecker:ignore-next-line` and `spellchecker:off`…`on` work the same way.
Every minor release of typos
brings a new dictionary, so a bump is a merge request of its own.

### Prose

[Vale](https://vale.sh) 3.29.0 checks the Markdown, the comments of code and
configs and the commit messages, here and in the projects, with the same rules:

| Path | Content |
| --- | --- |
| `template/.vale.ini`, `template/.vale/styles/Base/` | the rules owned by the template |
| `template/.vale/styles/config/views/*Comments.yml` | the views that find comments, owned by the template |
| `template/.vale/styles/config/vocabularies/Base/` | the base words owned by the template |
| `template/.vale/styles/config/vocabularies/Project/` | the seed vocabulary owned by the project |
| `.vale.ini`, `.vale/styles/` | the managed rules, views and base words, plus the words of this repository |

```bash
mise run lint:vale  # fails on errors only
```

Vale runs from the root with `--no-global` on every tracked file. `.vale.ini`
picks the files by section, and `IgnoredPaths` leaves out locks, vendored and
generated files. `vale sync`, which the `vale` provider of `[deps]` runs,
downloads the packages Std and Commits and the code grammars of this Vale
version into `.vale/styles/`. Git ignores them; it tracks the vocabularies, the
Base rules and the views. Without the network the Vale hooks are skipped.

The limits are in the project `CONTRIBUTING.md`, under Prose limits. The
comment rules render their limits and test cases from the `comment_*` answers,
so `managed.sha256` has no hash for them and only `lint:template` checks them.
Each rule of `.vale/styles/Base/` carries its test cases, and `lint:vale` runs them with
`vale test --coverage`: every rule must fire in one. Vale reads code comments
with its grammars. The tree-sitter view `HashComments` reads YAML, TOML and
shell, and the `textfsm` views read the files without a grammar.

A view leaves out directives. A new file type goes to the comment section of
`.vale.ini` and a view section: Vale reads every line of a type it does not
know as prose. The line rules read the raw file, because Vale splits a comment
into paragraphs before the other rules see it. A change of the rules goes to
both `.vale.ini`. Every Vale release and every package version is a merge
request of its own.

### Links

[lychee](https://lychee.cli.rs) 0.24.2 checks the web links of the tracked
Markdown here and in the projects, with one config: `template/lychee.toml`.
The root has a managed copy of it.

```bash
mise run lint:lychee  # all tracked Markdown; needs the network
```

The `pre-push` hook checks the links of the pushed Markdown, since a push has
the network; offline, push with `LEFTHOOK_EXCLUDE=lychee`. lychee checks `http`
and `https` only: local files and anchors, also in other files, are rumdl's
(MD057, MD051). It skips the anchors of web pages, mail addresses, links in
code and links to localhost, private networks and example domains.

A 403 or a 429 passes. Bot protection, a rate limit and the sign-in page that
a git host shows instead of a private repository say nothing about the page.
Such links pass without a real check. `.lycheecache`, which git ignores,
keeps the 2xx passes for a day; lychee never caches errors, so it checks a
failure again on every run. A project excludes its own links in
`.lycheeignore`, one regular expression per line; the file belongs to the
project, and the template ships none. lychee rejects unknown keys in
`lychee.toml`. Every lychee release is a merge request of its own.

### Agent files

[agnix](https://github.com/agent-sh/agnix) 0.63.0 checks the agent files here
and in the projects: `AGENTS.md`, `CLAUDE.md`, skills, hooks, MCP configs and
the configs of Claude Code, Codex, OpenCode and Antigravity, with one config:
`template/.agnix.toml`. The root has a managed copy of it.

```bash
mise run lint:agnix  # what the pre-commit hook runs
```

Every rule for Claude Code, Codex, OpenCode and Antigravity is on, the generic
ones for Agent Skills and `AGENTS.md` included; the rules of other agents are
off. agnix runs with `--strict`: warnings fail like errors, notes only show. A
rule goes off in `disabled_rules` only with its reason.

Two rules are raised so that they fail: `AS-008`, a skill description over
1024 characters, and `CC-SK-025`, skills over the listing budget of Claude
Code. The limits of agnix are its own and fixed. `SKILL.md` has up to 500
lines and about 5000 tokens of body (`AS-012`, `AS-021`). `CLAUDE.md` has up
to 200 lines (`CC-MEM-014`), `AGENTS.md` the 32 KiB that Codex reads
(`CDX-AG-009`).
`agnix explain AS-012` shows a rule with its sources.

agnix walks the whole tree, git-ignored files included, so `exclude` in
`.agnix.toml` keeps out the local settings and worktrees of Claude Code, the
clones of a meta-repository and `.venv`. Its rules span files, so the hook
runs on every commit. agnix has no build for Intel macOS: there `lint:agnix`
only says that it skips, and the tests of agnix skip too. Its telemetry is
opt-in and off.

agnix comes from `mise.lock` through the `github:` backend of mise,
which checks the checksums and the attestations of the release; from 0.62.1
on, `attestations_since` refuses a release without attestations. Its rules
change from release to release, so a bump is a merge request of its own, with
the findings fixed in it.

### Merge requests

`main` is protected: changes land through merge requests, squashed and
fast-forwarded, with a green pipeline and resolved threads; the pipeline only
previews the release. One logical change per merge request. A merge request is
the commit it becomes: the title, a blank line and the description; git-cliff
reads it ([Versioning](#versioning)).

- **Title**: the commit header, see [Commit messages](#commit-messages). Mark
  unfinished work with the Draft status, not in the title.
- **Description**: the commit body, plain text without headings or checklists:
  1-3 lines on why, `Closes #N` for an issue. With `!` in the title, end it with
  `BREAKING CHANGE: <what projects do after copier update>`.
- **Check**: the `commit-msg` hook lints the commits; nothing lints the title
  and the description, so write them by the same rules; only a type outside
  [Types](#types) fails `prepare`. A one-commit merge request lands as
  is, without the squash template, so its commit follows the same rules, body
  included.
- **Edits**: GitLab does not rerun pipelines on edits. After editing the title
  or the description, run the pipeline again for a new preview.
- **Preview**: the `prepare` CI job prints the version and the release
  notes the merge request would produce by the rules of `.cliff.toml` (see
  [Releases](#releases)).

### Versioning

[SemVer 2.0.0](https://semver.org/spec/v2.0.0.html), tags `vX.Y.Z`, set only by
the `release` job from the squash commit.

- **Public API**: what the projects rely on - question names, types, choices
  and defaults; the answers file; `_subdirectory`, `_templates_suffix`; the
  paths of project files and their classes;
  `_min_copier_version`.
- **Breaking**: a project needs manual work after `copier update`. Mark it with
  `!` in the title and a `BREAKING CHANGE:` footer in the description that says
  what the projects do: commitlint requires both or neither.

| Commit | 0.x (now) | ≥ 1.0.0 |
| --- | --- | --- |
| breaking | minor | major |
| `feat`: backward-compatible addition | patch | minor |
| `fix`, `perf` | patch | patch |
| `refactor` `docs` `test` `style` `build` `ops` `chore` | none | none |

- 0.x follows the Cargo and npm caret rule: the leftmost non-zero number marks
  breaking changes, so any update within one `0.Y` needs no manual work.
- Tags are immutable: never move, delete or re-push one; a bad release is fixed
  by the next version.
- Pre-releases are `-alpha.N`, `-beta.N`, `-rc.N` only: Copier sorts tags by
  PEP 440, ignores other suffixes and skips pre-releases without
  `--prereleases`. No build metadata. The stages are in
  [Pre-releases](#pre-releases).
- No tags by hand.
- 1.0.0: the stable API starts with `1.0.0-alpha.1` on top of the 0.x tags,
  which stay. `.cliff.toml` needs no change.

#### Pre-releases

The stage says how much the API may still change:

| Stage | When | Changes | For |
| --- | --- | --- | --- |
| `alpha.N` | The API is not fixed and the features are incomplete | Anything, breaking too, without notice | Us and trial projects |
| `beta.N` | The features and the API are frozen | Fixes; breaking only when a bug cannot be fixed without it | Real projects that update by hand |
| `rc.N` | No known blockers, and a beta ran on real projects | Fixes of blockers only; no features, no breaking | Anyone who checks before the release |
| `X.Y.Z` | The last `rc` lived without new issues | None: the code is that of the `rc` | Everyone |

- `N` counts up within a stage and restarts at 1 in the next:
  `1.0.0-alpha.2`, `1.0.0-beta.1`, `1.0.0-rc.1`, `1.0.0`.
- A stage goes forward only. Reopening the API starts the alpha of the next
  version.
- Every move to a next stage is deliberate: the commit says it with
  `Release-As: 1.0.0-beta.1`. The stable release is an empty commit with
  `Release-As: 1.0.0` on top of the last `rc`.
- git-cliff counts stable tags only (`tag_pattern`). While the last tag is a
  pre-release, a merge request that releases (`feat`, `fix`, `perf` or
  breaking) carries `Release-As:` too. Without it the version would come from
  the last stable tag and fall below the pre-release, so `prepare` fails. A
  merge request that releases nothing needs none.
- Projects take a pre-release with `copier update --prereleases`; without the
  flag they stay on the last stable tag.

### Releases

git-cliff picks the version of each release from the squash commit by the
rules in [Versioning](#versioning) and `.cliff.toml`, and writes its notes:

- the `prepare` job computes them in every pipeline: in a merge request
  for the commit it lands as, on `main` for the commit itself. On 0.0.z it
  turns the patch git-cliff gives a breaking change into 0.1.0, as the 0.x rule
  says;
- the `release` job on `main` publishes them with glab: the tag `v<version>`
  and a GitLab Release with the notes. There is no `CHANGELOG.md`.

`Release-As: X.Y.Z` in the message sets the version; a pre-release adds its stage, as in [Pre-releases](#pre-releases).
When `prepare` fails, the merge request cannot be merged. CI runs only these two jobs: the lint runs in the git hooks
and by hand.

After every release, update the root in a separate merge request titled
`chore: update the root from kit vX.Y.Z`:

```bash
mise x -- copier update --trust --defaults --conflict rej
```

Resolve any rejected hunks and run `mise lock` and the lint.
`.cliff.toml` skips `chore`, and `prepare` shows that this merge request
releases no version.

The job authenticates with `CI_JOB_TOKEN` (`GLAB_ENABLE_CI_AUTOLOGIN`), so
there is no secret to store or rotate: project access tokens are not available
on the Free tier of GitLab.com. The job token acts with the permissions of the
user who started the pipeline, so the Maintainer who merged the merge request
creates the tag and the release. Settings → Repository → Protected tags lets
Maintainers create `v*`. glab creates the tag through the
Releases API, not by a push, so **Allow Git push requests to the repository**
in Settings → CI/CD → Job token permissions stays off.

If the `release` job fails, the version and the notes are in the log and the
artifacts of `prepare`: a Maintainer reruns the job or publishes the
same tag with `glab release create`. The same locally: the next version (the
last tag with "nothing to bump" when there is none), then the notes of the
unreleased commits:

```bash
mise x -- git-cliff --offline --bumped-version
mise x -- git-cliff --offline --unreleased
```

Without `CI_PROJECT_URL` the notes have no links. `.cliff.toml` skips merge
commits.

### Commit message details

[Conventional Commits](https://www.conventionalcommits.org/), lowercase types:

```text
type(optional scope): description
```

#### Types

`feat` · `fix` · `refactor` · `perf` · `style` · `test` · `docs` · `build` ·
`ops` · `chore`

#### Rules

- **Subject line**: at most 70 characters
- **Description**: in English, in the imperative mood ("add", not "added"),
  starting with a lowercase letter, no trailing dot
- **Scope**: optional context in parentheses, lowercase Latin letters and digits
- **Breaking changes**: `!` before the colon and a `BREAKING CHANGE:` footer
- **Body**: optional in local commits, required in a merge request (its
  description)
- **Attribution**: no `Co-Authored-By` trailers and no Claude attribution -
  agent session links, `Generated with Claude Code` lines

#### Examples

```text
feat: add a pre-push hook to the projects
fix(template): keep the trailing newline in .gitignore
docs: describe the file ownership rules
build: bump copier to 9.19.2
ops(ci): pin the uv image
```

The rules above, the list of types included, live in
[`.commitlintrc.mjs`](.commitlintrc.mjs). They run in the `commit-msg`
git hook of [`.lefthook.yml`](.lefthook.yml); `mise install` installs
commitlint and the hooks, and lefthook updates the hooks itself when the file
changes. The `pre-commit` hook there runs `lint:rej` and `lint:agnix` on every
commit. It runs `mise run lint:rumdl` when a commit touches Markdown or a
`.rumdl.toml` and `mise run lint:yamllint` when it touches YAML. It fixes the
typos of the staged files and checks with `mise lock --check` that the mise
locks cover the configs. The `pre-push` hook checks the Markdown and the
comments of the pushed files with Vale and their web links with lychee.

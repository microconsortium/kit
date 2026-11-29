# Contributing to tpl-generic

## Change requests

Every change goes to the default branch through a change request: a merge
request or a pull request, whichever the git host calls it. CI must pass and
reviewers must resolve every thread before the merge.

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
`.commitlintrc.mjs`, which comes from the template, the spelling with
typos and the style with Vale.

## Setup

[mise](https://mise.jdx.dev) pins the base tools in `.mise.toml`, which comes
from the template, and installs them only from `mise.lock`. Project tools and
tasks go to `.config/mise/conf.d/project.toml`. In a new project, and after a
change to either config, `mise lock` writes the locks. `mise install` installs
the tools, the packages of `package.json` and the git hooks; its first run
writes `bun.lock`. `mise lock` also locks Copier and its Python dependencies in
`.mise/locks/`. Commit `mise.lock`, `.mise/locks/`, `bun.lock` and, when the
project config adds tools, `.config/mise/mise.lock`:

```bash
mise lock  # in a new project or after a change to a mise config
mise install
```

The `pre-commit` hook checks the mise locks, rejected update hunks and conflict
markers, runs the checks below on the Markdown, the YAML and the agent files of
a commit and fixes only typos with one correction. Project jobs go to
`.lefthook/project.yml`; local hook overrides go to `.lefthook-local.yml`.

## Lint

`lint` checks the tracked files, `fmt` fixes what the tools can fix by
themselves:

```bash
mise run lint
mise run fmt
```

Each tool has its own task, `lint:<tool>`, and `fmt:<tool>` where it can fix
by itself, such as `mise run lint:rumdl`; `lint` and `fmt` run all of them.

- **Markdown**: rumdl, by the rules in `.rumdl.toml`. A single exception goes
  in a comment on the line before it: `<!-- rumdl-disable-next-line MD013 -->`.
- **YAML**: yamlfmt formats and yamllint checks, by the rules in
  `.yamlfmt.yml` and `.yamllint.yml`. What yamllint finds after `fmt` you fix
  by hand. A single exception goes in a comment at the end of the line, rules
  separated by spaces: `# yamllint disable-line rule:line-length`.
- **Spelling**: typos, on every tracked file and file name, by the rules and
  the words of this project in `.typos.toml`. A single exception goes in a
  comment at the end of the line:
  `# spellchecker:disable-line`, or `<!-- spellchecker:disable-line -->` in
  Markdown.
- **Prose**: Vale, on the tracked Markdown, by `.vale.ini` and the packages
  `vale sync` downloads. Wrong terms and repeated words are errors and block
  the `pre-push` hook; the rest only shows. Project words go to
  `.vale/styles/config/vocabularies/Project/accept.txt`; the Base vocabulary
  and the rules belong to the template.
- **Links**: lychee, on the web links of the tracked Markdown, by
  `lychee.toml`; it needs the network. The `pre-push` hook checks the pushed
  Markdown; offline, push with `LEFTHOOK_EXCLUDE=lychee`. Local links and
  anchors are checked by rumdl. A 403 or a 429 passes, `.lycheecache` keeps
  the passes for a day. A link that lychee cannot check goes to
  `.lycheeignore`, one regular expression per line.
- **Agent files**: agnix, on `AGENTS.md`, `CLAUDE.md`, skills, hooks and MCP
  configs, by `.agnix.toml`, with `--strict`: warnings fail
  like errors. It checks a copy of the tracked files, all of them on every
  commit; `agnix explain AS-012` shows a rule. agnix has no build for Intel
  macOS, where `lint:agnix` skips.
- **Managed files**: `lint:template` renders the template pinned in
  `.copier-answers.yml` with Copier and diffs the managed paths of
  `.template-manifest.toml`. It needs access to the template repository and
  does not run in the `pre-commit` hook.

The lasting rule changes come from the template. `.typos.toml`, `.gitignore`,
`package.json`, the Project vocabulary and `.lycheeignore` belong to this
project.

## Template updates

Copier generates this project. Only `copier update` changes
`.copier-answers.yml`. `.template-manifest.toml` assigns every other rendered
path to `managed`, `reference`, `composite`, `migrated` or `seed`. Change
managed files in the template repository, not here; `lint:template` catches
local edits.

```bash
mise x -- copier update --defaults --trust --conflict rej
```

`--trust` runs migrations. An unaccepted hunk leaves the file valid and writes
`<file>.rej`; resolve it before committing. The `pre-commit` hook rejects
tracked or staged `.rej` files and conflict markers.

`AGENTS.md` and this file end with a part of the project, under the comment of
the `Project` heading. `CODEOWNERS` has the same rule below `# Project`.
Project mise settings go to `.config/mise/conf.d/project.toml`, lefthook jobs
to `.lefthook/project.yml`, and Vale words to the Project vocabulary.
`README.md`, `DEVELOPMENT.md`, `docs/adr/**`, the mise project config and the
Project vocabulary are seeds: updates leave them unchanged and do not restore
them after deletion. Use `copier recopy --overwrite` to create a seed again.
`package.json`, `.typos.toml` and `.gitignore` are migrated: the project owns
them, and template changes arrive only through migrations.

## Project

<!-- Below is the project's own part: template updates never change it. -->

### Layout

tpl-generic is a Copier template: it generates projects, and `copier update`
brings its new releases to them. Every project starts generic, whatever the
language. The repository has two levels:

| Path | Becomes |
| --- | --- |
| `/` | the template itself: `copier.yml`, the docs, the tests, the CI |
| `template/` | a project generated by the template |

`copier.yml` is one YAML document: the Copier settings, then the questions.
Every question has a default, so projects update with `--defaults`. The test
samples are `tests/data/*.yml`, the answers of a project each: `generic.yml`
with the defaults, `adr.yml` with `adr: true`. Copier is 9.19.1
everywhere: `_min_copier_version`, `uv.lock`, the commands here and in the
[README](README.md). Why Copier: [ADR 0001](docs/adr/0001-copier.md).

### Options

An option of a project is a question in `copier.yml` with a default, and the
files it adds stay in `template/`: an `_exclude` entry leaves them out without
the answer, guarded by `is not defined` for the old version on an update, as
`license` and `adr` do. The default keeps what projects had before the
question, so `--defaults` changes nothing in them. A question is renamed or
removed only with `!` and a migration of the answers. Text that only an option
brings goes under `{% if %}` in the file of the template, with no blank lines
left without it. Why questions: [ADR 0002](docs/adr/0002-options.md); a
larger addition is a stack, a template of its own: [ADR 0003](docs/adr/0003-stacks.md).

### File ownership

A project is updated from the template with `copier update`.
`template/.template-manifest.toml` assigns every rendered path exactly one of
five classes. Its keys are project paths without `.jinja`; a key can be a glob,
such as `docs/adr/**`. `.copier-answers.yml` is service data outside the
classes: only Copier changes it. Why the manifest:
[ADR 0004](docs/adr/0004-manifest.md).

| Class | Owner and update behavior |
| --- | --- |
| `managed` | the template owns the whole file; a customization needs a question or an override file, not an edit in the project |
| `reference` | the project keeps a thin, versioned reference to an external artifact that owns the content |
| `composite` | the file combines a base of the template with a separate part or extension of the project |
| `migrated` | the project owns the file after creation; later changes of the template arrive through migrations, not a full render |
| `seed` | the template creates the file once; an update leaves it to the project |

- `test_manifest_complete` renders a project with `adr=true` and fails for a
  file without exactly one class, a class outside the five, or a manifest key
  without a file. A new template file without a class therefore fails the
  tests.
- Every managed file has the header `Managed by tpl-generic: change it there`
  where its format allows comments. `lint:template` renders the template at
  `_src_path` and `_commit` of the project and diffs every managed path. It
  needs access to that repository, belongs to `lint`, and does not run in the
  `pre-commit` hook. Why managed files: [ADR 0005](docs/adr/0005-managed.md).
- Seed and migrated paths have `_exclude` entries guarded by
  `_copier_operation == 'update'`;
  `test_update_exclusions_match_manifest` keeps that list equal to the manifest.
- An update neither changes nor restores a seed: deleting one is an opt-out.
  `copier recopy --overwrite` creates it again. Why seeds:
  [ADR 0008](docs/adr/0008-seed.md).
- `package.json`, `.typos.toml` and `.gitignore` are migrated. After creation,
  only the project and the migrations of the template change them. Why migrated
  files: [ADR 0009](docs/adr/0009-migrated.md).
- No reference files exist yet. Move content to an external versioned
  artifact when it has a second consumer, such as a stack; update the version
  of its reference by hand. Why references: [ADR 0006](docs/adr/0006-reference.md).
- `mise.lock`, its native dependency locks in `.mise/locks/`, and `bun.lock`
  are not shipped: `mise lock` and the first `mise install` write them, and the
  project commits them. A tool in `.config/mise/conf.d/project.toml` adds
  `.config/mise/mise.lock`, which the project commits too. Installs read the
  locks and never change them (`[tool_config] locked = true`); the `pre-commit`
  hook runs `mise lock --check`.
- The root is a project of tpl-generic itself, pinned in `.copier-answers.yml`.
  Its managed files are regular files, not symlinks, and `lint:template` checks
  them against that release. Project additions live in the composite and seed
  files like those of any other project.
- `copier.yml`, `copier/`, `template/`, `tests/`, `pyproject.toml`, `uv.lock`,
  `.cliff.toml` and `.gitlab-ci.yml` belong to the template alone and stay
  outside the project manifest. `test_template_files_outside_manifest` keeps
  their paths separate.
- Projects get no CI config and name no git host. The template names GitLab
  only in its release files: `.gitlab-ci.yml` and glab in `.mise.toml`
  ([Releases](#releases)), and in the link to itself in the project
  `README.md`. The one other exception is the mise backend of agnix in
  `.mise.toml`, `github:agent-sh/agnix`: it names where the tool comes from,
  not the host of the repository.

#### Composite files

The template owns the base and the project owns the separate part. An include
mechanism of the tool is preferred; a marker heading is used where the format
has no include.

| Base of the template | Part of the project |
| --- | --- |
| `AGENTS.md`, `CONTRIBUTING.md` above `## Project` | below the comment of `## Project` |
| `CODEOWNERS` above `# Project` | below `# Project` |
| `.mise.toml` | `.config/mise/conf.d/project.toml`, a seed; `mise lock` locks both configs |
| `.lefthook.yml` with `extends:` | `.lefthook/project.yml`, optional; a missing file is valid |
| `.vale/styles/config/vocabularies/Base/accept.txt` | `.vale/styles/config/vocabularies/Project/accept.txt`, a seed; `.vale.ini` enables both |

`test_project_parts_update` changes every base and checks that the project part
survives without a conflict or `.rej`. Template text goes above a marker: a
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

[mise](https://mise.jdx.dev) pins Python, uv, Bun, Lua, lefthook, glab,
git-cliff, rumdl, yamlfmt, typos, Vale, lychee, agnix and Copier. Copier,
pytest and yamllint also come from `uv.lock` for the tests; the pipx backend
of mise locks Copier and its Python dependencies through uv. commitlint comes
from `bun.lock`, and it runs on Bun:
`bun --bun node_modules/.bin/commitlint`, without Node. Its config is `.mjs`,
so `package.json` needs no `"type": "module"`.

```bash
mise lock  # after a change to .mise.toml
mise install
```

`mise install` installs the tools from `mise.lock`, then the packages of
`bun.lock`, the Vale packages and the git hooks. Installs never change
`mise.lock`: after a version bump in `.mise.toml`, run `mise lock`.
`uv run` installs Copier and pytest on first use, and lefthook updates the
hooks itself when `.lefthook.yml` changes.

### Tests

```bash
mise run test
```

No CI runs them: run them before you hand over a change. The tests render
projects of every sample from `tests/data/` through the real Copier CLI, from
the working tree with its uncommitted changes. A test that changes the
template or releases it again works on a copy of the working tree in a
temporary git repository.

| Test | Catches |
| --- | --- |
| `test_template_generates_project` | a template that cannot generate a project or leaves `.jinja` files or Jinja blocks in it |
| `test_project_license` | a project that does not get the license of its answer, Apache-2.0 by default, or gets a `LICENSE` with `none` |
| `test_project_license_update` | a `LICENSE` lost on an update, or kept after a switch to `none` |
| `test_adr_option` | a project that gets `docs/adr/` or the Decisions section of `AGENTS.md` without `adr=true`, or misses them, a copy of the template files and the section right above the `Project` heading, with it |
| `test_adr_toggle` | a recopy with `adr=true` that misses `docs/adr/`; an update with `adr=false` that removes a seed file or keeps the Decisions section of `AGENTS.md` |
| `test_project_parts_update` | a conflict, `.rej` or lost project part when the base of any composite mechanism changes: Markdown, CODEOWNERS, mise, lefthook or Vale |
| `test_migrations_from_previous_tag` | lost project words, CODEOWNERS or migrated-file edits on an update from the previous tag to `v0.7.0`; a dirty second update |
| `test_legacy_typos_file_update` | the loss of a project's `_typos.toml` on an update from before the dot-config rename |
| `test_project_update` | conflicts and `.rej` files when a project of the previous tag updates to the working tree. Skipped before the first tag |
| `test_manifest_complete`, `test_update_exclusions_match_manifest` | a rendered path without exactly one class, a manifest key without a file, an unknown class, or update exclusions different from the seed and migrated paths |
| `test_seed_untouched` | a change to any edited seed file when a project of the previous tag updates to the working tree |
| `test_rejected_update_files` | the `rej` hook passing a clean project or missing a staged `.rej`, a worktree conflict marker or an index-only conflict marker |
| `test_real_project_update` | `.rej` files or invalid migrated mise and lefthook configs after updating a `main` clone from `tests/data/real-projects.txt`; needs the network and SSH access |
| `test_managed_lint` | `lint:template` failing on a clean project, passing after a managed-file edit, or not showing its diff |
| `test_markdown_lint` | rendered project Markdown that breaks the rules of `template/.rumdl.toml`, also from `.md.jinja` files |
| `test_yaml_lint` | rendered project YAML that `yamlfmt -lint` or `yamllint --strict` rejects; configs that are not regular files after a render |
| `test_tool_versions_pinned` | a `rumdl@`, `yamlfmt@`, `yamllint@` or `copier@X.Y.Z` in the repository that differs from the pin in `.mise.toml` or `pyproject.toml` |
| `test_template_files_outside_manifest` | a template-only file that matches a path of the project manifest |
| `test_task_names` | a `lint:` or `fmt:` task named after no tool, without `Lint` or `Fix … with <tool>` in its description, an `fmt:<tool>` without its `lint:<tool>`, a `lint` or `fmt` that does not depend on all of them |
| `test_hook_job_names` | two hook jobs with one name, a job that runs `lint:<tool>` or `fmt:<tool>` under another name |
| `test_generated_tooling` | project mise tasks or git hooks that `mise tasks validate` or `lefthook validate` rejects |
| `test_typos_baseline` | rules that miss a typo next to a hash or a mention in `tests/testdata/typos/must-flag.md`, or flags a line of `must-pass.*` |
| `test_generated_typos` | a project whose own `lint:typos` fails, or whose `.typos.toml` is not a regular file |
| `test_generated_prose` | a project whose own `lint:vale` fails, or a Vale key that Vale ignores (`W101`); needs the network |
| `test_agnix_limits` | an `.agnix.toml` that passes a `SKILL.md` over 500 lines or about 5000 tokens, a skill description over 1024 characters, skills over the listing budget, a `CLAUDE.md` over 200 lines or an `AGENTS.md` over 32 KiB |
| `test_agnix_clean` | an `.agnix.toml` that flags a short `AGENTS.md` and a skill within the limits |
| `test_generated_agents` | a project `.agnix.toml` that is not a copy of the one here, a project whose own `lint:agnix` finds anything, notes included, or that sees untracked files |
| `test_generated_links` | a project `lychee.toml` that is not a copy of the one here, or a project whose own `lint:lychee` fails; needs the network |
| `test_vale_commit_messages` | a commit message that Vale and commitlint decide differently; needs the network |
| `test_generated_commitlint` | commitlint of a project that accepts or rejects a message against the rules; needs the npm registry |
| `test_no_git_host_in_rendered_files` | a git host named in a rendered project, other than the mise backend of agnix and the link to this template |
| `test_cliff_commit_types` | a commit type that commitlint allows and `.cliff.toml` does not parse, or one it parses that commitlint rejects |
| `test_cliff_skips_merge_commits` | a merge commit that fails the release or shows in its notes |

A trial project from the working tree, without a release. `--vcs-ref HEAD`
takes the last commit together with uncommitted changes: Copier includes a
dirty local template automatically and warns with `DirtyLocalWarning`.

```bash
uv run --locked copier copy --vcs-ref HEAD --data-file tests/data/generic.yml . /tmp/my-project
```

### Lint tasks

`mise run lint` checks and `mise run fmt` fixes, with one task per tool, here
and in the projects:

- `lint:<tool>` checks with the tool, `fmt:<tool>` fixes what the tool can fix
  by itself. `<tool>` is the name of its command, such as `rumdl` or
  `yamllint`, and the task reads the config of that tool.
- Every `fmt:<tool>` has a `lint:<tool>` that fails on what it would change.
- The description says what the task checks, as `<Lint|Fix> <what> with
  <tool>`, so `mise tasks` shows it to someone who does not know the tool.
- `lint` and `fmt` depend on `lint:*` and `fmt:*`: a new task joins them
  without an edit, also one from `.config/mise/conf.d/`.
- `lint:template` and `lint:rej` are exceptions named for what they check.
  `lint:template` uses Copier to compare managed files with the pinned template,
  needs access to its repository and is not in the `pre-commit` hook. `lint:rej`
  uses git to find unfinished update hunks and runs in `pre-commit`.
- A git hook job that runs a task has the name of its tool, so
  `LEFTHOOK_EXCLUDE=<tool>` skips it.

### Markdown

[rumdl](https://rumdl.dev) 0.3.5 lints the Markdown here and in the projects,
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
line before it: `<!-- rumdl-disable-next-line MD013 -->`. The pin is in the
base `.mise.toml`. Its findings change even in patch releases, so a bump is a
merge request of its own
with `mise run fmt` in it.

Every rule is on, opt-in ones included, with the house style pinned: ATX
headings, `-` lists, sentence case below the level 1 heading, 120 characters,
compact tables. A project does not relax a rule; a lasting exception goes
here. rumdl comes from `mise.lock` through the aqua backend, which checks the
checksums and the attestations of the release, and runs no code-block tools.

### YAML

[yamlfmt](https://github.com/google/yamlfmt) 0.21.0 formats and
[yamllint](https://yamllint.readthedocs.io) 1.38.0 checks the YAML here and in
the projects, with one set of rules: `template/.yamlfmt.yml` and
`template/.yamllint.yml`. Neither tool takes the config of a parent directory,
so the root has its own managed copies, like every other project.

```bash
mise run lint:yamllint  # what the pre-commit hook runs, after lint:yamlfmt
mise run fmt:yamlfmt    # fixes the layout; the rest of yamllint is by hand
```

The tasks take the tracked files only. Answers files and lock files are
excluded: Copier and the package managers write them. YAML from `.yml.jinja`
files is checked after a render by `test_yaml_lint`.

The yamlfmt options are the combination that changes no data and is stable on a
second run: `include_document_start`, `pad_line_comments: 2`,
`retain_line_breaks_single`, `scan_folded_as_literal`, `drop_merge_tag`, paths
in doublestar mode. `trim_trailing_whitespace` and `strip_directives` stay off:
they change data. Recheck both properties before changing an option or bumping
yamlfmt. yamllint runs `--strict`, with every opt-in rule on and set to match
yamlfmt, except `key-ordering` (Copier asks the questions in file order) and
`document-end` (yamlfmt removes `...`).
yamlfmt ignores unknown keys silently: check a change with
`mise x -- yamlfmt -print_conf`. A single yamllint exception goes at the end of
the line: `# yamllint disable-line rule:line-length` (rules separated by spaces,
not commas). yamlfmt comes from `mise.lock` (checksum and signature checked by
aqua), yamllint from `uv.lock` here and from `uvx` in the projects; both
versions are also in the project docs, which `test_tool_versions_pinned`
checks. A bump of either is a merge request of its own, with `mise run fmt` in
it.

### Spelling

[typos](https://github.com/crate-ci/typos) 1.52.2 checks the spelling of every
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
Deliberate typos of tests go to `tests/testdata/`. Every minor release of typos
brings a new dictionary, so a bump is a merge request of its own.

### Prose

[Vale](https://vale.sh) 3.28.1 checks the prose of the tracked Markdown here and
in the projects and the commit messages, with the same rules:

| Path | Content |
| --- | --- |
| `template/.vale.ini`, `template/.vale/styles/config/vocabularies/Base/` | the rules and the base words owned by the template |
| `template/.vale/styles/config/vocabularies/Project/` | the seed vocabulary owned by the project |
| `.vale.ini`, `.vale/styles/config/vocabularies/Base/`, `.vale/styles/config/vocabularies/Project/` | the managed rules and base words, plus the words of this repository |

```bash
mise run lint:vale  # fails on errors only
```

Vale runs from the root with `--no-global`. `vale sync`, which `mise install`
runs, downloads the packages Std and Commits from their releases into
`.vale/styles/`, which git ignores but for the vocabulary; it needs the
network, and without it the Vale hooks are skipped. Errors are wrong terms,
words of `reject.txt` and repeated words; the rest only shows. A change of the
rules goes to both `.vale.ini`. Every Vale release and every package version is
a merge request of its own.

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

[agnix](https://github.com/agent-sh/agnix) 0.61.0 checks the agent files here
and in the projects: `AGENTS.md`, `CLAUDE.md`, skills, hooks, MCP configs and
the configs of Claude Code, Codex, OpenCode and Antigravity, with one config:
`template/.agnix.toml`. The root has a managed copy of it.

```bash
mise run lint:agnix  # what the pre-commit hook runs
```

Every rule for Claude Code, Codex, OpenCode and Antigravity is on, the generic
ones for Agent Skills and `AGENTS.md` included; the rules of other agents are
off. agnix runs with `--strict`: warnings fail like errors, notes only show. A
rule goes off in `disabled_rules` only with its reason. Two rules are raised so
that they fail: `AS-008`, a skill description over 1024 characters, and
`CC-SK-025`, skills over the listing budget of Claude Code. The limits of
agnix are its own and fixed: `SKILL.md` up to 500 lines and about 5000 tokens
of body (`AS-012`, `AS-021`), `CLAUDE.md` up to 200 lines (`CC-MEM-014`),
`AGENTS.md` up to the 32 KiB that Codex reads (`CDX-AG-009`).
`agnix explain AS-012` shows a rule with its sources.

agnix walks the whole tree, git-ignored files included, so `lint:agnix`
checks a copy of the tracked files; its rules span files, so the hook runs on
every commit. agnix has no build for Intel macOS: there `lint:agnix` only
says that it skips, and the tests of agnix skip too. Its telemetry is opt-in
and off. agnix comes from `mise.lock` through the `github:` backend of mise,
which checks the checksums and the attestations of the release. Its rules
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
  1–3 lines on why, `Closes #N` for an issue. With `!` in the title, end it with
  `BREAKING CHANGE: <what projects do after copier update>`.
- **Check**: the `commit-msg` hook lints the commits; nothing lints the title
  and the description, so write them by the same rules; only a type outside
  [Types](#types) fails `release-preview`. A one-commit merge request lands as
  is, without the squash template, so its commit follows the same rules, body
  included. GitLab does not rerun pipelines on edits: after editing the title
  or the description, run the pipeline again for a new preview.
- **Preview**: the `release-preview` CI job prints the version and the release
  notes the merge request would produce by the rules of `.cliff.toml` (see
  [Releases](#releases)).

### Versioning

[SemVer 2.0.0](https://semver.org/spec/v2.0.0.html), tags `vX.Y.Z`, set only by
the `release` job from the squash commit.

- **Public API**: what the projects rely on — question names, types, choices
  and defaults; the answers file; `_subdirectory`, `_templates_suffix`; the
  paths of project files and their classes in `.template-manifest.toml`;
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
  `--prereleases`. No build metadata.
- No tags by hand.
- 1.0.0: the breaking change that declares the API stable carries
  `Release-As: 1.0.0`; `.cliff.toml` needs no change.

### Releases

git-cliff picks the version of each release from the squash commit by the
rules in [Versioning](#versioning) and `.cliff.toml`, and writes its notes:

- the `release-preview` job computes them in every pipeline: in a merge request
  for the commit it lands as, on `main` for the commit itself. On 0.0.z it
  turns the patch git-cliff gives a breaking change into 0.1.0, as the 0.x rule
  says;
- the `release` job on `main` publishes them with glab: the tag `v<version>`
  and a GitLab Release with the notes. There is no `CHANGELOG.md`.

`Release-As: X.Y.Z` in the message sets the version. When `release-preview`
fails, the merge request cannot be merged. CI runs only these two jobs: the
tests and the lint run in the git hooks and by hand.

After every release, update the root in a separate merge request titled
`chore: update the root from tpl-generic vX.Y.Z`:

```bash
mise x -- copier update --trust --defaults --conflict rej
```

Resolve any rejected hunks and run `mise lock`, the tests and the lint.
`.cliff.toml` skips `chore`, and `release-preview` shows that this merge request
releases no version.

The job authenticates with `CI_JOB_TOKEN` (`GLAB_ENABLE_CI_AUTOLOGIN`), so
there is no secret to store or rotate: project access tokens are not available
on the Free tier of GitLab.com. The job token acts with the permissions of the
user who started the pipeline, so the tag and the release are created on
behalf of the Maintainer who merged the merge request; Settings → Repository →
Protected tags lets Maintainers create `v*`. glab creates the tag through the
Releases API, not by a push, so **Allow Git push requests to the repository**
in Settings → CI/CD → Job token permissions stays off.

If the `release` job fails, the version and the notes are in the log and the
artifacts of `release-preview`: a Maintainer reruns the job or publishes the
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
- **Attribution**: no `Co-Authored-By` trailers and no Claude attribution —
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
commit, `mise run lint:rumdl` when a commit touches Markdown or a
`.rumdl.toml`, `mise run lint:yamllint` when it touches YAML, fixes the typos
of the staged files and checks with `mise lock --check` that the mise locks
cover the configs.
The `pre-push` hook checks the pushed Markdown with Vale and its web links with
lychee.

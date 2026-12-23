# Agent instructions

## Setup and checks

Start with `mise status`: it lists the tools, the tasks, the lock files and the
names of the `[env]` variables, and says what is missing. It only reads and
never shows a value. What mise does here needs no other version manager,
`.envrc` or Makefile.

`mise` pins the base tools in `.config/mise/conf.d/kit.toml`; a project
configures its own in `.mise.toml`. First-time setup is `mise install`: it
installs the tools, the Vale packages and the git hooks;
`mise doctor project` checks them and names the command for what is amiss. In
a new repository and after a change to either config, run `mise lock` and
commit `.config/mise/mise.lock` and `.config/mise/locks/`, and `mise.lock` and
`.mise/locks/` if they exist.

The `pre-commit` hook checks the locks, the mise configs, the jobs of
`.lefthook.yml` and rejected update hunks, lints the agent files with agnix
and fixes the typos of a commit. The `commit-msg` hook
checks every commit message with typos and Vale. The `pre-push`
hook checks the messages again, the Markdown and the comments of the pushed
files with Vale and their web links with lychee.

The `lint` job of GitLab CI checks every merge request again: commits of a bot
or of the web editor run no hooks. When a check fails, fix the cause. Never
bypass a hook with `--no-verify`,
`git commit -n` or `LEFTHOOK=0`. Stage your files by path, never with
`git add -A`, `git add .` or `git commit -a`: they take the files of others too.

Valid words of the project go to
`.vale/styles/config/vocabularies/Project/accept.txt`; Base belongs to the
template. Valid words that typos flags go to `.typos.toml`, links that lychee
cannot check to `.lycheeignore`. `mise run fmt` fixes what the tools can fix
by themselves.

Run `mise run -c lint` before you hand over a change: `-c` runs every task
after a failure too. It needs the network for the links; offline,
`mise run -c --tag offline` leaves out them and the template diff. A lint task
whose files did not change replays its last pass; `--force` runs it anyway.
Under `MISE_TASK_OUTPUT=summary`, a task that passes prints one line:
`mise tasks log <task>` shows its output. Under `MISE_PROMPT=0`, mise fails
instead of waiting for an answer.

Vale limits the size of comments: 80 characters a line,
4 lines a line comment, 15 lines a block comment or docstring,
30 words a paragraph and 20 a sentence. Markdown has its
limits in `CONTRIBUTING.md`. A file has no exceptions: shorten the text or move
the details to the docs. A `TODO` names its issue, as in `TODO(#123):`.

A comment says only what the code cannot: a reason, a constraint from outside,
a trap. It describes the current code, never an earlier version, the task or
the review. When a change makes a comment false, fix or delete it in the same
change.

In a new git worktree, run `mise trust && mise install` first. A worktree in
`.claude/worktrees/` loads only its own mise config: `.miserc.toml` stops the
search there.
If your shell does not activate mise, run tools via `mise run` or `mise x --`;
the project also configures `mise mcp` for AI assistants.

Git holds only the agent files of open standards: `AGENTS.md` and the skills
in `.agents/skills`; `lint:agents` fails on `CLAUDE.md`, `GEMINI.md` and the
other files of one agent. Each skill that no `packslip:` tool brings has its
entry in `[skills]` of `.mise.toml`, and `lint:skills` fails on an own skill
without one. An own skill lives in `.agents/skills/<name>`, with
`source = "path:.agents/skills/<name>"`; `mise skills add <URL>` adds one from
GitHub, `mise skills add git::<URL>//<dir>` one from another git server, such as
GitLab. mise links the skills into `.agents/skills` and `.claude/skills`, which
Claude Code reads.
Git ignores these links; in a linked worktree it may show them as
untracked: never commit them.

## Secrets

Read `.env.example` for variable names instead of `.env`, `.env.*`, or
`*.local.toml`. Keep secret values out of `[env]` when an AI agent should not
see them. Declare `[secrets.fnox]` and grant keys per task with
`secrets = [...]` so `mise` masks them in task output.

## Rules

Change requests, commit messages and the lint rules: `CONTRIBUTING.md`. How
to run and operate the project: `DEVELOPMENT.md`.

## Template files

Copier generates the project from the template in `_src_path` of
`.copier-answers.yml`. `.config/mise/managed.sha256` lists the `managed` files
with their hashes: `pre-commit` checks them offline with `sha256sum` via
`mise run lint:managed`, and `mise run lint:template` diffs them against the
template repository.

Do NOT edit `managed` files or `.copier-answers.yml` locally: change `managed`
files in the template repository and update with
`mise x -- copier update --defaults --trust --conflict rej`.

## Decisions

When to propose an ADR and how to write one:
[docs/adr/AGENTS.md](docs/adr/AGENTS.md).

## GitLab

The repository lives on GitLab. Work with its merge requests, issues and
pipelines through `glab` of mise, as in `mise x -- glab mr create`. Write the
title and the description of a merge request by the comment of
`.gitlab/merge_request_templates/Default.md`, which GitLab puts into every new
one. `glab auth login` signs in: never put a token into a file or a command.

## Project

<!-- Below is the project's own part: template updates never change it. -->

### Layout

This repository is kit, a Copier template that generates projects and
a project of itself. [README.md](README.md) has the commands.

| Path | Becomes |
| --- | --- |
| `/` | the template and its own project: `copier.yml`, the docs and the lint configs |
| `template/` | a generated project |

Every question in `copier.yml` needs a default: projects update with
`--defaults`. Files in `template/` ending in `.jinja` are rendered with `{{ }}`
and `{% %}` and lose the suffix; other files are copied as they are. Foreign
`{{` in a `.jinja` file, such as a Helm template, goes in
`{% raw %}…{% endraw %}`. Who owns which file of a project:
[CONTRIBUTING.md](CONTRIBUTING.md#file-ownership).

`template/.config/mise/managed.sha256.jinja` holds the SHA-256 of every
managed file. After a change to a managed file, run `mise run fmt:manifest`:
`lint:manifest` renders the template and fails on a stale one. A line of a file
in `template/` has at most 80 characters, the least `line_length`, where a tool
checks it.

### Tools

Python and git-cliff are project additions in `.mise.toml`, glab comes with
`git_host: gitlab`; Copier 9.19.2 and ryl also come from `uv.lock`. After
a change to either mise config, run `mise lock` and commit its locks.

`lint` does not see what only a project gets: files ending in `.jinja`, the git
hooks and the linters of the languages. `mise run test:project` creates a
project with every option that brings tools, then commits, pushes, lints and
formats it. It takes about two minutes and needs the network and a commit of
your changes. The `project` job of GitLab CI runs it for a change to the
template.

For another set of answers, create a trial project by hand. It takes
`.config/mise/mise.lock` and `.config/mise/locks/` from here:

```bash
dst="$(mktemp -d)/project"
uv run --locked copier copy --trust --vcs-ref HEAD --defaults . "$dst"
cp .config/mise/mise.lock "$dst"/.config/mise/
cp -R .config/mise/locks "$dst"/.config/mise/
cd "$dst" && git add -A && mise trust && mise run lint
```

### Agent rules of the projects

Rules of this template for the agents of its projects go to
`template/AGENTS.md.jinja`, above the `Project` heading: a project writes only
below it. A rule of an option goes under `{% if %}` of its answer, as the
Decisions section under `adr`.

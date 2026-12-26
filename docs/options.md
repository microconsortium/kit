# Options

Where a new setting of a project goes: a question of `copier.yml`, a config of
kit or a config of the project. How to add a question:
[CONTRIBUTING.md](../CONTRIBUTING.md#options).

## Choose the place

A question costs every user a decision. Its answer also stays in the project,
so a new default of kit no longer reaches it, while a change of a managed file
does. Take the first place that fits:

1. **Derive it** when other data gives it, as the folder gives `project_slug`.
   A condition that many files test is a computed question with `when: false`,
   as `has_python`. `_exclude` cannot use it: an update applies the list to the
   old version too, which may not compute it.
2. **Ask** when it describes the project or decides which files it gets, such
   as `license`, `agents` or `languages`.
3. **Set it in a managed base** when the tool can extend a config, as Ruff
   does. The project overrides it in its own file.
4. **Set it in a seed** when the tool reads only one file, as ty does. The
   project owns the value from then on.
5. **Hide the question** with `ask: false` when managed files need the value
   and no file of the project can override it, as with `line_length`.

## Share a value between tools

The configs of several tools repeat these settings. An answer sets the ones
that a project may change, so that the tools cannot disagree:

| Setting | Where | Set by |
| --- | --- | --- |
| line length | `.editorconfig`, Ruff, rumdl, ryl, tombi, oxfmt | `line_length` |
| comment limits | the Vale rules, `AGENTS.md`, `CONTRIBUTING.md` | `comment_*` |
| Markdown limits | the Vale rules, `CONTRIBUTING.md` | `markdown_*` |
| age of a new release | `release-age.toml` of mise, `uv.toml`, `bunfig.toml`, `kit.json5` of Renovate | `release_age_hours` |
| Python version | `python-version.toml` of mise, `pyproject.toml`; from there Ruff, ty and uv | `python_version` |
| indent of 2 spaces | `.editorconfig`, ryl, yamlfmt, tombi, oxfmt, shfmt | kit, fixed |
| double quotes | ryl, tombi, Ruff, oxfmt | kit, fixed |
| LF line ends | `.editorconfig`, `.gitattributes`, yamlfmt, tombi, oxfmt, Ruff | kit, fixed |

Such a value becomes a question only when the files of kit pass the lint with
each value that the validator allows. `lint:manifest` checks both ends of
`line_length` and `release_age_hours`; `test:project` runs Vale at the least
limits, which are the defaults. The fixed ones fail this: with an indent of 4, single quotes or
CRLF, the lint of a new project fails on the YAML and TOML of kit itself.

## Choose the value

Set the strictest value that stays practical. Rules and thresholds of a tool
are never a visible question. Nor is there a choice between a strict and a
relaxed profile, which would double the renders to test. A project relaxes a
rule in its own file.

Code from before kit keeps the strict rules too. It records what fails today
and fixes it over time, as `Python code from before kit`,
`TypeScript code from before kit` and `CSS code from before kit` of
[the template](../template/CONTRIBUTING.md.jinja) show.

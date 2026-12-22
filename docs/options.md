# Options

Where a new setting of a project goes: a question of `copier.yml`, a config of
kit or a config of the project. How to add a question:
[CONTRIBUTING.md](../CONTRIBUTING.md#options).

## Choose the place

A question costs every user a decision. Its answer also stays in the project,
so a new default of kit no longer reaches it, while a change of a managed file
does. Take the first place that fits:

1. **Derive it** when other data gives it, as the folder gives `project_slug`.
2. **Ask** when it describes the project or decides which files it gets, such
   as `license` or `languages`.
3. **Set it in a managed base** when the tool can extend a config, as Ruff
   does. The project overrides it in its own file.
4. **Set it in a seed** when the tool reads only one file, as ty does. The
   project owns the value from then on.
5. **Hide the question** with `ask: false` when managed files need the value
   and no file of the project can override it, as with `comment_*`.

## Choose the value

Set the strictest value that stays practical. Rules and thresholds of a tool
are never a visible question. Nor is there a choice between a strict and a
relaxed profile, which would double the renders to test. A project relaxes a
rule in its own file.

Code from before kit keeps the strict rules too. It records what fails today
and fixes it over time, as `Python code from before kit` of
[the template](../template/CONTRIBUTING.md.jinja) shows.

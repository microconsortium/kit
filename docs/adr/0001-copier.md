# 0001. Copier for the templates

Date: 2026-11-29

## Status

Accepted

## Context

The templates of microconsortium generate projects that live for years, and
the projects must take later changes of their template without manual
copying. Cookiecutter only creates a project once. Cruft adds updates to
Cookiecutter through a diff, without migrations. Projen regenerates the files
from code and owns them, so a project cannot change its own copy.

## Decision

The templates are Copier templates. Copier updates a generated project with a
three-way merge of the old render, the new render and the project, and runs
the migrations of the template. `_min_copier_version` in `copier.yml` is the
oldest Copier that renders the template; `uv.lock` and the mise lock pin the
one the repository runs, and a new project takes any newer Copier.

## Consequences

Projects update with `copier update --defaults`, so every question needs a
default. A project edit to a template file can conflict on the next update,
which is why the project owns separate parts and seed files. A Copier bump is
a merge request of its own that changes the locks, and `_min_copier_version`
when the template needs the new version.

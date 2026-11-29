# 0009. Change project-owned files through migrations

- Status: Accepted
- Date: 2026-11-29

## Context

Files such as package.json, .typos.toml and .gitignore cannot be split into
independent template and project parts. Rendering them again can overwrite
project edits or conflict with them, while never changing them prevents the
template from evolving their initial content.

## Decision

These files are migrated: the project owns them after creation, Copier excludes
them during update, and the template changes them only through versioned,
idempotent migrations using the Python standard library. Migrations preserve
JSON formatting and make line-oriented TOML and gitignore changes. Updates run
with `--trust` and `--conflict rej`; the pre-commit hook rejects unresolved
rejected hunks and conflict markers.

## Consequences

Project edits survive updates and repeated migrations leave the files stable.
Every later template change to these files requires a migration. Users must
trust the template before updating because Copier executes its migration code.

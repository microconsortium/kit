# 0010. Keep a migration until the next breaking release

Date: 2026-12-21

## Status

Accepted

## Context

Copier does not step through versions: an update renders the target version
once and runs every migration between the two versions against it. So each
migration must work with every later template, and the list only grows. A
deleted migration is skipped without a word: a project that jumps across it
updates cleanly but keeps the old state.

## Decision

A migration lives until the next breaking release. That release deletes the
older migrations and raises the required stop in `_migrations` to the newest
version among them. Its `BREAKING CHANGE:` footer names the stop. An update
from a version before the stop fails before it changes a file and names the
release line to update to first.

## Consequences

A migration only has to work with the templates of its own release line, and
the template keeps few of them. A project that skips a breaking release
updates twice: to the newest release of the line of the stop, then on.

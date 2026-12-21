# 0004. Ownership classification and managed inventory

Date: 2026-11-30

## Status

Accepted

## Context

Template updates need different behavior for different files: some must stay
identical to the template, some are created once, some are extended by the
project, and some evolve through migrations. Without a clear inventory,
ownership rules drift.

## Decision

Every rendered path except the service file `.copier-answers.yml` belongs to
one of five classes: `managed`, `reference`, `composite`, `seed` or `migrated`.
`managed` paths and their SHA-256 hashes live in
`template/.config/mise/managed.sha256.jinja`, in the format of `sha256sum`.
A path that only some answers render stands under `{% if %}` of those answers.
`seed` and `migrated` paths are excluded from updates in `_exclude` of
`copier.yml`.

## Consequences

Each project gets `.config/mise/managed.sha256` for its own answers, the
single source of truth for its `managed` files. `lint:managed` checks it with
`sha256sum --check`, and `lint:template` diffs its paths. The template checks
its hashes the same way in renders that give every answer each of its values.
`copier.yml` keeps `seed` and `migrated` exclusions explicit without a separate
manifest file in the project root. Only Copier changes `.copier-answers.yml`.

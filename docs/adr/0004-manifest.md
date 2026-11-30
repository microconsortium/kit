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
`template/.config/mise/managed.mjs`. `seed` and `migrated` paths are excluded
from updates in `_exclude` of `copier.yml`.

## Consequences

`lint:managed` and `lint:template` read `managed.mjs` as the single source of
truth for `managed` files, while `copier.yml` keeps `seed` and `migrated`
exclusions explicit without a separate manifest file in the project root. Only
Copier changes `.copier-answers.yml`.

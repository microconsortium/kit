# 0004. Manifest

- Status: Accepted
- Date: 2026-11-29

## Context

Template updates need different behavior for different files. Without a single
inventory, ownership lives in prose and test lists. A new file can therefore
ship without an update policy.

## Decision

Every rendered path except the service file `.copier-answers.yml` has exactly
one class in `template/.template-manifest.toml`. The classes are `managed`,
`reference`, `composite`, `seed` and `migrated`. Keys are project paths without
`.jinja`; globs are allowed. `test_manifest_complete` rejects missing, duplicate
and stale classifications and unknown classes.

## Consequences

A contributor classifies every new template file. Update mechanisms use the
same manifest, or tests keep their configuration equal to it. Only Copier
changes the service answers file.

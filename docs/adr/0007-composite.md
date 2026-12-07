# 0007. Split base and project configs by tool mechanisms

Date: 2026-11-30

## Status

Accepted

## Context

Projects customize files that also receive template updates. Writing the same
lines from both sides loses changes or produces rejected hunks. Some tools
support includes or `extends`, while others only allow separate sections in one
file.

## Decision

Where a tool supports `conf.d` or `extends`, the template stores its `managed`
base in `.config/<tool>/generic.*`, and the project owns the root config file
as a `seed` that inherits from it. Where a tool splits rules across directories,
the template owns a `Base` (`managed`) folder and the project owns a `Project`
(`seed`) folder. Formats without includes use markers in a `composite` file:
`## Project` in `AGENTS.md` and `CONTRIBUTING.md`, and `# Project` /
`# Managed by tpl-generic` in `CODEOWNERS`.

## Consequences

Projects edit familiar root config files and can override base settings, while
template updates update `.config/<tool>/generic.*` without overwriting project
extensions. Edits too close to a marker in `composite` files can still
conflict.

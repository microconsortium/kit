# 0007. Split composite files by tool mechanisms

- Status: Accepted
- Date: 2026-11-29

## Context

Projects customize files that also receive template updates. Writing the same
lines from both sides loses changes or produces rejected hunks. Some formats
support includes, while others only allow separate sections in one file.

## Decision

A composite file has a template-owned base and a project-owned part, separated
by the native mechanism of its tool. mise uses `.config/mise/conf.d/project.toml`,
lefthook uses `extends` and `.lefthook/project.yml`, and Vale uses the Base and
Project vocabularies. Formats without includes use a marker: `## Project` in
AGENTS.md and CONTRIBUTING.md, and `# Project` in CODEOWNERS. Project files that
must be created initially are seeds.

## Consequences

Template updates can change each base without overwriting project extensions.
Every mechanism has an update test. Projects must place customizations in the
designated part, and edits too close to a marker can still conflict.

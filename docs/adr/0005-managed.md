# 0005. The template owns managed files

- Status: Accepted
- Date: 2026-11-30

## Context

Some configuration files must stay equal to the template. Local edits drift
away from later fixes and make updates unpredictable. These files still need
explicit customization points for real project differences.

## Decision

The template owns every managed file as a whole. Where the format allows
comments, the file carries the header `Managed by tpl-generic: change it
there`. Customization uses a question or a project-owned override file, not a
local edit. `lint:managed` verifies SHA-256 hashes from `.config/mise/managed.mjs`
offline in `pre-commit`, `lint:template` (`diff-managed.mjs`) diffs against the
template repository, and `CODEOWNERS` assigns all managed paths to the template
maintainers.

## Consequences

A local edit of a managed file fails `lint:managed` immediately on commit and
shows its diff in `lint:template`. Managed changes arrive through a template
release and `copier update`.

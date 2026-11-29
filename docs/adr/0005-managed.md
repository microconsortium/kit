# 0005. The template owns managed files

- Status: Accepted
- Date: 2026-11-29

## Context

Some configuration files must stay equal to the template. Local edits drift
away from later fixes and make updates unpredictable. These files still need
explicit customization points for real project differences.

## Decision

The template owns every managed file as a whole. Where the format allows
comments, the file carries the header `Managed by tpl-generic: change it
there`. Customization uses a question or an override file, not a local edit.
`lint:template` renders `_src_path` at `_commit` from `.copier-answers.yml` and
diffs every managed path against the project.

## Consequences

A local edit of a managed file fails `lint:template`, which shows its diff.
The task needs access to the template repository and runs in `lint`, not in
the `pre-commit` hook. Managed changes arrive through a template release and
`copier update`.

# 0003. Stacks are templates of their own

Date: 2026-11-29

## Status

Accepted

## Context

Some additions to a project are too large for a question of tpl-generic. They
are the files of a language or a platform, with their own tools, owners and
pace of releases. As options they would make the base template slow to change and
hard to test.

## Decision

A stack is a separate Copier template applied on top of tpl-generic. It keeps
its answers in `.copier-answers.<stack>.yml` and owns its own paths, which
never overlap with those of the base. An addition is a stack, not an option,
when it has another owner, its own release pace, its own tools or a large
volume. Otherwise it is a question of tpl-generic (ADR 0002).

## Consequences

The base and every stack release and update independently, and a project
updates each with `copier update -a <answers file>`. Shared tools such as
`mise` keep base fragments in `.config/mise/conf.d/` so the base, each stack
and the project's `.mise.toml` do not overwrite one another. Changes that span
the base and a stack need two merge requests in order.

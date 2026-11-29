# 0003. Stacks are templates of their own

- Status: Accepted
- Date: 2026-11-29

## Context

Some additions to a project are too large for a question of tpl-generic: the
files of a language or a platform, with their own tools, owners and pace of
releases. As options they would make the base template slow to change and
hard to test.

## Decision

A stack is a separate Copier template applied on top of tpl-generic. It keeps
its answers in `.copier-answers.<stack>.yml` and has a manifest of its own.
Its paths never overlap with those of the base, and a test of the stack checks
that. An addition is a stack, not an option, when it has another owner, its
own release pace, its own tools or a large volume; otherwise it is a question
of tpl-generic (ADR 0002).

## Consequences

The base and every stack release and update independently, and a project
updates each with `copier update -a <answers file>`. A file both need, such as
`.mise.toml`, cannot belong to both: the base provides a place for the stack,
such as a `conf.d` directory. Changes that span the base and a stack need two
merge requests in order.

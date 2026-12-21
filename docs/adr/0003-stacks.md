# 0003. Stacks are templates of their own

Date: 2026-11-29

## Status

Accepted

## Context

Some additions to a project are too large for a question of kit. They
are the files of a framework or a platform, with their own owners and pace of
releases. As options they would make the base template slow to change and
hard to test. The base tools of a language are smaller: a fragment of the
mise config, the base configs of its linters and a few seeds.

## Decision

The base tools of a language are an option of kit: an answer of the
multiselect question `languages` (ADR 0002). A stack is a separate Copier
template applied on top of kit, such as the files of a framework or a
platform. It keeps its answers in `.copier-answers.<stack>.yml` and owns its
own paths, which never overlap with those of the base. An addition is a
stack, not an option, when it has another owner, its own release pace or a
large volume. Otherwise it is a question of kit.

## Consequences

The base and every stack release and update independently, and a project
updates each with `copier update -a <answers file>`. Shared tools such as
`mise` keep base fragments in `.config/mise/conf.d/` so the base, each
language, each stack and the project's `.mise.toml` do not overwrite one
another. kit pins and bumps the tools of a language like its own, and a stack
builds on the languages of its project. Changes that span the base and a
stack need two merge requests in order.

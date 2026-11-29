# 0002. Options are questions of the template

- Status: Accepted
- Date: 2026-11-29

## Context

Projects differ in parts that every template could ship, such as a license or
architecture decision records. A separate template for each combination would
copy the shared files and drift apart, as tpl-project did from tpl-generic.

## Decision

An option of a project is a question in `copier.yml` of the same template,
with a default. The files of the option stay in `template/`, and an `_exclude`
entry leaves them out without the answer; text of the option goes under
`{% if %}` in the template file. The default keeps what projects had before the
question. A question is renamed or removed only with `!` and a migration of the
answers.

## Consequences

`copier update --defaults` changes nothing in a project when a question
appears, and a project turns an option on or off with `--data`. Every option
adds a branch the tests render: a sample in `tests/data/` and a test of the
switch. The names, types and defaults of the questions are public API.

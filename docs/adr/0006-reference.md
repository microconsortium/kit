# 0006. Shared external content is referenced

Date: 2026-11-29

## Status

Accepted

## Context

Tools can load content through `extends`, `remotes` or a package. Copying such
content into every consumer makes the copies drift. An external artifact needs
its own versioning and an explicit compatibility policy.

## Decision

Content that a tool loads by reference lives in an external versioned
artifact. A project keeps only the thin reference. Content moves to such an
artifact when it has a second consumer, such as a stack. Consumers update the
reference version by hand.

## Consequences

No template paths currently have the `reference` class. A reference update is
an explicit, reviewable change rather than part of a template update. The
external artifact must version its releases and document compatibility.

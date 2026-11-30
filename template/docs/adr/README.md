# Architecture decisions

This folder records the decisions that are hard to reverse, one file per
decision. Manage ADRs only through `adrs` (`mise x -- adrs`) or its MCP server:

```bash
mise x -- adrs new "Short title"
mise x -- adrs status 1 superseded --by 2
mise x -- adrs doctor --warnings-as-errors
```

A change to a recorded decision comes with an update of its ADR, so that it
states only the decision in force. A new ADR is for a new decision.

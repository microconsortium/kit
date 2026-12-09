# Development

How to run, test and operate this project: what a developer needs beyond the
rules of `CONTRIBUTING.md`. The template created this file once; it belongs to
the project, and `copier update` never changes it.

## Coding agents

Claude Code loads `mise` automatically via `.claude/settings.json` and
`.claude/hooks/mise-env.sh`. Other agents can use `mise mcp`, or you can
enable `mise` tools in their non-interactive shells on your machine:

- **`zsh` (`~/.zshenv`) or `bash` (`BASH_ENV`):** evaluate `mise hook-env` when
  an agent sets its environment marker:

  ```sh
  if [ -n "${AI_AGENT:-}${CODEX_SANDBOX:-}${CURSOR_AGENT:-}" ]; then
    eval "$(mise hook-env -s bash)"
  fi
  ```

  If `mise` is not on `PATH` there (for example, at `~/.local/bin/mise`), write
  its full path in place of `mise`.

- **Login shells (such as Codex):** add `"$HOME/.local/share/mise/shims"` to
  `PATH` in `~/.zprofile` or `~/.bash_profile`. Shims pass `[env]` only to
  launched tools (not the shell itself) and fail outside trusted project
  directories.

See [mise coding agents](https://mise.jdx.dev/agents.html) for details.

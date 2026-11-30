#!/bin/sh
# Managed by tpl-generic: change it there.
# Expose mise tools and [env] to Claude Code non-interactive Bash commands.

[ -n "${CLAUDE_ENV_FILE}" ] || exit 0
grep -qF 'hook-env -s bash' "${CLAUDE_ENV_FILE}" 2> /dev/null && exit 0

mise_bin=$(command -v mise 2> /dev/null || true)
if [ -z "${mise_bin}" ]; then
  for p in \
    "${HOME}/.local/bin/mise" \
    /opt/homebrew/bin/mise \
    /usr/local/bin/mise \
    /home/linuxbrew/.linuxbrew/bin/mise; do
    if [ -x "${p}" ]; then
      mise_bin="${p}"
      break
    fi
  done
fi

if [ -n "${mise_bin}" ]; then
  # Defer $(...) expansion until Claude Code sources $CLAUDE_ENV_FILE.
  # shellcheck disable=SC2016
  printf 'eval "$(%s hook-env -s bash)"\n' "\"${mise_bin}\"" >> "${CLAUDE_ENV_FILE}" || true
fi

#!/bin/sh
# Managed by kit: change it there.
# Expose mise tools and [env] to Claude Code non-interactive Bash commands.

[ -n "${CLAUDE_ENV_FILE}" ] || exit 0
grep -qF '" activate ' "${CLAUDE_ENV_FILE}" 2> /dev/null && exit 0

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
  # Claude Code sources the file before each command, in zsh or bash. activate
  # follows a cd inside the command; hook-env keeps the tools of the first folder.
  # shellcheck disable=SC2016
  printf 'eval "$(%s activate ${ZSH_VERSION:+zsh}${BASH_VERSION:+bash})"\n' "\"${mise_bin}\"" >> "${CLAUDE_ENV_FILE}" || true
fi

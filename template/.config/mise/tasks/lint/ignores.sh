#!/usr/bin/env bash
#MISE description="Lint the exceptions of linters: each one gives its reason"
#MISE tags=["offline"]

# Managed by kit: change it there. An ignore comment without a reason hides
# whether the rule or the code is wrong. The linters accept such a comment.
set -euo pipefail

failed=0

# bare <example> <pattern> <files>...: fails when the pattern finds
# a directive with no text after it in the tracked files.
bare() {
  local example=$1 pattern=$2 status=0
  shift 2
  git grep -nE -e "${pattern}" -- "$@" >&2 || status=$?
  # git grep exits 1 when it finds nothing.
  [[ ${status} -le 1 ]] || exit "${status}"
  if [[ ${status} -eq 0 ]]; then
    echo "lint:ignores: add the reason, as in: ${example}" >&2
    failed=1
  fi
}

# Only spaces and signs up to the end of the line.
end='[[:space:][:punct:]]*$'

bare '# ruff: ignore[<rule>] <reason>' \
  "#[[:space:]]*((ruff|ty|type|complexipy):[[:space:]]*ignore|ruff:[[:space:]]*(disable|file-ignore))(\[[^]]*\])?${end}" \
  '*.py' '*.pyi'
bare '# shellcheck disable=<code> # <reason>' \
  "#[[:space:]]*shellcheck[[:space:]].*disable=[^[:space:]]+${end}" \
  '*.sh'
bare '# ryl disable-line rule:<rule> # <reason>' \
  "#[[:space:]]*(ryl|yamllint)[[:space:]]+disable(-line|-file)?([[:space:]]+rule:[a-z-]+)*${end}" \
  '*.yml' '*.yaml'
bare '# tombi: lint.rules.<rule>.disabled = true # <reason>' \
  "#[[:space:]]*tombi:.*disabled[[:space:]]*=[[:space:]]*true${end}" \
  '*.toml'
# The reason stands after a double dash; in backticks it is an example.
bare '<!-- rumdl-disable-next-line <code> -- <reason> -->' \
  '(^|[^`])<!--[[:space:]]*(rumdl|markdownlint)-disable[a-z-]*([[:space:],]+[[:alnum:]]+(-[[:alnum:]]+)*)*[[:space:]]*(--)?[[:space:]]*-->' \
  '*.md' '*.mdx'
bare '# betterleaks:allow <reason>' \
  "(#|//|--|/\*|<!--)[[:space:]]*(betterleaks|gitleaks):allow${end}" \
  .

exit "${failed}"

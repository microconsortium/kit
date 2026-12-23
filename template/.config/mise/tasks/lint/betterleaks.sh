#!/usr/bin/env bash
#MISE description="Lint git history and changes for secrets with betterleaks"
#MISE tags=["offline"]
#USAGE flag "--staged" help="Only the staged changes"

# Managed by kit: change it there. Never add -v: it sends the secrets it finds
# to their providers.
set -euo pipefail

options=(--no-banner --redact --confidence low --config .betterleaks.toml)

# betterleaks reads the changes of a commit to come only as a patch. The flags
# keep it plain, whatever the git config says.
patch() {
  git diff "$@" --no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/ |
    betterleaks stdin --git-diff "${options[@]}"
}

patch --cached
[[ ${usage_staged:-false} != true ]] || exit 0
patch
betterleaks git --include=merges,commit-messages,notes,tag-messages "${options[@]}" .

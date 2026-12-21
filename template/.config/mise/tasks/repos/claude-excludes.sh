#!/usr/bin/env bash
#MISE description="Exclude root CLAUDE.md and AGENTS.md from cloned repos"
#MISE hide=true

# Managed by kit: change it there. Keep CLAUDE.md and AGENTS.md of this
# meta-repository out of Claude Code in its clones. Claude Code loads them
# from every parent folder.
set -euo pipefail
shopt -s nullglob

settings=.claude/settings.local.json
root=$(pwd -P)
excludes=$(jq -cn --arg root "${root}" '["CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"] | map("\($root)/\(.)")')
failed=0

for clone in repos/*/; do
  clone=${clone%/}
  name=${clone#repos/}
  [[ -e ${clone}/.git ]] || continue
  if git -C "${clone}" ls-files --error-unmatch -- "${settings}" > /dev/null 2>&1; then
    echo "repos:sync: ${name} tracks ${settings}; skipped" >&2
    continue
  fi

  path=${clone}/${settings}
  current='{}'
  [[ ! -e ${path} ]] || current=$(< "${path}")
  if ! jq -e 'type == "object"' <<< "${current}" > /dev/null 2>&1; then
    echo "repos:sync: ${name}/${settings} is not a JSON object; skipped" >&2
    failed=1
    continue
  fi
  missing=$(jq -c --argjson want "${excludes}" \
    '$want - (.claudeMdExcludes | if type == "array" then . else [] end)' <<< "${current}")
  if [[ ${missing} != "[]" ]]; then
    mkdir -p "${path%/*}"
    jq --argjson add "${missing}" \
      '.claudeMdExcludes = (.claudeMdExcludes | if type == "array" then . else [] end) + $add' \
      <<< "${current}" > "${path}"
  fi

  # An untracked settings file would make the clone dirty for repos:status.
  if ! git -C "${clone}" check-ignore -q -- "${settings}"; then
    exclude=$(git -C "${clone}" rev-parse --git-path info/exclude)
    [[ ${exclude} == /* ]] || exclude=${clone}/${exclude}
    mkdir -p "${exclude%/*}"
    last=
    [[ ! -s ${exclude} ]] || last=$(tail -c 1 "${exclude}")
    [[ -z ${last} ]] || echo >> "${exclude}"
    echo "/${settings}" >> "${exclude}"
  fi
done

exit "${failed}"

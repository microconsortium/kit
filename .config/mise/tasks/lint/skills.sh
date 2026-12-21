#!/usr/bin/env bash
#MISE description="Lint skills: each one declared in [skills] of .mise.toml"
#MISE tags=["offline"]

# Managed by kit: change it there. Lint the skills: every own skill has its
# entry in [skills] of .mise.toml.
set -euo pipefail

dir=.agents/skills
config=.mise.toml
work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT
root=$(pwd -P)/
failed=0

fail() {
  printf 'lint:skills: %s\n' "$1" >&2
  failed=1
}

# entries <config> <out>: the names in [skills] of a config, in file order.
entries() {
  mise config explain --json --file "$1" < /dev/null > "${work}/keys.json"
  jq -r '.[] | select(.path[0] == "skills" and (.path | length) == 2) | .path[1]' "${work}/keys.json" > "$2"
}

# The mise configs of this repository: not the global config and not
# git-ignored ones, such as mise.local.toml.
mise config ls --json < /dev/null | jq -r '.[].path' > "${work}/paths"
awk -v root="${root}" 'index($0, root) == 1 { print substr($0, length(root) + 1) }' "${work}/paths" > "${work}/inside"
git check-ignore --stdin --non-matching --verbose < "${work}/inside" > "${work}/checked" || [[ $? -eq 1 ]]
awk -F '\t' '$1 == "::" { print $2 }' "${work}/checked" > "${work}/configs"

# The own skills: a tracked SKILL.md one level below .agents/skills.
git ls-files -z -- ":(glob)${dir}/*/SKILL.md" | tr '\0' '\n' | cut -d / -f 3 > "${work}/own"

while IFS= read -r rel; do
  [[ ${rel} != "${config}" ]] || continue
  entries "${rel}" "${work}/names"
  [[ ! -s "${work}/names" ]] || fail "${rel}: [skills] belongs to ${config}"
done < "${work}/configs"

# Each entry of .mise.toml with its source: a string, or `source` of a table.
: > "${work}/declared"
if [[ -f ${config} ]]; then
  entries "${config}" "${work}/names"
  while IFS= read -r name; do
    key=$(jq -rn --arg name "${name}" 'if $name | test("^[A-Za-z0-9_-]+$") then $name else $name | tojson end')
    if jq -e --arg name "${name}" 'any(.[]; .path == ["skills", $name, "source"])' "${work}/keys.json" > /dev/null; then
      from=$(mise config get "skills.${key}.source" --file "${config}" < /dev/null)
    elif jq -e --arg name "${name}" 'any(.[]; .path[0:2] == ["skills", $name] and (.path | length) > 2)' "${work}/keys.json" > /dev/null; then
      from=
    else
      from=$(mise config get "skills.${key}" --file "${config}" < /dev/null)
    fi
    printf '%s\t%s\n' "${name}" "${from}" >> "${work}/declared"
  done < "${work}/names"
fi

while IFS=$'\t' read -r name from; do
  [[ ${from} == path:* ]] || continue
  want=${dir}/${name}
  path=$(printf '%s\n' "${from#path:}" | sed -e 's#/\./#/#g' -e 's#//*#/#g' -e 's#^\./##')
  if [[ ${path} != "${want}" ]]; then
    fail "${config}: skill ${name}: an own skill lives in ${want}; use source = \"path:${want}\""
  elif ! grep -Fqx -- "${name}" "${work}/own"; then
    fail "${config}: skill ${name}: ${want}/SKILL.md is not in git"
  fi
done < "${work}/declared"

while IFS= read -r name; do
  from=$(awk -F '\t' -v name="${name}" '$1 == name { print $2; exit }' "${work}/declared")
  if [[ -z ${from} ]]; then
    key=$(jq -rn --arg name "${name}" 'if $name | test("^[A-Za-z0-9_-]+$") then $name else $name | tojson end')
    fail "${dir}/${name}: no entry in [skills] of ${config}; add:"$'\n\n'"[skills.${key}]"$'\n'"source = \"path:${dir}/${name}\""$'\n'
  elif [[ ${from} != path:* ]]; then
    fail "${dir}/${name}: ${config} declares ${name} from ${from}; rename the own skill"
  fi
done < "${work}/own"

exit "${failed}"

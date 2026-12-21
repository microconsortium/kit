#!/usr/bin/env bash
#MISE description="Lint the tasks and config keys of mise with mise"
#MISE tags=["offline"]

# Managed by kit: change it there. Lint the tasks and config keys of mise of
# this repository. Warnings fail too, as in every lint task.
set -euo pipefail

work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT
root=$(pwd -P)/
failed=0

# mise_json <out> <args>: mise prints JSON, also when it exits 1 for the
# errors it reports. Its own messages show only when there is no JSON.
mise_json() {
  local out=$1 status=0
  shift
  mise "$@" < /dev/null > "${out}" 2> "${work}/stderr" || status=$?
  if [[ ${status} -gt 1 ]] || ! jq -e . "${out}" > /dev/null 2>&1; then
    echo "lint:mise: mise $* gave no JSON:" >&2
    cat "${work}/stderr" >&2
    exit 1
  fi
}

# ours <in> <out>: the absolute paths of <in> inside this repository and not
# git-ignored, such as mise.local.toml, as relative paths.
ours() {
  awk -v root="${root}" 'index($0, root) == 1 { print substr($0, length(root) + 1) }' "$1" > "${work}/inside"
  git check-ignore --stdin --non-matching --verbose < "${work}/inside" > "${work}/checked" || [[ $? -eq 1 ]]
  awk -F '\t' '$1 == "::" { print $2 }' "${work}/checked" > "$2"
}

# report <file>: its lines are findings.
report() {
  if [[ -s $1 ]]; then
    cat "$1" >&2
    failed=1
  fi
}

mise_json "${work}/tasks.json" tasks ls --hidden --json
jq -r '.[] | select(.global | not) | .source' "${work}/tasks.json" | sort -u > "${work}/sources"
ours "${work}/sources" "${work}/our-sources"
jq -r --arg root "${root}" --rawfile ours "${work}/our-sources" '
  ($ours | split("\n")) as $ours
  | .[] | select((.global | not) and (.source | ltrimstr($root) | IN($ours[]))) | .name
' "${work}/tasks.json" > "${work}/names"

names=()
while IFS= read -r name; do
  names+=("${name}")
done < "${work}/names"
if [[ ${#names[@]} -gt 0 ]]; then
  mise_json "${work}/validate.json" tasks validate --json "${names[@]}"
  jq -r '.issues[] | "lint:mise: task \(.task): \(.message) [\(.category)]"
    + (if .details then ": \(.details)" else "" end)' "${work}/validate.json" > "${work}/issues"
  report "${work}/issues"
fi

mise_json "${work}/configs.json" config ls --json
jq -r '.[].path' "${work}/configs.json" > "${work}/configs"
ours "${work}/configs" "${work}/our-configs"
while IFS= read -r path; do
  mise_json "${work}/keys.json" config explain --json --file "${path}"
  jq -r --arg path "${path}" '.[] | select(.known and (.deprecated | not) | not)
    | "lint:mise: \($path):\(.line): \(.key) "
    + (if .known then "is deprecated" else "is not a key mise reads" end)
    + (if .suggestion then "; did you mean \(.suggestion)?" else "" end)' "${work}/keys.json" > "${work}/keys"
  report "${work}/keys"
done < "${work}/our-configs"

exit "${failed}"

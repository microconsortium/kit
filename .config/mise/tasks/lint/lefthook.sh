#!/usr/bin/env bash
#MISE description="Lint .lefthook.yml: it keeps the base hooks of kit"
#MISE tags=["offline"]

# Managed by kit: change it there. lefthook merges a job of .lefthook.yml into
# the base job of its name. Such a job could switch a base check off.
set -euo pipefail

base=.config/lefthook/kit.yml
config=.lefthook.yml
work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT
failed=0

fail() {
  printf 'lint:lefthook: %s\n' "$1" >&2
  failed=1
}

# A project without .lefthook.yml has opted out of the hooks.
[[ -f ${config} ]] || exit 0

# The configs go to a scratch folder without .lefthook-local.yml. Its changes
# for one machine stay out of the check.
lefthook dump --format json > "${work}/here.json"
jq -r '.extends[]?' "${work}/here.json" > "${work}/extends"
for file in "${config}" "${base}"; do
  mkdir -p "${work}/tree/$(dirname "${file}")"
  cp "${file}" "${work}/tree/${file}"
done
while IFS= read -r file; do
  [[ -f ${file} ]] || continue
  mkdir -p "${work}/tree/$(dirname "${file}")"
  cp "${file}" "${work}/tree/${file}"
done < "${work}/extends"

# lefthook needs a repository. No git init: in a hook, GIT_DIR points it at the
# project. The scratch folder is a work tree of the project instead.
git_dir=$(git rev-parse --absolute-git-dir)
export GIT_DIR=${git_dir} GIT_WORK_TREE=${work}/tree
(cd "${work}/tree" && LEFTHOOK_CONFIG=${base} lefthook dump --format json) > "${work}/base.json"
(cd "${work}/tree" && lefthook dump --format json) > "${work}/merged.json"

if ! jq -e --arg base "${base}" '(.extends // []) | index($base)' "${work}/merged.json" > /dev/null; then
  fail "${config}: the base hooks need extends: [${base}]"
  exit 1
fi

# lefthook ignores this key in an extended file, so the base cannot set it.
command='mise exec -- lefthook'
if ! jq -e --arg command "${command}" '.lefthook == $command' "${work}/merged.json" > /dev/null; then
  fail "${config}: a hook needs the lefthook of mise: add lefthook: ${command}"
fi

# Each base hook keeps its settings and each base job stays as it is.
jq -r --slurpfile base "${work}/base.json" '
  . as $merged
  | $base[0] | to_entries[] | select(.value | type == "object")
  | .key as $hook | .value as $kit | ($merged[$hook] // {}) as $here
  | (($kit | del(.jobs)) + ($here | del(.jobs)) | keys[]
      | select($kit[.] != $here[.])
      | "\($hook): \(.) changes the base hook"),
    ($kit.jobs[]? | . as $job
      | select(([$here.jobs[]? | select(.name == $job.name)] | first) != $job)
      | "\($hook): the job \($job.name) changes the base job: rename it")
' "${work}/merged.json" > "${work}/changes"

while IFS= read -r change; do
  fail "${config}: ${change}"
done < "${work}/changes"
exit "${failed}"

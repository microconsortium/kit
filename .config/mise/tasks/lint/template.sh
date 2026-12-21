#!/usr/bin/env bash
#MISE description="Lint managed files against the pinned template with Copier"
#MISE timeout="5m"

# Managed by kit: change it there. Renders the template version of
# .copier-answers.yml and diffs the managed files of this project.
set -euo pipefail

work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT
render=${work}/render
mkdir "${render}"
cp .copier-answers.yml "${render}/"
# recopy reads _src_path, and with :current: the _commit, from the answers.
copier recopy --quiet --defaults --overwrite --skip-tasks --vcs-ref :current: "${render}"

# The paths of the hash list, the list itself and the Vale rules. The
# comment answers render some of these rules, so they have no hash.
manifest=.config/mise/managed.sha256
{
  cut -c67- "${render}/${manifest}"
  echo "${manifest}"
  cd "${render}" && find .vale/styles/Base -type f
} | sort -u > "${work}/paths"

different=0
while IFS= read -r path; do
  expected=${render}/${path}
  actual=${path}
  [[ -e ${expected} ]] || expected=/dev/null
  [[ -e ${actual} ]] || actual=/dev/null
  diff -u --label "template/${path}" --label "project/${path}" "${expected}" "${actual}" || different=1
done < "${work}/paths"

if [[ ${different} -ne 0 ]]; then
  echo "lint:template: managed files differ; change them in kit or update this project" >&2
  exit 1
fi

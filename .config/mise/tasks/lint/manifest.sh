#!/usr/bin/env bash
#MISE description="Lint the managed hashes of template/ with sha256sum"
#MISE tags=["offline"]
#MISE sources=["copier.yml", "template/**"]
#MISE outputs=[]
#MISE cache={ enabled = true }

# A task of kit only: each render of the working tree must pass lint:managed.
# The answer sets give every choice and bool question each of its values.
set -euo pipefail

manifest=template/.config/mise/managed.sha256.jinja
if command -v sha256sum > /dev/null; then sum=(sha256sum); else sum=(shasum -a 256); fi
renders=$(mktemp -d)
trap 'rm -rf "${renders}"' EXIT

failed=0
index=0
while read -r -a answers; do
  index=$((index + 1))
  data=()
  for answer in "${answers[@]}"; do data+=(--data "${answer}"); done
  dir=${renders}/project-${index} # the default of project_slug takes this name
  # --vcs-ref HEAD takes uncommitted changes too; Copier warns about them.
  if ! copier copy --quiet --defaults --skip-tasks --vcs-ref HEAD "${data[@]}" . "${dir}" 2> "${renders}/log"; then
    cat "${renders}/log" >&2
    echo "lint:manifest: copier copy failed with ${answers[*]}" >&2
    exit 1
  fi
  if ! (cd "${dir}" && "${sum[@]}" --check --quiet --strict .config/mise/managed.sha256); then
    echo "lint:manifest: the hashes above fail with ${answers[*]}" >&2
    failed=1
  fi
done << 'SETS'
license=Apache-2.0 adr=true meta=false git_host=gitlab languages=[python] python_version=3.12
license=MIT adr=false meta=true git_host=github languages=[python,typescript] python_version=3.15
license=none adr=false meta=false git_host=none languages=[]
SETS

if [[ ${failed} -ne 0 ]]; then
  echo "lint:manifest: update the hashes in ${manifest}" >&2
  exit 1
fi

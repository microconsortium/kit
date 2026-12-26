#!/usr/bin/env bash
#MISE description="Lint the hashes and line length of renders"
#MISE tags=["offline"]
#MISE sources=["copier.yml", "template/**"]
#MISE outputs=[]
#MISE cache={ enabled = true }

# A task of kit only: each render of the working tree must pass lint:managed
# and the linters that read line_length.
set -euo pipefail

# In a linked worktree, git gives hooks GIT_DIR and GIT_INDEX_FILE. With them,
# Copier would render HEAD without the changes and detach HEAD here.
git_vars=$(git rev-parse --local-env-vars)
while IFS= read -r name; do unset "${name}"; done <<< "${git_vars}"

manifest=template/.config/mise/managed.sha256.jinja
if command -v sha256sum > /dev/null; then sum=(sha256sum); else sum=(shasum -a 256); fi
renders=$(mktemp -d)
trap 'rm -rf "${renders}"' EXIT
root=${PWD}
failed=0

# Runs a linter with its options on the files of the render that find picks.
check() {
  local name=$1
  shift
  if ! (cd "${dir}" && find . -name "${name}" -type f -print0 | xargs -0 "$@") > "${renders}/log" 2>&1; then
    cat "${renders}/log" >&2
    echo "lint:manifest: ${name} fails with ${answers[*]}: change the lines above" >&2
    failed=1
  fi
}

index=0
# The answer sets give every choice and bool question each value.
# line_length and release_age_hours have both ends of their ranges.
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
    echo "lint:manifest: update the hashes above in ${manifest}: they fail with ${answers[*]}" >&2
    failed=1
  fi
  # The linters that read line_length, by the configs of the render. Ruff
  # stays out: kit renders no Python file.
  check '*.md' rumdl check --deny-config-warnings --no-cache --fail-on any
  check '*.y*ml' uv run --quiet --locked --project "${root}" ryl check --strict
  check '*.toml' tombi format --check
  check '*.json*' oxfmt --check
done << 'SETS'
license=Apache-2.0 adr=true meta=false git_host=gitlab renovate=true renovate_updates=[dependencies] renovate_automerge=patch renovate_major=false agents=[claude-code,codex,opencode,antigravity] languages=[python] python_version=3.12 line_length=80 release_age_hours=0
license=MIT adr=false meta=true git_host=github agents=[codex,antigravity] languages=[python,typescript,css] python_version=3.15 line_length=80 release_age_hours=168
license=none adr=false meta=false git_host=none agents=[] languages=[] line_length=200
license=none adr=false meta=false git_host=gitlab renovate=false agents=[opencode] languages=[typescript] line_length=200
license=none adr=false meta=true git_host=gitlab renovate=true renovate_updates=[template] agents=[] languages=[] line_length=200
license=none adr=false meta=true git_host=gitlab renovate=true renovate_automerge=minor renovate_major=true agents=[] languages=[] line_length=200
license=none adr=false meta=true git_host=none agents=[claude-code] languages=[css] line_length=80 strict_prose=true
SETS

exit "${failed}"

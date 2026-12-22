#!/usr/bin/env bash
#MISE description="Lint the messages of unpushed commits with Vale and typos"
#MISE tags=["offline"]

# Managed by kit: change it there. The commit-msg hook does not run in a
# rebase, so the push checks the messages again, by the same rules.

# Arguments: the commits to push, HEAD by default.
set -euo pipefail

# In CI the commits are pushed already.
[[ -z ${CI:-} ]] || exit 0
# A new project has no commit yet.
[[ $# -gt 0 ]] || git rev-parse --verify --quiet HEAD > /dev/null || exit 0

work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT
failed=0

# What no remote branch holds yet.
git rev-list --no-merges --abbrev-commit "${@:-HEAD}" --not --remotes > "${work}/commits"
while IFS= read -r commit; do
  git log -1 --format=%B "${commit}" > "${work}/message"
  # Messages that git writes itself pass, as in the commit-msg hook.
  case $(head -n 1 "${work}/message") in
    'Merge '* | 'Revert '* | 'Reapply '* | 'fixup! '* | 'squash! '* | 'amend! '*) continue ;;
    *) ;;
  esac

  : > "${work}/found"
  typos --format brief - < "${work}/message" >> "${work}/found" || true
  status=0
  vale --no-global --output=line --path=COMMIT_EDITMSG < "${work}/message" >> "${work}/found" 2>&1 || status=$?
  if [[ ${status} -gt 1 ]]; then
    cat "${work}/found" >&2
    echo "lint:commits: Vale cannot run; without its packages, run mise deps" >&2
    exit 1
  fi

  if [[ -s ${work}/found ]]; then
    git log -1 --format='lint:commits: %h %s' "${commit}" >&2
    sed -E 's/^(-|COMMIT_EDITMSG):/  /' "${work}/found" >&2
  fi
  # Warnings of Vale only show.
  if [[ ${status} -eq 1 ]] || grep -q '^-:' "${work}/found"; then
    failed=1
  fi
done < "${work}/commits"

[[ ${failed} -eq 0 ]] || echo "lint:commits: reword these commits, as with git rebase -i" >&2
exit "${failed}"

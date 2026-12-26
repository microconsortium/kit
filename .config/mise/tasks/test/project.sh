#!/usr/bin/env bash
#MISE description="Create a project from the template, commit it and lint it"

# A task of kit only: lint reads the template, this runs its hooks and tasks.
# The answers bring in every tool but gh.
set -euo pipefail

changes=$(git status --porcelain)
if [[ -n ${changes} ]]; then
  echo "test:project: commit your changes first: it renders the last commit" >&2
  exit 1
fi

# With CI set, mise installs no git hooks. The project is one of a developer.
unset CI

work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT
export MISE_TRUSTED_CONFIG_PATHS=${work}
project=${work}/project

# As from a release. Without a tag, the version in the project ends with a hash,
# and typos may find a word in it.
git clone --quiet . "${work}/kit"
git -C "${work}/kit" tag v99.0.0

copier copy --quiet --defaults --trust \
  --data adr=true --data meta=true --data git_host=gitlab --data renovate=true \
  --data strict_prose=true --data 'languages=[python,typescript,css]' \
  "${work}/kit" "${project}"
# Only what differs from the locks of kit is resolved anew.
cp .config/mise/mise.lock "${project}/.config/mise/"
cp -R .config/mise/locks "${project}/.config/mise/"
cd "${project}"

# Without a file of its language, a linter does not start.
mkdir src
cat > src/app.py << 'FILE'
"""The greeting of the app."""


def greet(name: str) -> str:
    """Return the greeting for a name."""
    return f"Hello, {name}"
FILE
cat > src/index.ts << 'FILE'
export const greet = (name: string): string => `Hello, ${name}`;
FILE
cat > src/index.test.ts << 'FILE'
import { expect, test } from "bun:test";

import { greet } from "./index";

test("greets by name", () => {
  expect(greet("kit")).toBe("Hello, kit");
});
FILE
cat > src/app.css << 'FILE'
.app {
  display: grid;
}
FILE

# The steps of README.md for a new project.
mise lock
mise install
mise x -- uv lock
mise x -- bun install
git config user.name kit
git config user.email kit@localhost
git add -A
git commit --quiet -m "chore: create the project from kit"
git init --quiet --bare "${work}/origin.git"
git remote add origin "${work}/origin.git"
git push --quiet origin HEAD
mise run -c lint
# The fixers have flags of their own; a new project has nothing to fix.
mise run fmt
git diff --exit-code

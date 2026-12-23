#!/usr/bin/env bash
#MISE description="Fix the hashes of the managed files with sha256sum"
#MISE wait_for=["fmt:*"]

# A task of kit only: writes the hash of each managed file in template/ to the
# manifest. Files with an answer in them have no hash there: rendered() does it.
set -euo pipefail

manifest=template/.config/mise/managed.sha256.jinja
if command -v sha256sum > /dev/null; then sum=(sha256sum); else sum=(shasum -a 256); fi
work=$(mktemp -d)
trap 'rm -rf "${work}"' EXIT

while IFS= read -r line; do
  path=${line:66}
  if [[ ${line} =~ ^[0-9a-f]{64}\ \  && -f template/${path} ]]; then
    hash=$("${sum[@]}" < "template/${path}")
    line="${hash%% *}  ${path}"
  fi
  printf '%s\n' "${line}"
done < "${manifest}" > "${work}/manifest"

# cat keeps the mode of the file and writes only a change.
cmp -s "${work}/manifest" "${manifest}" || cat "${work}/manifest" > "${manifest}"

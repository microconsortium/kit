#!/usr/bin/env bun
//MISE description="Lint managed files offline against manifest hashes"
//MISE tags=["offline"]

// Managed by kit: change it there.
// Verify managed files offline against managed.mjs.

import { join } from "node:path";

const project = process.cwd();
const { MANAGED } = await import(join(project, ".config/mise/managed.mjs"));

const OPTIONAL_MANAGED = new Set([
  "LICENSE",
  "adrs.toml",
  ".config/mise/conf.d/adrs.toml",
  ".config/mise/conf.d/github.toml",
  ".config/mise/conf.d/gitlab.toml",
  ".config/mise/conf.d/meta.toml",
  ".github/pull_request_template.md",
  ".gitlab/merge_request_templates/Default.md",
  ".config/mise/tasks/repos/claude-excludes.mjs",
  "repos/.gitignore",
]);

async function sha256(path) {
  const bytes = await Bun.file(path).bytes();
  return new Bun.CryptoHasher("sha256").update(bytes).digest("hex");
}

try {
  let failed = false;

  for (const [path, expected] of Object.entries(MANAGED)) {
    if (!expected) {
      continue;
    }

    const file = Bun.file(join(project, path));
    const exists = await file.exists();
    if (!exists && OPTIONAL_MANAGED.has(path)) {
      continue;
    }
    if (!exists) {
      console.error(`lint:managed: missing managed file ${path}; restore via copier update`);
      failed = true;
      continue;
    }

    const actual = await sha256(join(project, path));
    const allowed = Array.isArray(expected) ? expected : [expected];
    if (!allowed.includes(actual)) {
      console.error(
        `lint:managed: ${path} was modified; managed files are owned by kit (change it there or run copier update)`,
      );
      failed = true;
    }
  }

  if (failed) {
    process.exitCode = 1;
  }
} catch (error) {
  console.error(`lint:managed: ${error.message}`);
  process.exitCode = 1;
}

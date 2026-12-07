#!/usr/bin/env bun
//MISE description="Exclude root CLAUDE.md and AGENTS.md from cloned repos"
//MISE hide=true

// Managed by tpl-generic: change it there.
// Keep CLAUDE.md and AGENTS.md of this meta-repository out of Claude Code in
// its clones. Claude Code loads them from every parent folder.

import { existsSync, realpathSync } from "node:fs";
import { mkdir, readdir } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";

const root = realpathSync(process.cwd());
const SETTINGS = ".claude/settings.local.json";
const EXCLUDES = ["CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"].map((name) => join(root, name));

function git(clone, ...args) {
  return Bun.spawnSync(["git", "-C", clone, ...args], { stdout: "pipe", stderr: "pipe" });
}

try {
  let failed = false;
  const repos = join(root, "repos");
  const entries = existsSync(repos) ? await readdir(repos, { withFileTypes: true }) : [];

  for (const entry of entries) {
    const clone = join(repos, entry.name);
    if (!entry.isDirectory() || !existsSync(join(clone, ".git"))) {
      continue;
    }
    if (git(clone, "ls-files", "--error-unmatch", "--", SETTINGS).exitCode === 0) {
      console.error(`repos:sync: ${entry.name} tracks ${SETTINGS}; skipped`);
      continue;
    }

    const path = join(clone, SETTINGS);
    const file = Bun.file(path);
    let settings = {};
    if (await file.exists()) {
      try {
        settings = JSON.parse(await file.text());
      } catch {
        console.error(`repos:sync: ${entry.name}/${SETTINGS} is not valid JSON; skipped`);
        failed = true;
        continue;
      }
    }

    const current = Array.isArray(settings.claudeMdExcludes) ? settings.claudeMdExcludes : [];
    const missing = EXCLUDES.filter((exclude) => !current.includes(exclude));
    if (missing.length > 0) {
      settings.claudeMdExcludes = [...current, ...missing];
      await mkdir(dirname(path), { recursive: true });
      await Bun.write(path, `${JSON.stringify(settings, null, 2)}\n`);
    }

    // An untracked settings file would make the clone dirty for repos:status.
    if (git(clone, "check-ignore", "-q", "--", SETTINGS).exitCode !== 0) {
      const exclude = git(clone, "rev-parse", "--git-path", "info/exclude").stdout.toString().trim();
      const excludePath = resolve(clone, exclude);
      const text = existsSync(excludePath) ? await Bun.file(excludePath).text() : "";
      const separator = text === "" || text.endsWith("\n") ? "" : "\n";
      await mkdir(dirname(excludePath), { recursive: true });
      await Bun.write(excludePath, `${text}${separator}/${SETTINGS}\n`);
    }
  }

  if (failed) {
    process.exitCode = 1;
  }
} catch (error) {
  console.error(`repos:sync: ${error.message}`);
  process.exitCode = 1;
}

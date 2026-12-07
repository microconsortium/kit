#!/usr/bin/env bun
//MISE description="Lint the tasks and config keys of mise with mise"
//MISE tags=["offline"]

// Managed by tpl-generic: change it there.
// Lint the tasks and config keys of mise.

import { isAbsolute, relative } from "node:path";

const project = process.cwd();

// mise prints JSON on stdout, also when it exits 1 for the errors it reports.
function mise(args) {
  const run = Bun.spawnSync(["mise", ...args], { stdout: "pipe", stderr: "pipe" });
  const out = run.stdout.toString();
  try {
    return JSON.parse(out);
  } catch {
    throw new Error(`mise ${args.join(" ")}: ${run.stderr.toString().trim() || out.trim()}`);
  }
}

// Files of this repository: not the global config and not git-ignored ones,
// such as mise.local.toml.
function ours(paths) {
  const inside = paths.filter((path) => {
    const rel = relative(project, path);
    return rel !== "" && !rel.startsWith("..") && !isAbsolute(rel);
  });
  const run = Bun.spawnSync(["git", "check-ignore", "--stdin"], {
    stdin: Buffer.from(inside.join("\n")),
    stdout: "pipe",
  });
  const ignored = new Set(run.stdout.toString().split("\n"));
  return new Set(inside.filter((path) => !ignored.has(path)));
}

try {
  let failed = false;

  const tasks = mise(["tasks", "ls", "--hidden", "--json"]);
  const sources = ours([...new Set(tasks.map((task) => task.source))]);
  const names = tasks.filter((task) => !task.global && sources.has(task.source)).map((task) => task.name);
  if (names.length > 0) {
    // Warnings fail too, as in every lint task.
    for (const issue of mise(["tasks", "validate", "--json", ...names]).issues) {
      const details = issue.details ? `: ${issue.details}` : "";
      console.error(`lint:mise: task ${issue.task}: ${issue.message} [${issue.category}]${details}`);
      failed = true;
    }
  }

  const configs = ours(mise(["config", "ls", "--json"]).map((config) => config.path));
  for (const path of configs) {
    for (const key of mise(["config", "explain", "--json", "--file", path])) {
      if (key.known && !key.deprecated) {
        continue;
      }
      const where = `${relative(project, path)}:${key.line}`;
      const hint = key.suggestion ? `; did you mean ${key.suggestion}?` : "";
      const what = key.known ? "is deprecated" : "is not a key mise reads";
      console.error(`lint:mise: ${where}: ${key.key} ${what}${hint}`);
      failed = true;
    }
  }

  if (failed) {
    process.exitCode = 1;
  }
} catch (error) {
  console.error(`lint:mise: ${error.message}`);
  process.exitCode = 1;
}

#!/usr/bin/env bun
//MISE description="Lint skills: each one declared in [skills] of .mise.toml"
//MISE tags=["offline"]

// Managed by tpl-generic: change it there.
// Lint the skills: every own skill has its entry in [skills] of .mise.toml.

import { isAbsolute, normalize, relative } from "node:path";

const project = process.cwd();
const DIR = ".agents/skills";
const CONFIG = ".mise.toml";

function run(args) {
  const done = Bun.spawnSync(args, { stdout: "pipe", stderr: "pipe" });
  if (!done.success) {
    throw new Error(`${args.join(" ")}: ${done.stderr.toString().trim()}`);
  }
  return done.stdout.toString();
}

// The mise configs of this repository: not the global config and not
// git-ignored ones, such as mise.local.toml.
function configs() {
  const paths = JSON.parse(run(["mise", "config", "ls", "--json"])).map((config) => config.path);
  const inside = paths
    .map((path) => relative(project, path))
    .filter((rel) => rel !== "" && !rel.startsWith("..") && !isAbsolute(rel));
  const check = Bun.spawnSync(["git", "check-ignore", "--stdin"], {
    stdin: Buffer.from(inside.join("\n")),
    stdout: "pipe",
  });
  const ignored = new Set(check.stdout.toString().split("\n"));
  return inside.filter((rel) => !ignored.has(rel));
}

async function skillsOf(rel) {
  const file = Bun.file(rel);
  return (await file.exists()) ? (Bun.TOML.parse(await file.text()).skills ?? {}) : {};
}

function sourceOf(entry) {
  return typeof entry === "string" ? entry : (entry?.source ?? "");
}

function entryFor(name) {
  const key = /^[A-Za-z0-9_-]+$/u.test(name) ? name : JSON.stringify(name);
  return `[skills.${key}]\nsource = "path:${DIR}/${name}"`;
}

try {
  let failed = false;
  const fail = (message) => {
    console.error(`lint:skills: ${message}`);
    failed = true;
  };

  // The own skills: a tracked SKILL.md one level below .agents/skills.
  const own = new Set(
    run(["git", "ls-files", "-z", "--", `:(glob)${DIR}/*/SKILL.md`])
      .split("\0")
      .filter(Boolean)
      .map((path) => path.split("/")[2]),
  );

  for (const rel of configs()) {
    if (rel !== CONFIG && Object.keys(await skillsOf(rel)).length > 0) {
      fail(`${rel}: [skills] belongs to ${CONFIG}`);
    }
  }

  const declared = await skillsOf(CONFIG);
  for (const [name, entry] of Object.entries(declared)) {
    const source = sourceOf(entry);
    if (!source.startsWith("path:")) {
      continue;
    }
    const want = `${DIR}/${name}`;
    if (normalize(source.slice("path:".length)) !== want) {
      fail(`${CONFIG}: skill ${name}: an own skill lives in ${want}; use source = "path:${want}"`);
    } else if (!own.has(name)) {
      fail(`${CONFIG}: skill ${name}: ${want}/SKILL.md is not in git`);
    }
  }

  for (const name of own) {
    const source = sourceOf(declared[name]);
    if (source === "") {
      fail(`${DIR}/${name}: no entry in [skills] of ${CONFIG}; add:\n\n${entryFor(name)}\n`);
    } else if (!source.startsWith("path:")) {
      fail(`${DIR}/${name}: ${CONFIG} declares ${name} from ${source}; rename the own skill`);
    }
  }

  if (failed) {
    process.exitCode = 1;
  }
} catch (error) {
  console.error(`lint:skills: ${error.message}`);
  process.exitCode = 1;
}

#!/usr/bin/env bun
//MISE description="Lint the managed hashes of template/ with Copier"
//MISE tags=["offline"]
//MISE sources=["copier.yml", "template/**"]
//MISE outputs=[]
//MISE cache={ enabled = true }

// A task of kit only: the managed.mjs of template/ must match its renders.
// The working tree renders once per value of every choice and bool question.

import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

const root = process.cwd();
const manifest = "template/.config/mise/managed.mjs";
const { MANAGED } = await import(join(root, manifest));
const config = Bun.YAML.parse(await Bun.file(join(root, "copier.yml")).text());

// The answers a question can take, or none for free input.
function values(question) {
  if (question?.type === "bool") {
    return [false, true];
  }
  const choices = question?.choices;
  if (Array.isArray(choices)) {
    return choices;
  }
  if (choices && typeof choices === "object") {
    return Object.values(choices).map((choice) => choice?.value ?? choice);
  }
  return [];
}

const options = Object.entries(config)
  .filter(([name]) => !name.startsWith("_"))
  .map(([name, question]) => [name, values(question)])
  .filter(([, list]) => list.length > 0);
const count = Math.max(1, ...options.map(([, list]) => list.length));

function describe(answers) {
  return Object.entries(answers)
    .map(([name, value]) => `${name}=${value}`)
    .join(" ");
}

async function sha256(path) {
  const bytes = await Bun.file(path).bytes();
  return new Bun.CryptoHasher("sha256").update(bytes).digest("hex");
}

const temporary = await mkdtemp(join(tmpdir(), "kit-manifest-"));

try {
  const renders = [];
  for (let index = 0; index < count; index += 1) {
    const answers = Object.fromEntries(options.map(([name, list]) => [name, list[index % list.length]]));
    const data = Object.entries(answers).flatMap(([name, value]) => ["--data", `${name}=${value}`]);
    const dir = join(temporary, String(index));
    // --vcs-ref HEAD takes uncommitted changes too; Copier warns about them.
    const copier = Bun.spawnSync(
      [
        "mise",
        "x",
        "--",
        "copier",
        "copy",
        "--quiet",
        "--defaults",
        "--skip-tasks",
        "--vcs-ref",
        "HEAD",
        ...data,
        root,
        dir,
      ],
      { cwd: root, stdout: "pipe", stderr: "pipe" },
    );
    if (copier.exitCode !== 0) {
      process.stderr.write(copier.stderr);
      throw new Error(`copier copy failed with ${describe(answers)}`);
    }
    renders.push({ answers, dir });
  }

  let failed = false;
  for (const [path, expected] of Object.entries(MANAGED)) {
    const allowed = expected === null ? null : [expected].flat();
    const rendered = new Map();
    for (const { answers, dir } of renders) {
      const file = join(dir, path);
      if (await Bun.file(file).exists()) {
        rendered.set(allowed ? await sha256(file) : "", answers);
      }
    }

    if (rendered.size === 0) {
      console.error(`lint:manifest: ${path} is listed, but no render has it`);
      failed = true;
      continue;
    }
    if (!allowed) {
      continue;
    }
    for (const [hash, answers] of rendered) {
      if (!allowed.includes(hash)) {
        console.error(`lint:manifest: ${path} renders as ${hash} with ${describe(answers)}, which is not listed`);
        failed = true;
      }
    }
    for (const hash of allowed) {
      if (!rendered.has(hash)) {
        console.error(`lint:manifest: ${path} has the stale hash ${hash}: no render matches it`);
        failed = true;
      }
    }
  }

  if (failed) {
    console.error(`lint:manifest: update the hashes in ${manifest}`);
    process.exitCode = 1;
  }
} catch (error) {
  console.error(`lint:manifest: ${error.message}`);
  process.exitCode = 1;
} finally {
  await rm(temporary, { recursive: true, force: true });
}

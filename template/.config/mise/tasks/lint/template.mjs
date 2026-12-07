#!/usr/bin/env bun
//MISE description="Lint managed files with Copier"
//MISE timeout="5m"

// Managed by tpl-generic: change it there. Check managed files with Copier.

import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

const project = process.cwd();
const { MANAGED } = await import(join(project, ".config/mise/managed.mjs"));
const answersPath = join(project, ".copier-answers.yml");
const temporary = await mkdtemp(join(tmpdir(), "tpl-generic-"));

try {
  const answers = Bun.YAML.parse(await Bun.file(answersPath).text());
  if (typeof answers?._src_path !== "string" || typeof answers?._commit !== "string") {
    throw new Error(".copier-answers.yml has no _src_path or _commit");
  }

  const rendered = join(temporary, "project");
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
      answers._commit,
      "--data-file",
      answersPath,
      answers._src_path,
      rendered,
    ],
    { cwd: project, stdout: "inherit", stderr: "inherit" },
  );
  if (copier.exitCode !== 0) {
    throw new Error(`copier copy failed with exit code ${copier.exitCode}`);
  }

  const managed = Object.keys(MANAGED).sort((a, b) => a.localeCompare(b));
  let different = false;

  for (const path of managed) {
    const expected = join(rendered, path);
    const actual = join(project, path);
    const expectedExists = await Bun.file(expected).exists();
    const actualExists = await Bun.file(actual).exists();
    if (!(expectedExists || actualExists)) {
      continue;
    }
    const diff = Bun.spawnSync(
      [
        "diff",
        "-u",
        "--label",
        `template/${path}`,
        "--label",
        `project/${path}`,
        expectedExists ? expected : "/dev/null",
        actualExists ? actual : "/dev/null",
      ],
      { cwd: project, stdout: "inherit", stderr: "inherit" },
    );
    if (diff.exitCode === 1) {
      different = true;
    } else if (diff.exitCode !== 0) {
      throw new Error(`diff failed for ${path} with exit code ${diff.exitCode}`);
    }
  }

  if (different) {
    console.error("lint:template: managed files differ; change them in tpl-generic or update this project");
    process.exitCode = 1;
  }
} catch (error) {
  console.error(`lint:template: ${error.message}`);
  process.exitCode = 1;
} finally {
  await rm(temporary, { recursive: true, force: true });
}

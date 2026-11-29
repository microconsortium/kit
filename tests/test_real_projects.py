from pathlib import Path

import pytest
import yaml

from conftest import GIT_ENV, ROOT, copy_template, run

PROJECTS = [line for line in (ROOT / "tests/data/real-projects.txt").read_text(encoding="utf-8").splitlines() if line]
SELF = "git@gitlab.com:microconsortium/templates/tpl-generic.git"


@pytest.mark.parametrize("url", PROJECTS)
def test_real_project_update(tmp_path: Path, url: str):
    """A real project updates from main to this template without rejected hunks."""
    project = tmp_path / "project"
    if url == SELF:
        copy_template(project)
    else:
        run("git", "clone", "--quiet", "--branch", "main", url, str(project))
    answers = project / ".copier-answers.yml"
    previous = yaml.safe_load(answers.read_text(encoding="utf-8"))["_commit"]

    template = copy_template(tmp_path / "template", tag="v0.7.0")
    if previous != "v0.7.0":
        run("git", "fetch", "-q", str(ROOT), f"refs/tags/{previous}:refs/tags/{previous}", cwd=template)
    lines = answers.read_text(encoding="utf-8").splitlines()
    lines = [f"_src_path: {template}" if line.startswith("_src_path:") else line for line in lines]
    answers.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    run("git", "add", ".copier-answers.yml", cwd=project)
    run("git", "commit", "-qm", "test the local template", cwd=project)

    run(
        "copier", "update", "--trust", "--defaults", "--conflict", "rej", "--vcs-ref", "HEAD",
        cwd=project, env=GIT_ENV,
    )
    rejected = sorted(str(path.relative_to(project)) for path in project.rglob("*.rej"))
    assert not rejected, f"rejected hunks in {url}: {rejected}"
    trust = {"MISE_TRUSTED_CONFIG_PATHS": str(project)}
    run("mise", "tasks", "validate", cwd=project, env=trust)
    run("lefthook", "validate", cwd=project)

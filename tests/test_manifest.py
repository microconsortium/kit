import re
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

from conftest import GIT_ENV, ROOT, copy_template, git_commit_all, last_tag, lock_like_root, render_project, run

MANIFEST = ROOT / "template" / ".template-manifest.toml"
CLASSES = {"managed", "reference", "composite", "seed", "migrated"}
SERVICE_FILES = {Path(".copier-answers.yml")}


def _paths() -> dict[str, str]:
    return tomllib.loads(MANIFEST.read_text(encoding="utf-8"))["paths"]


def _matches(project: Path, pattern: str) -> set[Path]:
    return {p.relative_to(project) for p in project.glob(pattern) if p.is_file()}


def test_manifest_complete(tmp_path: Path):
    """Every rendered path has exactly one manifest class, and every manifest path matches a file."""
    project = render_project(tmp_path / "project", sample="adr")
    paths = _paths()
    assert set(paths.values()) <= CLASSES
    matches = {pattern: _matches(project, pattern) for pattern in paths}
    assert all(matches.values()), f"manifest paths without files: {[p for p, m in matches.items() if not m]}"

    owners = {}
    for pattern, matched in matches.items():
        for path in matched:
            owners.setdefault(path, []).append(pattern)
    assert not {p: pats for p, pats in owners.items() if len(pats) != 1}, "a path matches more than one class"
    rendered = {p.relative_to(project) for p in project.rglob("*") if p.is_file()}
    assert set(owners) == rendered - SERVICE_FILES


def test_template_files_outside_manifest():
    """Files that belong only to the template do not match a project manifest path."""
    own = {
        Path(path)
        for path in (
            "copier.yml", "pyproject.toml", "uv.lock", ".cliff.toml", ".gitlab-ci.yml",
        )
    }
    for directory in ("copier", "template", "tests"):
        own.update(path.relative_to(ROOT) for path in (ROOT / directory).rglob("*") if path.is_file())
    project_paths = {path for pattern in _paths() for path in _matches(ROOT, pattern)}
    collisions = own & project_paths
    assert not collisions, f"template-only files in the project manifest: {sorted(collisions)}"


def test_update_exclusions_match_manifest():
    """The update exclusions are exactly the seed and migrated paths of the manifest."""
    config = yaml.safe_load((ROOT / "copier.yml").read_text(encoding="utf-8"))
    update = re.compile(r"\{% if _copier_operation == 'update' %}/(.*)\{% endif %}")
    excluded = {match[1] for entry in config["_exclude"] if (match := update.fullmatch(entry))}
    project_owned = {pattern for pattern, kind in _paths().items() if kind in {"seed", "migrated"}}
    assert excluded == project_owned


def test_seed_untouched(tmp_path: Path):
    """An update keeps every edited seed file of a project of the previous tag."""
    previous = last_tag()
    if not previous:
        pytest.skip("no previous tag")
    project = render_project(tmp_path / "project", previous, sample="adr")
    seeds = sorted({
        path
        for pattern, kind in _paths().items() if kind == "seed"
        for path in _matches(project, pattern)
    })
    assert seeds
    edited = {}
    for path in seeds:
        file = project / path
        with file.open("a", encoding="utf-8") as stream:
            stream.write("\nA note of the project.\n")
        edited[path] = file.read_bytes()

    git_commit_all(project, f"from tpl-generic {previous}")
    run("copier", "update", "--quiet", "--defaults", "--trust", "--vcs-ref", "HEAD", cwd=project)
    for path, content in edited.items():
        assert (project / path).read_bytes() == content, f"seed file changed: {path}"


def test_managed_lint(tmp_path: Path):
    """lint:template accepts managed files of the template and shows a diff for a project edit."""
    template = copy_template(tmp_path / "template")
    project = render_project(tmp_path / "project", src=template)
    lock_like_root(project)
    trust = {"MISE_TRUSTED_CONFIG_PATHS": str(project)}
    run("mise", "run", "lint:template", cwd=project, env=trust)

    with (project / ".editorconfig").open("a", encoding="utf-8") as stream:
        stream.write("\n# A project edit.\n")
    result = subprocess.run(
        ["mise", "run", "lint:template"], cwd=project, env={**GIT_ENV, **trust},
        text=True, capture_output=True,
    )
    assert result.returncode != 0, result.stdout + result.stderr
    assert "--- template/.editorconfig" in result.stdout
    assert "+++ project/.editorconfig" in result.stdout
    assert "+# A project edit." in result.stdout

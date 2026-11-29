import json
import os
import re
import subprocess
import tomllib
from pathlib import Path

import pytest

from conftest import GIT_ENV, ROOT, copy_template, git_commit_all, lock_like_root, release, render_project, run

# Seed files of a project: an update never changes them; the same list as in copier.yml.
SEEDS = ["DEVELOPMENT.md"]


def _no_leftovers(project: Path) -> None:
    """No .rej files and no conflict markers in a project."""
    files = [p for p in project.rglob("*") if p.is_file() and ".git" not in p.parts]
    assert not [p for p in files if p.suffix == ".rej"], ".rej files after the update"
    conflicts = [p for p in files if "<<<<<<<" in p.read_text(encoding="utf-8", errors="ignore")]
    assert not conflicts, f"conflict markers after the update: {conflicts}"


def test_template_generates_project(tmp_path: Path, sample: str):
    """The template generates a project without .jinja files and template blocks left."""
    project = render_project(tmp_path / "project", sample=sample)
    assert (project / ".copier-answers.yml").is_file()
    files = [p for p in project.rglob("*") if p.is_file()]
    assert not [p for p in files if p.suffix == ".jinja"], ".jinja files left in the project"
    leftovers = [p for p in files if re.search(r"\{%|\{\{ *[a-z_]+ *\}\}", p.read_text(encoding="utf-8"))]
    assert not leftovers, f"template blocks not rendered: {leftovers}"


# Answer of the project and the first line of LICENSE, or None.
LICENSES = [
    (None, "Apache License"),
    ("Apache-2.0", "Apache License"),
    ("MIT", "MIT License"),
    ("none", None),
]


@pytest.mark.parametrize(("license_answer", "first_line"), LICENSES)
def test_project_license(tmp_path: Path, license_answer: str | None, first_line: str | None):
    """A project picks its license, Apache-2.0 by default; none leaves out LICENSE."""
    data = [f"license={license_answer}"] if license_answer else []
    project = render_project(tmp_path / "project", "HEAD", *data)
    answers = (project / ".copier-answers.yml").read_text(encoding="utf-8")
    assert f"\nlicense: {license_answer or 'Apache-2.0'}\n" in answers, answers
    license_file = project / "LICENSE"
    if first_line is None:
        assert not license_file.exists(), "LICENSE in a project without a license"
        return
    text = license_file.read_text(encoding="utf-8")
    assert text.strip().splitlines()[0].strip() == first_line, text[:200]
    assert "{%" not in text, text[:200]
    if first_line == "MIT License":
        assert "\nCopyright (c) microconsortium\n" in text, text[:200]


def test_project_license_update(tmp_path: Path):
    """A project keeps its LICENSE through updates and drops it when it switches to none."""
    template = copy_template(tmp_path / "template")
    project = tmp_path / "project"
    run("copier", "copy", "--quiet", "--defaults", "--data", "license=MIT", str(template), str(project))
    git_commit_all(project, "init")
    release(template, "v0.0.2")
    run("copier", "update", "--quiet", "--defaults", cwd=project)
    assert (project / "LICENSE").read_text(encoding="utf-8").startswith("MIT License\n")
    assert "\nlicense: MIT\n" in (project / ".copier-answers.yml").read_text(encoding="utf-8")
    run("git", "add", "-A", cwd=project)
    run("git", "commit", "-qm", "update", cwd=project)
    run("copier", "update", "--quiet", "--defaults", "--data", "license=none", cwd=project)
    assert not (project / "LICENSE").exists(), "LICENSE left after license=none"


# The end of the project AGENTS.md and CONTRIBUTING.md: below it, the project writes.
PROJECT_PART = "\n## Project\n\n<!-- Below is the project's own part: template updates never change it. -->\n"
# The files of the adr question and the section of AGENTS.md that points to them.
ADR_FILES = ["docs/adr/0000-template.md", "docs/adr/AGENTS.md", "docs/adr/README.md"]
DECISIONS = (
    "\n\n## Decisions\n\nWhen to propose an ADR and how to write one:\n"
    "[docs/adr/AGENTS.md](docs/adr/AGENTS.md).\n"
)


def _adr_files(project: Path) -> list[str]:
    """The files of a project under docs/adr/."""
    adr = project / "docs" / "adr"
    return sorted(str(p.relative_to(project)) for p in adr.rglob("*") if p.is_file()) if adr.is_dir() else []


@pytest.mark.parametrize("adr", [None, "false", "true"])
def test_adr_option(tmp_path: Path, adr: str | None):
    """A project gets docs/adr/ and the Decisions section above the project part only with adr=true."""
    data = [f"adr={adr}"] if adr else []
    project = render_project(tmp_path / "project", "HEAD", *data)
    agents = (project / "AGENTS.md").read_text(encoding="utf-8")
    assert agents.endswith(".\n" + PROJECT_PART) and "{%" not in agents, agents[-300:]
    assert f"\nadr: {adr or 'false'}\n" in (project / ".copier-answers.yml").read_text(encoding="utf-8")
    if adr != "true":
        assert not _adr_files(project), "docs/adr/ without adr=true"
        assert "## Decisions" not in agents, agents[-300:]
        return
    assert _adr_files(project) == ADR_FILES
    for name in ADR_FILES:
        assert (project / name).read_bytes() == (ROOT / "template" / name).read_bytes(), name
    assert agents.endswith(DECISIONS + PROJECT_PART), agents[-300:]
    run("rumdl", "check", "--deny-config-warnings", "--no-cache", "AGENTS.md", cwd=project)


def test_adr_toggle(tmp_path: Path):
    """An update with adr=true adds docs/adr/; one with adr=false removes the files of the template,
    edited ones too, and keeps the ADRs of the project."""
    template = copy_template(tmp_path / "template")
    project = tmp_path / "project"
    run("copier", "copy", "--quiet", "--defaults", str(template), str(project))
    git_commit_all(project, "init")
    release(template, "v0.0.2")
    run("copier", "update", "--quiet", "--defaults", "--data", "adr=true", cwd=project)
    _no_leftovers(project)
    assert _adr_files(project) == ADR_FILES
    assert (project / "AGENTS.md").read_text(encoding="utf-8").endswith(DECISIONS + PROJECT_PART)

    with (project / "docs" / "adr" / "README.md").open("a", encoding="utf-8") as f:
        f.write("\nA note of the project.\n")
    (project / "docs" / "adr" / "0001-own.md").write_text("# 0001. A decision of the project\n", encoding="utf-8")
    run("git", "add", "-A", cwd=project)
    run("git", "commit", "-qm", "adr", cwd=project)
    release(template, "v0.0.3")
    run("copier", "update", "--quiet", "--defaults", "--data", "adr=false", cwd=project)
    _no_leftovers(project)
    assert _adr_files(project) == ["docs/adr/0001-own.md"]
    assert "## Decisions" not in (project / "AGENTS.md").read_text(encoding="utf-8")


def _replace(path: Path, old: str, new: str) -> None:
    """Replace the one occurrence of old in a file."""
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"{path}: {old!r}"
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_project_parts_update(tmp_path: Path):
    """A project keeps its parts of AGENTS.md, CONTRIBUTING.md and DEVELOPMENT.md through an update
    that changes the template text right above them."""
    template = copy_template(tmp_path / "template")
    project = tmp_path / "project"
    run("copier", "copy", "--quiet", "--defaults", str(template), str(project))
    own = {name: "\nA rule of the project.\n" for name in ("AGENTS.md", "CONTRIBUTING.md", "DEVELOPMENT.md")}
    for name, text in own.items():
        with (project / name).open("a", encoding="utf-8") as f:
            f.write(text)
    development = (project / "DEVELOPMENT.md").read_text(encoding="utf-8")
    git_commit_all(project, "init")

    _replace(template / "template" / "AGENTS.md.jinja", "by hand.\n{%- if adr", "by hand. A new rule.\n{%- if adr")
    _replace(template / "template" / "CONTRIBUTING.md.jinja", "belongs to the project.\n", "belongs to the project. A new rule.\n")
    _replace(template / "template" / "DEVELOPMENT.md", "# Development\n", "# Development notes\n")
    release(template, "v0.0.2", "change the text next to the project parts")
    run("copier", "update", "--quiet", "--defaults", cwd=project)

    _no_leftovers(project)
    for name in ("AGENTS.md", "CONTRIBUTING.md"):
        text = (project / name).read_text(encoding="utf-8")
        assert "A new rule." in text and text.endswith(PROJECT_PART + own[name]), f"{name}: {text[-300:]}"
    assert (project / "DEVELOPMENT.md").read_text(encoding="utf-8") == development


def _last_tag() -> str | None:
    """The last tag before HEAD, or None."""
    res = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0", "HEAD^"],
        cwd=ROOT, text=True, capture_output=True,
    )
    return res.stdout.strip() or None


def test_project_update(tmp_path: Path, sample: str):
    """A project of the last tag updates to HEAD without conflicts and keeps its seed files."""
    prev = _last_tag()
    if not prev:
        pytest.skip("no previous tag")
    project = render_project(tmp_path / "project", prev, sample=sample)
    for name in SEEDS:
        if (project / name).is_file():
            with (project / name).open("a", encoding="utf-8") as f:
                f.write("\nA note of the project.\n")
    seeds = {p: (project / p).read_text(encoding="utf-8") for p in SEEDS if (project / p).is_file()}
    git_commit_all(project, f"from tpl-generic {prev}")
    run("copier", "update", "--quiet", "--defaults", "--vcs-ref", "HEAD", cwd=project)
    _no_leftovers(project)
    for p, text in seeds.items():
        assert (project / p).read_text(encoding="utf-8") == text, f"seed file changed: {p}"
    assert (project / "AGENTS.md").read_text(encoding="utf-8").endswith(PROJECT_PART)


def test_markdown_lint(tmp_path: Path, sample: str):
    """Rendered Markdown passes the shipped rules, templated files included."""
    project = render_project(tmp_path / "project", sample=sample)
    assert (project / ".rumdl.toml").is_file()
    run("rumdl", "check", "--deny-config-warnings", "--no-cache", ".", cwd=project)


YAML_CONFIGS = [".yamllint.yml", ".yamlfmt.yml"]


def test_yaml_lint(tmp_path: Path, sample: str):
    """Rendered YAML passes the shipped rules, templated files included."""
    project = render_project(tmp_path / "project", sample=sample)
    for name in YAML_CONFIGS:
        assert (project / name).is_file() and not (project / name).is_symlink(), name
    run("yamlfmt", "-lint", cwd=project)
    run("yamllint", "--strict", ".", cwd=project)


def _mise_pin(tool: str) -> str:
    return tomllib.loads((ROOT / ".mise.toml").read_text(encoding="utf-8"))["tools"][tool]


def _uv_pin(package: str) -> str:
    dev = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["dependency-groups"]["dev"]
    return next(d.split("==", 1)[1] for d in dev if d.startswith(f"{package}=="))


PINS = {
    "rumdl": lambda: _mise_pin("aqua:rvben/rumdl"),
    "yamlfmt": lambda: _mise_pin("aqua:google/yamlfmt"),
    "yamllint": lambda: _uv_pin("yamllint"),
    "copier": lambda: _uv_pin("copier"),
}


@pytest.mark.parametrize("tool", sorted(PINS))
def test_tool_versions_pinned(tool: str):
    """Every `tool@X.Y.Z` in the repository matches the pin."""
    pinned = PINS[tool]()
    pin = re.compile(rf"\b{tool}@(\d+\.\d+\.\d+)")
    files = run("git", "ls-files", cwd=ROOT).splitlines()
    stale = sorted(
        f"{f}: {tool}@{v}"
        for f in files
        if (ROOT / f).is_file()
        for v in pin.findall((ROOT / f).read_text(encoding="utf-8", errors="ignore"))
        if v != pinned
    )
    assert not stale, f"{tool} is {pinned}: {stale}"


def _tool_lines(path: Path) -> dict[str, str]:
    """The lines of the [tools] table of a .mise.toml by tool, comments included."""
    table = path.read_text(encoding="utf-8").split("\n[tools]\n", 1)[1].split("\n\n", 1)[0]
    return {line.split("=", 1)[0].strip().strip('"'): line for line in table.splitlines()}


def test_generated_tools_match_root():
    """template/.mise.toml pins the tools of the root with the same lines, comments included."""
    path = "template/.mise.toml"
    root = _tool_lines(ROOT / ".mise.toml")
    stale = sorted(line for tool, line in _tool_lines(ROOT / path).items() if line != root.get(tool))
    assert not stale, f"{path} differs from .mise.toml: {stale}"
    generated = tomllib.loads((ROOT / path).read_text(encoding="utf-8"))
    assert generated["min_version"] == tomllib.loads((ROOT / ".mise.toml").read_text(encoding="utf-8"))["min_version"]


def test_generated_tooling(tmp_path: Path, sample: str):
    """Generated mise tasks and git hooks are valid."""
    project = render_project(tmp_path / "project", sample=sample)
    lock_like_root(project)
    trust = {"MISE_TRUSTED_CONFIG_PATHS": str(project)}
    run("mise", "tasks", "validate", cwd=project, env=trust)
    run("mise", "lock", "--check", cwd=project, env=trust)
    run("lefthook", "validate", cwd=project)


def test_generated_packages_match_root():
    """template/package.json pins the versions of the root."""
    root = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["devDependencies"]
    generated = json.loads((ROOT / "template" / "package.json").read_text(encoding="utf-8"))["devDependencies"]
    stale = sorted(f"{p}: {v}, here {root.get(p)}" for p, v in generated.items() if v != root.get(p))
    assert not stale, f"template/package.json differs from package.json: {stale}"


# Messages and whether commitlint accepts them.
COMMITS = {
    "feat(api): add the ban action": True,
    "Feat: Add the ban action.": False,
    "feat!: drop the old api": False,
    "feat!: drop the old api\n\nBREAKING CHANGE: the old api is gone": True,
    "fix: keep the token\n\nCo-Authored-By: someone <someone@example.com>": False,
}


def test_generated_commitlint(tmp_path: Path, sample: str):
    """Generated commitlint accepts and rejects messages by the commit rules."""
    project = render_project(tmp_path / "project", sample=sample)
    run("git", "init", "-q", cwd=project)  # commitlint needs a git root
    lock_like_root(project)
    message = tmp_path / "message"
    # Outside `mise run`, bun is a mise shim that reads the generated config.
    trust = {"MISE_TRUSTED_CONFIG_PATHS": str(project)}
    run("bun", "install", "--silent", cwd=project, env=trust)
    wrong = []
    for text, ok in COMMITS.items():
        message.write_text(text + "\n", encoding="utf-8")
        res = subprocess.run(
            ["bun", "--bun", "node_modules/.bin/commitlint", "--edit", str(message)],
            cwd=project, text=True, capture_output=True, env={**os.environ, **trust},
        )
        if (res.returncode == 0) != ok:
            wrong.append(text.splitlines()[0])
    assert not wrong, f"commitlint decided wrong on {wrong}"


def test_cliff_commit_types(tmp_path: Path):
    """git-cliff parses every type commitlint allows and fails on any other."""
    config = (ROOT / ".commitlintrc.mjs").read_text(encoding="utf-8")
    enum = re.search(r'"type-enum":.*?\[([^\[\]]*)\]\]', config, re.S)
    assert enum, "no type-enum in .commitlintrc.mjs"
    allowed = re.findall(r'"(\w+)"', enum.group(1))
    (tmp_path / "file").write_text("init\n", encoding="utf-8")
    git_commit_all(tmp_path, "feat: init", tag="v0.1.0")
    wrong = []
    for kind in [*allowed, "ci", "revert"]:
        run("git", "reset", "-q", "--hard", "v0.1.0", cwd=tmp_path)
        run("git", "commit", "-q", "--allow-empty", "--no-verify", "-m", f"{kind}: change it", cwd=tmp_path)
        res = subprocess.run(
            ["git-cliff", "--config", str(ROOT / ".cliff.toml"), "--offline", "--bumped-version"],
            cwd=tmp_path, env=GIT_ENV, text=True, capture_output=True,
        )
        if (res.returncode == 0) != (kind in allowed):
            wrong.append(f"{kind}: exit {res.returncode}")
    assert not wrong, f"git-cliff decided wrong on {wrong}"


def test_cliff_skips_merge_commits(tmp_path: Path):
    """git-cliff releases what a merge commit brings and leaves the merge out."""
    (tmp_path / "file").write_text("init\n", encoding="utf-8")
    git_commit_all(tmp_path, "feat: init", tag="v0.1.0")
    run("git", "switch", "-q", "-c", "topic", cwd=tmp_path)
    (tmp_path / "file").write_text("fixed\n", encoding="utf-8")
    run("git", "commit", "-q", "--no-verify", "-am", "fix: keep the file", cwd=tmp_path)
    run("git", "switch", "-q", "main", cwd=tmp_path)
    run("git", "merge", "-q", "--no-ff", "--no-verify", "-m", "Merge branch 'topic' into 'main'", "topic",
        cwd=tmp_path)
    cliff = ("git-cliff", "--config", str(ROOT / ".cliff.toml"), "--offline")
    assert run(*cliff, "--bumped-version", cwd=tmp_path).strip() == "v0.1.1"
    notes = run(*cliff, "--unreleased", "--strip", "all", cwd=tmp_path)
    assert "keep the file" in notes and "Merge branch" not in notes, notes


HOST_NAMES = re.compile(r"gitlab|github|bitbucket", re.I)
# Where the tools and the template come from, not the host of the project: the
# mise backend of agnix and the link to this template in the README.
SOURCES = re.compile(r'"github:agent-sh/agnix"|https://gitlab\.com/microconsortium/templates/tpl-generic\b')


def test_no_git_host_in_rendered_files(tmp_path: Path, sample: str):
    """Projects name no git host but the sources of agnix and of this template."""
    project = render_project(tmp_path / "project", sample=sample)
    hits = []
    for p in project.rglob("*"):
        rel = p.relative_to(project)
        # The answers file holds the path of this checkout; .vale.ini downloads
        # the Vale packages from their upstream.
        if not p.is_file() or p.name in (".copier-answers.yml", ".vale.ini"):
            continue
        text = SOURCES.sub("", p.read_text(encoding="utf-8", errors="ignore"))
        if HOST_NAMES.search(str(rel)) or HOST_NAMES.search(text):
            hits.append(str(rel))
    assert not hits, f"git host named in rendered files: {hits}"

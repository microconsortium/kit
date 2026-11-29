import subprocess
from pathlib import Path

from conftest import ROOT, git_commit_all, lock_like_root, render_project, run

RULES = ROOT / "template" / ".typos.toml.jinja"
FIXTURES = ROOT / "tests" / "testdata" / "typos"


def _typos(*args: str) -> subprocess.CompletedProcess:
    cmd = ["typos", "--isolated", "--config", str(RULES), "--format", "brief", *args]
    return subprocess.run(cmd, cwd=FIXTURES, text=True, capture_output=True)


def test_typos_baseline():
    """The rules hide hashes, mentions and escapes, but no typo next to them."""
    accepted = _typos("must-pass.md", "must-pass.py")
    assert accepted.returncode == 0, accepted.stdout
    flagged = _typos("must-flag.md")
    assert flagged.returncode == 2, flagged.stdout
    assert len(flagged.stdout.splitlines()) == 3, flagged.stdout


def test_generated_typos(tmp_path: Path, sample: str):
    """Projects pass their own typos task with their own .typos.toml."""
    # Under another name, so typos does not take it for the config of template/.
    assert not (ROOT / "template" / ".typos.toml").exists()
    project = render_project(tmp_path / "project", sample=sample)
    git_commit_all(project, "init")
    lock_like_root(project)
    rules = project / ".typos.toml"
    assert rules.is_file() and not rules.is_symlink()
    run("mise", "run", "lint:typos", cwd=project, env={"MISE_TRUSTED_CONFIG_PATHS": str(project)})

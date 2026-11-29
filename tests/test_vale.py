import subprocess
from pathlib import Path

from conftest import git_commit_all, lock_like_root, render_project, run


def _generate(tmp_path: Path, sample: str) -> Path:
    project = render_project(tmp_path / "project", sample=sample)
    git_commit_all(project, "init")
    lock_like_root(project)
    return project


def _vale(root: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["vale", "--no-global", *args], cwd=root, input=stdin, text=True, capture_output=True)


def test_generated_prose(tmp_path: Path, sample: str):
    """Projects pass their own lint:vale, and Vale ignores no key."""
    project = _generate(tmp_path, sample)
    run("vale", "--no-global", "sync", cwd=project)  # needs the network
    run("mise", "run", "lint:vale", cwd=project, env={"MISE_TRUSTED_CONFIG_PATHS": str(project)})
    res = _vale(project, "ls-config")
    assert res.returncode == 0 and "W101" not in res.stderr, res.stderr


# Messages and whether Vale accepts them, as commitlint does.
MESSAGES = {
    "feat(api): add the ban action": True,
    "fix!: drop the old token\n\nBREAKING CHANGE: sign in again": True,
    "docs: explain the setup\n\nNew readers asked how.\n\n# Please enter the commit message\n"
    "# ------------------------ >8 ------------------------\ndiff --git a/a b/a\n": True,
    "wip": False,
    "Fixed the thing.": False,
}


def test_vale_commit_messages(tmp_path: Path, sample: str):
    """Commits and Conventional accept the messages commitlint accepts."""
    project = _generate(tmp_path, sample)
    run("vale", "--no-global", "sync", cwd=project)
    wrong = [
        text.splitlines()[0]
        for text, ok in MESSAGES.items()
        if (_vale(project, "--path=COMMIT_EDITMSG", stdin=text + "\n").returncode == 0) != ok
    ]
    assert not wrong, f"Vale decided wrong on {wrong}"


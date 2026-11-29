import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
# Answers of the sample projects, one file each.
SAMPLES = sorted(p.stem for p in (ROOT / "tests" / "data").glob("*.yml"))
# A git identity for the commits of the tests.
GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "ci",
    "GIT_AUTHOR_EMAIL": "ci@local",
    "GIT_COMMITTER_NAME": "ci",
    "GIT_COMMITTER_EMAIL": "ci@local",
}


def run(*args: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> str:
    """Run a command and return its output; fail the test on a non-zero exit."""
    res = subprocess.run(args, cwd=cwd, env={**GIT_ENV, **(env or {})}, text=True, capture_output=True)
    assert res.returncode == 0, f"{' '.join(args)}\n{res.stdout}\n{res.stderr}"
    return res.stdout


def git_commit_all(path: Path, msg: str, tag: str | None = None) -> None:
    """Make path a git repository with one commit of all its files."""
    run("git", "init", "-q", "-b", "main", cwd=path)
    run("git", "add", "-A", cwd=path)
    run("git", "commit", "-qm", msg, cwd=path)
    if tag:
        run("git", "tag", tag, cwd=path)


def lock_like_root(*roots: Path) -> None:
    """Copy the mise lock and its native dependency locks of the root."""
    for root in roots:
        shutil.copy(ROOT / "mise.lock", root / "mise.lock")
        locks = ROOT / ".mise" / "locks"
        if locks.is_dir():
            shutil.copytree(locks, root / ".mise" / "locks", dirs_exist_ok=True)


def last_tag() -> str | None:
    """The last tag before HEAD, or None."""
    res = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0", "HEAD^"],
        cwd=ROOT, text=True, capture_output=True,
    )
    return res.stdout.strip() or None


def render_project(dst: Path, ref: str = "HEAD", *data: str, sample: str = "generic", src: Path = ROOT) -> Path:
    """Render the template at ref into dst with the answers of a sample.

    HEAD takes the working tree, uncommitted changes included.
    """
    extra = [arg for d in data for arg in ("--data", d)]
    run(
        "copier", "copy", "--quiet", "--defaults", "--vcs-ref", ref,
        "--data-file", str(ROOT / "tests" / "data" / f"{sample}.yml"), *extra, str(src), str(dst),
    )
    return dst


def copy_template(dst: Path, tag: str = "v0.0.1") -> Path:
    """Copy the working tree, without ignored files, into a new git repository tagged tag.

    For the tests that change the template or release it again.
    """
    files = run("git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=ROOT).split("\0")
    dst.mkdir()
    archive = dst / ".tree.tar"
    with tarfile.open(archive, "w") as tar:
        for f in files:
            # Deleted tracked files are left out.
            if f and ((ROOT / f).is_symlink() or (ROOT / f).is_file()):
                tar.add(ROOT / f, arcname=f, recursive=False)
    with tarfile.open(archive) as tar:
        tar.extractall(dst, filter="tar")
    archive.unlink()
    git_commit_all(dst, "init", tag=tag)
    return dst


def release(template: Path, tag: str, msg: str = "release") -> None:
    """Commit every change of a template copy and tag it."""
    run("git", "add", "-A", cwd=template)
    run("git", "commit", "-q", "--allow-empty", "-m", msg, cwd=template)
    run("git", "tag", tag, cwd=template)


@pytest.fixture(params=SAMPLES)
def sample(request) -> str:
    return request.param

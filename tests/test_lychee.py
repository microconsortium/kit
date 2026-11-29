from pathlib import Path

from conftest import ROOT, git_commit_all, lock_like_root, render_project, run


def test_generated_links(tmp_path: Path, sample: str):
    """Projects get the lychee config of the root and pass their own lint:lychee."""
    project = render_project(tmp_path / "project", sample=sample)
    git_commit_all(project, "init")
    lock_like_root(project)
    config = project / "lychee.toml"
    assert config.is_file() and not config.is_symlink()
    assert config.read_bytes() == (ROOT / "lychee.toml").read_bytes()
    # Offline: a config lychee cannot load exits with 3.
    run("lychee", "--dump", "README.md", cwd=project)
    run("mise", "run", "lint:lychee", cwd=project, env={"MISE_TRUSTED_CONFIG_PATHS": str(project)})  # needs the network

import json
import platform
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import ROOT, git_commit_all, lock_like_root, render_project, run

# agnix has no build for Intel macOS, where lint:agnix only says that it skips.
pytestmark = pytest.mark.skipif(
    (platform.system(), platform.machine()) == ("Darwin", "x86_64"), reason="no agnix build for Intel macOS"
)


def _rules(n: int) -> str:
    return "".join(f"- Rule {i}: run the tests before you hand over a change.\n" for i in range(n))


def _skill(name: str, description: str, body: str) -> str:
    return f"---\nname: {name}\ndescription: {description}\n---\n\n# {name}\n\n{body}"


AGENTS = (
    "# Agent instructions\n\nThis repository is a sample project: a tool that formats release notes.\n\n"
    "## Build and test\n\n- `make test`\n"
)
USE = "Formats the release notes of the project. Use when asked to write or fix them."
PROSE = "".join(f"Step {i}. " + "Check the notes and the links. " * 16 + "\n\n" for i in range(60))

# A finding that the config must fail on, and the files that cause it.
MUST_FAIL = {
    "AS-012": {".claude/skills/big/SKILL.md": _skill("big", USE, _rules(520))},  # over 500 lines
    "AS-021": {".claude/skills/big/SKILL.md": _skill("big", USE, PROSE)},  # body over about 5000 tokens
    "AS-008": {".claude/skills/big/SKILL.md": _skill("big", USE + " More." * 170, "Text.\n")},  # over 1024 characters
    "CC-SK-025": {  # names and descriptions of all skills over the listing budget
        f".claude/skills/s{i:02}/SKILL.md": _skill(f"s{i:02}", (USE + " ") * 12, "Text.\n") for i in range(40)
    },
    "CC-MEM-014": {"CLAUDE.md": "# Notes\n\n" + _rules(210)},  # over 200 lines
    "CDX-AG-009": {"AGENTS.md": AGENTS + ("- " + "word " * 80 + "\n") * 100},  # over 32 KiB
}


def _agnix(root: Path, files: dict[str, str]) -> tuple[int, set[tuple[str, str]]]:
    """Exit code of agnix --strict on a repository of files with the root config, and its findings."""
    shutil.copy(ROOT / ".agnix.toml", root / ".agnix.toml")
    for name, text in {"AGENTS.md": AGENTS, **files}.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    res = subprocess.run(["agnix", "--strict", "--format", "json", "."], cwd=root, text=True, capture_output=True)
    return res.returncode, {(d["rule"], d["level"]) for d in json.loads(res.stdout)["diagnostics"]}


@pytest.mark.parametrize("rule", sorted(MUST_FAIL))
def test_agnix_limits(tmp_path: Path, rule: str):
    """The config fails on every limit of the agent files, warnings included."""
    code, found = _agnix(tmp_path, MUST_FAIL[rule])
    assert code != 0 and {(rule, "warning"), (rule, "error")} & found, found


def test_agnix_clean(tmp_path: Path):
    """A short AGENTS.md and a skill within the limits pass without a finding."""
    code, found = _agnix(tmp_path, {".claude/skills/notes/SKILL.md": _skill("notes", USE, "Text.\n")})
    assert code == 0 and not found, found


def test_generated_agents(tmp_path: Path, sample: str):
    """Projects get the agnix config of the root and pass their own lint:agnix without a finding."""
    project = render_project(tmp_path / "project", sample=sample)
    git_commit_all(project, "init")
    lock_like_root(project)
    config = project / ".agnix.toml"
    assert config.is_file() and not config.is_symlink()
    assert config.read_bytes() == (ROOT / ".agnix.toml").read_bytes()
    # Untracked files never reach the lint.
    (project / "notes").mkdir()
    (project / "notes" / "CLAUDE.md").write_text("# Notes\n\n" + _rules(210), encoding="utf-8")
    out = run("mise", "run", "lint:agnix", cwd=project, env={"MISE_TRUSTED_CONFIG_PATHS": str(project)})
    assert "No issues found" in out, out

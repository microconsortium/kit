import os
import subprocess
import sys
from pathlib import Path

MARKER = "# Project"
CODEOWNERS = Path("CODEOWNERS")


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def write_lines(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def state_path() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"], check=True, text=True, capture_output=True,
    )
    return Path(result.stdout.strip()) / "tpl-generic-codeowners-project"


def before() -> None:
    state = state_path()
    if state.exists() or not CODEOWNERS.exists():
        return
    lines = read_lines(CODEOWNERS)
    if MARKER in lines:
        split = lines.index(MARKER)
    else:
        split = next((index + 1 for index, line in enumerate(lines) if line.startswith("* ")), 0)
    if not split:
        print("split_codeowners: no owner pattern found; keeping the file as project lines", file=sys.stderr)
        base, project = [], lines
    else:
        base, project = lines[:split], lines[split + 1:] if MARKER in lines else lines[split:]
    write_lines(state, project)
    write_lines(CODEOWNERS, base)
    subprocess.run(["git", "add", "-A", "--", str(CODEOWNERS)], check=True)


def after() -> None:
    state = state_path()
    if not state.exists():
        return
    current = read_lines(CODEOWNERS)
    if MARKER not in current:
        current.append(MARKER)
    project = read_lines(state)
    if project and current[-len(project):] != project:
        current.extend(project)
    write_lines(CODEOWNERS, current)
    state.unlink()


def main() -> None:
    if os.environ.get("STAGE") == "before":
        before()
    else:
        after()


if __name__ == "__main__":
    main()

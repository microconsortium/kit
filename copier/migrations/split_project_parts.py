import os
import subprocess
from pathlib import Path

MARKER = "# Project"
PROJECT_COMMENT = "<!-- Below is the project's own part: template updates never change it. -->"
PROJECT_CONFIG = Path(".config/mise/conf.d/project.toml")
PROJECT_HOOKS = Path(".lefthook/project.yml")


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def write_lines(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def stage(path: Path) -> None:
    subprocess.run(["git", "add", "-A", "--", str(path)], check=True)


def state_dir() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"], check=True, text=True, capture_output=True,
    )
    return Path(result.stdout.strip()) / "tpl-generic-project-parts"


def next_table(lines: list[str], start: int) -> int:
    return next((index for index in range(start, len(lines)) if lines[index].startswith("[")), len(lines))


def mise_blocks(lines: list[str]) -> list[str]:
    blocks = []
    for index, line in enumerate(lines):
        if line.strip() != "# this project":
            continue
        following = next_table(lines, index + 1)
        if following == index + 1:
            end = next_table(lines, following + 1)
            blocks.extend([*lines[index:end], ""])
            continue
        previous = next_table(list(reversed(lines[:index])), 0)
        header = index - previous - 1
        blocks.extend([lines[header], *lines[index:following], ""])
    return blocks


def before_mise() -> None:
    legacy = Path("mise.toml")
    state = state_dir() / "mise.toml"
    if not legacy.exists() or state.exists():
        return
    write_lines(state, mise_blocks(read_lines(legacy)))
    legacy.unlink()
    stage(legacy)


def after_mise() -> None:
    state = state_dir() / "mise.toml"
    seed = Path(__file__).resolve().parents[2] / "template" / PROJECT_CONFIG
    current = read_lines(PROJECT_CONFIG) or read_lines(seed)
    blocks = read_lines(state)
    if blocks:
        if blocks[0] == "[tools]" and "[tools]" in current:
            end = next_table(blocks, 1)
            tools, rest = blocks[1:end], blocks[end:]
            header = current.index("[tools]")
            insert = next_table(current, header + 1)
            current[insert:insert] = tools
        else:
            rest = blocks
        if rest:
            current.extend(["", *rest])
    write_lines(PROJECT_CONFIG, current)
    state.unlink(missing_ok=True)


def before_lefthook() -> None:
    path = Path(".lefthook.yml")
    state = state_dir() / "lefthook.yml"
    if not path.exists() or state.exists():
        return
    lines = read_lines(path)
    start = next((i for i, line in enumerate(lines) if line.strip().startswith("# this project")), None)
    if start is None:
        return
    end = next((i for i in range(start, len(lines)) if lines[i] == "commit-msg:"), len(lines))
    write_lines(state, lines[start:end])
    base = [*lines[:start], *lines[end:]]
    if start and lines[start - 1]:
        base.insert(start, "")
    write_lines(path, base)
    stage(path)


def after_lefthook() -> None:
    state = state_dir() / "lefthook.yml"
    project = read_lines(state)
    if project:
        current = read_lines(PROJECT_HOOKS) or ["pre-commit:", "  jobs:"]
        if current[-len(project):] != project:
            current.extend(project)
        write_lines(PROJECT_HOOKS, current)
    state.unlink(missing_ok=True)


def before_document(name: str) -> None:
    path = Path(name)
    state = state_dir() / name
    if not path.exists() or state.exists():
        return
    lines = read_lines(path)
    if MARKER in lines:
        split = lines.index(MARKER) + 1
        if PROJECT_COMMENT in lines[split:]:
            split = lines.index(PROJECT_COMMENT, split) + 1
        project = lines[split:]
    elif "## This project" in lines:
        split = lines.index("## This project")
        project = lines[split + 1:]
    else:
        return
    base = lines[:split]
    while base and not base[-1]:
        base.pop()
    write_lines(state, project)
    write_lines(path, base)
    stage(path)


def after_document(name: str) -> None:
    state = state_dir() / name
    project = read_lines(state)
    while project and not project[0]:
        project.pop(0)
    if project:
        path = Path(name)
        current = read_lines(path) or ["## Project", "", PROJECT_COMMENT]
        if current[-len(project):] != project:
            current.extend(["", *project])
        write_lines(path, current)
    state.unlink(missing_ok=True)


def before() -> None:
    before_mise()
    before_lefthook()
    for name in ("AGENTS.md", "CONTRIBUTING.md"):
        before_document(name)


def after() -> None:
    after_mise()
    after_lefthook()
    for name in ("AGENTS.md", "CONTRIBUTING.md"):
        after_document(name)
    try:
        state_dir().rmdir()
    except OSError:
        pass


def main() -> None:
    if os.environ.get("STAGE") == "before":
        before()
    else:
        after()


if __name__ == "__main__":
    main()

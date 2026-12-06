import sys
from pathlib import Path

GITIGNORE = Path(".gitignore")
RULES = [
    "# The link of `mise install` to .agents/skills: Claude Code reads only its own.",
    "/.claude/skills",
]


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def write_lines(path: Path, lines: list[str]) -> None:
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def main() -> None:
    lines = read_lines(GITIGNORE)
    if RULES[-1] in lines:
        return
    if not GITIGNORE.exists():
        print("ignore_claude_skills: .gitignore was missing; added the Claude Code skills link rule", file=sys.stderr)
    write_lines(GITIGNORE, [*lines, *RULES])


if __name__ == "__main__":
    main()

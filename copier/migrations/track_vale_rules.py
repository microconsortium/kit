import sys
from pathlib import Path

GITIGNORE = Path(".gitignore")
ANCHOR = "!/.vale/styles/config/vocabularies/Project/"
OLD_NOTE = "# Vale packages of `vale sync`; only the vocabulary files are tracked."
NEW_NOTE = [
    "# Vale packages of `vale sync`; tracked are the vocabularies, the Base rules and",
    "# the comment views.",
]
RULES = [
    "!/.vale/styles/Base/",
    "!/.vale/styles/config/views/",
    "/.vale/styles/config/views/*",
    "!/.vale/styles/config/views/*Comments.yml",
]


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def write_lines(path: Path, lines: list[str]) -> None:
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def main() -> None:
    lines = read_lines(GITIGNORE)
    if OLD_NOTE in lines:
        at = lines.index(OLD_NOTE)
        lines[at : at + 1] = NEW_NOTE
    missing = [rule for rule in RULES if rule not in lines]
    if not missing:
        if GITIGNORE.is_file():
            write_lines(GITIGNORE, lines)
        return
    if ANCHOR in lines:
        at = lines.index(ANCHOR) + 1
    else:
        at = len(lines)
        print("track_vale_rules: no Vale vocabulary rule in .gitignore; added the rules at the end", file=sys.stderr)
    write_lines(GITIGNORE, [*lines[:at], *missing, *lines[at:]])


if __name__ == "__main__":
    main()

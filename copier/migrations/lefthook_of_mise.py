"""Make the git hooks run the lefthook of mise.

The project owns .lefthook.yml, and lefthook ignores this key in an extended
file. So only a migration can add it.
"""

import sys
from pathlib import Path

COMMENT = "# git runs a hook with any PATH, so mise picks the lefthook of this checkout."
KEY = "lefthook:"
LINE = f"{KEY} mise exec -- lefthook"


def end_of_extends(lines: list[str]) -> int:
    """Return the index after the list of extends, or the end of the file."""
    end = None
    for index, line in enumerate(lines):
        if line.startswith("extends:"):
            end = index + 1
        elif end and line[:1].isalpha():
            break
        elif end and line.startswith((" ", "-", "]")):
            end = index + 1
    return end or len(lines)


def main() -> None:
    path = Path(".lefthook.yml")
    if not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    found = [line for line in lines if line.startswith(KEY)]
    if found:
        if found[0].rstrip() != LINE:
            print(f"lefthook_of_mise: {path} needs the line: {LINE}", file=sys.stderr)
        return
    end = end_of_extends(lines)
    lines[end:end] = [COMMENT, LINE]
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


if __name__ == "__main__":
    main()

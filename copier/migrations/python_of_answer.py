"""Take the Python of the project out of .mise.toml.

The answer python_version sets it in python-version.toml, and a line in
.mise.toml would win over that.
"""

import re
import sys
from pathlib import Path

COMMENT = [
    "# The Python of the project, as in requires-python of pyproject.toml: change",
    "# both together. mise.lock pins its patch.",
]
KEY = '"core:python"'


# This runs before the update, which may change the answer: the old one is what
# kit wrote into .mise.toml.
def old_answer() -> str | None:
    """Return python_version of the last update; None without Python."""
    path = Path(".copier-answers.yml")
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    found = re.search(r"^python_version: ['\"]?([0-9.]+)", text, re.MULTILINE)
    return found.group(1) if found else None


def main() -> None:
    path = Path(".mise.toml")
    version = old_answer()
    if version is None or not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    found = [index for index, line in enumerate(lines) if line.startswith(KEY)]
    if not found:
        return
    end = found[0]
    if lines[end].rstrip() != f'{KEY} = "{version}"':
        print(
            f"python_of_answer: {path} keeps its own line {lines[end]}. It wins"
            " over the answer python_version: delete it to follow the answer",
            file=sys.stderr,
        )
        return
    start = end - len(COMMENT)
    if start < 0 or lines[start:end] != COMMENT:
        start = end
    del lines[start : end + 1]
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


if __name__ == "__main__":
    main()

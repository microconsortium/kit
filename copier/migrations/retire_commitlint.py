"""Retire commitlint, Bun and oxlint from a project of kit.

The update removes their managed files; this script cleans up the files of
the project.
"""

import json
import sys
from pathlib import Path

COMMITLINT = ("@commitlint/cli", "@commitlint/config-conventional")
OXLINT_BASE = "./.config/oxlint/kit.json"
VALE_STYLES = "/.vale/styles/*"
BASE_STYLE = "!/.vale/styles/Base/"
PROJECT_STYLE = "!/.vale/styles/Project/"


def warn(message: str) -> None:
    print(f"retire_commitlint: {message}", file=sys.stderr)


def load(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def package_json() -> None:
    """Drop the commitlint packages, and the file when nothing is left."""
    path = Path("package.json")
    if not path.is_file():
        return
    data = load(path)
    if not isinstance(data, dict):
        warn("package.json is not a JSON object: remove commitlint by hand")
        return
    dev = data.get("devDependencies")
    if isinstance(dev, dict) and any(name in dev for name in COMMITLINT):
        for name in COMMITLINT:
            dev.pop(name, None)
        if not dev:
            del data["devDependencies"]
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        path.write_text(text, encoding="utf-8")
    if set(data) <= {"private"}:
        path.unlink()
        Path("bun.lock").unlink(missing_ok=True)


def oxlintrc() -> None:
    """Drop the oxlint config of the template; keep one of the project."""
    path = Path(".oxlintrc.json")
    if not path.is_file():
        return
    data = load(path)
    if (
        isinstance(data, dict)
        and set(data) <= {"$schema", "extends"}
        and data.get("extends") == [OXLINT_BASE]
    ):
        path.unlink()
    elif OXLINT_BASE in path.read_text(encoding="utf-8"):
        warn(f".oxlintrc.json extends {OXLINT_BASE}, which kit removed")


def gitignore() -> None:
    """Track .vale/styles/Project/ where .gitignore leaves out the styles."""
    path = Path(".gitignore")
    if not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    if PROJECT_STYLE in lines or VALE_STYLES not in lines:
        return
    at = lines.index(BASE_STYLE) + 1 if BASE_STYLE in lines else len(lines)
    lines.insert(at, PROJECT_STYLE)
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def main() -> None:
    package_json()
    Path(".commitlintrc.mjs").unlink(missing_ok=True)
    oxlintrc()
    gitignore()


if __name__ == "__main__":
    main()

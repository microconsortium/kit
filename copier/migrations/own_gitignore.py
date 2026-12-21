"""Replace the header of .gitignore that names kit as its owner.

The project owns .gitignore: kit changes it only through migrations.
"""

from pathlib import Path

OLD = "# Managed by kit: change it there."
NEW = "# The paths that git ignores, from kit; the project owns this file."


def main() -> None:
    path = Path(".gitignore")
    if not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    if OLD not in lines:
        return
    lines[lines.index(OLD)] = NEW
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


if __name__ == "__main__":
    main()

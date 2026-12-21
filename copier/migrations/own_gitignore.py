"""Replace the header of .gitignore that names kit as its owner.

The project owns .gitignore: kit changes it only through migrations. Until
v0.1.3 the name had a capital.
"""

from pathlib import Path

OLD = ("# Managed by kit: change it there.", "# Managed by Kit: change it there.")
NEW = "# The paths that git ignores, from kit; the project owns this file."


def main() -> None:
    path = Path(".gitignore")
    if not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    found = [index for index, line in enumerate(lines) if line in OLD]
    if not found:
        return
    lines[found[0]] = NEW
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


if __name__ == "__main__":
    main()

import os
import subprocess
import sys
from pathlib import Path

VOCABULARIES = Path(".vale/styles/config/vocabularies")
PROJECT = VOCABULARIES / "Project/accept.txt"
OLD = VOCABULARIES / "Repo/accept.txt"
IGNORE_RULES = [
    "!/.vale/styles/config/vocabularies/Base/",
    "!/.vale/styles/config/vocabularies/Project/",
]


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def write_lines(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def state_path() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"], check=True, text=True, capture_output=True,
    )
    return Path(result.stdout.strip()) / "tpl-generic-vale-project"


def before() -> None:
    state = state_path()
    if state.exists():
        return
    base = Path(__file__).resolve().parents[2] / "template" / VOCABULARIES / "Base/accept.txt"
    if not base.is_file():
        print(f"split_vale_vocab: missing template vocabulary {base}", file=sys.stderr)
        return
    base_words = set(read_lines(base))
    additions = [line for line in read_lines(OLD) if line and line not in base_words]
    write_lines(state, additions)
    if OLD.exists():
        OLD.unlink()
        subprocess.run(["git", "add", "-A", "--", str(OLD)], check=True)
        try:
            OLD.parent.rmdir()
        except OSError:
            pass


def after() -> None:
    state = state_path()
    project_words = read_lines(PROJECT)
    known = set(project_words)
    additions = [line for line in read_lines(state) if line not in known]
    if additions or not PROJECT.exists():
        write_lines(PROJECT, [*project_words, *additions])
    state.unlink(missing_ok=True)

    gitignore = Path(".gitignore")
    if not gitignore.exists():
        print("split_vale_vocab: .gitignore was missing; added vocabulary rules", file=sys.stderr)
    ignore_lines = read_lines(gitignore)
    missing = [rule for rule in IGNORE_RULES if rule not in ignore_lines]
    if missing:
        write_lines(gitignore, [*ignore_lines, *missing])


def main() -> None:
    if os.environ.get("STAGE") == "before":
        before()
    else:
        after()


if __name__ == "__main__":
    main()

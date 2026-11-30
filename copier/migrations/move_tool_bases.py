import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "template"
LEGACY_HOOKS = Path(".lefthook/project.yml")

TARGETS = (
    (Path(".config/commitlint/generic.mjs"), Path(".commitlintrc.mjs")),
    (Path(".config/yamllint/generic.yml"), Path(".yamllint.yml")),
)


def stage(path: Path) -> None:
    subprocess.run(["git", "add", "-A", "--", str(path)], check=True)


def migrate_lefthook() -> None:
    base = Path(".config/lefthook/generic.yml")
    target = Path(".lefthook.yml")
    if base.exists():
        return
    seed = (ROOT / target).read_text(encoding="utf-8")
    if LEGACY_HOOKS.is_file():
        extra = LEGACY_HOOKS.read_text(encoding="utf-8").splitlines()
        if extra and extra[0].strip() == "---":
            extra = extra[1:]
        body = seed.rstrip("\n") + "\n" + "\n".join(extra).lstrip("\n") + "\n"
        target.write_text(body, encoding="utf-8")
        LEGACY_HOOKS.unlink()
        stage(LEGACY_HOOKS)
        try:
            LEGACY_HOOKS.parent.rmdir()
        except OSError:
            pass
        stage(target)
    elif target.is_file():
        target.write_text(seed, encoding="utf-8")
        stage(target)


def migrate_simple(base: Path, target: Path) -> None:
    if base.exists() or not target.is_file():
        return
    target.write_text((ROOT / target).read_text(encoding="utf-8"), encoding="utf-8")
    stage(target)


def main() -> None:
    """Move base lefthook, commitlint and yamllint configs to .config/."""
    migrate_lefthook()
    for base, target in TARGETS:
        migrate_simple(base, target)


if __name__ == "__main__":
    main()

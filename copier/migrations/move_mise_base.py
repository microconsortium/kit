import subprocess
from pathlib import Path

OLD_PROJECT = Path(".config/mise/conf.d/project.toml")
TARGET = Path(".mise.toml")


def stage(path: Path) -> None:
    subprocess.run(["git", "add", "-A", "--", str(path)], check=True)


def main() -> None:
    """Move project mise config from conf.d/project.toml to .mise.toml."""
    if not OLD_PROJECT.is_file():
        return
    TARGET.write_text(OLD_PROJECT.read_text(encoding="utf-8"), encoding="utf-8")
    OLD_PROJECT.unlink()
    stage(OLD_PROJECT)
    stage(TARGET)


if __name__ == "__main__":
    main()

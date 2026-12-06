import subprocess
import sys
import tomllib
from pathlib import Path

CONFIG = Path(".mise.toml")
SKILLS = Path(".agents/skills")
LINK = Path(".claude/skills")
NAME = "declare_own_skills"


def own_skills() -> list[str]:
    """The tracked SKILL.md one level below .agents/skills, or on disk outside git."""
    pattern = f":(glob){SKILLS.as_posix()}/*/SKILL.md"
    run = subprocess.run(["git", "ls-files", "-z", "--", pattern], capture_output=True, text=True)
    if run.returncode == 0:
        paths = [Path(path) for path in run.stdout.split("\0") if path]
    else:
        paths = [path for path in SKILLS.glob("*/SKILL.md") if not path.parent.is_symlink()]
    return sorted({path.parent.name for path in paths})


def entry(name: str) -> str:
    key = name if name.replace("-", "").replace("_", "").isalnum() and name.isascii() else f'"{name}"'
    return f'\n[skills.{key}]\nsource = "path:{SKILLS.as_posix()}/{name}"\n'


def declare(names: list[str]) -> None:
    """Appends an entry to .mise.toml for each own skill that has none."""
    text = CONFIG.read_text(encoding="utf-8") if CONFIG.is_file() else ""
    declared = tomllib.loads(text).get("skills", {})
    missing = [name for name in names if name not in declared]
    if not missing:
        return
    if text and not text.endswith("\n"):
        text += "\n"
    CONFIG.write_text(text + "".join(entry(name) for name in missing), encoding="utf-8")
    print(f"{NAME}: declared in {CONFIG}: {', '.join(missing)}", file=sys.stderr)


def unlink() -> None:
    """Removes the old link of .claude/skills to .agents/skills: mise links each skill now."""
    if not LINK.is_symlink():
        return
    if LINK.resolve() != SKILLS.resolve():
        print(f"{NAME}: {LINK} links elsewhere; left as it is", file=sys.stderr)
        return
    LINK.unlink()
    print(f"{NAME}: removed the {LINK} link; run `mise install` to link the skills", file=sys.stderr)


def main() -> None:
    declare(own_skills())
    unlink()


if __name__ == "__main__":
    main()

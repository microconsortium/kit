import subprocess
import sys
from pathlib import Path

LEGACY = Path("_typos.toml")
CURRENT = Path(".typos.toml")


def main() -> None:
    if not LEGACY.exists():
        return
    if CURRENT.exists():
        print("keep_legacy_typos: both spelling configs exist; kept the current one", file=sys.stderr)
        return
    LEGACY.rename(CURRENT)
    subprocess.run(["git", "add", "-A", "--", str(LEGACY), str(CURRENT)], check=True)


if __name__ == "__main__":
    main()

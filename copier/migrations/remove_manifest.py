import subprocess
from pathlib import Path

MANIFEST = Path(".template-manifest.toml")


def main() -> None:
    """Remove legacy .template-manifest.toml when updating to TPL_GENERIC_MANAGED."""
    if not MANIFEST.is_file():
        return
    MANIFEST.unlink()
    subprocess.run(["git", "add", "-A", "--", str(MANIFEST)], check=True)


if __name__ == "__main__":
    main()

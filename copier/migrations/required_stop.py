"""Stop an update from a version before the required stop of kit.

The migrations up to the stop are gone: the project updates in two steps.
"""

import os
import re
import sys


def release(version: str) -> tuple[int, ...]:
    """The release numbers of a version, such as (0, 2, 0) of v0.2.0.dev1."""
    match = re.match(r"v?(\d+(?:\.\d+)*)", version)
    return tuple(int(part) for part in match.group(1).split(".")) if match else ()


def main() -> None:
    stop = sys.argv[1]
    current = os.environ.get("VERSION_PEP440_FROM", "")
    if not current or release(current) >= release(stop):
        return
    numbers = release(stop)
    line = "v" + ".".join(map(str, numbers[:2] if numbers[0] == 0 else numbers[:1]))
    sys.exit(
        f"kit: the project is on {current}, older than the required stop"
        f" {stop}: the migrations up to it are gone.\n"
        f"Update to the newest {line} release of kit first, then update again:\n"
        f"  mise x -- copier update --defaults --trust --conflict rej"
        f" --vcs-ref <the newest {line} tag>"
    )


if __name__ == "__main__":
    main()

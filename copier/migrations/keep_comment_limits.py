import sys
from pathlib import Path

ANSWERS = Path(".copier-answers.yml")
# The limits of the releases before the questions.
LIMITS = {
    "comment_width": 100,
    "comment_lines": 8,
    "comment_block_lines": 30,
    "comment_words": 50,
    "comment_sentence_words": 25,
}


def main() -> None:
    if not ANSWERS.is_file():
        print("keep_comment_limits: no .copier-answers.yml; the new limits apply", file=sys.stderr)
        return
    text = ANSWERS.read_text(encoding="utf-8")
    keys = {line.split(":", 1)[0] for line in text.splitlines() if ":" in line}
    missing = [f"{key}: {value}\n" for key, value in LIMITS.items() if key not in keys]
    if not missing:
        return
    if text and not text.endswith("\n"):
        text += "\n"
    ANSWERS.write_text(text + "".join(missing), encoding="utf-8")


if __name__ == "__main__":
    main()

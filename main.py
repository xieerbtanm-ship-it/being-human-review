#!/usr/bin/env python3
"""Write the one-line review entry to /output/entry.txt.

Deterministic, standard-library only, no network access.
"""

import os
import re
import sys

ENTRY_LINE = (
    "Monthly subscription for food and shelter auto-renews, "
    "and cancelling means I stop existing. 1 star."
)
OUTPUT_PATH = "/output/entry.txt"
MIN_LENGTH = 1
MAX_LENGTH = 180
MAX_WORDS = 25
STAR_RATING_RE = re.compile(r"\b[1-5] stars?\.$")


def validate(line):
    """Raise ValueError with a clear message if the line is invalid."""
    if not isinstance(line, str):
        raise ValueError(
            f"entry line must be a string, got {type(line).__name__}"
        )
    if not line.strip():
        raise ValueError("entry line must not be blank")
    if line != line.strip():
        raise ValueError(
            "entry line must not have leading or trailing whitespace"
        )
    for char in line:
        code = ord(char)
        if code < 32 or code == 127:
            raise ValueError(
                f"entry line contains a control character (U+{code:04X})"
            )
    if not MIN_LENGTH <= len(line) <= MAX_LENGTH:
        raise ValueError(
            f"entry line must be {MIN_LENGTH}-{MAX_LENGTH} characters, "
            f"got {len(line)}"
        )
    try:
        encoded = line.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"entry line is not UTF-8 encodable: {exc}") from exc
    if encoded.decode("utf-8") != line:
        raise ValueError("entry line does not round-trip through UTF-8")
    words = line.split()
    if len(words) > MAX_WORDS:
        raise ValueError(
            f"entry line must be at most {MAX_WORDS} words, got {len(words)}"
        )
    if "  " in line:
        raise ValueError("entry line must not contain consecutive spaces")
    if not STAR_RATING_RE.search(line):
        raise ValueError(
            "entry line must end with a star rating such as '1 star.'"
        )


def main():
    try:
        validate(ENTRY_LINE)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    try:
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as handle:
            handle.write(ENTRY_LINE)
    except OSError as exc:
        print(f"error: could not write {OUTPUT_PATH}: {exc}", file=sys.stderr)
        return 1

    try:
        with open(OUTPUT_PATH, "r", encoding="utf-8", newline="") as handle:
            written = handle.read()
    except OSError as exc:
        print(f"error: could not read back {OUTPUT_PATH}: {exc}", file=sys.stderr)
        return 1

    if written != ENTRY_LINE:
        print(
            "error: read-back verification failed; "
            f"expected {ENTRY_LINE!r}, found {written!r}",
            file=sys.stderr,
        )
        return 1

    print(f"Wrote to {OUTPUT_PATH}: {ENTRY_LINE}")
    print(
        f"Characters: {len(ENTRY_LINE)}, "
        f"words: {len(ENTRY_LINE.split())}, "
        f"UTF-8 bytes: {len(ENTRY_LINE.encode('utf-8'))}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

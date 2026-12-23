#!/usr/bin/env python3
"""The Washing Machine Ate One Sock: write the entry to entry.txt.

The brief asks for exactly one line inside a 1-160 character
gate. The program validates that shape before publishing atomically
via temp file + rename, then reads the file back to prove the bytes
match what was intended.
"""

import os
import tempfile

LINE = 'I kept the blue striped sock because you overload me every Sunday, ignore my lint filter, then act shocked when I finally collect rent.'
MIN_CHARS = 1
MAX_CHARS = 160
OUTPUT_NAME = "entry.txt"


def validate(line: str) -> str:
    """Return the line unchanged, or raise if it breaks the brief."""
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, gate is {MIN_CHARS}-{MAX_CHARS}"
        )
    if line != line.strip() or "\n" in line or "\r" in line:
        raise ValueError("line must be one trimmed line of text")
    if not line.strip():
        raise ValueError("line must not be only white space")
    return line


def output_dir() -> str:
    """Where the grader expects entry.txt (overridable for local runs)."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def write_atomically(directory: str, name: str, text: str) -> str:
    """Write text to directory/name via a temp file + rename."""
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(tmp_path, 0o644)
        final_path = os.path.join(directory, name)
        os.replace(tmp_path, final_path)
        return final_path
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def verify_written(path: str, expected: str) -> None:
    """Read the published file back and confirm it matches byte for byte."""
    with open(path, "rb") as handle:
        actual = handle.read()
    if actual != expected.encode("utf-8"):
        raise ValueError(f"{path} does not contain the validated line")


def main() -> None:
    line = validate(LINE)
    written = write_atomically(output_dir(), OUTPUT_NAME, line)
    verify_written(written, line)


if __name__ == "__main__":
    main()

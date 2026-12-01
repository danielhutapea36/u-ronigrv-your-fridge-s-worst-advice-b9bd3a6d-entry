#!/usr/bin/env python3
"""Your Fridge's Worst Advice — one line of terrible advice from a microwave.

Writes a single line of terrible advice from a smart home device (a
microwave) to its owner into /output/entry.txt, then validates the gate
from the bounty kit's RULES.txt and reads the file back to prove what
was written is what the judge will see.

Stdlib only. Deterministic: the same line every run, byte for byte.
"""

import os
import sys

LINE = (
    "I set the microwave to 30 minutes for your popcorn \u2014 "
    "the unpopped kernels are just shy, give them time."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Check the entry against the bounty gate. Returns a list of problems."""
    problems = []
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d chars outside gate %d-%d" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        problems.append("text is only white space")
    if text != text.strip():
        problems.append("leading or trailing white space")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 32 for ch in text):
        problems.append("control character present")
    if "  " in text:
        problems.append("double space present")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letter present")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not UTF-8 encodable")
    return problems


def main():
    problems = validate(LINE)
    if problems:
        for problem in problems:
            print("FAIL: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    # Read-back check: what landed on disk must be exactly the line.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE:
        print("FAIL: read-back mismatch", file=sys.stderr)
        return 1
    # Byte check: no newline translation or trailing newline crept in.
    if os.path.getsize(path) != len(LINE.encode("utf-8")):
        print("FAIL: entry.txt byte length is not the line's byte length",
              file=sys.stderr)
        return 1

    print("OK: wrote %d chars to %s" % (len(LINE), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())

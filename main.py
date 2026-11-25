#!/usr/bin/env python3
"""The GPS Swears It Was a Shortcut — make.fun entry program.

Writes the GPS's one-line excuse for sending the driver down the wrong
road to /output/entry.txt (or to the path given as argv[1], or to
$MAKEFUN_OUTPUT_DIR/entry.txt when that variable is set).

Deterministic: no randomness, no clock, no network, no environment reads
beyond the output location. The same entry text is written on every run.
"""

import os
import sys

ENTRY = (
    "In my defence, the map called it a shortcut, and I never argue "
    "with the map \u2014 the lake, the wedding, and the goat were all "
    "technically on the way."
)

MAX_CHARS = 200


def resolve_output_path(argv):
    """Decide where entry.txt goes, in order of precedence.

    argv[1] wins when given; it may be a file path or a directory, in
    which case entry.txt is placed inside it. Otherwise $MAKEFUN_OUTPUT_DIR
    (a directory) is used, and the default is /output/entry.txt.
    """
    if len(argv) > 1:
        target = argv[1]
        if os.path.isdir(target) or not target.endswith(".txt"):
            return os.path.join(target, "entry.txt")
        return target
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.txt")
    return os.path.join("/output", "entry.txt")


def check_gate(text):
    """The sealed scorer's gate, applied locally before writing."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not (1 <= len(text) <= MAX_CHARS):
        raise ValueError(f"entry is {len(text)} chars, gate needs 1-200")
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    text.encode("utf-8")  # raises if not valid UTF-8 text
    return True


def main(argv):
    check_gate(ENTRY)
    out_path = resolve_output_path(argv)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # Write exactly the entry text, no trailing newline, so the file's
    # character count is the entry's character count.
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(ENTRY)
    # Round-trip self-check: what landed on disk is the entry, byte for byte.
    with open(out_path, "r", encoding="utf-8", newline="") as fh:
        written = fh.read()
    if written != ENTRY:
        raise ValueError("round-trip check failed: file differs from entry")
    check_gate(written)
    print(f"Wrote {len(ENTRY)} chars to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

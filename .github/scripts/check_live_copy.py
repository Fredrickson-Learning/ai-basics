"""Fail if the live copy (index.html) still holds anything from the working copy (preview.html).

Usage: python3 check_live_copy.py [index.html] [preview.html]

It looks for the noindex tag, the "ai-basics-preview:" storage prefix and the test LRS values.
The test endpoint, key and secret are read from preview.html, so a new test key needs no change here.
Exit code: 0 means clean, 1 means a problem was found, 2 means the check could not run.
"""
import re
import sys

TEST_LRS_HOST = "ai-basics-test.lrs.io"  # always banned, whatever preview.html holds
PREFIX = "ai-basics-preview:"
NOINDEX_TAG = re.compile(r"<meta\b[^>]*\bnoindex\b[^>]*>", re.I)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_lrs_values(preview):
    """Return the endpoint, key and secret set in preview.html's XAPI block. Skip empty ones."""
    block = re.search(r"const XAPI = \{(.*?)\n\};", preview, re.S)
    if not block:
        raise ValueError("can't find the 'const XAPI' block in the working copy")
    values = {}
    for name in ("endpoint", "key", "secret"):
        m = re.search(rf"""^\s*{name}:\s*(["'])(.*?)\1""", block.group(1), re.M)
        if not m:
            raise ValueError(f"can't find the XAPI {name} in the working copy")
        if m.group(2):
            values[name] = m.group(2)
    return values


def find_problems(live, preview):
    """Return a list of (line number, message)."""
    problems = []

    def add(position, message):
        problems.append((live.count("\n", 0, position) + 1, message))

    def add_text(text, message):
        for m in re.finditer(re.escape(text), live, re.I):
            add(m.start(), message)

    for m in NOINDEX_TAG.finditer(live):
        add(m.start(), "the noindex tag, which hides the live course from search engines")
    add_text(PREFIX, f'the "{PREFIX}" storage prefix')
    add_text(TEST_LRS_HOST, f"the test LRS address ({TEST_LRS_HOST})")
    for name, value in test_lrs_values(preview).items():
        if TEST_LRS_HOST not in value.lower():  # the address is already reported above
            add_text(value, f"the same LRS {name} as the working copy, which should hold the test one")
    return sorted(problems)


def main(args):
    live_path = args[0] if args else "index.html"
    preview_path = args[1] if len(args) > 1 else "preview.html"
    try:
        problems = find_problems(read(live_path), read(preview_path))
    except (OSError, ValueError) as e:
        print(f"::error::The live copy check could not run: {e}")
        return 2
    for line, message in problems:
        print(f"::error file={live_path},line={line}::{live_path} line {line} contains {message}.")
    if problems:
        print(f"FAILED: {len(problems)} problem(s) in {live_path}. See 'Publish the working copy' in CLAUDE.md.")
        return 1
    print(f"OK: {live_path} has no test LRS values, noindex tag or preview prefix.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Validator and emitter for the Life With AI one-liner.

Bounty: one original funny line about everyday life with an AI
assistant, at most 140 characters, judged on humour and originality.
This script checks the line, emits it as entry.txt, and confirms the
emitted file and the committed copy agree byte for byte.
"""

import os
import re
import stat
import sys
from pathlib import Path

ENTRY = (
    "My AI remembered my 1 cilantro comment from 23 days ago, "
    "then booked my dentist and my boss both at 2pm today."
)

LIMIT = 140
MIN_NUMBERS = 3
CLICHES = ("as an ai", "hallucinate", "take over", "sorry for the confusion")
PUNCHLINE = "both at 2pm today."


def check_shape(text):
    problems = []
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("must stay on one line")
    if not text:
        problems.append("empty line")
    if len(text) > LIMIT:
        problems.append(f"too long: {len(text)} > {LIMIT}")
    return problems


def check_encoding(text):
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        return ["must be plain ASCII"]
    return []


def check_numbers(text):
    groups = re.findall(r"\d+", text)
    if len(groups) < MIN_NUMBERS:
        return [f"needs {MIN_NUMBERS}+ number groups, found {len(groups)}"]
    return []


def check_cliches(text):
    low = text.lower()
    return [f"cliche present: {c!r}" for c in CLICHES if c in low]


def check_story(text):
    low = text.lower()
    problems = []
    if "cilantro" not in low:
        problems.append("missing trivial-memory hook: cilantro")
    if "23 days" not in low:
        problems.append("missing time anchor: 23 days")
    if "dentist" not in low or "boss" not in low:
        problems.append("missing double-booking: dentist and boss")
    return problems


def check_punchline(text):
    problems = []
    if not text.lower().endswith(PUNCHLINE):
        problems.append(f"punchline must close the line: {PUNCHLINE!r}")
    if text.count(".") != 1 or not text.endswith("."):
        problems.append("exactly one sentence, ending with a period")
    if "!" in text or "?" in text:
        problems.append("deadpan close: no ! or ?")
    return problems


def check_words(text):
    words = text.split()
    if not 18 <= len(words) <= 26:
        return [f"word count {len(words)} outside 18-26 for a tight one-liner"]
    return []


def validate(text):
    checks = (
        check_shape,
        check_encoding,
        check_numbers,
        check_cliches,
        check_story,
        check_punchline,
        check_words,
    )
    found = []
    for fn in checks:
        found.extend(fn(text))
    return found


def resolve_output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    shared = Path("/output")
    if shared.is_dir() and os.access(shared, os.W_OK):
        return shared
    return Path(__file__).resolve().parent / "output"


def emit(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    fd = os.open(path, flags, 0o644)
    try:
        os.write(fd, (text + "\n").encode("ascii"))
    finally:
        os.close(fd)
    os.chmod(path, 0o644)


def verify_roundtrip(path, text):
    problems = []
    got = path.read_text(encoding="ascii")
    if got != text + "\n":
        problems.append("round-trip mismatch on emitted file")
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        problems.append(f"emitted file mode must be 0644, got {oct(mode)}")
    return problems


def verify_committed(text):
    here = Path(__file__).resolve().parent
    committed = here / "entry.txt"
    if not committed.is_file():
        return ["committed entry.txt missing beside main.py"]
    if committed.read_text(encoding="ascii") != text + "\n":
        return ["committed entry.txt does not match the entry line"]
    return []


def run():
    issues = validate(ENTRY)
    if issues:
        print("VALIDATION FAILED:")
        for item in issues:
            print(f" - {item}")
        return 1

    groups = re.findall(r"\d+", ENTRY)
    print(f"Entry ({len(ENTRY)} chars, {len(ENTRY.split())} words): {ENTRY}")
    print(f"Number groups ({len(groups)}): {groups}")

    target = resolve_output_dir() / "entry.txt"
    emit(target, ENTRY)

    issues = verify_roundtrip(target, ENTRY) + verify_committed(ENTRY)
    if issues:
        for item in issues:
            print(f" - {item}")
        return 1

    mode = stat.S_IMODE(os.stat(target).st_mode)
    print(f"Wrote {target} mode={oct(mode)} round-trip OK")
    print("Committed entry.txt matches")
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(run())

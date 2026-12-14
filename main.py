#!/usr/bin/env python3
"""Life With AI Assistants one-liner entry.

One original funny line about everyday life with an AI assistant.
Judged on humor first, originality next. Hard limit 140 characters.
"""

import os
import re
import sys

LINE = (
    "My AI remembered my 1 cilantro comment from 23 days ago, "
    "then booked my dentist and my boss both at 2pm today."
)

HARD_LIMIT = 140
TARGET_MIN = 95
TARGET_MAX = 135

BANNED_PHRASES = (
    "as an ai",
    "hallucinate",
    "take over",
    "sorry for the confusion",
)


def validate(line):
    errors = []

    if "\n" in line or "\r" in line:
        errors.append("must be a single line")
    if not line.strip():
        errors.append("must not be empty")
    if len(line) > HARD_LIMIT:
        errors.append(f"exceeds hard limit {HARD_LIMIT}")
    if len(line) < TARGET_MIN or len(line) > TARGET_MAX:
        errors.append(f"outside target {TARGET_MIN}-{TARGET_MAX} chars")
    try:
        line.encode("ascii")
    except UnicodeEncodeError:
        errors.append("must be plain ASCII")

    numbers = re.findall(r"\d+", line)
    if len(numbers) < 3:
        errors.append("needs at least 3 specific number groups")

    lowered = line.lower()
    for phrase in BANNED_PHRASES:
        if phrase in lowered:
            errors.append(f"cliche phrase banned: {phrase!r}")

    # The joke: perfect memory for trivia, failure at the core job.
    # A throwaway food comment survives 23 days; the calendar does not.
    if "cilantro" not in lowered or "23 days" not in lowered:
        errors.append("needs the trivial-memory setup: cilantro + 23 days")
    if "dentist" not in lowered or "boss" not in lowered:
        errors.append("needs the double-booking: dentist and boss")

    # Punchline is the collision itself, deadpan at the very end.
    if not lowered.endswith("both at 2pm today."):
        errors.append("punchline must end the line: 'both at 2pm today.'")

    if line.count(".") != 1 or not line.endswith("."):
        errors.append("must be one sentence ending with a period")
    if "!" in line or "?" in line:
        errors.append("deadpan ending: no exclamation or question marks")

    if line != line.strip():
        errors.append("no leading or trailing whitespace")

    return errors


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output"
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "output")


def write_fresh(path, text):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, text.encode("ascii"))
    finally:
        os.close(fd)
    os.chmod(path, 0o644)


def main():
    errors = validate(LINE)
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f" - {e}")
        return 1

    print(f"Line ({len(LINE)} chars): {LINE}")
    print(f"Number groups: {re.findall(r'[0-9]+', LINE)}")

    out = os.path.join(output_dir(), "entry.txt")
    write_fresh(out, LINE + "\n")

    with open(out, "r", encoding="ascii") as f:
        got = f.read()
    if got != LINE + "\n":
        print("ROUND-TRIP FAILED")
        return 1
    mode = oct(os.stat(out).st_mode & 0o777)
    print(f"Wrote {out} mode={mode} round-trip OK")

    here = os.path.dirname(os.path.abspath(__file__))
    committed = os.path.join(here, "entry.txt")
    if os.path.isfile(committed):
        with open(committed, "r", encoding="ascii") as f:
            c = f.read()
        if c != LINE + "\n":
            print("COMMITTED entry.txt MISMATCH")
            return 1
        print("Committed entry.txt matches")

    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Publish the one-line doomsday prediction to /output/entry.txt.

The make.fun gate for this bounty accepts a single line of UTF-8 text,
1 to 200 characters, not only whitespace. This program reads the
prediction from the entry.txt beside it, checks it against that gate,
writes it to /output/entry.txt and reads the file back to confirm the
bytes on disk are exactly the prediction that was checked.

The prediction is 119 characters (the em dash counts as one
character); it names a real date — February 29, 2028 is a leap day —
and gives the funny reason in the same line.
"""

import sys
from pathlib import Path

MAX_CHARS = 200
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_prediction() -> str:
    """Return the prediction, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read that
    strips whitespace would silently pass a file whose bytes differ
    from the text that was checked, so the shape is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line prediction "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check(prediction: str) -> None:
    problems = []
    if not prediction.strip():
        problems.append("entry is empty or whitespace only")
    if len(prediction) > MAX_CHARS:
        problems.append(
            f"entry is {len(prediction)} characters, over the {MAX_CHARS} limit"
        )
    if problems:
        raise ValueError("; ".join(problems))


def publish(prediction: str) -> Path:
    data = prediction.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        prediction = load_prediction()
        check(prediction)
        written = publish(prediction)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != prediction.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(prediction)
    print(
        f"({len(prediction)} characters, {len(prediction.encode('utf-8'))} bytes, "
        f"written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

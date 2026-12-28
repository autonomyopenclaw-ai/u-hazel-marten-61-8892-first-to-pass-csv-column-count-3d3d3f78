#!/usr/bin/env python3
"""Count CSV fields per line per the make.fun scanner rules."""

import os
import sys


def count_fields(line_bytes):
    """Count fields in one line per the brief's scanner.

    Rules (from the bounty):
      - A comma (U+002C) while outside quotes ends one field and starts the next.
      - A double-quote (U+0022) toggles the in-quotes flag wherever it stands,
        except a doubled double-quote inside quotes is consumed as a literal
        quote and leaves the flag on.
      - Field count = outside-quote commas + 1; an empty line has 1 field.
      - Only U+002C and U+0022 are special; backslashes, blanks and other
        scripts' punctuation are ordinary characters.
    """
    in_quotes = False
    count = 1
    i = 0
    n = len(line_bytes)
    while i < n:
        c = line_bytes[i]
        if c == 0x22:  # double-quote
            if in_quotes and i + 1 < n and line_bytes[i + 1] == 0x22:
                # doubled quote inside quotes: one literal quote, flag stays on
                i += 2
            else:
                in_quotes = not in_quotes
                i += 1
        elif c == 0x2C and not in_quotes:  # comma outside quotes
            count += 1
            i += 1
        else:
            i += 1
    return count


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    try:
        names = os.listdir(input_dir)
    except FileNotFoundError:
        names = []

    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break

    if in_name is None and names:
        in_name = names[0]

    if in_name is None:
        open(os.path.join(output_dir, "out.out"), "w").close()
        return

    input_path = os.path.join(input_dir, in_name)
    with open(input_path, "rb") as f:
        content = f.read()

    # Split on LF only. Files end with a trailing LF per spec.
    if content and content[-1:] == b"\n":
        content = content[:-1]
    lines = content.split(b"\n")

    out_name = in_name.replace(".in", ".out")
    output_path = os.path.join(output_dir, out_name)

    with open(output_path, "wb") as f:
        for line in lines:
            count = count_fields(line)
            f.write(str(count).encode("ascii"))
            f.write(b"\n")


if __name__ == "__main__":
    main()

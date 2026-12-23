"""Advent of Code 2026 - Day 08 solution."""

import math


def parse_spec(lines):
    """Read the password, start index and length from the input lines."""
    password = ""
    pw_start = 0
    pw_length = 0
    for line in lines:
        label, _, value = line.partition(": ")
        if label == "Seed":
            password = value
        elif label == "Password start":
            pw_start = int(value)
        elif label == "Password length":
            pw_length = int(value)
    return password, pw_start, pw_length


def char_at(password, position):
    """Return the character at 1-indexed position without building the string."""
    # every character past the seed was copied from an earlier position:
    # step N appended a block of N characters, the reverse of positions
    # N..2N-1 of the string as it stood; walking that copy backwards
    # shrinks any position until it lands inside the seed
    while position > len(password):
        # which block owns this position?  blocks add 1, 2, 3, ... characters,
        # so after step N the string is len(password) + N*(N+1)/2 long;
        # inverting that sum gives the smallest N that reaches the position
        remaining = position - len(password)
        step = (math.isqrt(8 * remaining + 1) - 1) // 2
        if step * (step + 1) // 2 < remaining:
            step += 1  # isqrt rounds down, so bump N at block boundaries
        # the string was this long before step N ran
        block_start = len(password) + (step - 1) * step // 2
        # where we sit inside the block, 0-based
        offset = position - block_start - 1
        # the block is reversed, so block offset j was copied from position
        # 2N-1-j: e.g. example position 60 hops to 10, then to 4 -> 'd'
        position = 2 * step - 1 - offset
    return password[position - 1]


def solve(lines, offset=0):
    """Extract the answer from the grown password."""
    password, pw_start, pw_length = parse_spec(lines)
    # part b shifts the window 100000000000000 positions further out
    start = pw_start + offset
    # each character costs a handful of hops, never a 100 TB string
    return "".join(char_at(password, start + i) for i in range(pw_length))


def main():
    """Run the solution on example.txt, then on input.txt."""
    for file_name in ("example.txt", "input.txt"):
        try:
            with open(file_name, encoding="utf-8") as file:
                lines = file.read().splitlines()
        except FileNotFoundError:
            print(f"file: {file_name}: not found, skipping")
            print()
            continue
        print(f"file: {file_name}")
        print(f"part a: {solve(lines)}")
        print(f"part b: {solve(lines, offset=100000000000000)}")
        print()


if __name__ == "__main__":
    main()

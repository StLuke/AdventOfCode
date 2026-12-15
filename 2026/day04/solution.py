"""Advent of Code 2026 - Day 04 solution."""

colors = ["r", "o", "y", "g", "b", "v"]
any_color = "?"


def count_unique_symbols(path):
    """Count the unique colors represented in a path, ignoring '?'."""
    return len({symbol for symbol in path if symbol in colors})


def find_min_path(path, length):
    """Build the length-sized min_path the path repeats, or False.

    Each path position fills the min_path slot at that position
    modulo the length: '?' overrides nothing, a color binds an
    unbound '?' slot exactly once, and a second, different color
    hitting a bound slot cannot be represented (False). A path
    containing only '?' symbols has min_path '?'.
    """
    if length == 0:
        return any_color
    min_path = [any_color] * length
    for position, symbol in enumerate(path):
        if symbol == any_color:
            continue
        slot = position % length
        if min_path[slot] == any_color:
            min_path[slot] = symbol
        elif min_path[slot] != symbol:
            return False
    return "".join(min_path)


def find_shortest_min_path(path):
    """Find the shortest min_path that builds the path.

    The length starts at the number of unique symbols in the path
    and increases until find_min_path succeeds; at the path's own
    length every symbol gets its own slot, so one always exists.
    """
    for length in range(count_unique_symbols(path), len(path) + 1):
        min_path = find_min_path(path, length)
        if min_path is not False:
            return min_path
    return False


def main():
    """Run solution A (per line) and B (one continuous path)."""
    for file_name in ("example.txt", "input.txt"):
        try:
            with open(file_name, encoding="utf-8") as file:
                lines = file.read().splitlines()
        except FileNotFoundError:
            print(f"file: {file_name}: not found, skipping")
            print()
            continue
        print(f"file: {file_name}")
        total = sum(len(find_shortest_min_path(line)) for line in lines)
        print(f"solution A: sum of min_path sizes: {total}")
        size = len(find_shortest_min_path("".join(lines)))
        print(f"solution B: continuous path min_path size: {size}")
        print()


if __name__ == "__main__":
    main()

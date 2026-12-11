"""Advent of Code 2026 - Day 01 solution."""

from collections import OrderedDict


def load_values(path):
    """Read the input file one value per line and return them as integers."""
    values = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                values.append(int(line))
    return values


def count_values(values):
    """Count occurrences of each value.

    The first occurrence of a key gets value 1; each repeat
    occurrence increases the value by 1.
    """
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return counts


def order_by_count(counts):
    """Return an OrderedDict sorted by value (count) in descending order."""
    return OrderedDict(
        sorted(counts.items(), key=lambda item: item[1], reverse=True)
    )


def multiply_top_keys(ordered_counts, top=3):
    """Multiply together the keys with the highest values."""
    result = 1
    for key in list(ordered_counts)[:top]:
        result *= key
    return result


def multiply_bottom_keys(ordered_counts, bottom=3):
    """Multiply together the keys with the lowest values."""
    result = 1
    for key in list(ordered_counts)[-bottom:]:
        result *= key
    return result


def main():
    """Run the solution for both parts."""
    values = load_values("input.txt")
    counts = count_values(values)
    ordered_counts = order_by_count(counts)
    print(ordered_counts)
    print(multiply_top_keys(ordered_counts))
    print(multiply_bottom_keys(ordered_counts))


if __name__ == "__main__":
    main()

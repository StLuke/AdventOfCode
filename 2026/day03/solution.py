"""Advent of Code 2026 - Day 03 solution."""


def load_matrices(lines):
    """Parse blank-line separated square matrices from the input lines.

    The first line of each matrix determines its size; the next
    size - 1 lines complete the matrix.
    """
    matrices = []
    i = 0
    while i < len(lines):
        if lines[i]:
            size = len(lines[i])
            matrices.append([list(line) for line in lines[i:i + size]])
            i += size
        else:
            i += 1
    return matrices


def count_squares(matrix):
    """Count all squares (axis-aligned or rotated) with '#' corners.

    Each square is counted once, through its canonical edge: the only
    edge running strictly right and not upward (vertical distance >= 0,
    horizontal distance > 0). The remaining corners are the edge
    rotated by 90 degrees: (row + horizontal, column - vertical) from
    each edge symbol. A vertical distance of 0 is the axis-aligned
    case; equal distances give diamonds.
    """
    size = len(matrix)
    corners = [(row, column)
               for row in range(size)
               for column, symbol in enumerate(matrix[row])
               if symbol == "#"]
    squares = 0
    for i, (row, column) in enumerate(corners):
        for row2, column2 in corners[i + 1:]:
            vertical = row2 - row
            horizontal = column2 - column
            if horizontal <= 0:
                continue
            r3, c3 = row + horizontal, column - vertical
            r4, c4 = row2 + horizontal, column2 - vertical
            if r4 < size and c3 >= 0 \
                    and matrix[r3][c3] == "#" and matrix[r4][c4] == "#":
                squares += 1
    return squares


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
        matrices = load_matrices(lines)
        print(f"file: {file_name}: {len(matrices)} matrices")
        for number, matrix in enumerate(matrices, start=1):
            print(f"matrix {number}: {count_squares(matrix)} squares")
        print()


if __name__ == "__main__":
    main()

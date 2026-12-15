"""Advent of Code 2026 - Day 06 solution."""

import math
import re


def load_graph(lines):
    """Parse 'A - B, C, D' lines into an undirected graph.

    Each line names one node and the nodes it connects to; the
    whole file is read so later lines can add connections to
    nodes seen earlier. Connections are stored in both directions.
    """
    graph = {}
    for line in lines:
        numbers = [int(number) for number in re.findall(r"\d+", line)]
        if not numbers:
            continue
        node, neighbors = numbers[0], numbers[1:]
        graph.setdefault(node, set()).update(neighbors)
        for neighbor in neighbors:
            graph.setdefault(neighbor, set()).add(node)
    return graph


def solve_matrix(graph):
    """Build the square matrix of nodes from the graph.

    A corner node (exactly two connections) starts at
    matrix[0][0]; its two neighbors fill matrix[0][1] and
    matrix[1][0], and their common neighbor fills matrix[1][1].
    The top row and the left column are then extended one cell
    at a time up to the far corners, each step one cell ahead of
    the second row and second column. With both borders known,
    the rest is filled cell by cell: each cell is the single
    unused node connected to both the cell above it and the cell
    to its left.
    """
    size = math.isqrt(len(graph))
    matrix = [[None] * size for _ in range(size)]
    placed = set()

    def place(row, col, node):
        matrix[row][col] = node
        placed.add(node)

    def common(a, b):
        """The single unplaced node connected to both a and b."""
        candidates = graph[a] & graph[b] - placed
        if len(candidates) != 1:
            raise ValueError(f"expected 1 candidate for {a}, {b}, found {sorted(candidates)}")
        return candidates.pop()

    def next_border(previous):
        """The single unplaced neighbor of a border cell."""
        candidates = graph[previous] - placed
        if len(candidates) != 1:
            raise ValueError(f"expected 1 candidate for {previous}, found {sorted(candidates)}")
        return candidates.pop()

    corner = min(node for node in graph if len(graph[node]) == 2)
    first, second = sorted(graph[corner])
    place(0, 0, corner)
    place(0, 1, first)
    place(1, 0, second)
    place(1, 1, common(first, second))

    for i in range(2, size):
        place(0, i, next_border(matrix[0][i - 1]))
        place(1, i, common(matrix[0][i], matrix[1][i - 1]))
        place(i, 0, next_border(matrix[i - 1][0]))
        place(i, 1, common(matrix[i][0], matrix[i - 1][1]))

    for row in range(2, size):
        for col in range(2, size):
            place(row, col, common(matrix[row - 1][col], matrix[row][col - 1]))

    return matrix


def find_position(matrix, node):
    """Return the (row, column) where a node sits in the matrix."""
    for row_index, row in enumerate(matrix):
        for col_index, value in enumerate(row):
            if value == node:
                return (row_index, col_index)
    return None


def rotate_90(matrix):
    """Rotate the matrix by 90 degrees clockwise."""
    return [list(row) for row in zip(*matrix[::-1])]


def flip_diagonal(matrix):
    """Flip the matrix mirror-wise over the diagonal axis."""
    return [list(row) for row in zip(*matrix)]


def check_anchors(matrix, anchors, shift):
    """True when every anchor node lands on its target after the shift."""
    for node, row, col in anchors:
        position = find_position(matrix, node)
        if position is None or (position[0] + shift[0], position[1] + shift[1]) != (row, col):
            return False
    return True


def orient_matrix(matrix, anchors):
    """Shift the first anchor onto its target, then rotate around it until the others match.

    The matrix is shifted so the first anchor node sits exactly
    on its target position, and every orientation keeps it pinned
    there. Up to four 90-degree rotations are tried; an
    orientation is accepted when every other anchor lands on its
    target. If no rotation works, the matrix is flipped
    mirror-wise over the diagonal axis and four more rotations
    are tried. Returns the oriented matrix and its shift, or
    (None, None) when no orientation works.
    """
    node, row, col = anchors[0]
    pin = (row, col)
    current = [row[:] for row in matrix]
    for step in range(8):
        if step == 4:
            current = flip_diagonal(current)
        position = find_position(current, node)
        shift = (pin[0] - position[0], pin[1] - position[1])
        print(f"attempt {step}: shift {shift} pins light {node} at {pin}")
        if check_anchors(current, anchors[1:], shift):
            return current, shift
        current = rotate_90(current)
    return None, None


def main():
    """Run the solutions on example.txt, then on input.txt."""
    anchors = [(1, 47, 30), (2, 29, 59), (3, 56, 35)]
    for file_name in ("example.txt", "input.txt"):
        try:
            with open(file_name, encoding="utf-8") as file:
                lines = file.read().splitlines()
        except FileNotFoundError:
            print(f"file: {file_name}: not found, skipping")
            print()
            continue
        print(f"file: {file_name}")
        graph = load_graph(lines)
        if not graph:
            print("no nodes found, skipping")
            print()
            continue
        try:
            matrix = solve_matrix(graph)
        except ValueError as error:
            print(f"cannot build matrix: {error}")
            print()
            continue
        matrix, shift = orient_matrix(matrix, anchors)
        if matrix is None:
            print("no orientation satisfies the anchors")
            print()
            continue
        for row in matrix:
            print(" ".join(str(node) for node in row))
        size = len(matrix)
        print(f"shift: {shift}")
        print(f"solution A: {matrix[size // 2][size // 2]}")
        position = find_position(matrix, 2026)
        print(f"solution B: ({position[0] + shift[0]}, {position[1] + shift[1]})")
        print()


if __name__ == "__main__":
    main()

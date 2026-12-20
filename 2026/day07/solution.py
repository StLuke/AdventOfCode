"""Advent of Code 2026 - Day 07 solution."""

import re
from fractions import Fraction


class Pos:
    """A pair of x, y coordinates."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Pos({self.x}, {self.y})"


class Entity:
    """A named point defined by exactly one of three relations."""

    def __init__(self, name, position=None, offset=None, reference=None, between=None):
        self.name = name
        self.position = position
        self.offset = offset
        self.reference = reference
        self.between = between


def parse_entities(lines):
    """Parse each line into an Entity."""
    entities = []
    for line in lines:
        if " is between " in line:
            name, rest = line.split(" is between ")
            first, second = rest.split(" and ")
            entity = Entity(name, between=[first, second])
        elif " is at " in line:
            name, coords = line.split(" is at ")
            numbers = [int(number) for number in coords.split(",")]
            entity = Entity(name, position=Pos(*numbers))
        elif " from " in line:
            left, reference = line.split(" from ")
            name, offset = left.split(" is ")
            # -?\d+ matches an optional minus sign followed by digits,
            # so it reads both "+17,-161" and "-91,+60" correctly
            numbers = [int(number) for number in re.findall(r"-?\d+", offset)]
            entity = Entity(name, offset=Pos(*numbers), reference=reference)
        else:
            continue
        entities.append(entity)
    return entities


def build_classes(entities):
    """Group names that provably refer to the same point."""
    # union-find: each class is a tree stored as name -> parent;
    # the tree root (its own parent) represents the whole class
    parent = {}

    def find(name):
        parent.setdefault(name, name)
        root = name
        while parent[root] != root:
            root = parent[root]
        # path compression: repoint every node on the path straight at the
        # root, so later finds walk at most one hop
        while parent[name] != root:
            parent[name], name = root, parent[name]
        return root

    def union(a, b):
        first, second = find(a), find(b)
        if first == second:
            return False
        parent[first] = second
        return True

    merged = True
    while merged:
        # fixpoint loop: each merge can enable further merges, so repeat
        # whole passes until one changes nothing (merged stays False)
        merged = False
        by_reference = {}  # (reference, offset) -> target
        by_target = {}  # (target, offset) -> reference
        by_pair = {}  # (first, second) -> target
        by_shared = {}  # (target, one ref) -> other ref
        for entity in entities:
            target = find(entity.name)
            if entity.position is not None:
                continue
            if entity.between is None:
                reference = find(entity.reference)
                offset = (entity.offset.x, entity.offset.y)
                if offset == (0, 0):  # zero offset: target is the reference
                    merged |= union(target, reference)
                    continue
                key = (reference, offset)
                if key in by_reference:  # same offset from the same reference
                    merged |= union(target, by_reference[key])
                else:
                    by_reference[key] = target
                key = (target, offset)
                if key in by_target:  # same offset to the same target
                    merged |= union(reference, by_target[key])
                else:
                    by_target[key] = reference
                continue
            # sorting the pair makes it order-independent, so (A, B)
            # and (B, A) collide in the dicts below
            first, second = sorted(find(name) for name in entity.between)
            if first == second:  # both references already one point
                merged |= union(target, first)
                continue
            if (first, second) in by_pair:  # between the same pair of references
                merged |= union(target, by_pair[(first, second)])
            else:
                by_pair[(first, second)] = target
            for ref, other in ((first, second), (second, first)):
                key = (target, ref)
                if key in by_shared:  # shared target and reference: other refs coincide
                    merged |= union(other, by_shared[key])
                else:
                    by_shared[key] = other
    return find, set(parent)


def whole(value):
    """Whole fractions become plain integers."""
    # Fraction normalizes itself, so denominator 1 means the value is whole
    return int(value) if value.denominator == 1 else value


def solve_system(entities, find):
    """Solve every class position as a system of linear equations."""
    # each row is one sparse equation: {variable: coefficient} plus (cx, cy);
    # a dict keeps only nonzero terms, so rows stay tiny however many names exist
    rows = []
    for entity in entities:
        target = find(entity.name)
        if entity.position is not None:
            row = {target: 1}  # x_target = px
            const = (entity.position.x, entity.position.y)
        elif entity.between is None:
            row = {target: 1}  # x_target - x_reference = dx
            # reading a missing variable as 0 lets the +1 and -1 cancel
            # when target and reference are the same class
            reference = find(entity.reference)
            row[reference] = row.get(reference, 0) - 1
            const = (entity.offset.x, entity.offset.y)
        else:
            row = {target: 2}  # 2 * x_target - x_first - x_second = 0
            for name in entity.between:
                member = find(name)
                row[member] = row.get(member, 0) - 1
            const = (0, 0)
        # if every coefficient cancelled, this line constrains nothing
        row = {member: coeff for member, coeff in row.items() if coeff}
        if row:
            rows.append([row, const])

    pivots = []
    while rows:
        rows = [entry for entry in rows if entry[0]]  # drop fully cancelled rows
        if not rows:
            break
        # pivot the equation with the fewest terms, and within it the variable
        # appearing in the fewest other equations: rarest-term pivoting keeps
        # the other rows from filling in with new terms as elimination proceeds
        row, const = rows.pop(min(range(len(rows)), key=lambda i: len(rows[i][0])))
        var = min(row, key=lambda member: sum(member in other[0] for other in rows))
        # Fraction is exact rational arithmetic: 1/3 stays 1/3, no float
        # rounding; scaling by 1/coeff makes the pivot coefficient exactly 1
        scale = Fraction(1, row.pop(var))
        row = {member: value * scale for member, value in row.items()}
        const = (const[0] * scale, const[1] * scale)
        # Gauss-Jordan elimination: subtract a multiple of the pivot equation
        # from every equation containing the variable, making it vanish there;
        # each pass turns one variable into a solved form
        for other in rows:
            if var not in other[0]:
                continue
            factor = other[0].pop(var)
            for member, value in row.items():
                total = other[0].get(member, 0) - factor * value
                if total:
                    other[0][member] = total
                elif member in other[0]:
                    del other[0][member]
            other[1] = (other[1][0] - factor * const[0], other[1][1] - factor * const[1])
        pivots.append((var, row, const))

    values = {}
    # back-substitution: each pivot's equation was expressed only in variables
    # eliminated before it, so walking in reverse has every value ready
    for var, row, const in reversed(pivots):
        point = list(const)
        for member, value in row.items():
            if member not in values:
                # an unknown term means the class floats freely - not determined
                point = None
                break
            point[0] -= value * values[member][0]
            point[1] -= value * values[member][1]
        if point is not None:
            values[var] = (whole(point[0]), whole(point[1]))
    return values


def resolve_entities(lines):
    """Resolve a position for every name the lines determine."""
    entities = parse_entities(lines)
    find, names = build_classes(entities)
    values = solve_system(entities, find)
    # values is keyed by class representative, so each name looks up its class
    positions = {}
    for name in names:
        root = find(name)
        if root in values:
            x, y = values[root]
            positions[name] = Pos(x, y)
    return positions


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
        positions = resolve_entities(lines)
        print(f"SHOVEL: {positions.get('SHOVEL')}")
        print(f"X: {positions.get('X')}")
        print()


if __name__ == "__main__":
    main()

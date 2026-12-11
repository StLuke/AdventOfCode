"""Advent of Code 2026 - Day 02 solution."""

path = "roygbv"
optimized_order = "rvbgyo"


def calculate_result(instruction):
    """Distance a robot walks from path position 0 to each letter's
    next waypoint (a distance of 0 means a full lap)."""
    result, pos = 0, 0
    for symbol in instruction:
        target = path.index(symbol)
        travel = (target - pos) % len(path) or len(path)
        result += travel
        pos = target
    return result


def optimize_instruction(instruction):
    """Rebuild the instruction grouped by letter, in optimized order."""
    keymap = {letter: instruction.count(letter) for letter in path}
    return "".join(letter * keymap[letter] for letter in optimized_order)


def main():
    """Run the solution on example.txt, then on input.txt."""
    for file_name in ("example.txt", "input.txt"):
        with open(file_name, encoding="utf-8") as file:
            instructions = file.read().splitlines()
        print(f"file: {file_name} | path: {path}")
        for instruction in instructions:
            optimized = optimize_instruction(instruction)
            result = calculate_result(instruction)
            optimized_result = calculate_result(optimized)
            print(f"{instruction} -> {result}"
                  f" -> {optimized} -> {optimized_result}")
        print()


if __name__ == "__main__":
    main()

"""Advent of Code 2026 - Day 05 solution."""

import re


def load_symbols(lines):
    """Parse each line into the symbols inside [] brackets."""
    symbols = []
    for line in lines:
        symbols.append(re.findall(r"\[(.*?)\]", line))
    return symbols


def classify_symbol(symbol):
    """Name a bracketed symbol as a tuple; numbers are kept in it."""
    if "oct" in symbol:
        return ("OCT",)
    if "bksp" in symbol:
        return ("BACK",)
    if "->" in symbol:
        return ("SUBS", *(int(n) for n in re.findall(r"\d+", symbol)))
    if "*" in symbol:
        return ("MULT", *(int(n) for n in re.findall(r"\d+", symbol)))
    if "/" in symbol:
        return ("DIV", *(int(n) for n in re.findall(r"\d+", symbol)))
    return ("DIGIT", int(symbol))


def calculate(value, symbol):
    """Apply one classified symbol to the displayed value.

    DIGIT appends the digit (a displayed 0 is replaced by it),
    MULT multiplies, DIV divides rounded down, SUBS replaces all
    instances of its first digit with its second, OCT replaces
    the value with the digits of its octal representation, and
    BACK removes the rightmost digit (a one-digit value becomes
    0, and 0 stays 0).
    """
    if symbol[0] == "DIGIT":
        return symbol[1] if value == 0 else value * 10 + symbol[1]
    if symbol[0] == "MULT":
        return value * symbol[1]
    if symbol[0] == "DIV":
        return value // symbol[1]
    if symbol[0] == "SUBS":
        return int(str(value).replace(str(symbol[1]), str(symbol[2])))
    if symbol[0] == "OCT":
        return int(format(value, "o"))
    if symbol[0] == "BACK":
        return value // 10
    return value


def expand(symbols, numbers, previous, limit=None):
    """Expand every number with every symbol, skipping duplicates.

    Returns (numbers, chains): numbers starts as a copy of the
    given numbers plus each new result; chains holds a
    (new number, previous instruction, applied instruction)
    entry for every new number, where the previous instruction
    is looked up in the given mapping (None when missing). A
    result above the limit (when given) is skipped as well.
    """
    result_numbers = list(numbers)
    chains = []
    for number in numbers:
        for symbol in symbols:
            new = calculate(number, symbol)
            if new in result_numbers:
                continue
            if limit is not None and new > limit:
                continue
            result_numbers.append(new)
            chains.append((new, previous.get(number), symbol))
    return result_numbers, chains


def start_level(symbols):
    """Build the first level from the DIGIT and leading-zero SUBS symbols.

    Returns (numbers, chains): numbers starts at 0 and collects
    the DIGIT digits and SUBS replacement digits; chains holds
    the (number, symbol) pair for each added number.
    """
    numbers = [0]
    chains = []
    for symbol in symbols:
        if symbol[0] == "DIGIT":
            numbers.append(symbol[1])
            chains.append((symbol[1], symbol))
        elif symbol[0] == "SUBS" and symbol[1] == 0:
            numbers.append(symbol[2])
            chains.append((symbol[2], symbol))
    return numbers, chains


def calculate_result(symbols):
    """Calculate the result from the classified symbols.

    The result is a list of three tuples, each holding two lists:
    the first collects the added numbers, the second collects
    the (number, previous instruction, applied instruction)
    chains. result[1] expands every number from result[0][0]
    with every symbol, and result[2] expands result[1][0] the
    same way; numbers already in the list are skipped.
    """
    result = [start_level(symbols)]
    previous = {number: symbol for number, symbol in result[0][1]}
    result.append(expand(symbols, result[0][0], previous))
    previous.update({chain[0]: chain for chain in result[1][1]})
    result.append(expand(symbols, result[1][0], previous))
    return result


def calculate_result_b(symbols):
    """Calculate solution B: expand levels until none adds a new number.

    Levels are built like solution A but keep expanding past
    result[2]; results above 9999 are skipped like duplicates,
    so the numbers are bounded and a level eventually repeats.
    Returns all levels, the last one holding every reachable
    number.
    """
    result = [start_level(symbols)]
    previous = {number: symbol for number, symbol in result[0][1]}
    while True:
        numbers, chains = expand(symbols, result[-1][0], previous, limit=9999)
        if not chains:
            break
        result.append((numbers, chains))
        previous.update({chain[0]: chain for chain in chains})
    return result


def main():
    """Run solutions A and B on example.txt, then on input.txt."""
    for file_name in ("example.txt", "input.txt"):
        try:
            with open(file_name, encoding="utf-8") as file:
                lines = file.read().splitlines()
        except FileNotFoundError:
            print(f"file: {file_name}: not found, skipping")
            print()
            continue
        print(f"file: {file_name}")
        for symbols in load_symbols(lines):
            classified = [classify_symbol(symbol) for symbol in symbols]
            result = calculate_result(classified)
            result_b = calculate_result_b(classified)
            print(f"instructions: {classified}")
            print(f"solution A: {sum(result[2][0])}")
            print(f"solution B: {sum(result_b[-1][0])} ({len(result_b)} levels)")
            print()
        print()


if __name__ == "__main__":
    main()

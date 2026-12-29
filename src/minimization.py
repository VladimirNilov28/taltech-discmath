"""Minimization of the partially defined Boolean function (task 2).

Every term, implicant and cover is a SymPy expression, so each result can be
rendered as a formula. Row indices 0..15 are used only as input data.

Variables follow src/function.py: x1 is the leftmost bit of a row index.
"""

from itertools import combinations

from sympy import And, Integer, Not, Or, Symbol, false, symbols, to_cnf

X = symbols("x1:5")  # (x1, x2, x3, x4)
N_VARIABLES = len(X)
GRAY_ORDER = (0, 1, 3, 2)
RECTANGLE_SIZES = (1, 2, 4)  # a rectangle in a 4x4 map has 1, 2 or 4 cells per side
VOLATILE_CELL = Symbol("—")


def row_assignment(index: int) -> dict:
    """Map each variable to its bit, for example 6 -> {x1: 0, x2: 1, x3: 1, x4: 0}."""
    bits = format(index, f"0{N_VARIABLES}b")
    return {x: int(bit) for x, bit in zip(X, bits, strict=True)}


def minterm(index: int):
    """Term that is 1 on exactly one row: x if the bit is 1, Not(x) if it is 0."""
    bits = format(index, f"0{N_VARIABLES}b")
    return And(*(x if bit == "1" else Not(x) for x, bit in zip(X, bits, strict=True)))


def value_at(expression, index: int) -> bool:
    """Value of a SymPy expression on the row ``index``."""
    # SymPy returns 1/0 or true/false depending on the expression; bool() handles both.
    return bool(expression.subs(row_assignment(index)))


def merge(first, second):
    """Merge two terms that differ in exactly one literal, else None.

    x1*x2*x3 and x1*x2*Not(x3) merge into x1*x2 (the literal x3 disappears).
    """
    literals_first = set(first.args)
    literals_second = set(second.args)
    only_first = literals_first - literals_second
    only_second = literals_second - literals_first
    if len(only_first) != 1 or len(only_second) != 1:
        return None
    (lit_first,) = only_first
    (lit_second,) = only_second
    if Not(lit_first) != lit_second:
        return None
    return And(*(literals_first & literals_second))


def merge_level(terms: set) -> tuple[set, set]:
    """One McCluskey step: the merged terms and the terms that were merged."""
    merged_terms = set()
    used = set()
    for first, second in combinations(terms, 2):
        merged = merge(first, second)
        if merged is not None:
            merged_terms.add(merged)
            used.update({first, second})
    return merged_terms, used


def mccluskey_levels(region: set[int]) -> list[set]:
    """All levels of McCluskey merging: the minterms, then the merged terms."""
    levels = []
    current = {minterm(index) for index in region}
    while current:
        levels.append(current)
        current, _ = merge_level(current)
    return levels


def prime_implicants(region: set[int]) -> set:
    """All prime implicants of a region of rows (McCluskey merging)."""
    primes = set()
    current = {minterm(index) for index in region}
    while current:
        next_level, used = merge_level(current)
        primes |= current - used
        current = next_level
    return primes


def minimal_cover(primes: set, ones: set[int]):
    """Smallest Or of prime implicants that is 1 on every row in ``ones``.

    Ties are broken by the fewest literals.
    """
    if not ones:
        return false
    candidates = sorted(primes, key=str)
    for size in range(1, len(candidates) + 1):
        best = None
        for chosen in combinations(candidates, size):
            if all(any(value_at(term, i) for term in chosen) for i in ones):
                cost = sum(len(term.args) for term in chosen)
                if best is None or cost < best[0]:
                    best = (cost, chosen)
        if best is not None:
            return Or(*best[1])
    return false


def minimal_dnf(one_domain, volatile_domain):
    """MDNF: 1 on the one-domain, may use volatile rows as 1."""
    ones = {int(i) for i in one_domain}
    region = ones | {int(i) for i in volatile_domain}
    return minimal_cover(prime_implicants(region), ones)


def minimal_cnf(zero_domain, volatile_domain):
    """MCNF through duality: MCNF(f) = not MDNF(not f).

    The zeros of f are the ones of not f, so the same method applies.
    """
    dnf_of_negation = minimal_dnf(zero_domain, volatile_domain)
    return to_cnf(Not(dnf_of_negation))


def karnaugh_grid() -> list[list[int]]:
    """Row indices arranged as a 4x4 Karnaugh map: rows x1x2, columns x3x4"""
    return [[4 * row + col for col in GRAY_ORDER] for row in GRAY_ORDER]


def karnaugh_values(one_domain, zero_domain, volatile_domain) -> list[list]:
    """Value of every cell of the Karnaugh map: 1, 0 or the volatile dash."""
    ones = {int(i) for i in one_domain}
    zeros = {int(i) for i in zero_domain}
    volatile = {int(i) for i in volatile_domain}

    def value(index: int):
        if index in ones:
            return Integer(1)
        if index in zeros:
            return Integer(0)
        if index in volatile:
            return VOLATILE_CELL
        raise ValueError(f"row {index} belongs to no domain")

    return [[value(index) for index in row] for row in karnaugh_grid()]


def rectangle(row: int, col: int, height: int, width: int) -> frozenset[int]:
    """Indices of the rectangle with top-left corner (row, col), wrapping at edges."""
    grid = karnaugh_grid()
    return frozenset(
        grid[(row + dr) % 4][(col + dc) % 4]
        for dr in range(height)
        for dc in range(width)
    )


def term_of_cells(cells: frozenset[int]):
    """Term that is 1 exactly on ``cells`` (a rectangle is a subcube).

    A variable is kept when it has the same bit in every cell; otherwise it
    disappears from the term.
    """
    bit_rows = [format(index, f"0{N_VARIABLES}b") for index in cells]
    literals = []
    for position, variable in enumerate(X):
        bits = {row[position] for row in bit_rows}
        if bits == {"1"}:
            literals.append(variable)
        elif bits == {"0"}:
            literals.append(Not(variable))
    return And(*literals)


def karnaugh_groups(one_domain, volatile_domain) -> set:
    """Prime rectangles of the map that hold only ones and volatile cells.

    Returns the same terms as prime_implicants on the same region.
    """
    allowed = {int(i) for i in one_domain} | {int(i) for i in volatile_domain}
    candidates = set()
    for height in RECTANGLE_SIZES:
        for width in RECTANGLE_SIZES:
            for row in range(4):
                for col in range(4):
                    cells = rectangle(row, col, height, width)
                    if cells <= allowed:
                        candidates.add(cells)
    # A group is prime when no other allowed group contains it.
    primes = {
        cells for cells in candidates if not any(cells < other for other in candidates)
    }
    return {term_of_cells(cells) for cells in primes}


def karnaugh_mdnf(one_domain, volatile_domain):
    """MDNF read from the Karnaugh map: smallest cover of the ones by groups."""
    ones = {int(i) for i in one_domain}
    return minimal_cover(karnaugh_groups(one_domain, volatile_domain), ones)

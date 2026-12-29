"""Reed-Muller (Zhegalkin) polynomial of a fully defined function (task 2, item 10).

The method follows the lecturer (slides 169-173): cover the ONE-domain by
disjoint groups, so that every one-vector is covered exactly once. Then each
group is a term; a disjunction of disjoint terms equals their exclusive OR.
Negated literals are replaced by x = not x XOR 1, and the products are expanded
modulo 2 (x*x = x). The result has only straight literals and XOR.

A polynomial is a set of monomials; a monomial is a frozenset of variable
positions 0..3 (x1..x4). The empty monomial is the constant 1.
"""

from itertools import product

from src.minimization import X, value_at
from src.normal_forms import true_rows

PATTERNS = ["".join(p) for p in product("01-", repeat=len(X)) if p != ("-",) * len(X)]


def cube_rows(pattern) -> set[int]:
    """Rows (0..15) covered by a cube, for example "1-0-" means x1 and not x3."""
    rows = set()
    for index in range(16):
        bits = [(index >> (len(X) - 1 - k)) & 1 for k in range(len(X))]
        if all(p == "-" or int(p) == b for p, b in zip(pattern, bits, strict=True)):
            rows.add(index)
    return rows


def disjoint_cover(ones: set[int]) -> list[str]:
    """A cover of ``ones`` by disjoint cubes, with the fewest negations, then fewest terms.

    Every row of ``ones`` is covered exactly once, and no cube covers a row outside ``ones``.
    """
    cubes = [(p, cube_rows(p)) for p in PATTERNS]
    cubes = [(p, rows) for p, rows in cubes if rows <= ones]
    best = None

    def search(uncovered: set[int], chosen: list[str]) -> None:
        nonlocal best
        if not uncovered:
            negations = sum(p.count("0") for p in chosen)
            key = (negations, len(chosen))
            if best is None or key < best[0]:
                best = (key, list(chosen))
            return
        row = min(uncovered)
        for pattern, rows in cubes:
            if row in rows and rows <= uncovered:
                search(uncovered - rows, chosen + [pattern])

    search(set(ones), [])
    if best is None:
        raise ValueError("no disjoint cover exists")
    return best[1]


def term_polynomial(pattern: str) -> set:
    """Polynomial of one cube: x -> x, not x -> x XOR 1, product modulo 2."""
    term = {frozenset()}
    for position, bit in enumerate(pattern):
        if bit == "-":
            continue
        factor = (
            {frozenset({position})}
            if bit == "1"
            else {frozenset({position}), frozenset()}
        )
        product_terms: set = set()
        for left in term:
            for right in factor:
                product_terms ^= {left | right}
        term = product_terms
    return term


def reed_muller_polynomial(cover) -> frozenset:
    """XOR of the term polynomials of a disjoint cover."""
    total: set = set()
    for pattern in cover:
        total ^= term_polynomial(pattern)
    return frozenset(total)


def polynomial_value(polynomial, index: int) -> int:
    """Value of a polynomial on row ``index`` (0..15)."""
    total = 0
    for monomial in polynomial:
        bits = [(index >> (len(X) - 1 - k)) & 1 for k in range(len(X))]
        total ^= int(all(bits[k] for k in monomial))
    return total


def reed_muller_of(expression) -> tuple[list[str], frozenset]:
    """The disjoint cover and the Reed-Muller polynomial of a fully defined expression."""
    cover = disjoint_cover(true_rows(expression))
    return cover, reed_muller_polynomial(cover)


def check_against(expression, polynomial) -> bool:
    """Rule: the polynomial equals the expression on all 16 rows."""
    return all(
        polynomial_value(polynomial, i) == int(bool(value_at(expression, i)))
        for i in range(16)
    )

"""Residual functions (subfunctions) of a partially defined function (task 2, item 9).

A residual function is the function that remains when some variables are fixed
to constants. Its truth table lists the free variables, so it has 2^k rows for k
free variables, even when some of them are not essential.

Every result is a SymPy expression or a plain list of rows, so it can be rendered.
"""

from itertools import product

from sympy import false, true

from src.minimization import X, minimal_dnf, value_at
from src.shannon_expansion import cofactor


def free_variables(assignment: dict) -> list:
    """The variables that are not fixed by ``assignment``, in order x1..x4."""
    return [variable for variable in X if variable not in assignment]


def residual_table(expression, assignment: dict) -> list:
    """Truth table of the residual function over its free variables.

    Returns a list of (bits, value) pairs, where ``bits`` is a tuple of 0/1 for
    the free variables in order, and ``value`` is 0 or 1. There are 2^k rows.
    """
    free = free_variables(assignment)
    rows = []
    for bits in product((0, 1), repeat=len(free)):
        point = {**assignment, **dict(zip(free, bits, strict=True))}
        index = sum(point[variable] << (len(X) - 1 - k) for k, variable in enumerate(X))
        rows.append((bits, int(bool(value_at(expression, index)))))
    return rows


def row_matches(index: int, assignment: dict) -> bool:
    """True if row ``index`` (0..15) has the values fixed by ``assignment``."""
    return all(
        ((index >> (len(X) - 1 - X.index(variable))) & 1) == value
        for variable, value in assignment.items()
    )


def residual_mdnf(expression, assignment: dict):
    """Minimal DNF of the residual function (McCluskey), or ``true``/``false``.

    Rows that disagree with ``assignment`` are don't-care, so the result does not
    use the fixed variables.
    """
    residual = cofactor(expression, assignment)
    if is_constant(residual):
        return residual
    matching = {index for index in range(16) if row_matches(index, assignment)}
    ones = {index for index in matching if value_at(expression, index)}
    return minimal_dnf(ones, set(range(16)) - matching)


def is_constant(residual) -> bool:
    """True if the residual function is the constant 0 or 1."""
    return residual in (true, false)


def essential_variables(expression, assignment: dict) -> list:
    """Free variables that change the residual function for some row.

    A variable is essential if flipping it changes the value on at least one row.
    """
    free = free_variables(assignment)
    table = dict(residual_table(expression, assignment))
    essential = []
    for position, variable in enumerate(free):
        for bits, value in table.items():
            flipped = list(bits)
            flipped[position] = 1 - flipped[position]
            if table[tuple(flipped)] != value:
                essential.append(variable)
                break
    return essential

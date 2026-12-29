"""Shannon expansion of a partially defined function (task 2, items 7-8).

Subfunctions (cofactors) are obtained by fixing variables to constants. The
disjunctive Shannon expansion is the OR of, for every assignment of the chosen
variables, the literals of that assignment AND the subfunction at it.

Every result is a SymPy expression, so it can be rendered as a formula.
"""

from itertools import product

from sympy import And, Not, Or, false, simplify_logic, true

from src.minimization import X
from src.normal_forms import dnf_terms


def literal_of(variable, value: int):
    """The literal that is 1 when ``variable`` has ``value``."""
    return variable if value else Not(variable)


def cofactor(expression, assignment: dict):
    """Subfunction of ``expression`` with the variables in ``assignment`` fixed.

    ``assignment`` maps variables to 0 or 1, for example {x2: 1}. The result is
    simplified to a DNF.
    """
    fixed = {
        variable: (true if value else false) for variable, value in assignment.items()
    }
    return simplify_logic(expression.subs(fixed), form="dnf")


def occurrences(expression) -> dict:
    """How many terms of the DNF of ``expression`` contain each variable.

    A variable and its negation count as one variable.
    """
    terms = dnf_terms(expression)
    return {
        variable: sum(1 for term in terms if variable in term.free_symbols)
        for variable in X
    }


def most_frequent(expression) -> list:
    """The variables that occur most often in the DNF (all of them if tied)."""
    counts = occurrences(expression)
    highest = max(counts.values())
    return [variable for variable in X if counts[variable] == highest]


def subfunctions(expression, variables) -> dict:
    """Map every assignment of ``variables`` (a tuple of 0/1) to its subfunction."""
    return {
        values: cofactor(expression, dict(zip(variables, values, strict=True)))
        for values in product((0, 1), repeat=len(variables))
    }


def shannon_expansion(expression, variables):
    """Disjunctive Shannon expansion of ``expression`` over ``variables``.

    One term per assignment: the literals of the assignment AND its subfunction.
    """
    parts = subfunctions(expression, variables)
    terms = []
    for values, part in parts.items():
        literals = [
            literal_of(variable, value)
            for variable, value in zip(variables, values, strict=True)
        ]
        terms.append(And(*literals, part))
    return Or(*terms)


def item7_variables(expression) -> list:
    """Variables for item 7 of the homework.

    The most frequent variables: one if it is unique, two or three if they are
    tied, and all four if all of them are tied (that is the full expansion).
    """
    return most_frequent(expression)


def item8_size(item7_count: int) -> int:
    """How many variables item 8 uses, given how many item 7 used.

    Item 8 uses two free variables, unless item 7 already used two: then item 8
    uses one free variable.
    """
    if item7_count not in (1, 2, 3, 4):
        raise ValueError(f"item 7 uses 1 to 4 variables, got {item7_count}")
    return 1 if item7_count == 2 else 2


def item7_expansion(expression):
    """Shannon expansion of item 7: over ``item7_variables(expression)``."""
    return shannon_expansion(expression, item7_variables(expression))

"""Normal forms for task 2, items 4-6: expansion, complete and reduced forms.

Every result is a SymPy expression, so it can be rendered as a formula.
"""

from itertools import product

from sympy import And, Not, Or, false, to_cnf

from src.minimization import prime_implicants, value_at


def literals_of(clause) -> tuple:
    """Literals of a clause (an Or), or of a single literal."""
    return clause.args if isinstance(clause, Or) else (clause,)


def expand_clauses(clauses) -> list:
    """Distributive law: choose one literal from every clause, join the choices with And.

    (a | b) & (c | d) gives the terms a&c, a&d, b&c, b&d (in this order).
    The result is a list of terms, one for each choice, before simplification.
    """
    return [And(*choice) for choice in product(*(literals_of(c) for c in clauses))]


def term_literals(term) -> frozenset:
    """The set of literals of a term, for example {x1, Not(x3)}.

    A term is an And of literals; a term with one literal is just that literal.
    """
    return frozenset(term.args if isinstance(term, And) else (term,))


def has_contradiction(term) -> bool:
    """True if a term contains some literal together with its negation."""
    literals = term_literals(term)
    return any(Not(literal) in literals for literal in literals)


def simplify_steps(terms) -> list:
    """Simplify a list of terms (a DNF) and record every step.

    Returns a list of (name, terms) pairs. Each list of terms is the same
    function as the first one; only the shape changes.
    """
    steps = [("expanded", list(terms))]

    # x & ~x = 0: a term with a contradiction is always 0, so drop it.
    current = [term for term in terms if not has_contradiction(term)]
    steps.append(("contradictions removed", current))

    # x | x = x: keep the first copy of every repeated term.
    current = list(dict.fromkeys(current))
    steps.append(("duplicates removed", current))

    # x | x*y = x: a term whose literals contain a shorter term's literals is absorbed.
    current = [
        term
        for term in current
        if not any(term_literals(other) < term_literals(term) for other in current)
    ]
    steps.append(("absorbed", current))
    return steps


def dnf_terms(expression) -> list:
    """The terms of a DNF (an Or of terms, or a single term)."""
    if expression == false:
        return []
    return list(expression.args) if isinstance(expression, Or) else [expression]


def same_terms(first, second) -> bool:
    """True if two DNFs have exactly the same terms (the same expression)."""
    return set(first) == set(second)


def differing_rows(first, second) -> set[int]:
    """Rows (0..15) where two expressions have different values."""
    return {i for i in range(16) if value_at(first, i) != value_at(second, i)}


def true_rows(expression) -> set[int]:
    """Rows (0..15) where an expression is 1."""
    return {i for i in range(16) if value_at(expression, i)}


def covers_exactly(terms, ones: set[int]) -> bool:
    """True if the terms are 1 on exactly the rows in ``ones``."""
    return {i for i in range(16) if any(value_at(t, i) for t in terms)} == ones


def complete_dnf(expression):
    """Complete DNF: the Or of all prime implicants of the function ``expression`` defines."""
    primes = sorted(prime_implicants(true_rows(expression)), key=str)
    return Or(*primes)


def complete_cnf(expression):
    """Complete CNF: the dual of the complete DNF of the negation (zeros as ones)."""
    zeros = set(range(16)) - true_rows(expression)
    primes = sorted(prime_implicants(zeros), key=str)
    return to_cnf(Not(Or(*primes)))


def _one_step_changes(state: frozenset):
    """Forms reached by deleting one term, or one literal from one term."""
    for term in state:
        rest = state - {term}
        yield rest
        literals = term_literals(term)
        if len(literals) > 1:
            for literal in literals:
                yield rest | {And(*(literals - {literal}))}


def _literal_total(state: frozenset) -> int:
    return sum(len(term_literals(term)) for term in state)


def reduced_dnf(expression):
    """Reduced DNF: the shortest form reachable from the complete DNF.

    Start from the complete DNF. Delete a term or a literal only if the function
    stays the same, search all such forms, and keep the one with the fewest
    terms, then the fewest literals.
    """
    ones = true_rows(expression)
    start = frozenset(prime_implicants(ones))
    valid = {start}
    frontier = [start]
    while frontier:
        state = frontier.pop()
        for neighbour in _one_step_changes(state):
            if neighbour not in valid and covers_exactly(neighbour, ones):
                valid.add(neighbour)
                frontier.append(neighbour)
    best = min(valid, key=lambda state: (len(state), _literal_total(state)))
    return Or(*sorted(best, key=str))

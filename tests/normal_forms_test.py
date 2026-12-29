"""Tests for task 2, items 4-6. Each proof is also written to build/proofs/."""

from itertools import product
from math import prod

from sympy import And, Not, Or, symbols

from src import latex as tex
from src.function import dont_care, one_domain, zero_domain
from src.minimization import karnaugh_mdnf, minimal_cnf, value_at
from src.normal_forms import (
    complete_cnf,
    complete_dnf,
    covers_exactly,
    differing_rows,
    dnf_terms,
    expand_clauses,
    reduced_dnf,
    same_terms,
    simplify_steps,
    term_literals,
    true_rows,
)
from tests.proof import record

x1, x2, x3, x4 = symbols("x1:5")
VARIABLES = (x1, x2, x3, x4)


def mdnk():
    return karnaugh_mdnf(one_domain, dont_care)


def mknk():
    return minimal_cnf(zero_domain, dont_care)


def simplified_mknk_dnf():
    final = simplify_steps(expand_clauses(list(mknk().args)))[-1][1]
    return Or(*final)


def all_implicants(ones: set[int]) -> list:
    """Brute-force oracle: every term that is 1 only on rows in ``ones``."""
    found = []
    for pattern in product("01-", repeat=4):
        literals = []
        for variable, bit in zip(VARIABLES, pattern, strict=True):
            if bit == "1":
                literals.append(variable)
            elif bit == "0":
                literals.append(Not(variable))
        if literals:
            term = And(*literals)
            if true_rows(term) <= ones and true_rows(term):
                found.append(term)
    return found


def is_prime(term, ones: set[int]) -> bool:
    """A term is prime if deleting any one literal makes it cover a row outside ``ones``."""
    literals = term_literals(term)
    for literal in literals:
        shorter = literals - {literal}
        if shorter and true_rows(And(*shorter)) <= ones:
            return False
    return True


def brute_force_primes(ones: set[int]) -> set:
    """Oracle: every implicant of ``ones`` that is prime."""
    return {term for term in all_implicants(ones) if is_prime(term, ones)}


# ---- item 4: expansion, simplification, comparison -------------------------


def test_expansion_of_two_small_clauses():
    # (x1 | x2) & (x3 | x4) -> x1&x3, x1&x4, x2&x3, x2&x4
    terms = expand_clauses([Or(x1, x2), Or(x3, x4)])
    assert terms == [And(x1, x3), And(x1, x4), And(x2, x3), And(x2, x4)]


def test_expansion_keeps_the_function_on_every_row():
    clauses = [Or(x1, Not(x2)), Or(x2, x3, x4)]
    terms = expand_clauses(clauses)
    for index in range(16):
        product_value = all(value_at(c, index) for c in clauses)
        assert product_value == any(value_at(t, index) for t in terms)


def test_number_of_terms_is_product_of_clause_sizes():
    clauses = [Or(x1, x2), Or(x3, x4, Not(x1)), Or(x2, Not(x4))]
    assert len(expand_clauses(clauses)) == prod(len(c.args) for c in clauses)


def test_simplify_example_x1_or_x2_and_x1_or_x3():
    # (x1 | x2)(x1 | x3) = x1 | x2*x3
    steps = simplify_steps(expand_clauses([Or(x1, x2), Or(x1, x3)]))
    assert set(steps[-1][1]) == {x1, And(x2, x3)}


def test_simplify_example_with_contradiction_and_absorption():
    # (x1 | x2)(~x1 | x2) = x2
    steps = simplify_steps(expand_clauses([Or(x1, x2), Or(Not(x1), x2)]))
    assert steps[1][0] == "contradictions removed"
    assert set(steps[-1][1]) == {x2}


def test_every_simplification_step_keeps_the_function():
    expanded = expand_clauses(list(mknk().args))
    for name, terms in simplify_steps(expanded):
        for index in range(16):
            assert value_at(mknk(), index) == any(value_at(t, index) for t in terms), (
                name
            )


def test_simplified_mknk_is_the_same_function_as_mknk():
    dnf = simplified_mknk_dnf()
    for index in range(16):
        assert value_at(dnf, index) == value_at(mknk(), index)


def test_simplified_mknk_is_not_the_same_expression_as_mdnk():
    assert not same_terms(dnf_terms(simplified_mknk_dnf()), dnf_terms(mdnk()))


def test_simplified_mknk_differs_from_mdnk_only_on_volatile_rows():
    # Hand-checked: rows 13 and 15 are the only disagreement (see 02 Section 2.4).
    differ = differing_rows(simplified_mknk_dnf(), mdnk())
    assert differ == {13, 15}
    assert differ <= {int(i) for i in dont_care}


def test_proof_item4_comparison():
    dnf = simplified_mknk_dnf()
    record(
        "item4-comparison",
        "The DNF obtained from MKNK is the same function as MKNK. Its terms are "
        "not the same as the terms of MDNK, and the two functions differ only on "
        "the volatile rows listed below.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{DNF from MKNK}", tex.mdnf(dnf)),
                    (r"\text{terms}", str(len(dnf_terms(dnf)))),
                    (r"\text{MDNK terms}", str(len(dnf_terms(mdnk())))),
                    (r"D", tex.finite_set(sorted(differing_rows(dnf, mdnk())))),
                ]
            )
        ),
    )


# ---- item 5: complete DNF and reduced DNF ----------------------------------


def test_complete_dnf_is_the_function_of_mdnk():
    cdnf = complete_dnf(mdnk())
    assert true_rows(cdnf) == true_rows(mdnk())


def test_complete_dnf_terms_are_exactly_the_prime_implicants():
    # Independent oracle: enumerate all 81 patterns and keep the prime ones.
    ones = true_rows(mdnk())
    assert set(dnf_terms(complete_dnf(mdnk()))) == brute_force_primes(ones)


def test_reduced_dnf_is_the_same_function():
    rdnf = reduced_dnf(mdnk())
    assert true_rows(rdnf) == true_rows(mdnk())


def test_reduced_dnf_cannot_lose_a_term_or_a_literal():
    # Rule check: every single deletion changes the function.
    ones = true_rows(mdnk())
    terms = frozenset(dnf_terms(reduced_dnf(mdnk())))
    for term in terms:
        assert not covers_exactly(terms - {term}, ones)
        literals = term_literals(term)
        for literal in literals:
            shorter = And(*(literals - {literal}))
            if len(literals) > 1:
                assert not covers_exactly((terms - {term}) | {shorter}, ones)


def test_reduced_dnf_is_not_longer_than_complete_dnf():
    complete = dnf_terms(complete_dnf(mdnk()))
    reduced = dnf_terms(reduced_dnf(mdnk()))
    assert len(reduced) <= len(complete)
    assert sum(len(term_literals(t)) for t in reduced) <= sum(
        len(term_literals(t)) for t in complete
    )


def test_proof_item5_complete_and_reduced_dnf():
    cdnf = complete_dnf(mdnk())
    rdnf = reduced_dnf(mdnk())
    record(
        "item5-dnf",
        "Complete DNF: the disjunction of all prime implicants of MDNK's function.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{Complete DNF}", tex.mdnf(cdnf)),
                    (r"\text{prime implicants}", str(len(dnf_terms(cdnf)))),
                ]
            )
        ),
        "Reduced DNF: delete terms and literals while the function stays the same.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{Reduced DNF}", tex.mdnf(rdnf)),
                    (r"\text{terms}", str(len(dnf_terms(rdnf)))),
                ]
            )
        ),
    )


# ---- item 6: complete CNF ---------------------------------------------------


def test_complete_cnf_is_the_function_of_mknk():
    ccnf = complete_cnf(mknk())
    for index in range(16):
        assert value_at(ccnf, index) == value_at(mknk(), index)


def test_every_clause_of_complete_cnf_is_a_prime_implicate():
    # Rule check: removing any literal from a clause changes the function.
    ccnf = complete_cnf(mknk())
    clauses = list(ccnf.args)
    for position, clause in enumerate(clauses):
        others = clauses[:position] + clauses[position + 1 :]
        for literal in clause.args:
            shorter = Or(*(other for other in clause.args if other != literal))
            changed = And(*others, shorter)
            assert any(value_at(changed, i) != value_at(ccnf, i) for i in range(16))


def test_proof_item6_complete_cnf():
    ccnf = complete_cnf(mknk())
    record(
        "item6-cnf",
        "Complete CNF: the conjunction of all prime implicates of MKNK's function.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{Complete CNF}", tex.mknf(ccnf)),
                    (r"\text{clauses}", str(len(list(ccnf.args)))),
                ]
            )
        ),
    )


def test_proof_item4_steps():
    steps = simplify_steps(expand_clauses(list(mknk().args)))
    rows = [(rf"\text{{{name}}}", str(len(terms))) for name, terms in steps]
    rows.append((r"\text{result}", tex.mdnf(Or(*steps[-1][1]))))
    record(
        "item4-steps",
        "Number of terms after each step of the expansion and simplification of MKNK.",
        tex.display(tex.aligned(rows)),
    )


def test_proof_item4_truth_tables():
    """Truth tables of MDNK, of the DNF from MKNK and of MKNK on all 16 rows."""
    dnf = simplified_mknk_dnf()
    lines = [
        r"\begin{array}{c|cccc|c|c|c}",
        r"N & x_1 & x_2 & x_3 & x_4 & \text{MDNK} & \text{DNF} & \text{MKNK} \\",
        r"\hline",
    ]
    for index in range(16):
        bits = format(index, "04b")
        values = [
            int(bool(value_at(expression, index)))
            for expression in (mdnk(), dnf, mknk())
        ]
        cells = " & ".join(bits) + " & " + " & ".join(map(str, values))
        lines.append(f"{index} & {cells} \\\\")
    lines.append(r"\end{array}")
    record(
        "item4-truth-tables",
        "Truth tables of the three forms. The DNF from MKNK agrees with MKNK on "
        "every row. MDNK differs on rows 13 and 15.",
        tex.display("\n".join(lines)),
    )


def test_proof_item5_removed_term():
    """The term that the complete DNF has and the reduced DNF does not need."""
    complete = set(dnf_terms(complete_dnf(mdnk())))
    reduced = set(dnf_terms(reduced_dnf(mdnk())))
    removed = complete - reduced
    assert len(removed) == 1
    (term,) = removed
    record(
        "item5-removed-term",
        "The complete DNF has one term more than the reduced DNF. The term is not "
        "needed to cover the ones of MDNK's function.",
        tex.display(tex.aligned([(r"\text{not needed}", tex.mdnf(term))])),
    )

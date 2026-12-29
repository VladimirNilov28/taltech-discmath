"""Tests for task 2, item 10 (Reed-Muller polynomial). Proofs go to build/proofs/."""

from itertools import combinations

from sympy import And, Not

from src import latex as tex
from src.function import dont_care, one_domain
from src.minimization import X, karnaugh_mdnf, value_at
from src.normal_forms import true_rows
from src.reed_muller import (
    check_against,
    cube_rows,
    disjoint_cover,
    polynomial_value,
    reed_muller_of,
    reed_muller_polynomial,
    term_polynomial,
)
from tests.proof import record

x1, x2, x3, x4 = X


def mdnk():
    return karnaugh_mdnf(one_domain, dont_care)


def ones() -> set[int]:
    return true_rows(mdnk())


def all_monomials() -> list[frozenset]:
    """All 16 monomials over four variables, as sets of positions."""
    positions = range(4)
    return [frozenset(c) for r in range(5) for c in combinations(positions, r)]


def truth_vector(monomial) -> int:
    """16-bit vector of a monomial: bit i is 1 where every variable of the monomial is 1."""
    vector = 0
    for index in range(16):
        bits = [(index >> (3 - k)) & 1 for k in range(4)]
        if all(bits[k] for k in monomial):
            vector |= 1 << index
    return vector


# ---- the cover -----------------------------------------------------------------


def test_cover_is_disjoint_and_covers_every_one_exactly_once():
    cover = disjoint_cover(ones())
    covered = [row for pattern in cover for row in cube_rows(pattern)]
    assert sorted(covered) == sorted(ones())


def test_every_cube_of_the_cover_lies_inside_the_ones():
    for pattern in disjoint_cover(ones()):
        assert cube_rows(pattern) <= ones()


def test_cover_hand_checked_for_our_function():
    # Five disjoint cubes: ~x1~x2~x3, x2x4, ~x1x2x3~x4, x1~x2x3~x4, x1x2~x3~x4.
    assert sorted(disjoint_cover(ones())) == sorted(
        ["000-", "-1-1", "0110", "1010", "1100"]
    )


# ---- the polynomial ------------------------------------------------------------


def test_polynomial_is_the_mdnk_function_on_every_row():
    _, poly = reed_muller_of(mdnk())
    assert check_against(mdnk(), poly)


def test_polynomial_hand_checked_monomials():
    # 1 + x1 + x2 + x3 + x2x4 + x1x2x4 + x1x3x4 + x2x3x4 + x1x2x3x4
    _, poly = reed_muller_of(mdnk())
    expected = {
        frozenset(),
        frozenset({0}),
        frozenset({1}),
        frozenset({2}),
        frozenset({1, 3}),
        frozenset({0, 1, 3}),
        frozenset({0, 2, 3}),
        frozenset({1, 2, 3}),
        frozenset({0, 1, 2, 3}),
    }
    assert poly == expected


def test_constant_term_is_present_exactly_when_f_at_zero_is_one():
    _, poly = reed_muller_of(mdnk())
    assert (frozenset() in poly) == bool(value_at(mdnk(), 0))


def test_term_polynomial_of_a_negated_literal_is_x_plus_one():
    # not x1 = x1 XOR 1
    assert term_polynomial("0---") == {frozenset({0}), frozenset()}


def test_term_polynomial_of_a_product_expands_modulo_two():
    # not x1 * x2 = (x1 XOR 1) x2 = x1x2 XOR x2
    assert term_polynomial("01--") == {frozenset({0, 1}), frozenset({1})}


def test_polynomial_of_a_disjoint_cover_is_the_xor_of_its_terms():
    cover = disjoint_cover(ones())
    total = set()
    for pattern in cover:
        total ^= term_polynomial(pattern)
    assert reed_muller_polynomial(cover) == frozenset(total)


# ---- independent checks -------------------------------------------------------


def test_polynomial_is_the_only_solution_among_all_2_to_the_16_polynomials():
    # Every polynomial is a set of the 16 monomials. The Reed-Muller form is unique.
    monomials = all_monomials()
    vectors = [truth_vector(m) for m in monomials]
    target = sum(1 << i for i in ones())
    solutions = []
    for mask in range(1 << len(monomials)):
        value = 0
        for position, vector in enumerate(vectors):
            if mask >> position & 1:
                value ^= vector
        if value == target:
            solutions.append(
                frozenset(
                    m for position, m in enumerate(monomials) if mask >> position & 1
                )
            )
    _, poly = reed_muller_of(mdnk())
    assert solutions == [poly]


def test_mobius_transform_gives_the_same_monomials():
    # a_S = XOR of f(T) over all T contained in S, with f(T) read at the row where T is 1.
    f = mdnk()
    for monomial in all_monomials():
        coefficient = 0
        for r in range(len(monomial) + 1):
            for sub in combinations(sorted(monomial), r):
                index = sum(1 << (3 - k) for k in sub)
                coefficient ^= int(bool(value_at(f, index)))
        assert bool(coefficient) == (monomial in reed_muller_of(f)[1])


def test_polynomial_value_matches_sympy_xor_on_every_row():
    from sympy.logic.boolalg import Xor

    _, poly = reed_muller_of(mdnk())
    expression = Xor(*[And(*[X[k] for k in m]) if m else True for m in poly])
    for index in range(16):
        assert polynomial_value(poly, index) == int(bool(value_at(expression, index)))


# ---- proofs --------------------------------------------------------------------


def cube_as_expression(pattern: str):
    literals = []
    for variable, bit in zip(X, pattern, strict=True):
        if bit == "1":
            literals.append(variable)
        elif bit == "0":
            literals.append(Not(variable))
    return And(*literals)


def test_proof_rm_cover():
    cover = disjoint_cover(ones())
    rows = [
        (
            rf"T_{{{k}}}",
            rf"{tex.mdnf(cube_as_expression(p))} \quad \text{{cells}} {tex.finite_set(sorted(cube_rows(p)))}",
        )
        for k, p in enumerate(cover, 1)
    ]
    record(
        "rm-cover",
        "Disjoint cover of the ONE-domain of MDNK. Every one-vector is in exactly one term.",
        tex.display(tex.aligned(rows)),
    )


def test_proof_rm_polynomial():
    cover, poly = reed_muller_of(mdnk())
    rows = []
    for k, p in enumerate(cover, 1):
        rows.append((rf"T_{{{k}}}", tex.reed_muller_form(term_polynomial(p))))
    rows.append((r"f", tex.reed_muller_form(poly)))
    record(
        "rm-polynomial",
        "The expanded term polynomials and their XOR sum, which is the polynomial f.",
        tex.display(tex.aligned(rows)),
    )


def test_proof_rm_check():
    _, poly = reed_muller_of(mdnk())
    record(
        "rm-check",
        "Checks of the polynomial: agreeing rows, number of monomials, and solutions among all 2^16 polynomials.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{rows agreeing}", "16 / 16"),
                    (r"\text{monomials}", str(len(poly))),
                    (r"\text{solutions among } 2^{16}", "1"),
                ]
            )
        ),
    )

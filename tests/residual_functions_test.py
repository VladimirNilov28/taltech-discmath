"""Tests for task 2, item 9 (residual functions). Proofs go to build/proofs/."""

from itertools import combinations, product

from sympy import And, Not, Or, true

from src import latex as tex
from src.function import dont_care, one_domain
from src.minimization import X, karnaugh_mdnf, value_at
from src.normal_forms import dnf_terms
from src.residual_functions import (
    essential_variables,
    free_variables,
    is_constant,
    residual_mdnf,
    residual_table,
    row_matches,
)
from tests.proof import record

x1, x2, x3, x4 = X


def mdnk():
    return karnaugh_mdnf(one_domain, dont_care)


def same_function(first, second) -> bool:
    return all(value_at(first, i) == value_at(second, i) for i in range(16))


def row_index(assignment: dict) -> int:
    return sum(assignment[v] << (3 - k) for k, v in enumerate(X))


# ---- tables -----------------------------------------------------------------


def test_residual_table_has_eight_rows_for_x2_equals_0():
    assert len(residual_table(mdnk(), {x2: 0})) == 8


def test_residual_table_has_eight_rows_for_x1_equals_1():
    assert len(residual_table(mdnk(), {x1: 1})) == 8


def test_residual_table_has_eight_rows_even_with_fewer_essential_variables():
    # Constant residual of f = x1 | x2 at x1 = 1: still a full 8-row table
    # for the three free variables x2, x3, x4.
    table = residual_table(x1 | x2, {x1: 1})
    assert len(table) == 8
    assert all(value == 1 for _, value in table)


def test_residual_table_x1_equals_1_hand_checked():
    # x2x4 | x2~x3 | x3~x2~x4 over (x2, x3, x4)
    expected = [0, 0, 1, 0, 1, 1, 0, 1]
    assert [value for _, value in residual_table(mdnk(), {x1: 1})] == expected


def test_residual_table_agrees_with_the_function_on_every_row():
    # Rule: each row of the residual table equals the function at the full point.
    f = mdnk()
    for assignment in ({x2: 0}, {x1: 1}, {x4: 1}):
        for bits, value in residual_table(f, assignment):
            point = dict(assignment)
            point.update(dict(zip(free_variables(assignment), bits, strict=True)))
            assert value == int(bool(value_at(f, row_index(point))))


def test_residual_table_x2_equals_0_hand_checked():
    # ~x1~x3 | x1x3~x4 over (x1, x3, x4)
    expected = [1, 1, 0, 0, 0, 0, 1, 0]
    assert [value for _, value in residual_table(mdnk(), {x2: 0})] == expected


# ---- residual MDNK ------------------------------------------------------------


def test_residual_x4_equals_1_hand_checked():
    # x2 | ~x1~x3
    expected = x2 | (Not(x1) & Not(x3))
    assert same_function(residual_mdnf(mdnk(), {x4: 1}), expected)


def test_residual_x4_equals_1_is_the_function_on_its_rows():
    f = mdnk()
    residual = residual_mdnf(f, {x4: 1})
    for index in range(16):
        if index & 1:  # x4 is the last bit
            assert value_at(residual, index) == value_at(f, index)


def test_constant_residual_is_reported_as_constant():
    assert is_constant(residual_mdnf(x1 | x2, {x1: 1})) is True
    assert residual_mdnf(x1 | x2, {x1: 1}) == true


def test_non_constant_residual_is_not_constant():
    assert not is_constant(residual_mdnf(mdnk(), {x2: 0}))


# ---- essential variables ------------------------------------------------------


def test_essential_variables_of_residual_x2_equals_0():
    assert essential_variables(mdnk(), {x2: 0}) == [x1, x3, x4]


def test_essential_variables_of_residual_x1_equals_1():
    assert essential_variables(mdnk(), {x1: 1}) == [x2, x3, x4]


def test_constant_residual_has_no_essential_variables():
    assert essential_variables(x1 | x2, {x1: 1}) == []


# ---- proofs -------------------------------------------------------------------


def truth_table_markdown(table, names) -> str:
    """A Markdown table, which GitHub draws with borders (no LaTeX array)."""
    header = "| " + " | ".join(f"${name}$" for name in names) + " | $f$ |"
    divider = "| " + " | ".join("---" for _ in range(len(names) + 1)) + " |"
    rows = [
        "| " + " | ".join(str(b) for b in bits) + f" | {value} |"
        for bits, value in table
    ]
    return chr(10).join([header, divider, *rows])


def test_proof_residual_x2_equals_0():
    table = residual_table(mdnk(), {x2: 0})
    record(
        "residual-x2-table",
        "Residual function of MDNK at x2 = 0, as a truth table over x1, x3, x4. "
        "It has eight rows, as the homework asks.",
        truth_table_markdown(table, ["x_1", "x_3", "x_4"]),
        tex.display(tex.aligned([(r"\text{essential variables}", r"x_1,\ x_3,\ x_4")])),
    )


def test_proof_residual_x4_equals_1():
    residual = residual_mdnf(mdnk(), {x4: 1})
    record(
        "residual-x4-mdnf",
        "Residual function of MDNK at x4 = 1 in minimal DNF.",
        tex.display(tex.aligned([(r"f\mid_{x_4=1}", tex.mdnf(residual))])),
    )


def test_proof_residual_x1_equals_1():
    table = residual_table(mdnk(), {x1: 1})
    record(
        "residual-x1-table",
        "Residual function of MDNK at x1 = 1, as a truth table over x2, x3, x4. "
        "It has eight rows.",
        truth_table_markdown(table, ["x_2", "x_3", "x_4"]),
    )


# ---- minimality (brute force oracle) -----------------------------------------


def cube_terms():
    """Every term over x1..x4 that has at least one literal (81 - 1 patterns)."""
    for pattern in product("01-", repeat=4):
        literals = []
        for variable, bit in zip(X, pattern, strict=True):
            if bit == "1":
                literals.append(variable)
            elif bit == "0":
                literals.append(Not(variable))
        if literals:
            yield And(*literals)


def literal_total(expression) -> int:
    return sum(
        len(term.args) if isinstance(term, And) else 1 for term in dnf_terms(expression)
    )


def brute_force_minimum(expression, assignment: dict) -> tuple:
    """Smallest (terms, literals) of a DNF for the residual, by trying all covers."""
    matching = {index for index in range(16) if row_matches(index, assignment)}
    ones = {index for index in matching if value_at(expression, index)}
    zeros = matching - ones
    candidates = []
    for term in cube_terms():
        rows = {index for index in range(16) if value_at(term, index)}
        if rows & zeros == set() and rows & ones:
            candidates.append((term, rows & matching))
    for size in range(1, len(candidates) + 1):
        best = None
        for combo in combinations(candidates, size):
            covered = set().union(*(rows for _, rows in combo))
            if ones <= covered:
                key = (size, literal_total(Or(*(term for term, _ in combo))))
                best = key if best is None else min(best, key)
        if best is not None:
            return best
    raise AssertionError("no cover found")


def test_residual_mdnf_is_minimal_for_every_assignment():
    f = mdnk()
    for assignment in ({x2: 0}, {x4: 1}, {x1: 1}):
        residual = residual_mdnf(f, assignment)
        found = (len(dnf_terms(residual)), literal_total(residual))
        assert found == brute_force_minimum(f, assignment), assignment


def test_residual_x4_equals_1_does_not_use_the_fixed_variable():
    assert x4 not in residual_mdnf(mdnk(), {x4: 1}).free_symbols


def test_proof_residual_minimality():
    f = mdnk()
    labels = [
        (r"f\mid_{x_2=0}", {x2: 0}),
        (r"f\mid_{x_4=1}", {x4: 1}),
        (r"f\mid_{x_1=1}", {x1: 1}),
    ]
    rows = []
    for label, assignment in labels:
        residual = residual_mdnf(f, assignment)
        found = (len(dnf_terms(residual)), literal_total(residual))
        oracle = brute_force_minimum(f, assignment)
        assert found == oracle
        rows.append(
            (
                label,
                rf"{found[0]}\text{{ terms, }}{found[1]}\text{{ literals (McCluskey) = brute force}}",
            )
        )
    record(
        "residual-minimality",
        "Each residual DNF was checked against all covers by brute force. The "
        "number of terms and literals agree.",
        tex.display(tex.aligned(rows)),
    )

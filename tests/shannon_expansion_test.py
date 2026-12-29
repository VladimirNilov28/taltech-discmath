"""Tests for task 2, items 7-8 (Shannon expansion). Proofs go to build/proofs/."""

from sympy import And, Not

from src import latex as tex
from src.function import dont_care, one_domain
from src.minimization import X, karnaugh_mdnf, value_at
from src.shannon_expansion import (
    cofactor,
    item7_expansion,
    item7_variables,
    item8_size,
    literal_of,
    most_frequent,
    occurrences,
    shannon_expansion,
    subfunctions,
)
from tests.proof import record

x1, x2, x3, x4 = X


def mdnk():
    return karnaugh_mdnf(one_domain, dont_care)


def same_function(first, second) -> bool:
    return all(value_at(first, i) == value_at(second, i) for i in range(16))


def rows_where(expression) -> set[int]:
    return {i for i in range(16) if value_at(expression, i)}


# ---- basics -----------------------------------------------------------------


def test_literal_of_gives_variable_or_its_negation():
    assert literal_of(x1, 1) == x1
    assert literal_of(x1, 0) == Not(x1)


def test_occurrences_of_mdnk_hand_checked():
    # MDNK terms: x2x4, x1x2~x3, x2x3~x1, ~x1~x2~x3, x1x3~x2~x4
    assert occurrences(mdnk()) == {x1: 4, x2: 5, x3: 4, x4: 2}


def test_most_frequent_variable_of_mdnk_is_x2():
    assert most_frequent(mdnk()) == [x2]


def test_most_frequent_returns_all_variables_when_tied():
    assert most_frequent(And(x1, x2) | And(x3, x4)) == [x1, x2, x3, x4]


# ---- subfunctions (cofactors) -----------------------------------------------


def test_cofactor_x2_equals_0_hand_checked():
    # Put x2 = 0: x2x4, x1x2~x3, x2x3~x1 vanish; the rest is ~x1~x3 | x1x3~x4.
    expected = (Not(x1) & Not(x3)) | (x1 & x3 & Not(x4))
    assert same_function(cofactor(mdnk(), {x2: 0}), expected)


def test_cofactor_x2_equals_1_hand_checked():
    # Put x2 = 1: ~x2 term vanishes; the rest is x4 | x1~x3 | x3~x1.
    expected = x4 | (x1 & Not(x3)) | (x3 & Not(x1))
    assert same_function(cofactor(mdnk(), {x2: 1}), expected)


def test_cofactor_rule_on_every_row():
    # Rule: a subfunction agrees with the function on every row where its variables have the fixed values.
    f = mdnk()
    for variable in X:
        for value in (0, 1):
            part = cofactor(f, {variable: value})
            for index in range(16):
                bits = format(index, "04b")
                if int(bits[X.index(variable)]) == value:
                    assert value_at(part, index) == value_at(f, index)


def test_subfunctions_count_is_two_to_the_number_of_variables():
    assert len(subfunctions(mdnk(), [x1, x3])) == 4


# ---- expansions -------------------------------------------------------------


def test_one_variable_expansion_of_mdnk_equals_the_function():
    assert same_function(shannon_expansion(mdnk(), [x2]), mdnk())


def test_two_variable_expansion_of_mdnk_equals_the_function():
    assert same_function(shannon_expansion(mdnk(), [x1, x3]), mdnk())


def test_full_expansion_over_all_variables_equals_the_function():
    assert same_function(shannon_expansion(mdnk(), list(X)), mdnk())


def test_expansion_of_the_theory_example():
    # f = x1x2 | ~x1x3 expanded over x1 gives ~x1*x3 | x1*x2
    f = (x1 & x2) | (Not(x1) & x3)
    parts = subfunctions(f, [x1])
    assert same_function(parts[(0,)], x3)
    assert same_function(parts[(1,)], x2)
    assert same_function(shannon_expansion(f, [x1]), f)


def test_each_term_of_one_variable_expansion_contains_the_variable_literal():
    expansion = shannon_expansion(mdnk(), [x2])
    for term in expansion.args:
        assert x2 in term.free_symbols


# ---- proofs -----------------------------------------------------------------


def test_proof_shannon_counts():
    counts = occurrences(mdnk())
    rows = [
        (rf"\text{{occurrences of }} x_{{{i}}}", str(counts[variable]))
        for i, variable in enumerate(X, 1)
    ]
    record(
        "shannon-counts",
        "Occurrences of each variable in the terms of MDNK. x2 occurs most often.",
        tex.display(tex.aligned(rows)),
    )


def test_proof_shannon_one_variable():
    f = mdnk()
    f0, f1 = cofactor(f, {x2: 0}), cofactor(f, {x2: 1})
    record(
        "shannon-one-variable",
        "Shannon expansion of MDNK over x2 (the most frequent variable).",
        tex.display(
            tex.aligned(
                [
                    (r"f|_{x_2=0}", tex.mdnf(f0)),
                    (r"f|_{x_2=1}", tex.mdnf(f1)),
                    (r"f", tex.mdnf(shannon_expansion(f, [x2]))),
                ]
            )
        ),
    )


def test_proof_shannon_two_variables():
    f = mdnk()
    parts = subfunctions(f, [x1, x3])
    rows = [
        (rf"f|_{{x_1={a},\ x_3={b}}}", tex.mdnf(parts[(a, b)]))
        for a in (0, 1)
        for b in (0, 1)
    ]
    rows.append((r"f", tex.mdnf(shannon_expansion(f, [x1, x3]))))
    record(
        "shannon-two-variables",
        "Shannon expansion of MDNK over x1 and x3. Both variables occur four times.",
        tex.display(tex.aligned(rows)),
    )


def test_proof_shannon_check():
    f = mdnk()
    checked = sum(
        value_at(shannon_expansion(f, [x2]), i) == value_at(f, i) for i in range(16)
    )
    assert checked == 16
    record(
        "shannon-check",
        f"The one-variable and two-variable expansions agree with MDNK on all {checked} rows.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{rows checked}", "16"),
                    (r"\text{rows agreeing}", str(checked)),
                ]
            )
        ),
    )


# ---- homework rules for items 7 and 8 ----------------------------------------


def test_item7_variables_of_mdnk_is_x2_only():
    assert item7_variables(mdnk()) == [x2]


def test_item7_uses_two_variables_when_two_are_tied():
    # x1 and x3 each occur twice, x2 and x4 once.
    f = (x1 & x2) | (x1 & x3) | (x3 & x4)
    assert item7_variables(f) == [x1, x3]


def test_item7_expansion_of_mdnk_is_the_function():
    assert same_function(item7_expansion(mdnk()), mdnk())


def test_item7_expansion_of_tied_function_is_the_function():
    f = (x1 & x2) | (x1 & x3) | (x3 & x4)
    assert same_function(item7_expansion(f), f)


def test_item8_uses_one_variable_when_item7_used_two():
    assert item8_size(2) == 1


def test_item8_uses_two_variables_otherwise():
    assert item8_size(1) == 2
    assert item8_size(3) == 2


def test_item8_rejects_impossible_counts():
    import pytest

    with pytest.raises(ValueError):
        item8_size(5)


def test_proof_item7_rule():
    f = mdnk()
    variables = item7_variables(f)
    shown = (
        r"\lbrace "
        + ", ".join(f"x_{{{X.index(v) + 1}}}" for v in variables)
        + r"\rbrace "
    )
    record(
        "shannon-item7",
        "Item 7 uses the most frequent variable of MDNK. It is unique, so the "
        "expansion uses one variable.",
        tex.display(
            tex.aligned(
                [
                    (r"\text{variables}", shown),
                    (r"f", tex.mdnf(item7_expansion(f))),
                ]
            )
        ),
    )

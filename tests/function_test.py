"""
Verification of the partially defined Boolean function (homework step 1).

Each test checks one mathematical property and records its proof as LaTeX
fragment ``build/proofs/proof-<name>.md`` (see ``tests/proof.py``). The
calculations themselves live in ``src/function.py``.
"""

import pytest
from sympy import FiniteSet, Integer, S, Symbol

from src import function as f
from src import latex as tex
from src.function import VALIDATION_EXPRESSIONS, VOLATILE_VALUE
from tests.proof import record

# Worked example printed in the homework (Estonian source, step 1).
# The example starts from the six-digit number 135678, not from five digits.
EXAMPLE_START = 135678
EXAMPLE = {
    "start": "211FE",
    "seven": "2C61B52",
    "nine": "3B76E9ADE",
    "one": {1, 2, 5, 6, 11, 12},
    "volatile": {3, 7, 9, 10, 13, 14},
    "zero": {0, 4, 8, 15},
}

NAMES = {
    f.one_domain: tex.DOMAIN_ONE,
    f.zero_domain: tex.DOMAIN_ZERO,
    f.dont_care: tex.DOMAIN_VOLATILE,
    f.universe: tex.DOMAIN_UNIVERSE,
}


def hex_chain(start: int, length: int):
    """Rows ``a_k = 7 * a_{k-1}`` shown until the hex value has ``length`` digits."""
    rows = [("a_0", rf"\mathtt{{{format(start, 'X')}}}")]
    value, k = start, 0
    while len(format(value, "X")) < length:
        value *= 7
        k += 1
        rows.append(
            (f"a_{{{k}}}", rf"7\cdot a_{{{k - 1}}} = \mathtt{{{format(value, 'X')}}}")
        )
    return rows


def test_student_code_extraction():
    assert f.digits == "266257"
    assert f.last_five == "66257"
    assert f.matriculation_hex == "102D1"
    assert int(f.last_five) == int(f.matriculation_hex, 16)
    record(
        "code-extraction",
        tex.display(
            tex.aligned(
                [
                    (r"\text{digits}", rf"\mathtt{{{f.digits}}}"),
                    (r"\text{last five}", rf"{f.last_five}_{{10}}"),
                    (
                        rf"{f.last_five}_{{10}}",
                        rf"\mathtt{{{f.matriculation_hex}}}_{{16}}",
                    ),
                ]
            )
        ),
    )


def test_hex_chain_reaches_first_seven_digit_number():
    start = f.matriculation_number
    seven = f.one_domain_source
    k, value = 0, start
    while value < seven:
        value *= 7
        k += 1
    assert value == seven and k >= 1, "seven-digit value is not start * 7^k"
    assert len(format(seven, "X")) == 7
    assert len(format(seven // 7, "X")) == 6, "an earlier step already had 7 digits"


def test_hex_chain_reaches_first_nine_digit_number():
    seven = f.one_domain_source
    nine = f.dont_care_source
    m, value = 0, seven
    while value < nine:
        value *= 7
        m += 1
    assert value == nine and m >= 1, "nine-digit value is not seven-digit * 7^m"
    assert len(format(nine, "X")) == 9
    assert len(format(nine // 7, "X")) == 8, "an earlier step already had 9 digits"
    record(
        "hex-chain",
        tex.display(tex.aligned(hex_chain(f.matriculation_number, 9))),
    )


def test_one_domain_is_hex_digits_of_seven_digit_number():
    symbols = set(format(f.one_domain_source, "X"))
    assert f.one_domain_symbols == symbols
    assert f.one_domain == FiniteSet(*(int(s, 16) for s in symbols))


def test_volatile_domain_is_new_digits_of_nine_digit_number():
    h7 = set(format(f.one_domain_source, "X"))
    h9 = set(format(f.dont_care_source, "X"))
    assert f.dont_care_symbols == h9 - h7
    assert f.dont_care == FiniteSet(*(int(s, 16) for s in h9 - h7))


def test_domain_cardinalities_sum_to_sixteen():
    n_one, n_zero, n_vol = len(f.one_domain), len(f.zero_domain), len(f.dont_care)
    assert n_one + n_zero + n_vol == 16 == len(f.universe)
    record(
        "cardinality",
        tex.display(
            tex.aligned(
                [
                    (
                        rf"|{tex.DOMAIN_ONE}| + |{tex.DOMAIN_ZERO}| + |{tex.DOMAIN_VOLATILE}|",
                        f"{n_one} + {n_zero} + {n_vol} = {n_one + n_zero + n_vol}",
                    ),
                    (rf"|{tex.DOMAIN_UNIVERSE}|", str(len(f.universe))),
                ]
            )
        ),
    )


@pytest.mark.parametrize(
    "condition",
    VALIDATION_EXPRESSIONS.values(),
    ids=VALIDATION_EXPRESSIONS.keys(),
)
def test_domains_partition(condition, request):
    """Check that the three domains form a valid partition and record it."""
    assert condition.doit() == S.true
    name = request.node.callspec.id.replace("_", "-")
    record(name, tex.display(tex.relation(condition, NAMES)))


def test_worked_example_from_homework_is_reproduced():
    p = f.run_procedure(EXAMPLE_START)
    assert format(p.start, "X") == EXAMPLE["start"]
    assert format(p.seven_source, "X") == EXAMPLE["seven"]
    assert format(p.nine_source, "X") == EXAMPLE["nine"]
    assert p.one == FiniteSet(*EXAMPLE["one"])
    assert p.volatile == FiniteSet(*EXAMPLE["volatile"])
    assert p.zero == FiniteSet(*EXAMPLE["zero"])
    record(
        "worked-example",
        tex.display(
            tex.aligned(
                [
                    (r"\text{start}", rf"\mathtt{{{EXAMPLE['start']}}}"),
                    (r"\text{seven-digit}", rf"\mathtt{{{EXAMPLE['seven']}}}"),
                    (r"\text{nine-digit}", rf"\mathtt{{{EXAMPLE['nine']}}}"),
                    (tex.DOMAIN_ONE, tex.finite_set(p.one)),
                    (tex.DOMAIN_VOLATILE, tex.finite_set(p.volatile)),
                    (tex.DOMAIN_ZERO, tex.finite_set(p.zero)),
                ]
            )
        ),
    )


def test_truth_table_contains_all_combinations():
    table = f.generate_truth_table()

    assert len(table) == 16
    assert [row["index"] for row in table] == list(range(16))


def test_truth_table_variables_are_correct():
    table = f.generate_truth_table()

    for row in table:
        expected = tuple(int(bit) for bit in format(row["index"], "04b"))
        assert row["variables"] == expected


def test_truth_table_values_are_sympy_objects():
    for row in f.generate_truth_table():
        assert isinstance(row["value"], (Integer, Symbol))


def test_truth_table_values_match_domains():
    table = f.generate_truth_table()

    for row in table:
        index = row["index"]

        if index in f.one_domain:
            assert row["value"] == 1
        elif index in f.zero_domain:
            assert row["value"] == 0
        else:
            assert row["value"] == VOLATILE_VALUE
    record(
        "truth-table",
        tex.display(
            tex.aligned(
                [
                    (r"\text{rows}", "16"),
                    (r"N", "0, 1, \\ldots, 15 \\text{ (binary order)}"),
                    (r"f^{-1}(1)", tex.finite_set(f.one_domain)),
                    (r"f^{-1}(0)", tex.finite_set(f.zero_domain)),
                    (r"f^{-1}(\text{—})", tex.finite_set(f.dont_care)),
                ]
            )
        ),
    )

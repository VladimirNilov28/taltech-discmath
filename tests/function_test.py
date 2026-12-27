"""
Validation of the partially defined Boolean function.

Mathematical validation conditions are SymPy expressions defined in
``src/function.py`` and shared with the assignment generator.
"""

import pytest
from sympy import S

from src.function import (
    VALIDATION_EXPRESSIONS,
    dont_care,
    generate_truth_table,
    one_domain,
    zero_domain,
)


@pytest.mark.parametrize(
    "condition",
    VALIDATION_EXPRESSIONS.values(),
    ids=VALIDATION_EXPRESSIONS.keys(),
)
def test_domains_partition(condition):
    """Check that the three domains form a valid partition."""
    assert condition.doit() == S.true


def test_truth_table_contains_all_combinations():
    table = generate_truth_table()

    assert len(table) == 16
    assert [row["index"] for row in table] == list(range(16))


def test_truth_table_variables_are_correct():
    table = generate_truth_table()

    for row in table:
        expected = tuple(int(bit) for bit in format(row["index"], "04b"))
        assert row["variables"] == expected


def test_truth_table_values_match_domains():
    table = generate_truth_table()

    for row in table:
        index = row["index"]

        if index in one_domain:
            assert row["value"] == 1
        elif index in zero_domain:
            assert row["value"] == 0
        else:
            assert row["value"] == "—"

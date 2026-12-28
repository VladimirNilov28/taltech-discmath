import pytest
from sympy import And, Integer, Not, Symbol, symbols

from src.function import dont_care, one_domain, zero_domain
from src.minimization import (
    VOLATILE_CELL,
    karnaugh_grid,
    karnaugh_values,
    merge,
    minimal_cnf,
    minimal_dnf,
    minterm,
    prime_implicants,
    value_at,
)

x1, x2, x3, x4 = symbols("x1:5")


def rows_where(expression) -> set[int]:
    return {i for i in range(16) if value_at(expression, i)}


def test_minterm_is_one_on_exactly_one_row():
    for index in range(16):
        assert rows_where(minterm(index)) == {index}


def test_merge_adjacent_minterms():
    # 6 = 0110 and 7 = 0111 differ only in x4
    assert merge(minterm(6), minterm(7)) == And(Not(x1), x2, x3)


def test_merge_rejects_two_differences():
    # 6 = 0110 and 5 = 0101 differ in two bits
    assert merge(minterm(6), minterm(5)) is None


def test_merge_rejects_identical_terms():
    assert merge(minterm(6), minterm(6)) is None


def test_merged_term_covers_exactly_both_rows():
    # Rule check for every pair of rows: if merge succeeds, the result is
    # 1 exactly on the two original rows.
    for a in range(16):
        for b in range(16):
            merged = merge(minterm(a), minterm(b))
            if merged is not None:
                assert rows_where(merged) == {a, b}


def test_prime_implicants_cover_only_the_region():
    region = {int(i) for i in one_domain} | {int(i) for i in dont_care}
    for term in prime_implicants(region):
        assert rows_where(term) <= region


@pytest.mark.parametrize(
    "one, volatile",
    [({1, 2}, set()), ({0, 15}, {5}), (set(), {3}), ({3, 6, 7}, set())],
)
def test_minimal_dnf_is_one_on_ones_and_zero_on_zeros(one, volatile):
    expression = minimal_dnf(one, volatile)
    zeros = set(range(16)) - one - volatile
    for index in one:
        assert value_at(expression, index)
    for index in zeros:
        assert not value_at(expression, index)


def test_mdnf_of_our_function_matches_domains():
    expression = minimal_dnf(one_domain, dont_care)
    for index in range(16):
        if index in one_domain:
            assert value_at(expression, index)
        elif index in zero_domain:
            assert not value_at(expression, index)


def test_mcnf_of_our_function_matches_domains():
    expression = minimal_cnf(zero_domain, dont_care)
    for index in range(16):
        if index in zero_domain:
            assert not value_at(expression, index)
        elif index in one_domain:
            assert value_at(expression, index)


def test_karnaugh_grid_has_gray_order():
    assert karnaugh_grid()[0] == [0, 1, 3, 2]


def test_neighbours_differ_in_one_bit_including_wrap_around():
    grid = karnaugh_grid()
    for r in range(4):
        for c in range(4):
            right = grid[r][(c + 1) % 4]  # % 4 wraps the last column to the first
            down = grid[(r + 1) % 4][c]  # % 4 wraps the last row to the first
            assert bin(grid[r][c] ^ right).count("1") == 1
            assert bin(grid[r][c] ^ down).count("1") == 1


def test_karnaugh_values_are_sympy_objects():
    values = karnaugh_values(one_domain, zero_domain, dont_care)
    for row in values:
        for cell in row:
            assert isinstance(cell, (Integer, Symbol))


def test_karnaugh_values_first_row_of_our_function():
    # Row x1x2 = 00 holds indices 0, 1, 3, 2 -> values 1, 1, —, 0
    values = karnaugh_values(one_domain, zero_domain, dont_care)
    assert values[0] == [Integer(1), Integer(1), VOLATILE_CELL, Integer(0)]

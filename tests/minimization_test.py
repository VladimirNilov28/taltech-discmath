import itertools

import pytest
from sympy import And, Integer, Not, Or, Symbol, false, symbols

from src import latex as tex
from src.function import dont_care, one_domain, zero_domain
from src.minimization import (
    RECTANGLE_SIZES,
    VOLATILE_CELL,
    karnaugh_grid,
    karnaugh_groups,
    karnaugh_mdnf,
    karnaugh_values,
    mccluskey_levels,
    merge,
    minimal_cnf,
    minimal_dnf,
    minterm,
    prime_implicants,
    rectangle,
    term_of_cells,
    value_at,
)
from tests.proof import record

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


def region_of_our_function() -> set[int]:
    return {int(i) for i in one_domain} | {int(i) for i in dont_care}


def test_rectangle_wraps_around_the_top_and_bottom_edge():
    # Rows 3 and 0 are neighbours through the edge: cells 8 and 0.
    assert rectangle(3, 0, 2, 1) == frozenset({8, 0})


def test_term_of_every_rectangle_is_one_exactly_on_its_cells():
    # Rule check over all rectangles of allowed sizes and all corners.
    for height in RECTANGLE_SIZES:
        for width in RECTANGLE_SIZES:
            for row in range(4):
                for col in range(4):
                    cells = rectangle(row, col, height, width)
                    assert rows_where(term_of_cells(cells)) == set(cells)


def test_karnaugh_groups_contain_no_zeros():
    for term in karnaugh_groups(one_domain, dont_care):
        assert rows_where(term) <= region_of_our_function()


def test_karnaugh_primes_equal_mccluskey_primes():
    # Two different methods must find the same prime implicants.
    assert karnaugh_groups(one_domain, dont_care) == prime_implicants(
        region_of_our_function()
    )


def test_hand_checked_column_group():
    # Column x3x4 = 01 holds cells 1, 5, 9, 13 (values 1, 1, —, —).
    # The four cells share x3 = 0 and x4 = 1, so the group is Not(x3) and x4.
    column = frozenset({1, 5, 9, 13})
    assert term_of_cells(column) == And(Not(x3), x4)
    assert And(Not(x3), x4) in karnaugh_groups(one_domain, dont_care)


def test_karnaugh_mdnf_is_one_on_ones_and_zero_on_zeros():
    expression = karnaugh_mdnf(one_domain, dont_care)
    assert rows_where(expression) >= {int(i) for i in one_domain}
    assert rows_where(expression) <= region_of_our_function()


def test_karnaugh_mdnf_equals_mccluskey_mdnf():
    assert karnaugh_mdnf(one_domain, dont_care) == minimal_dnf(one_domain, dont_care)


# ---- Task 2, item 3: proofs for the template 02-minimization.md ----------

GRID_LABELS = ("00", "01", "11", "10")


def terms_of(expression) -> list:
    """The terms of a DNF (an Or of And terms, or a single term)."""
    if expression == false:
        return []
    return list(expression.args) if isinstance(expression, Or) else [expression]


def literal_count(terms) -> int:
    return sum(len(t.args) if isinstance(t, And) else 1 for t in terms)


def smallest_cover(primes, ones) -> tuple[int, int, int]:
    """Brute force over every subset of primes.

    Returns (fewest terms, fewest literals among those, number of subsets checked).
    """
    primes = list(primes)
    best = None
    checked = 0
    for size in range(1, len(primes) + 1):
        for chosen in itertools.combinations(primes, size):
            checked += 1
            if all(any(value_at(t, i) for t in chosen) for i in ones):
                key = (size, literal_count(chosen))
                if best is None or key < best:
                    best = key
    return (*best, checked)


def karnaugh_array(values, grid) -> str:
    """LaTeX array of the map: value (index) in every cell."""
    lines = [
        r"\begin{array}{c|cccc}",
        r"x_1x_2 \backslash x_3x_4 & 00 & 01 & 11 & 10 \\",
        r"\hline",
    ]
    for label, row_values, row_indices in zip(GRID_LABELS, values, grid, strict=True):
        cells = " & ".join(
            f"{tex.truth_value(value)}\\ ({index})"
            for value, index in zip(row_values, row_indices, strict=True)
        )
        lines.append(f"{label} & {cells} \\\\")
    lines.append(r"\end{array}")
    return "\n".join(lines)


def test_proof_kmap_table():
    values = karnaugh_values(one_domain, zero_domain, dont_care)
    record("kmap-table", tex.display(karnaugh_array(values, karnaugh_grid())))


def test_proof_kmap_groups():
    primes = sorted(karnaugh_groups(one_domain, dont_care), key=str)
    rows = [
        (
            f"P_{{{k}}}",
            rf"{tex.mdnf(term)} \quad \text{{cells}} {tex.finite_set(sorted(rows_where(term)))}",
        )
        for k, term in enumerate(primes, 1)
    ]
    record(
        "kmap-groups",
        f"The map has {len(primes)} prime groups. Each group is a term; its cells are listed.",
        tex.display(tex.aligned(rows)),
    )


def test_proof_kmap_mdnk_and_its_minimality():
    expression = karnaugh_mdnf(one_domain, dont_care)
    terms = terms_of(expression)
    primes = karnaugh_groups(one_domain, dont_care)
    ones = {int(i) for i in one_domain}
    fewest_terms, fewest_literals, checked = smallest_cover(primes, ones)

    assert (len(terms), literal_count(terms)) == (fewest_terms, fewest_literals)
    record(
        "kmap-mdnk",
        tex.display(
            tex.aligned(
                [
                    (r"\text{MDNK}", tex.mdnf(expression)),
                    (r"\text{terms}", str(len(terms))),
                    (r"\text{literals}", str(literal_count(terms))),
                ]
            )
        ),
    )
    record(
        "minimality-mdnk",
        f"I checked all {checked} subsets of the prime groups that cover the ones. "
        "No cover has fewer terms, and none with the same number of terms has "
        "fewer literals.",
        tex.display(
            tex.aligned(
                [
                    (r"\min |\text{terms}|", str(fewest_terms)),
                    (r"\min |\text{literals}|", str(fewest_literals)),
                ]
            )
        ),
    )


def test_proof_mccluskey_mknk_and_its_minimality():
    zeros = {int(i) for i in zero_domain}
    region = zeros | {int(i) for i in dont_care}
    primes = prime_implicants(region)
    mknk = minimal_cnf(zero_domain, dont_care)

    dnf_of_negation = minimal_dnf(zero_domain, dont_care)
    fewest_terms, fewest_literals, checked = smallest_cover(primes, zeros)
    terms = terms_of(dnf_of_negation)
    assert (len(terms), literal_count(terms)) == (fewest_terms, fewest_literals)
    record(
        "mccluskey-mknk",
        f"McCluskey merging on the zero side gives {len(primes)} prime implicants "
        "of the negation. Their minimal cover gives MKNK by De Morgan.",
        tex.display(
            tex.aligned(
                [
                    (r"V^{0} \cup V^{-}", tex.finite_set(sorted(region))),
                    (r"\text{MKNK}", tex.mknf(mknk)),
                ]
            )
        ),
        f"I checked all {checked} subsets of the prime implicants. "
        f"Minimum: {fewest_terms} terms, {fewest_literals} literals.",
    )
    for index in range(16):
        if index in zeros:
            assert not value_at(mknk, index)
        elif index in one_domain:
            assert value_at(mknk, index)


def test_proof_equality_of_mdnk_and_mknk():
    mdnk = karnaugh_mdnf(one_domain, dont_care)
    mknk = minimal_cnf(zero_domain, dont_care)
    differ = {i for i in range(16) if value_at(mdnk, i) != value_at(mknk, i)}
    volatile = {int(i) for i in dont_care}
    defined = {int(i) for i in one_domain} | {int(i) for i in zero_domain}

    assert differ <= volatile, "MDNK and MKNK may only differ on volatile rows"
    assert all(value_at(mdnk, i) == value_at(mknk, i) for i in defined)
    record(
        "equality",
        "MDNK and MKNK are not logically equal as functions. They differ only on "
        "volatile rows, which the homework allows.",
        tex.display(
            tex.aligned(
                [
                    (r"D", tex.finite_set(sorted(differ))),
                    (r"V^{-}", tex.finite_set(sorted(volatile))),
                    (r"D \subseteq V^{-}", r"\text{true}"),
                ]
            )
        ),
    )


def test_proof_kmap_alternative_minimal_forms():
    """The homework allows any minimal form; list all of them and name the chosen one."""
    ones = {int(i) for i in one_domain}
    primes = sorted(karnaugh_groups(one_domain, dont_care), key=str)
    best = None
    minimal_covers = []
    for size in range(1, len(primes) + 1):
        for chosen in itertools.combinations(primes, size):
            if all(any(value_at(t, i) for t in chosen) for i in ones):
                key = (size, literal_count(chosen))
                if best is None or key < best:
                    best, minimal_covers = key, [chosen]
                elif key == best:
                    minimal_covers.append(chosen)

    chosen_terms = set(terms_of(karnaugh_mdnf(one_domain, dont_care)))
    chosen_index = next(
        k for k, cover in enumerate(minimal_covers, 1) if set(cover) == chosen_terms
    )
    rows = [
        (f"M_{{{k}}}", tex.mdnf(Or(*cover)))
        for k, cover in enumerate(minimal_covers, 1)
    ]
    record(
        "kmap-alternatives",
        f"There are {len(minimal_covers)} minimal forms with {best[0]} terms and "
        f"{best[1]} literals. The homework allows any of them. I chose the one "
        f"in Section 2.2, which is M_{chosen_index} below.",
        tex.display(tex.aligned(rows)),
    )


def test_mccluskey_levels_start_from_the_minterms_and_lose_one_literal_per_level():
    zeros = {int(i) for i in zero_domain}
    region = zeros | {int(i) for i in dont_care}
    levels = mccluskey_levels(region)
    assert levels[0] == {minterm(i) for i in region}
    for level in levels[1:]:
        literal_counts = {len(term.args) for term in level}
        assert len(literal_counts) == 1, "all terms of a level have the same size"


def test_proof_mccluskey_levels_and_table():
    zeros = sorted(int(i) for i in zero_domain)
    region = set(zeros) | {int(i) for i in dont_care}
    levels = mccluskey_levels(region)
    rows = [
        (
            f"L_{{{k}}}",
            rf"{len(level)} \text{{ terms}}",
        )
        for k, level in enumerate(levels)
    ]
    record(
        "mccluskey-levels",
        "McCluskey merging of the zero side. Level 0 holds the minterms of "
        "V^{0} and V^{-}. Two terms merge when they differ in one variable.",
        tex.display(tex.aligned(rows)),
    )

    primes = sorted(prime_implicants(region), key=str)
    header = " & ".join(str(i) for i in zeros)
    lines = [
        r"\begin{array}{c|" + "c" * len(zeros) + "}",
        rf"\text{{prime}} & {header} \\",
        r"\hline",
    ]
    for k, term in enumerate(primes, 1):
        marks = " & ".join(r"\times" if value_at(term, i) else "" for i in zeros)
        lines.append(f"P_{{{k}}} & {marks} \\\\")
    lines.append(r"\end{array}")
    for i in zeros:
        assert any(value_at(term, i) for term in primes)
    record(
        "mccluskey-table",
        "Prime implicant table of the zero side: a cross marks each zero that a "
        "prime implicant covers. Every zero is covered.",
        tex.display("\n".join(lines)),
        tex.display(
            tex.aligned(
                [(f"P_{{{k}}}", tex.mdnf(term)) for k, term in enumerate(primes, 1)]
            )
        ),
    )

"""Tests for the shared LaTeX generator (exact string comparisons)."""

import pytest
from sympy import EmptySet, FiniteSet, Integer, Rational, S, symbols
from sympy.logic.boolalg import And, Not, Or

from src import latex as tex
from src.function import (
    dont_care,
    generate_truth_table,
    one_domain,
    zero_domain,
)

x, y = symbols("x y")


def test_domain_symbols():
    assert tex.domain_symbol("one") == "V_1"
    assert tex.domain_symbol("zero") == "V_0"
    assert tex.domain_symbol("volatile") == "V_-"
    assert tex.inline(tex.DOMAIN_ONE) == "$V_1$"
    with pytest.raises(ValueError):
        tex.domain_symbol("other")


def test_sigma_sorted_and_exact():
    assert (
        tex.sigma_form(FiniteSet(9, 1, 5), FiniteSet(12, 3), 4)
        == r"f(x_{1},x_{2},x_{3},x_{4}) = Σ(1,5,9)\;1\;(3,12)\;—"
    )


def test_pi_sorted_and_exact():
    assert (
        tex.pi_form(FiniteSet(10, 2, 7), FiniteSet(15, 0), 4)
        == r"f(x_{1},x_{2},x_{3},x_{4}) = Π(2,7,10)\;0\;(0,15)\;—"
    )


def test_empty_domains():
    assert tex.sigma_form(EmptySet, EmptySet, 2) == r"f(x_{1},x_{2}) = Σ()\;1\;()\;—"
    assert tex.pi_form(S.EmptySet, FiniteSet(1), 3) == r"f(x_{1},x_{2},x_{3}) = Π()\;0\;(1)\;—"
    assert tex.finite_set(EmptySet) == r"\emptyset"


def test_custom_name_and_no_conventional_notation():
    out = tex.sigma_form(FiniteSet(1), FiniteSet(), 1, name="g")
    assert out == r"g(x_{1}) = Σ(1)\;1\;()\;—"
    assert "Σm" not in out
    assert "ΠM" not in tex.pi_form(FiniteSet(1), FiniteSet(), 1)


def test_ordering_independent_of_set_construction():
    a = tex.sigma_form(FiniteSet(3, 1, 2), FiniteSet(), 2)
    b = tex.sigma_form({2, 3, 1}, [], 2)
    assert a == b == r"f(x_{1},x_{2}) = Σ(1,2,3)\;1\;()\;—"


def test_finite_set_and_definitions():
    assert tex.finite_set(FiniteSet(3, 1, 2)) == r"\{1, 2, 3\}"
    assert tex.domain_definition("volatile", FiniteSet(4, 2)) == r"V_- = \{2, 4\}"
    assert tex.domains(FiniteSet(1), EmptySet, FiniteSet(2)).split("\n") == [
        r"$V_1 = \{1\}$",
        r"$V_0 = \emptyset$",
        r"$V_- = \{2\}$",
    ]


def test_wrappers():
    assert tex.display("a") == "$$\na\n$$"


def test_boolean_expressions_use_sympy_printer():
    assert tex.boolean_expression(And(x, y)) == r"x \wedge y"
    assert tex.boolean_expression(Or(x, Not(y))) == r"x \vee \neg y"
    assert tex.mdnf(Or(And(x, y), Not(x))) == tex.boolean_expression(
        Or(And(x, y), Not(x))
    )
    assert tex.mknf(And(Or(x, y), Not(x))) == r"\neg x \wedge \left(x \vee y\right)"


def test_boolean_constants():
    assert tex.boolean_expression(S.true) == "1"
    assert tex.boolean_expression(False) == "0"
    assert tex.boolean_constant(S.false) == "0"
    assert tex.expression(True) == "1"


def test_deterministic_boolean_output():
    assert tex.boolean_expression(And(y, x)) == tex.boolean_expression(And(x, y))


def test_truth_values():
    assert tex.truth_value(1) == "1"
    assert tex.truth_value(0) == "0"
    assert tex.truth_value("X") == "—"
    assert tex.truth_value("—") == "—"


def test_truth_table_format():
    rows = [
        {"index": 0, "variables": (0, 0), "value": 1},
        {"index": 1, "variables": (0, 1), "value": "X"},
    ]
    assert tex.truth_table(rows) == "\n".join(
        [
            r"\begin{tabular}{c|c|c|c}",
            r"\hline",
            r"N & $x_1$ & $x_2$ & $f$ \\",
            r"\hline",
            r"0 & 0 & 0 & 1 \\",
            r"1 & 0 & 1 & — \\",
            r"\hline",
            r"\end{tabular}",
        ]
    )
    with pytest.raises(ValueError):
        tex.truth_table(rows, variable_names=["a"])


# Integration with the real project data.


def test_project_sigma_and_pi_match_domains():
    ones = sorted(int(i) for i in one_domain)
    zeros = sorted(int(i) for i in zero_domain)
    volatile = sorted(int(i) for i in dont_care)
    join = lambda v: ",".join(map(str, v))  # noqa: E731

    assert tex.sigma_form(one_domain, dont_care, 4) == (
        rf"f(x_{{1}},x_{{2}},x_{{3}},x_{{4}}) = Σ({join(ones)})\;1\;({join(volatile)})\;—"
    )
    assert tex.pi_form(zero_domain, dont_care, 4) == (
        rf"f(x_{{1}},x_{{2}},x_{{3}},x_{{4}}) = Π({join(zeros)})\;0\;({join(volatile)})\;—"
    )


def test_project_truth_table_uses_dash_not_x():
    out = tex.truth_table(generate_truth_table())
    assert "& X" not in out
    assert out.count("— \\\\") == len(dont_care)


# Boolean constants.


@pytest.mark.parametrize(
    ("value", "expected"),
    [(True, "1"), (False, "0"), (S.true, "1"), (S.false, "0")],
)
def test_boolean_constants_are_consistent(value, expected):
    assert tex.boolean_constant(value) == expected
    assert tex.boolean_expression(value) == expected
    assert tex.expression(value) == expected


@pytest.mark.parametrize("value", [1, 0, "1", None, x])
def test_boolean_constant_rejects_non_constants(value):
    with pytest.raises(TypeError):
        tex.boolean_constant(value)


# Truth-table values.


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0, "0"), (1, "1"), (Integer(0), "0"), (Integer(1), "1"),
     ("X", "—"), ("—", "—")],
)
def test_truth_value_accepts(value, expected):
    assert tex.truth_value(value) == expected


@pytest.mark.parametrize(
    "value", [2, -1, True, False, 1.0, None, "x", "1", "0", " X", "-", "–", ""]
)
def test_truth_value_rejects(value):
    with pytest.raises(ValueError, match="Invalid truth-table value"):
        tex.truth_value(value)


# Index validation.


def test_sorted_indices_accepts_int_and_sympy_integer():
    assert tex.sorted_indices([Integer(10), 2, Integer(7)]) == [2, 7, 10]
    assert tex.sorted_indices(FiniteSet(5, 3, 4)) == [3, 4, 5]
    assert tex.sorted_indices(EmptySet) == []
    assert all(type(i) is int for i in tex.sorted_indices(FiniteSet(1, 2)))


@pytest.mark.parametrize(
    "bad", [1.5, 2.0, Rational(1, 2), "3", None, True, x]
)
def test_sorted_indices_rejects_non_integers(bad):
    with pytest.raises(ValueError, match="integer"):
        tex.sorted_indices([1, bad])


def test_sigma_pi_reject_non_integer_indices():
    with pytest.raises(ValueError):
        tex.sigma_form([1.5], [], 2)
    with pytest.raises(ValueError):
        tex.pi_form([], FiniteSet(Rational(1, 2)), 2)


# Decimal representation.


def test_sigma_pi_exact_with_sympy_integers_and_empty_volatile():
    assert tex.sigma_form(FiniteSet(2, 1), EmptySet, 2) == r"f(x_{1},x_{2}) = Σ(1,2)\;1\;()\;—"
    assert tex.pi_form(FiniteSet(3, 0), EmptySet, 2) == r"f(x_{1},x_{2}) = Π(0,3)\;0\;()\;—"
    assert tex.sigma_form([], [], 1) == r"f(x_{1}) = Σ()\;1\;()\;—"


@pytest.mark.parametrize("count", [0, -1, 2.0, "4", None, True])
def test_variable_count_must_be_positive_integer(count):
    with pytest.raises(ValueError, match="variable_count"):
        tex.sigma_form([1], [], count)
    with pytest.raises(ValueError, match="variable_count"):
        tex.pi_form([1], [], count)


# Truth-table validation.

GOOD_ROWS = [
    {"index": 0, "variables": (0, 0), "value": 0},
    {"index": 1, "variables": (0, 1), "value": 1},
]


def test_truth_table_custom_names_and_function_name():
    assert tex.truth_table(GOOD_ROWS, ["a", "b"], "g").split("\n")[2] == (
        r"N & $a$ & $b$ & $g$ \\"
    )


@pytest.mark.parametrize("key", ["index", "variables", "value"])
def test_truth_table_requires_keys(key):
    row = {k: v for k, v in GOOD_ROWS[1].items() if k != key}
    with pytest.raises(ValueError, match="missing keys"):
        tex.truth_table([GOOD_ROWS[0], row])


def test_truth_table_rejects_unequal_vector_lengths():
    rows = [GOOD_ROWS[0], {"index": 1, "variables": (0, 1, 1), "value": 1}]
    with pytest.raises(ValueError, match="expected 2"):
        tex.truth_table(rows)


@pytest.mark.parametrize("names", [[], ["a"], ["a", "b", "c"]])
def test_truth_table_name_count_must_match(names):
    with pytest.raises(ValueError, match="variable names"):
        tex.truth_table(GOOD_ROWS, names)


@pytest.mark.parametrize(
    "bad_row",
    [
        {"index": 1, "variables": (0, 2), "value": 1},
        {"index": 1, "variables": (0, True), "value": 1},
        {"index": "1", "variables": (0, 1), "value": 1},
        {"index": 1, "variables": (0, 1), "value": "maybe"},
        {"index": 1, "variables": (), "value": 1},
    ],
)
def test_truth_table_rejects_malformed_rows(bad_row):
    with pytest.raises(ValueError):
        tex.truth_table([bad_row])


def test_truth_table_normalizes_x():
    rows = [{"index": 0, "variables": (0,), "value": "X"}]
    assert tex.truth_table(rows).split("\n")[4] == r"0 & 0 & — \\"


# No hardcoded assignment data in the generator.


def test_generator_source_has_no_assignment_data():
    from pathlib import Path

    source = Path(tex.__file__).read_text(encoding="utf-8")
    assert "266257" not in source
    assert "student_code" not in source


# Generated reference document.


def test_reference_document_is_up_to_date_and_matches_sympy_objects():
    from scripts.generate_latex_doc import OUTPUT, build_document

    document = build_document()
    assert OUTPUT.read_text(encoding="utf-8") == document, (
        "docs/latex-generator-test.md is stale; run "
        "`uv run python -m scripts.generate_latex_doc`"
    )
    assert tex.display(tex.sigma_form(one_domain, dont_care, 4)) in document
    assert tex.display(tex.pi_form(zero_domain, dont_care, 4)) in document
    for kind, domain in (
        ("one", one_domain),
        ("zero", zero_domain),
        ("volatile", dont_care),
    ):
        assert tex.inline(tex.domain_definition(kind, domain)) in document
    table = tex.display(tex.truth_table(generate_truth_table(), math_mode=True))
    assert table in document
    assert table.count(r" \\") == 16 + 1  # 16 data rows + header
    assert "```" not in document
    for old in ("\\(", "\\)", "\\[", "\\]"):
        assert old not in document.replace("\\\\", "")  # ignore row breaks
    assert document.count("$$") % 2 == 0
    assert r"egin{tabular}" not in document
    assert "Σm" not in document and "ΠM" not in document
    assert "| X |" not in document and "& X" not in document


def test_truth_table_accepts_sympy_integer_index():
    rows = [{"index": Integer(0), "variables": (0,), "value": 1}]
    assert tex.truth_table(rows).split("\n")[4] == r"0 & 0 & 1 \\"


def test_truth_table_math_mode_uses_array_without_dollars():
    rows = [{"index": 0, "variables": (0,), "value": "X"}]
    assert tex.truth_table(rows, math_mode=True).split("\n") == [
        r"\begin{array}{c|c|c}",
        r"\hline",
        r"N & x_1 & f \\",
        r"\hline",
        r"0 & 0 & — \\",
        r"\hline",
        r"\end{array}",
    ]


def test_decimal_forms_separate_components_with_thin_spaces():
    sigma = tex.sigma_form(FiniteSet(2, 1), FiniteSet(3), 2)
    pi = tex.pi_form(FiniteSet(0, 3), FiniteSet(2), 2)
    assert sigma == r"f(x_{1},x_{2}) = Σ(1,2)\;1\;(3)\;—"
    assert pi == r"f(x_{1},x_{2}) = Π(0,3)\;0\;(2)\;—"
    for form in (sigma, pi):
        assert form.count(r"\;") == 3
        assert " 1 " not in form and " 0 " not in form


# Named set expressions and relations.


def _names():
    return {
        one_domain: tex.DOMAIN_ONE,
        zero_domain: tex.DOMAIN_ZERO,
        dont_care: tex.DOMAIN_VOLATILE,
    }


def test_named_expression_prints_symbols_for_known_sets():
    from sympy import Intersection

    expr = Intersection(one_domain, zero_domain, evaluate=False)
    assert tex.named_expression(expr, _names()) == r"V_1 \cap V_0"
    # Unknown sets fall back to SymPy's own printing.
    assert tex.named_expression(FiniteSet(1, 2), {}) == tex.expression(FiniteSet(1, 2))


def test_relation_has_named_and_expanded_line():
    from src.function import domain_disjointness

    text = tex.relation(domain_disjointness[0], _names())
    lines = text.split("\n")
    assert lines[0] == r"\begin{aligned}"
    assert lines[1] == r"V_1 \cap V_0 &= \emptyset \\"
    assert lines[2] == (
        tex.expression(one_domain)
        + r" \cap "
        + tex.expression(zero_domain)
        + r" &= \emptyset"
    )
    assert lines[3] == r"\end{aligned}"


def test_aligned_and_definition():
    assert tex.definition("a", "b") == "a = b"
    assert tex.aligned([("a", "1"), ("b", "2")]) == (
        "\\begin{aligned}\na &= 1 \\\\\nb &= 2\n\\end{aligned}"
    )

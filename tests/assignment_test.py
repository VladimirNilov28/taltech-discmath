"""Tests for the assignment Markdown generator (temporary files only)."""

import hashlib
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import generate_assignment as gen
from src import function as data
from src import latex as tex

REAL_TEMPLATE = gen.TEMPLATE


def marker(name: str) -> str:
    return f"<!-- GENERATED: {name} -->"


def make_template(extra: str = "") -> str:
    """A template using every known placeholder plus ordinary Markdown/math."""
    body = "\n\n".join(marker(name) for name in gen.build_values())
    return (
        "# Title\n\nPlain text with $V_1$ inline math.\n\n"
        "$$\nV_0 = V \\setminus (V_1 \\cup V_-)\n$$\n\n" + body + extra + "\n"
    )


@pytest.fixture
def values():
    return gen.build_values()


def test_all_placeholders_are_replaced(values):
    result = gen.fill_template(make_template(), values)
    assert "GENERATED" not in result
    for text in values.values():
        assert text in result


def test_generate_writes_output_and_keeps_template(tmp_path):
    template = tmp_path / "template.md"
    template.write_text(make_template(), encoding="utf-8")
    before = template.read_bytes()
    output = tmp_path / "out" / "doc.md"

    assert gen.generate(template, output) == output
    assert template.read_bytes() == before
    assert "GENERATED" not in output.read_text(encoding="utf-8")


def test_refuses_to_overwrite_template(tmp_path):
    template = tmp_path / "template.md"
    template.write_text(make_template(), encoding="utf-8")
    with pytest.raises(gen.AssignmentError, match="differ"):
        gen.generate(template, template)
    assert marker("student-code") in template.read_text(encoding="utf-8")


def test_missing_placeholder_is_detected(values):
    template = make_template().replace(marker("truth-table"), "")
    with pytest.raises(gen.AssignmentError, match="missing from template.*truth-table"):
        gen.fill_template(template, values)


def test_unknown_placeholder_is_detected(values):
    template = make_template(extra=f"\n{marker('no-such-thing')}")
    with pytest.raises(gen.AssignmentError, match="Unknown.*no-such-thing"):
        gen.fill_template(template, values)


def test_ordinary_markdown_and_template_math_are_preserved(values):
    result = gen.fill_template(make_template(), values)
    assert result.startswith("# Title\n\nPlain text with $V_1$ inline math.\n\n")
    assert "$$\nV_0 = V \\setminus (V_1 \\cup V_-)\n$$" in result


def test_backslashes_in_values_survive_substitution(values):
    result = gen.fill_template(make_template(), {**values, "truth-table": r"\1 \g<0> \n"})
    assert r"\1 \g<0> \n" in result


def project_names():
    return {
        data.one_domain: tex.DOMAIN_ONE,
        data.zero_domain: tex.DOMAIN_ZERO,
        data.dont_care: tex.DOMAIN_VOLATILE,
        data.universe: tex.DOMAIN_UNIVERSE,
    }


def test_placeholders_match_the_real_template(values):
    found = {m.group(1) for m in gen.PLACEHOLDER.finditer(REAL_TEMPLATE.read_text("utf-8"))}
    assert found == set(values)


def test_decimal_representations_come_from_project_data(values):
    expected = "\n\n".join(
        [
            tex.display(tex.sigma_form(data.one_domain, data.dont_care, 4)),
            tex.display(tex.pi_form(data.zero_domain, data.dont_care, 4)),
        ]
    )
    assert values["decimal-representations"] == expected
    assert "—" in expected and "Σ" in expected and "Π" in expected


def test_truth_table_is_a_math_array(values):
    table = values["truth-table"]
    assert table.startswith("$$\n\\begin{array}")
    assert table.count(r" \\") == 17  # 16 rows + header
    assert "X" not in table


def test_domain_calculations_come_from_project_data(values):
    one = values["one-domain-calculation"]
    assert f"`{data.one_domain_hex}`" in one
    assert tex.finite_set(data.one_domain) in one
    assert tex.hex_digit_set(data.one_domain_symbols) in one

    volatile = values["volatile-domain-calculation"]
    assert f"`{data.dont_care_hex}`" in volatile
    assert tex.hex_digit_set(data.dont_care_hex_symbols) in volatile
    assert tex.hex_digit_set(data.dont_care_symbols) in volatile
    assert tex.finite_set(data.dont_care) in volatile

    zero = values["zero-domain-calculation"]
    assert zero == tex.display(
        "V_0 = "
        + tex.expression(data.zero_domain_complement.rhs)
        + " = "
        + tex.finite_set(data.zero_domain)
    )


def test_domain_disjointness_is_built_from_sympy_relations(values):
    names = project_names()
    expected = "\n\n".join(
        tex.display(tex.relation(eq, names)) for eq in data.domain_disjointness
    )
    assert values["domain-disjointness"] == expected
    for symbols in (r"V_1 \cap V_0", r"V_1 \cap V_-", r"V_0 \cap V_-"):
        assert symbols + r" &= \emptyset" in expected
    assert expected.count("$$") == 6


def test_domain_completeness_is_built_from_sympy_relation(values):
    assert values["domain-completeness"] == tex.display(
        tex.relation(data.domain_completeness, project_names())
    )
    assert r"V_1 \cup V_0 \cup V_- &= V" in values["domain-completeness"]


def test_zero_domain_complement_is_built_from_sympy_relation(values):
    text = values["zero-domain-complement"]
    assert text == tex.display(tex.expression(data.zero_domain_complement))
    # Both sides of the equality, with the actual sets substituted.
    assert tex.expression(data.zero_domain) + " = " in text
    assert tex.expression(data.universe) + r" \setminus" in text
    assert tex.expression(data.one_domain) in text
    assert tex.expression(data.dont_care) in text
    assert "V_" not in text


def test_student_code_values_come_from_project_data(values):
    text = values["student-code"]
    assert f"`{data.student_code}`" in text
    assert tex.inline(data.digits) in text
    assert tex.inline(data.last_five) in text
    assert f"`{data.matriculation_hex}`" in text
    assert "Decimal value" not in text  # would repeat the last five digits


def test_generated_values_use_obsidian_delimiters(values):
    for name, text in values.items():
        assert "```" not in text, name
        assert r"\(" not in text and r"\[" not in text, name
        assert text.count("$$") % 2 == 0, name
    assert f"`{data.student_code}`" in values["student-code"]
    assert f"`{data.matriculation_hex}`" in values["student-code"]


def test_missing_mathematical_data_fails_clearly():
    incomplete = SimpleNamespace(
        **{k: v for k, v in vars(data).items() if k != "one_domain_symbols"}
    )
    with pytest.raises(gen.AssignmentError, match="one_domain_symbols"):
        gen.build_values(incomplete)


def test_hex_digit_set_validation():
    assert tex.hex_digit_set({"C", "0", "A", "A"}) == r"\{0, A, C\}"
    assert tex.hex_digit_set([]) == r"\emptyset"
    for bad in ("G", "AB", 5, ""):
        with pytest.raises(ValueError, match="hexadecimal"):
            tex.hex_digit_set([bad])  # type: ignore[list-item]


def test_universe_symbol():
    assert tex.domain_definition("universe", [1, 0]) == r"V = \{0, 1\}"


def test_real_template_is_filled_completely_in_temp_dir(tmp_path):
    digest = hashlib.sha256(REAL_TEMPLATE.read_bytes()).hexdigest()
    output = gen.generate(REAL_TEMPLATE, tmp_path / "01-function.md")
    text = output.read_text(encoding="utf-8")

    assert "GENERATED" not in text
    assert text.startswith("# Individual Partially Defined Boolean Function")
    assert tex.display(tex.sigma_form(data.one_domain, data.dont_care, 4)) in text
    # Obsidian math: no \( \) \[ \] delimiters, no doubled command backslashes.
    for old in (r"\(", r"\)", r"\[", r"\]"):
        assert old not in text
    assert not re.search(r"\\\\[A-Za-z]", text)
    assert text.count("$$") % 2 == 0
    template = REAL_TEMPLATE.read_text(encoding="utf-8")
    assert r"\(" not in template and r"\)" not in template
    assert not re.search(r"\\\\[A-Za-z]", template)
    assert hashlib.sha256(REAL_TEMPLATE.read_bytes()).hexdigest() == digest
    assert Path(gen.OUTPUT) != output

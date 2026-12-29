"""
Build ``docs/01-function.md`` from ``templates/01-function.md``.

The template holds the human-written text and ``<!-- GENERATED: name -->``
placeholders. Two kinds of placeholders are filled here:

* ``name`` — calculation displays built from ``src/function.py`` and
  formatted by ``src/latex.py``;
* ``proof-<name>`` — proof fragments written by the tests into
  ``build/proofs/`` (see ``tests/proof.py``).

The build first runs the test suite and stops if any test fails, so the
document is only written from verified mathematics. It then joins the parts
into one Word file, ``build/IAX0010-homework-266257TAF.docx`` (see ``write_word``).

Usage:  uv run python build_docs.py
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:  # allow running as a plain script
    sys.path.insert(0, str(ROOT))

from src import function as function_data  # noqa: E402
from src import latex as tex  # noqa: E402
from tests.proof import PROOF_DIR  # noqa: E402

TEMPLATE = ROOT / "templates" / "01-function.md"
OUTPUT = ROOT / "docs" / "01-function.md"
MINIMIZATION_TEMPLATE = ROOT / "templates" / "02-minimization.md"
MINIMIZATION_OUTPUT = ROOT / "docs" / "02-minimization.md"
NORMAL_FORMS_TEMPLATE = ROOT / "templates" / "03-normal-forms.md"
NORMAL_FORMS_OUTPUT = ROOT / "docs" / "03-normal-forms.md"
SHANNON_TEMPLATE = ROOT / "templates" / "04-shannon-expansion.md"
SHANNON_OUTPUT = ROOT / "docs" / "04-shannon-expansion.md"
RESIDUAL_TEMPLATE = ROOT / "templates" / "05-residual-functions.md"
RESIDUAL_OUTPUT = ROOT / "docs" / "05-residual-functions.md"
REED_MULLER_TEMPLATE = ROOT / "templates" / "06-reed-muller.md"
REED_MULLER_OUTPUT = ROOT / "docs" / "06-reed-muller.md"
# (template, output) pairs built by main().
DOCUMENTS = (
    (TEMPLATE, OUTPUT),
    (MINIMIZATION_TEMPLATE, MINIMIZATION_OUTPUT),
    (NORMAL_FORMS_TEMPLATE, NORMAL_FORMS_OUTPUT),
    (SHANNON_TEMPLATE, SHANNON_OUTPUT),
    (RESIDUAL_TEMPLATE, RESIDUAL_OUTPUT),
    (REED_MULLER_TEMPLATE, REED_MULLER_OUTPUT),
)

PLACEHOLDER = re.compile(r"<!--\s*GENERATED:\s*([A-Za-z0-9_-]+)\s*-->")
PROOF_PREFIX = "proof-"


class AssignmentError(Exception):
    """Raised when the template or the mathematical data is unusable."""


def _get(data: Any, name: str):
    """Fetch a required value from the data module, failing clearly."""
    try:
        return getattr(data, name)
    except AttributeError:
        raise AssignmentError(
            f"Required mathematical value {name!r} is not available"
        ) from None


def build_values(data: Any = function_data) -> dict[str, str]:
    """Map every calculation placeholder to its generated Markdown (Obsidian math)."""
    one = _get(data, "one_domain")
    zero = _get(data, "zero_domain")
    volatile = _get(data, "dont_care")
    complement = _get(data, "zero_domain_complement")
    rows = _get(data, "generate_truth_table")()
    variable_count = len(rows[0]["variables"])

    def attribute(name: str) -> str:
        return _get(data, name)

    def hex_set(name: str) -> str:
        return tex.hex_digit_set(attribute(name))

    return {
        "student-code": "\n".join(
            [
                f"- Student code: `{attribute('student_code')}`",
                f"- Extracted digits: {tex.inline(attribute('digits'))}",
                f"- Last five digits (decimal): {tex.inline(attribute('last_five'))}",
                f"- Hexadecimal value: `{attribute('matriculation_hex')}`",
            ]
        ),
        "one-domain-calculation": "\n\n".join(
            [
                f"- First seven-digit hexadecimal number: `{attribute('one_domain_hex')}`",
                tex.display(
                    tex.aligned(
                        [
                            ("H_7", hex_set("one_domain_symbols")),
                            (tex.DOMAIN_ONE, tex.finite_set(one)),
                        ]
                    )
                ),
            ]
        ),
        "volatile-domain-calculation": "\n\n".join(
            [
                f"- First nine-digit hexadecimal number: `{attribute('dont_care_hex')}`",
                tex.display(
                    tex.aligned(
                        [
                            ("H_9", hex_set("dont_care_hex_symbols")),
                            ("H^{-}", hex_set("dont_care_symbols")),
                            (tex.DOMAIN_VOLATILE, tex.finite_set(volatile)),
                        ]
                    )
                ),
            ]
        ),
        "zero-domain-calculation": tex.display(
            tex.definition(
                tex.DOMAIN_ZERO,
                tex.definition(tex.expression(complement.rhs), tex.finite_set(zero)),
            )
        ),
        "decimal-representations": "\n\n".join(
            [
                tex.display(tex.sigma_form(one, volatile, variable_count)),
                tex.display(tex.pi_form(zero, volatile, variable_count)),
            ]
        ),
        "truth-table": tex.display(tex.truth_table(rows, math_mode=True)),
    }


def load_proofs(proof_dir: Path = PROOF_DIR) -> dict[str, str]:
    """Read the proof fragments written by the tests, keyed by placeholder name."""
    if not proof_dir.is_dir():
        return {}
    return {
        path.stem: path.read_text(encoding="utf-8").rstrip("\n")
        for path in sorted(proof_dir.glob(f"{PROOF_PREFIX}*.md"))
    }


def fill_template(template: str, values: dict[str, str]) -> str:
    """Replace all placeholders in ``template``; fail on any mismatch."""
    found = [match.group(1) for match in PLACEHOLDER.finditer(template)]
    unknown = sorted(set(found) - set(values))
    if unknown:
        raise AssignmentError(f"Unknown placeholders in template: {unknown}")
    missing = sorted(set(values) - set(found))
    if missing:
        raise AssignmentError(f"Placeholders missing from template: {missing}")

    # A function replacement keeps backslashes in LaTeX untouched.
    result = PLACEHOLDER.sub(lambda match: values[match.group(1)], template)

    if "GENERATED" in result:
        raise AssignmentError("Unfilled GENERATED markers remain in the output")
    return result


def generate(
    template_path: Path = TEMPLATE,
    output_path: Path = OUTPUT,
    data: Any = function_data,
    proofs: dict[str, str] | None = None,
) -> Path:
    """Read the template, fill it and write the completed document."""
    if template_path.resolve() == output_path.resolve():
        raise AssignmentError("Output path must differ from the template path")
    if proofs is None:
        proofs = load_proofs()
    template = template_path.read_text(encoding="utf-8")

    needed = {m.group(1) for m in PLACEHOLDER.finditer(template)}
    missing_proofs = sorted(
        name for name in needed if name.startswith(PROOF_PREFIX) and name not in proofs
    )
    if missing_proofs:
        raise AssignmentError(
            f"No proof fragment for {missing_proofs}; run `uv run python build_docs.py`"
        )

    # Each template gets only the values it names, so one template's
    # proof fragments never have to appear in another template.
    calculations = build_values(data)
    values = {}
    for name in needed:
        if name in proofs:
            values[name] = proofs[name]
        elif name in calculations:
            values[name] = calculations[name]
    document = fill_template(template, values)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(document, encoding="utf-8", newline="\n")
    return output_path


# ---- one Word document ----------------------------------------------------------
#
# The completed parts are joined into one Markdown file. Each display array (truth
# tables, Karnaugh and McCluskey tables) becomes a Markdown table, so that Word draws
# the borders. pandoc turns the TeX into editable Word equations. python-docx adds
# the title page, page breaks, page numbers and the style of the reference list.

BUILD_DIR = ROOT / "build"
WORD_OUTPUT = BUILD_DIR / "IAX0010-homework-266257TAF.docx"
MARKDOWN_OUTPUT = BUILD_DIR / "IAX0010-homework.md"
PANDOC_INPUT = "markdown+tex_math_dollars+footnotes+pipe_tables"
FONT = "Times New Roman"

TITLE_UNIVERSITY = "Tallinn University of Technology"
TITLE_COURSE = "IAX0010 Discrete Mathematics"
TITLE_KIND = "Written homework"
STUDENT_NAME = "Vladimir Nilov"
STUDENT_GROUP = "IADB10"
STUDENT_MATRICULATION = "266257TAF"

# IEEE reference list (IEEE Reference Guide for Authors). The numbers follow the
# order of the first citation in the text; ``check_citations`` enforces it.
REFERENCES = [
    "H. Lensen, “Written homework (kirjalik kodutöö), IAX0010 Discrete Mathematics, "
    "2026 session,” Tallinn Univ. Technol., Tallinn, Estonia, 2026 (in Estonian). "
    "Accessed: Dec. 29, 2026. [Online]. Available: https://www.diskmat.ee/kaug/kodokaug.htm",
    "IAX0010 Discrete Mathematics, lecture slides, Tallinn Univ. Technol., Tallinn, "
    "Estonia, (n.d.) [PDF, 344 pp.].",
    "M. Karnaugh, “The map method for synthesis of combinational logic circuits,” "
    "*Trans. Amer. Inst. Elect. Eng., Part I, Commun. Electron.*, vol. 72, no. 5, "
    "pp. 593–599, Nov. 1953, doi: 10.1109/TCE.1953.6371932.",
    "E. J. McCluskey Jr., “Minimization of Boolean functions,” *Bell Syst. Tech. J.*, "
    "vol. 35, no. 6, pp. 1417–1444, Nov. 1956, doi: 10.1002/j.1538-7305.1956.tb03835.x.",
    "C. E. Shannon, “A symbolic analysis of relay and switching circuits,” *Trans. "
    "Amer. Inst. Elect. Eng.*, vol. 57, no. 12, pp. 713–723, Dec. 1938, "
    "doi: 10.1109/T-AIEE.1938.5057767.",
    "I. S. Reed, “A class of multiple-error-correcting codes and the decoding scheme,” "
    "*Trans. IRE Prof. Group Inf. Theory*, vol. 4, no. 4, pp. 38–49, Sep. 1954, "
    "doi: 10.1109/TIT.1954.1057465.",
    "D. E. Muller, “Application of Boolean algebra to switching circuit design and to "
    "error detection,” *Trans. IRE Prof. Group Electron. Comput.*, vol. EC-3, no. 3, "
    "pp. 6–12, Sep. 1954, doi: 10.1109/IREPGELC.1954.6499441.",
]

CITATION = re.compile(r"\[(\d+)\]")
DISPLAY_ARRAY = re.compile(
    r"\$\$\n(\\begin\{array\}\{[^}]*\}.*?\\end\{array\})\n\$\$", re.S
)
ARRAY_START = re.compile(r"\\begin\{array\}\{([^}]*)\}")
COLUMN_LETTER = re.compile(r"[lcr]")


def check_citations(markdown: str, count: int = len(REFERENCES)) -> None:
    """Citations must be numbered 1..count in the order of their first use."""
    order: list[int] = []
    for match in CITATION.finditer(markdown):
        number = int(match.group(1))
        if number not in order:
            order.append(number)
    expected = list(range(1, count + 1))
    if order != expected:
        raise AssignmentError(f"Citations appear as {order}, expected {expected}")


def array_to_pipe_table(block: str) -> str:
    """Turn a display ``array`` (its first row is the header) into a Markdown table."""
    start = ARRAY_START.match(block)
    if start is None:
        raise AssignmentError("Block is not an array environment")
    columns = len(COLUMN_LETTER.findall(start.group(1)))
    rows: list[list[str]] = []
    body = block[start.end() :].replace("\\end{array}", "")
    for line in body.split("\n"):
        line = line.strip()
        if not line or line == "\\hline":
            continue
        if not line.endswith("\\\\"):
            raise AssignmentError(f"Array row without a row break: {line!r}")
        cells = [cell.strip() for cell in line[:-2].split("&")]
        if len(cells) != columns:
            raise AssignmentError(
                f"Array row has {len(cells)} cells, expected {columns}: {line!r}"
            )
        rows.append(cells)

    def math_cell(text: str) -> str:
        return f"${text}$" if text else ""

    header, *data = rows
    lines = [
        "| " + " | ".join(math_cell(cell) for cell in header) + " |",
        "|" + "|".join(":---:" for _ in range(columns)) + "|",
    ]
    lines += ["| " + " | ".join(math_cell(c) for c in row) + " |" for row in data]
    return "\n".join(lines)


def combine_markdown(parts: list[str]) -> str:
    """Join the completed documents into one Markdown file with the reference list."""
    body = "\n\n".join(part.strip() for part in parts) + "\n"
    body = DISPLAY_ARRAY.sub(
        lambda match: "\n" + array_to_pipe_table(match.group(1)) + "\n", body
    )
    check_citations(body)
    entries = "\n\n".join(
        f'::: {{custom-style="Reference"}}\n{entry}\n:::' for entry in REFERENCES
    )
    return f"{body}\n# References\n\n{entries}\n"


def _plain_style(style, size: float, bold: bool) -> None:
    """Set a font and black text without theme overrides, so Word uses them as given."""
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    properties = style.element.get_or_add_rPr()
    fonts = properties.find(qn("w:rFonts"))
    for attribute in list(fonts.attrib):
        if "theme" in attribute.lower():
            del fonts.attrib[attribute]
    color = properties.find(qn("w:color"))
    for attribute in list(color.attrib):
        if "theme" in attribute.lower():
            del color.attrib[attribute]


def _style_reference(path: Path) -> None:
    """Adjust pandoc's reference styles: fonts, heading colour and spacing."""
    import docx
    from docx.oxml.ns import qn
    from docx.shared import Pt

    document = docx.Document(path)
    styles = document.styles
    _plain_style(styles["Normal"], 11, False)
    _plain_style(styles["Heading 1"], 16, True)
    _plain_style(styles["Heading 2"], 13, True)
    _plain_style(styles["Heading 3"], 11, True)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.15
    defaults = document.styles.element.find(qn("w:docDefaults"))
    fonts = defaults.find(f".//{qn('w:rFonts')}")
    for attribute in list(fonts.attrib):
        if "theme" in attribute.lower():
            del fonts.attrib[attribute]
    fonts.set(qn("w:ascii"), FONT)
    fonts.set(qn("w:hAnsi"), FONT)
    document.save(path)


def _add_title_page(document) -> None:
    """Title page: course and kind centred, name, group and number on the right."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    first = document.paragraphs[0]
    lines = [
        (TITLE_UNIVERSITY, WD_ALIGN_PARAGRAPH.CENTER, 14, False, 0),
        (TITLE_COURSE, WD_ALIGN_PARAGRAPH.CENTER, 18, True, 160),
        (TITLE_KIND, WD_ALIGN_PARAGRAPH.CENTER, 14, False, 8),
        (STUDENT_NAME, WD_ALIGN_PARAGRAPH.RIGHT, 14, True, 280),
        (f"Group {STUDENT_GROUP}", WD_ALIGN_PARAGRAPH.RIGHT, 12, False, 6),
        (
            f"Matriculation number {STUDENT_MATRICULATION}",
            WD_ALIGN_PARAGRAPH.RIGHT,
            12,
            False,
            2,
        ),
    ]
    for text, alignment, size, bold, before in lines:
        paragraph = first.insert_paragraph_before()
        paragraph.alignment = alignment
        paragraph.paragraph_format.space_before = Pt(before)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(text)
        run.font.size = Pt(size)
        run.font.bold = bold


def _set_borders(table) -> None:
    """Draw single borders on a table, placed where the schema expects them."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    properties = table._tbl.tblPr
    for old in properties.findall(qn("w:tblBorders")):
        properties.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        for name, value in (
            ("w:val", "single"),
            ("w:sz", "4"),
            ("w:space", "0"),
            ("w:color", "000000"),
        ):
            element.set(qn(name), value)
        borders.append(element)
    later = {
        qn(name)
        for name in (
            "w:shd",
            "w:tblLayout",
            "w:tblCellMar",
            "w:tblLook",
            "w:tblCaption",
            "w:tblDescription",
        )
    }
    for index, child in enumerate(properties):
        if child.tag in later:
            properties.insert(index, borders)
            break
    else:
        properties.append(borders)


def _page_number_field():
    """A PAGE field for the footer."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = "1"
    run.append(text)
    field.append(run)
    return field


def _finish_word(document) -> None:
    """Page size and margins, page breaks, tables, references, footer, properties."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Mm, Pt

    for section in document.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.left_margin = section.right_margin = Cm(2.5)
        section.top_margin = section.bottom_margin = Cm(2.5)

    for paragraph in document.paragraphs:
        if paragraph.style.name == "Heading 1":
            paragraph.paragraph_format.page_break_before = True
        if paragraph.style.name == "Reference":
            paragraph.paragraph_format.left_indent = Cm(0.9)
            paragraph.paragraph_format.first_line_indent = Cm(-0.9)

    for table in document.tables:
        _set_borders(table)
        for row_index, row in enumerate(table.rows):
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(10)
                        run.font.bold = row_index == 0

    section = document.sections[0]
    section.different_first_page_header_footer = True
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer._p.append(_page_number_field())

    properties = document.core_properties
    properties.title = f"{TITLE_COURSE}: {TITLE_KIND.lower()}"
    properties.author = STUDENT_NAME
    properties.subject = (
        f"{STUDENT_GROUP}, matriculation number {STUDENT_MATRICULATION}"
    )


def write_word(markdown: str, output: Path = WORD_OUTPUT) -> Path:
    """Convert the combined Markdown to one Word file with a title page."""
    import docx
    import pypandoc

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    MARKDOWN_OUTPUT.write_text(markdown, encoding="utf-8", newline="\n")
    pandoc = pypandoc.get_pandoc_path()
    reference = BUILD_DIR / "reference.docx"
    with reference.open("wb") as handle:
        subprocess.run(
            [pandoc, "--print-default-data-file", "reference.docx"],
            stdout=handle,
            check=True,
        )
    _style_reference(reference)
    body = BUILD_DIR / "body.docx"
    pypandoc.convert_file(
        str(MARKDOWN_OUTPUT),
        "docx",
        format=PANDOC_INPUT,
        outputfile=str(body),
        extra_args=["--reference-doc", str(reference)],
    )
    document = docx.Document(body)
    _add_title_page(document)
    _finish_word(document)
    document.save(output)
    return output


def run_tests() -> bool:
    """Run the full test suite from a clean proof directory."""
    shutil.rmtree(PROOF_DIR, ignore_errors=True)
    result = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    return result.returncode == 0


def main() -> int:
    """Command-line entry point: verify first, then render the document."""
    if not run_tests():
        print("Error: tests failed; the document was not built.", file=sys.stderr)
        return 1
    for template, output in DOCUMENTS:
        try:
            path = generate(template, output)
        except (AssignmentError, OSError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
        print(f"Wrote {path}")
    try:
        combined = combine_markdown(
            [output.read_text(encoding="utf-8") for _, output in DOCUMENTS]
        )
        word = write_word(combined)
    except (
        AssignmentError,
        OSError,
        RuntimeError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {word}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

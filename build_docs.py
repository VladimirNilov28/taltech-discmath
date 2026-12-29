"""
Build ``docs/01-function.md`` from ``templates/01-function.md``.

The template holds the human-written text and ``<!-- GENERATED: name -->``
placeholders. Two kinds of placeholders are filled here:

* ``name`` — calculation displays built from ``src/function.py`` and
  formatted by ``src/latex.py``;
* ``proof-<name>`` — proof fragments written by the tests into
  ``build/proofs/`` (see ``tests/proof.py``).

The build first runs the test suite and stops if any test fails, so the
document is only written from verified mathematics.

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
    return 0


if __name__ == "__main__":
    sys.exit(main())

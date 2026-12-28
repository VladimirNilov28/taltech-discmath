"""
Proof recorder shared by the tests.

A test that verifies a property also writes the proof as LaTeX (Obsidian
math) to ``build/proofs/proof-<name>.md``. ``build_docs.py`` reads these
fragments and inserts them into the template placeholders
``<!-- GENERATED: proof-<name> -->``. Nothing here computes mathematics:
the formulas are built from the values the test has just checked.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROOF_DIR = ROOT / "build" / "proofs"


def record(name: str, *blocks: str) -> Path:
    """Write the proof fragment ``proof-<name>`` made of Markdown blocks."""
    PROOF_DIR.mkdir(parents=True, exist_ok=True)
    path = PROOF_DIR / f"proof-{name}.md"
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")
    return path

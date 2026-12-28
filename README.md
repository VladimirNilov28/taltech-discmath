# IAX0010 Discrete Mathematics

Homework workspace for TalTech IAX0010 Discrete Mathematics: a step-by-step workflow with Python, SymPy, Markdown and automated verification.

## Principles

- Python/SymPy is the single source of truth for mathematical expressions (later converted to LaTeX).
- Markdown (`templates/`) is the single source of truth for explanations and reasoning.
- `src/` only calculates; `tests/` verifies each property and writes its proof as LaTeX (`build/proofs/`).
- `build_docs.py` runs the tests first and fills the templates with the verified formulas.
- The final single document (PDF preferred by the assignment) is assembled outside this repository.

## Stack

Python 3.12+, uv, SymPy, pytest.

## Structure

    templates/    one Markdown template per assignment stage (01–06)
    src/          Python/SymPy calculations and LaTeX formatting
    tests/        pytest verification and proofs
    build_docs.py tests, then renders templates into docs/
    docs/         generated documents
    PROGRESS.md   checklist

## Setup

    uv sync --locked
    uv run pytest
    uv run python build_docs.py

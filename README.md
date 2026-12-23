# IAX0010 Discrete Mathematics

Homework workspace for TalTech IAX0010 Discrete Mathematics: a step-by-step workflow with Python, SymPy, Markdown and automated verification.

## Principles

- Python/SymPy is the single source of truth for mathematical expressions (later converted to LaTeX).
- Markdown (`assignment/`) is the single source of truth for explanations and reasoning.
- pytest independently verifies mathematical properties and results.
- The final DOCX is assembled outside this repository.

## Stack

Python 3.12+, uv, SymPy, pytest.

## Structure

    assignment/   one Markdown template per assignment stage (01–06)
    src/          Python/SymPy code
    tests/        pytest verification
    scripts/      helper scripts
    PROGRESS.md   checklist

## Setup

    uv sync --locked
    uv run pytest

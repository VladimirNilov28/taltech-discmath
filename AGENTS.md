# AGENTS.md — working agreements for the IAX0010 homework

Read this before changing anything. It records decisions made in chat, so they are not lost between sessions.

## Who and how we work
- Student: Vladimir Nilov, group IADB10. Chat with the assistant in Russian. Everything written to the repo (code, docstrings, tests, documents) is in English.
- The student is a beginner in discrete mathematics and will defend the homework in English. Explain each English term once, with a short Russian gloss.
- Short answers. Code goes into code blocks, not into line-number references.
- Step by step: the student writes or copies the code, the assistant explains each piece. Agree on the next step before going beyond the step under discussion.
- Do not commit or push unless the student asks.
- No extra `scripts/` folder. No editor plugins for chat math.

## Sources of truth
- Task text: the Estonian homework (https://www.diskmat.ee/kaug/kodokaug.htm). The English page could not be fetched; use English only as a reference.
- Notation: the lecturer's slides in `docs/study.pdf`. Text extraction garbles superscripts and dashes, so check symbols on the rendered page images. Summary: skill `iax0010-teacher-notation`.
- Do not commit `docs/study.pdf` (teacher's material, 17.7 MB).

## Notation (lecturer's)
- Domains are superscripts: one-domain $V^{1}$, zero-domain $V^{0}$, volatile-domain $V^{-}$.
- Undefined value in tables, decimal forms and K-maps: the em dash `—`.
- Decimal forms: $\Sigma(\dots)\,1\,(\dots)\,\text{—}$ and $\Pi(\dots)\,0\,(\dots)\,\text{—}$.
- MDNK = MDNF, MKNK = MCNF (Estonian → English).
- Täielik DNK = Complete DNF = disjunction of all prime implicants (not the canonical form).
- Taandatud DNK = reduced DNF.
- Jääkfunktsioon = subfunction (cofactor).
- Variables $x_1 \dots x_4$; $x_1$ is the leftmost bit of a row index (as in `src/function.py`).

## Code conventions
- Python 3.12+, `uv`, SymPy, pytest, ruff (line length 88, 4 spaces). Commands: `uv run pytest`, `uv run ruff check .`, `uv run ruff format .`.
- `src/` contains calculations. `tests/` verifies properties and writes proof fragments. `build_docs.py` runs the tests first and then fills `templates/` into `docs/`.
- Use SymPy objects only where the value is rendered: domains, terms, covers, truth-table values, K-map cell values. Use plain Python for row indices, bit strings, `bool` checks, counters, and input dictionaries for `subs`.
- Pass domains as arguments to functions. Do not read module globals inside library functions. The student's code stays hardcoded in `src/function.py` for now; it will be adapted at the end.
- Tests check rules (membership, coverage, equivalence on the domains), not copied answers. Hand-checked examples are allowed when marked as such.
- Obsidian math: `$...$` inline, `$$` on their own lines for display. No `\(` / `\[`. Placeholders use HTML comments `<!-- GENERATED: name -->`.
- Each template gets only the values it names. A proof fragment `build/proofs/proof-<name>.md` is used only by a template that has the placeholder `<!-- GENERATED: proof-<name> -->`. A name a template does not use is ignored.

## Current state
- Task 1 (`docs/01-function.md`) is done. Commits: `5337ca9`, `ea5a80c`, `38aaf75`.
- Task 2 (minimization) is done for items 3–6, in three documents:
  - `docs/02-minimization.md` (item 3): MDNK by Karnaugh map, MKNK by McCluskey, equality check, minimality checks, alternative minimal forms (3 for MDNK, we chose M_2).
  - `docs/03-normal-forms.md` (items 4–6): MKNK expanded and simplified to a DNF (6 terms; same function as MKNK, different from MDNK on the volatile rows 13 and 15); complete DNF (6 prime implicants); reduced DNF (5 terms, equal to MDNK); complete CNF (6 clauses).
- Source code: `src/minimization.py`, `src/normal_forms.py`; tests: `tests/minimization_test.py`, `tests/normal_forms_test.py`.
- Still open: items 7–8 (Shannon expansion, template `04-shannon-expansion.md`), item 9 (residual functions, `05-residual-functions.md`), item 10 (Reed–Muller, `06-reed-muller.md`), updating `PROGRESS.md`. Templates 04–06 are still empty stubs.

## Tooling
- Editor: Zed. Python formatting on save with `ruff format` (global `ruff` in `~/.local/bin`). Zed settings are personal and not in the repo.
- Git remote: `origin` (`main`).

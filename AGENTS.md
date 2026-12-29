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
- A proof fragment `build/proofs/proof-<name>.md` needs a matching placeholder in the template, otherwise `build_docs.py` fails.

## Current state (2026-12-28)
- Task 1 (`docs/01-function.md`) is done and generated. Commits: `5337ca9`, `ea5a80c`, `38aaf75`.
- Task 2 (minimization) is in progress, in `src/minimization.py` and `tests/minimization_test.py`:
  - done and tested: `row_assignment`, `minterm`, `value_at`, `merge`, `prime_implicants`, `minimal_cover`, `minimal_dnf`, `minimal_cnf` (the last four were written ahead of the agreed order; the student has not yet walked through them);
  - Karnaugh map: `karnaugh_grid` (Gray order, step 1), `karnaugh_values` (cell values as SymPy objects, step 2), `rectangle` (step 3).
  - Next: step 4, choose rectangles that contain only 1s and volatile cells and are not inside a bigger rectangle; compare them with the prime implicants; then the minimal cover.
- Task 2 item 3 is done: `docs/02-minimization.md` is generated from `templates/02-minimization.md`. MDNK by Karnaugh map, MKNK by McCluskey, equality check, minimality checks, and the alternative minimal forms (3 for MDNK).
- Still open for task 2: items 4–6 (MKNK to DNF by algebra and comparison; Complete DNF, Reduced DNF; Complete CNF) as templates `03-normal-forms.md`; Shannon (items 7–8), residual functions (item 9), Reed–Muller (item 10) in templates 04–06; updating `PROGRESS.md`.

## Tooling
- Editor: Zed. Python formatting on save with `ruff format` (global `ruff` in `~/.local/bin`). Zed settings are personal and not in the repo.
- Git remote: `origin` (`main`).

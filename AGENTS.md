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
- Undefined value in tables, decimal forms and K-maps: the em dash, written as `	ext{—}` inside formulas (a bare `—` in `$$` is not safe in GitHub/KaTeX).
- Decimal forms: $\Sigma(\dots)\,1\,(\dots)\,\text{—}$ and $\Pi(\dots)\,0\,(\dots)\,\text{—}$.
- MDNK = MDNF, MKNK = MCNF (Estonian → English).
- Täielik DNK = Complete DNF = disjunction of all prime implicants (not the canonical form).
- Taandatud DNK = reduced DNF.
- Jääkfunktsioon = subfunction (cofactor).
- Variables $x_1 \dots x_4$; $x_1$ is the leftmost bit of a row index (as in `src/function.py`).

## Code conventions
- Python 3.12+, `uv`, SymPy, pytest, ruff (line length 88, 4 spaces). Commands: `uv run pytest`, `uv run ruff check .`, `uv run ruff format .`.
- `src/` contains calculations. `tests/` verifies properties and writes proof fragments. `build_docs.py` runs the tests first, then fills `templates/` into `docs/`, then joins the parts into one Word file `build/IAX0010-homework-266257TAF.docx` (title page, IEEE references, arrays as Word tables).
- Use SymPy objects only where the value is rendered: domains, terms, covers, truth-table values, K-map cell values. Use plain Python for row indices, bit strings, `bool` checks, counters, and input dictionaries for `subs`.
- Pass domains as arguments to functions. Do not read module globals inside library functions. The student's code stays hardcoded in `src/function.py` for now; it will be adapted at the end.
- Tests check rules (membership, coverage, equivalence on the domains), not copied answers. Hand-checked examples are allowed when marked as such.
- Obsidian math: `$...$` inline, `$$` on their own lines for display. No `\(` / `\[`. Placeholders use HTML comments `<!-- GENERATED: name -->`.
- Each template gets only the values it names. A proof fragment `build/proofs/proof-<name>.md` is used only by a template that has the placeholder `<!-- GENERATED: proof-<name> -->`. A name a template does not use is ignored.

## Current state
- Task 1 (`docs/01-function.md`) is done. Commits: `5337ca9`, `ea5a80c`, `38aaf75`.
- Task 2 items 3–6 are done, in `docs/02-minimization.md` and `docs/03-normal-forms.md`:
  - `02` (item 3): MDNK by Karnaugh map, MKNK by McCluskey, equality check, minimality checks, alternative minimal forms (3 for MDNK, we chose M_1).
  - `03` (items 4–6): MKNK expanded and simplified to a DNF (6 terms; same function as MKNK, different from MDNK on the volatile rows 13 and 15); complete DNF (6 prime implicants); reduced DNF (5 terms, equal to MDNK); complete CNF (6 clauses).
  - Decisions: our own expansion with each step recorded; complete forms from the fully defined functions of MDNK and MKNK; reduced DNF by deleting terms and literals while the function stays the same (smallest found).
- Task 2 items 7–8: `docs/04-shannon-expansion.md`. Code in `src/shannon_expansion.py` (underscore, because Python cannot import names with hyphens). Item 7 uses the most frequent variable(s) of MDNK; ties expand over all tied variables. Item 8 uses two free variables, one if item 7 used two. We chose x1 and x3 for item 8.
- Source code: `src/minimization.py`, `src/normal_forms.py`, `src/shannon_expansion.py`. Tests: `tests/minimization_test.py`, `tests/normal_forms_test.py`, `tests/shannon_expansion_test.py`.
- Task 2 item 9: `docs/05-residual-functions.md`, code in `src/residual_functions.py`. Residuals at x2=0 and x1=1 are eight-row truth tables (Markdown tables, not LaTeX arrays, because GitHub does not draw `\hline`); residual at x4=1 is a minimal DNF.
- Task 2 item 10: `docs/06-reed-muller.md`, code in `src/reed_muller.py` (`reed_muller_form` in `src/latex.py`). Method from slides 169-173: disjoint cover of the ONE-domain, each term expanded with x = not x XOR 1, terms added by XOR. Checked by the 16-row rule, by brute force over all 2^16 polynomials (the form is unique), and by the Moebius transform.
- Single Word document: done (`build/IAX0010-homework-266257TAF.docx`, generated, not committed). Title page: course, name, group IADB10, matriculation number 266257TAF. The student exports the PDF himself.

## Tooling
- Editor: Zed. Python formatting on save with `ruff format` (global `ruff` in `~/.local/bin`). Zed settings are personal and not in the repo.
- Git remote: `origin` (`main`).
- Word build: `pypandoc-binary` (pandoc) and `python-docx` are dev dependencies. References are IEEE style (`IEEE Reference Guide for Authors`, attached by the student). Numbers follow the first citation in the text; `check_citations` enforces the order.
